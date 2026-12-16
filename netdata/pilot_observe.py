"""One foreground, time-bounded pre-enrollment observation. No automatic retries."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

TARGETS = {'j2-svpi4mf': 'ama@10.1.2.170', 'j1-svmf': 'pi@10.1.3.83'}
KNOWN_HOSTS_SHA256 = 'd0bb9544e44474288b15ca68f12d8298af17ba72b18a9c05543075f7ad2c39bb'
PERIOD = 300
COUNT = 289


def check(row, host, previous, scheduled, *, agent_load='not-found'):
    if (row['host'] != host or not re.fullmatch('[a-f0-9-]{36}', row['boot'])
            or previous not in ('initial', row['boot'])):
        raise ValueError('identity or boot drift')
    if not -2 <= row['utc'] - scheduled <= 30:
        raise ValueError('clock drift or late sample')
    if row['failed_count'] or row['throttling'] != 'throttled=0x0':
        raise ValueError('failed units or throttle flags')
    pilot = host == 'j2-svpi4mf'
    if pilot and row['memory_kib']['MemAvailable'] < 1536 * 1024:
        raise ValueError('below Nautobot available memory floor')
    backup = 'nautobot-protection' if pilot else 'uptime-kuma-backup'
    job = row['units'][backup + '.service']
    if job['LoadState'] != 'loaded' or job.get('Result') != 'success':
        raise ValueError('backup state requires review')
    protection = pilot and job['ActiveState'] in ('activating', 'active')
    pause = False
    if pilot:
        for part in ('web', 'worker', 'scheduler', 'postgresql', 'redis'):
            name = 'nautobot-' + part
            if (not row['workloads'][name]['running']
                    or row['units'][name + '.service']['ActiveState'] != 'active'):
                if not protection or part in ('postgresql', 'redis'):
                    raise ValueError('workload unavailable: ' + name)
                pause = True
    if set(row['health']) != {'-4', '-6'}:
        raise ValueError('missing HTTPS measurement')
    if any(v[0] != 200 or v[2] != 0 for v in row['health'].values()):
        if not protection or row['units']['nautobot-web.service']['ActiveState'] == 'active':
            raise ValueError('HTTPS check failed')
        pause = True
    for name, props in row['units'].items():
        if name.endswith('.timer') or name in ('munin-node.service', 'apache2.service',
                                                'apprise-api.service', 'mailrise.service'):
            if props['ActiveState'] != 'active':
                raise ValueError('inactive service: ' + name)
    agent = row['units']['netdata.service']
    if host == 'j1-svmf' and agent['ActiveState'] != 'active':
        raise ValueError('Parent inactive')
    if host == 'j2-svpi4mf' and agent['LoadState'] != agent_load:
        raise ValueError('pilot installation changed')
    return pause


def collect(host, previous, keys, source):
    if hashlib.sha256(keys.read_bytes()).hexdigest() != KNOWN_HOSTS_SHA256:
        raise ValueError('host keys changed')
    cmd = ['ssh', '-F', '/dev/null', '-T', '-oBatchMode=yes', '-oConnectTimeout=7',
           '-oStrictHostKeyChecking=yes', '-oUpdateHostKeys=no', '-oGlobalKnownHostsFile=/dev/null',
           '-oUserKnownHostsFile=' + str(keys), TARGETS[host],
           'sudo -n timeout 30 python3 -IB - ' + host + ' ' + previous]
    p = subprocess.run(cmd, input=source, capture_output=True, timeout=42)
    if p.returncode or p.stderr:
        raise ValueError(f'SSH status {p.returncode}, stderr bytes {len(p.stderr)}')
    return json.loads(p.stdout)


def observe(start, keys, source, log):
    boots = dict.fromkeys(TARGETS, 'initial')
    paused = False
    oom = {}
    origin = time.monotonic() + start - time.time()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for index in range(COUNT):
            scheduled = start + index * PERIOD
            due = origin + index * PERIOD
            time.sleep(max(0, due - time.monotonic()))
            record = dict(index=index, scheduled=scheduled, samples={}, errors={})
            if abs(time.time() - scheduled) > 10 or abs(time.monotonic() - due) > 10:
                record['errors']['controller'] = 'missed slot or clock step'
            else:
                jobs = {h: pool.submit(collect, h, boots[h], keys, source) for h in TARGETS}
                for host, job in jobs.items():
                    try:
                        row = job.result()
                        record['samples'][host] = row
                        pause = check(row, host, boots[host], scheduled)
                        if host == 'j2-svpi4mf':
                            record['writer_pause'] = pause
                            if pause and (paused or index == COUNT - 1):
                                raise ValueError('writer recovery unconfirmed')
                            paused = pause
                        kills = row['vm']['oom_kill']
                        if kills != oom.setdefault(host, kills):
                            raise ValueError('host OOM count changed')
                        boots[host] = row['boot']
                    except Exception as exc:
                        record['errors'][host] = type(exc).__name__ + ': ' + str(exc)[:160]
            record['completed'] = time.time()
            log.write(json.dumps(record) + '\n')
            log.flush()
            os.fsync(log.fileno())
            if record['errors']:
                raise RuntimeError(f'observation stopped at slot {index}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--observe', help='approved SHA-256 of the exact observation inputs')
    args = parser.parse_args()
    os.umask(0o077)
    root = args.directory.resolve(strict=True)
    if root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
        parser.error('expected owner-private directory')
    keys = root / 'known_hosts'
    if hashlib.sha256(keys.read_bytes()).hexdigest() != KNOWN_HOSTS_SHA256:
        parser.error('wrong host keys')
    source = Path(__file__).with_name('pilot_sample.py').read_bytes()
    digest = hashlib.sha256(Path(__file__).read_bytes() + b'\0' + source + b'\0' + keys.read_bytes()).hexdigest()
    if args.observe is None:
        print(digest)
        return
    if args.observe != digest:
        parser.error('observation digest mismatch')
    start = (int(time.time()) // PERIOD + 1) * PERIOD
    with (root / 'observation.jsonl').open('x') as log:
        log.write(json.dumps(dict(digest=digest, start=start, end=start + 86400)) + '\n')
        log.flush()
        os.fsync(log.fileno())
        observe(start, keys, source, log)


if __name__ == '__main__':
    main()
