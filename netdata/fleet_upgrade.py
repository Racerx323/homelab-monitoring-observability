"""Attended execution of a separately prepared and reviewed patch wave."""
import hashlib
import json
from pathlib import Path
import re
import shlex
import sys
import time

from fleet_release import HOSTS, ROOT, inspect, remote, summary
from release_probe import FAMILY
from upgrade_wave import patch_delta
from parent_host import require


def sha(data):
    return hashlib.sha256(data).hexdigest()


def validate(wave, report):
    require(list(wave['hosts']) == list(HOSTS), 'order')
    for host, item in wave['hosts'].items():
        require(re.fullmatch(r'/var/tmp/nd-review\.[A-Za-z0-9_-]+', item['stage']), 'stage')
        review = json.loads(item['review'])
        require(review['kind'] == 'held-patch' and review['node'] == host, 'scope')
        require(report[host] == [review['previous'], wave['target']] and
                review['target'] == wave['target'], 'version drift')
        require(set(review['packages']) == FAMILY, 'package membership')
        for name in ('upgrade_wave.py', 'parent_host.py', 'release_probe.py'):
            require(sha((ROOT/name).read_bytes()) == review['files'][name], 'runner drift')
        patch_delta('\n'.join(review['delta']), FAMILY, review['previous'], wave['target'])


def stage(host, item, boot, mode):
    review = json.loads(item['review'])
    checks = {name: review['files'][name] for name in ('upgrade_wave.py', 'parent_host.py', 'release_probe.py')}
    checks['review'] = sha(item['review'].encode())
    require(re.fullmatch('[a-f0-9-]{36}', boot), 'boot')
    script = f"set -eu; cd {item['stage']}; test \"$(stat -c %u:%a .)\" = 0:700; "
    for name, digest in checks.items():
        script += f"test \"$(sha256sum {name})\" = '{digest}  {name}'; "
    script += f"exec /usr/bin/python3 -EBs upgrade_wave.py {host} {boot} {checks['review']} {mode}"
    print(remote(host, 'sudo -n /bin/sh -c ' + shlex.quote(script), timeout=1200), flush=True)


def streams():
    peers = remote('j1-svmf', 'ss -Hnt state established sport = :19999')
    return all(f'[fd36:5aa8:6971:1::{ip}]:' in peers for ip in ('170', '75', '54', '53'))


def execute(wave, marker, confirm=input):
    print('Cold backup and readback before each stop-controlled APT transaction. Hold on uncertainty.')
    for host, item in wave['hosts'].items():
        print(host, item['stage'], json.loads(item['review'])['delta'])
    if confirm('Apply this wave once? Type APPLY [cancel] ') != 'APPLY':
        print('Cancelled')
        return
    marker.touch(exist_ok=False, mode=0o600)
    boots = {}
    for host, item in wave['hosts'].items():
        boots[host] = remote(host, 'cat /proc/sys/kernel/random/boot_id').strip()
        stage(host, item, boots[host], 'inspect')
    for host, item in wave['hosts'].items():
        require(streams(), 'stream unavailable')
        print('Starting', host, flush=True)
        stage(host, item, boots[host], 'apply')
        for _ in range(24):
            if streams():
                break
            time.sleep(5)
        else:
            raise RuntimeError('stream recovery incomplete')
        require(inspect()[host] == [wave['target']]*2, 'release or holds')
        require(remote(host, 'cat /proc/sys/kernel/random/boot_id').strip() == boots[host], 'boot drift')
        print(host, wave['target'], '18 held, TCP peers returned. Verify advancing Parent charts.')
        if confirm('Parent data advancing and services healthy? Type YES [stop] ') != 'YES':
            raise RuntimeError('acceptance pending')


def main(args):
    report = inspect()
    print(summary(report))
    require(None not in report.values(), 'check incomplete')
    if all(a == b for a, b in report.values()):
        return
    if len(args) != 2:
        sys.exit('Supply the private staged wave path and its independently reviewed SHA-256.')
    path = Path(args[0])
    data = path.read_bytes()
    require(sha(data) == args[1], 'review identity')
    wave = json.loads(data)
    validate(wave, report)
    require(sys.stdin.isatty() and sys.stdout.isatty(), 'attendance')
    execute(wave, path.with_name(args[1]+'.consumed'))


if __name__ == '__main__':
    main(sys.argv[1:])
