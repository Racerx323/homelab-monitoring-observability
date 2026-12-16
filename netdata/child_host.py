"""Pilot-specific entry points for the guarded package window. No activation."""
import grp
import json
import os
from pathlib import Path
import pwd
import re
import stat
import sys
import time

import parent_host as host
from parent_host import require, run, digest, continuity
from pilot_sample import PILOT, sample
from pilot_observe import check
from child_limits import evaluate
from verify_cache import verify


def observe(data, masked):
    started = time.time()
    row = sample(PILOT, data['boot'])
    require(not check(row, PILOT, data['boot'], started,
                      agent_load='masked' if masked else 'not-found'), 'service paused')
    require(time.time() - started <= 30, 'late resource observation')
    require(row['units']['nautobot-protection.service']['ActiveState'] == 'inactive',
            'protection in progress')
    require(row['temperature_mC'] < 75000 and row['memory_kib']['MemAvailable'] >= 3 * 1024**2,
            'pilot pressure')
    require(all(0 < result[1] <= 1 for result in row['health'].values()), 'health latency')
    require(min(row['free_bytes'].values()) >= (10 if masked else 12) * host.GIB, 'disk reserve')
    require(not run('ss', '-H', '-lntu', 'sport = :8125 or sport = :19998 or sport = :19999'),
            'unexpected listener')
    if 'sample' in data:
        before = data['sample']
        require(row['vm'] == before['vm'], 'swap or OOM')
        delta = [b - a for a, b in zip(before['cpu'], row['cpu'], strict=True)]
        total = sum(delta)
        require(total > 0 and min(delta) >= 0 and (total - sum(delta[3:5])) * 100 < 70 * total
                and delta[4] * 100 < 5 * total, 'CPU pressure')
        busy = row['sectors_and_busy_ms'][2] - before['sectors_and_busy_ms'][2]
        require(0 <= busy < 200 * (row['utc'] - before['utc']), 'disk pressure')
        for name, workload in before['workloads'].items():
            now = row['workloads'][name]
            require(all(now[k] == workload[k] for k in ('pid', 'restarts')) and
                    now['events']['oom_kill'] == workload['events']['oom_kill'], 'workload changed')
    return row


def baseline(start, boot):
    continuity(boot, start, 1200)
    host.idle()
    host.absent()
    require(run('timedatectl', 'show', '-p', 'NTPSynchronized', '--value').strip() == 'yes', 'clock')
    for target, source in [('10.1.3.83', '10.1.2.170'),
                           ('fd36:5aa8:6971:1::83', 'fd36:5aa8:6971:1::170')]:
        route = run('ip', 'route', 'get', target).split()
        require(route[route.index('src') + 1] == source, 'route drift')
    uid = run('id', '-u', 'nautobot').strip()
    next_backup = run('runuser', '-u', 'nautobot', '--', 'env', 'XDG_RUNTIME_DIR=/run/user/' + uid,
                      'systemctl', '--user', 'show', 'nautobot-protection.timer',
                      '-p', 'NextElapseUSecRealtime', '--value').strip()
    require(next_backup and int(run('date', '-d', next_backup, '+%s')) > start + 2700,
            'backup overlaps window')
    require(not any(g.gr_name in ('docker', 'ceph', 'I2C') for g in grp.getgrall())
            and not Path('/etc/pve').exists() and not Path('/dev/nvidiactl').exists(),
            'package group access requires review')
    require(all(Path(p).stat().st_dev == Path('/').stat().st_dev for p in
                ('/var/tmp', '/var/lib', '/var/cache', '/var/log', '/etc', '/usr')), 'mount layout')
    data = dict(start=start, boot=boot, inventory=host.inventory(), stopped=[], owned={},
                timers={t: host.active(t) for t in host.TIMERS},
                masks=[str(p) for p in host.MASKS if p.is_symlink()],
                holds=run('apt-mark', 'showhold').splitlines(),
                auto=run('apt-mark', 'showauto').splitlines(), selections=run('dpkg', '--get-selections'),
                users=run('getent', 'passwd'), groups=run('getent', 'group'))
    require(set(data['timers'].values()) <= {'active', 'inactive'}, 'unstable timer')
    first = observe(data, False)
    time.sleep(60)
    last = observe(data, False)
    require(not evaluate(first, last), 'resource admission')
    data.update(sample=last, free=last['free_bytes']['/'])
    continuity(boot, start, 1200)
    return data


def guard(stage, data):
    continuity(data['boot'], data['start'], 1200)
    host.masked()
    require(all(host.active(t) == 'inactive' for t in host.TIMERS), 'timer restarted')
    require(host.inventory() == data['inventory'], 'package drift')
    require(int(run('du', '-sb', stage).split()[0]) <= host.GIB, 'staging budget')
    require(all(host.identity(Path(n)) == v for n, v in data['owned'].items()), 'control drift')
    row = observe(data, True)
    require(data['free'] - row['free_bytes']['/'] <= 2 * host.GIB, 'disk growth')


def installed(stage, data, final):
    continuity(data['boot'], data['start'], 2700 if final else 1800)
    require((stage / 'entered').is_file() and not os.path.lexists(host.POLICY), 'policy or marker')
    host.masked()
    host.idle()
    require(all(host.identity(Path(n)) == v for n, v in data['owned'].items()), 'control drift')
    group = grp.getgrnam('netdata')
    require(set(group.gr_mem) <= {'netdata'} and
            {p.pw_name for p in pwd.getpwall() if p.pw_gid == group.gr_gid} == {'netdata'}
            and not any('netdata' in g.gr_mem and g.gr_name != 'netdata' for g in grp.getgrall()),
            'account access')
    for name in ('netdata.conf', 'stream.conf', 'go.d/httpcheck.conf', 'ssl/parent-ca.pem'):
        path = Path('/etc/netdata') / name
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o640 and
                info.st_uid == 0 and info.st_gid == group.gr_gid and
                digest(path) == data['hashes'][path.name], 'file drift ' + name)
    require(Path('/etc/netdata/.opt-out-from-anonymous-statistics').read_bytes() == b'' and
            not list(Path('/etc').glob('cron*/*netdata*')), 'telemetry or cron')
    family = host.verify_added(data['inventory'], host.inventory(), data['archives'], final, count=23)
    if not final:
        run('apt-mark', 'hold', *family)
    host.verify_added(data['inventory'], host.inventory(), data['archives'], True, count=23)
    require(set(run('apt-mark', 'showhold').splitlines()) == set(data['holds']) | set(family), 'holds')
    auto = set(run('apt-mark', 'showauto').splitlines())
    added = {name.split('_')[0] for name in data['archives']}
    require({pkg for pkg in auto if pkg.split(':')[0] not in added} == set(data['auto']), 'auto marks')
    if not final:
        continuity(data['boot'], data['start'], 1800)
        (stage / 'holds-verified').touch(exist_ok=False)
    else:
        require(all(host.active(t) == v for t, v in data['timers'].items()), 'timers')
    row = observe(data, True)
    require(data['free'] - row['free_bytes']['/'] <= 2 * host.GIB, 'growth')
    continuity(data['boot'], data['start'], 2700 if final else 1800)
    print(json.dumps(row))


def main():
    os.umask(0o077)
    os.environ['LC_ALL'] = 'C'
    action, name = sys.argv[1:3]
    stage = Path(name)
    require(os.geteuid() == 0 and host.socket.gethostname().lower() == PILOT and
            re.fullmatch(r'/var/tmp/netdata-[a-zA-Z0-9_]+', name) and stage.resolve(strict=True) == stage
            and stage.stat().st_uid == 0 and not stage.stat().st_mode & 0o022, 'pilot staging')
    if action == 'baseline':
        print(json.dumps(baseline(int(sys.argv[3]), sys.argv[4])))
        return
    data = json.loads((stage / 'state.json').read_text())
    continuity(data['boot'], data['start'], 2700)
    if action == 'prepare':
        require(digest(stage / 'state.json') == sys.argv[3], 'state drift')
        verify(stage / 'archives', data['archives'], data['actions'])
        observe(data, False)
        require(all(not os.path.lexists(Path('/var/lib/systemd/deb-systemd-helper-masked', name))
                    for name in host.UNITS), 'helper mask')
        host.controls(stage, data)
        host.indexes(stage, data, guard=guard, hook='child_host.py')
    elif action == 'entering':
        if not (stage / 'entered').exists():
            guard(stage, data)
            require(digest(host.POLICY) == data['denial'], 'denial drift')
            (stage / 'entered').touch(exist_ok=False)
    elif action == 'configured':
        require((stage / 'entered').is_file(), 'missing entry')
        host.masked()
    elif action == 'restore':
        result = host.restore(stage, data)
        if result == 'restored':
            observe(data, False)
        print(result)
    elif action in ('installed', 'final'):
        installed(stage, data, action == 'final')
    else:
        raise ValueError('unknown action')


if __name__ == '__main__':
    main()
