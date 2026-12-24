"""Guard the masked Pi 3 transaction. Run only in a verified private stage."""
import grp
import json
import os
from pathlib import Path
import shutil
import socket
import sys
import time

import parent_host as host
from parent_host import require, run
from verify_cache import verify


def observe():
    require(socket.gethostname().lower() == 'j2-svpi3bmf' and
            run('dpkg', '--print-architecture').strip() == 'arm64' and
            'VERSION_CODENAME=trixie' in Path('/etc/os-release').read_text().splitlines(), 'identity')
    require(run('timedatectl', 'show', '-p', 'NTPSynchronized', '--value').strip() == 'yes', 'clock')
    for unit in ('uptime-kuma.service', 'munin-node.service'):
        require(host.active(unit) == 'active', unit)
    response = run('curl', '-qfsS', '--noproxy', '*', '-o', '/dev/null', '-w', '%{http_code}',
                   '--max-time', '3', 'http://127.0.0.1:3001/')
    require(response in ('200', '302'), 'Kuma HTTP ' + response)
    available = int(next(x for x in Path('/proc/meminfo').read_text().splitlines()
                         if x.startswith('MemAvailable:')).split()[1])
    temperature = int(Path('/sys/class/thermal/thermal_zone0/temp').read_text())
    counters = {k: int(v) for k, v in map(str.split, Path('/proc/vmstat').read_text().splitlines())
                if k in ('oom_kill', 'pswpout')}
    row = dict(available_kib=available, temperature_mc=temperature, http=response,
               free=shutil.disk_usage('/').free, counters=counters,
               kuma=run('systemctl', 'show', 'uptime-kuma', '-p', 'InvocationID', '--value').strip())
    print(json.dumps(row), flush=True)
    require(available >= 256*1024 and temperature < 75000 and row['free'] >= 8*host.GIB, 'capacity')
    require(not run('ss', '-H', '-lntu', 'sport = :8125 or sport = :19998 or sport = :19999'), 'listener')
    return row


def check(data, phase='admission'):
    host.continuity(data['boot'], data['start'], 1200)
    row = observe()
    before = data['row']
    require(row['kuma'] == before['kuma'], 'Kuma restarted')
    require(row['counters']['oom_kill'] == before['counters']['oom_kill'], 'OOM kill')
    current = row['counters']['pswpout']
    if phase == 'installed':
        require(current >= before['counters']['pswpout'], 'swap counter reset')
        data['post_install_swap'] = current
    elif phase == 'final':
        require(current == data['post_install_swap'], 'continued swap-out after installation')
    else:
        require(current == before['counters']['pswpout'], 'swap-out before installation')


def prepare(stage, boot, review, *, observe=observe, check=check, release="trixie", version="2.13.0"):
    host.idle()
    host.absent()
    require(not any(os.path.lexists(p) for p in host.MASKS), 'existing mask')
    require(not any(g.gr_name in ('docker', 'ceph', 'I2C') for g in grp.getgrall()), 'extra groups')
    require(not Path('/etc/pve').exists() and not Path('/dev/nvidiactl').exists(), 'extra access')
    require(not any(Path('/etc/apt/preferences.d').glob('netdata*')), 'existing preference')
    hashes = review['files']
    for name, digest in hashes.items():
        require(host.digest(stage / name) == digest, 'input ' + name)
    verify(stage / 'archives', review['archives_sha256'], review['netdata_reviewed_delta'])
    data = dict(start=int(time.time()), boot=boot, row=observe(), inventory=host.inventory(),
                holds=run('apt-mark', 'showhold').splitlines(), hashes=hashes, owned={}, stopped=[],
                timers={t: host.active(t) for t in host.TIMERS}, masks=[])
    require(set(data['timers'].values()) == {'active'}, 'unexpected timer state')
    lists = stage / 'lists'
    lists.mkdir()
    (lists / 'partial').mkdir()
    for path in Path('/var/lib/apt/lists').iterdir():
        if path.is_file() and path.name != 'lock':
            (lists / path.name).symlink_to(path)
    prefix = f'repository.netdata.cloud_repos_stable_debian_{release}_'
    for name in ('Packages', 'InRelease'):
        shutil.copyfile(stage / (release + '.' + name), lists / (prefix + name))
    prefs = stage / 'prefs'
    shutil.copytree('/etc/apt/preferences.d', prefs)
    (prefs / 'netdata.pref').write_text(f'Package: netdata netdata-*\nPin: version {version}\nPin-Priority: 990\n')
    (stage / 'apt.conf').write_text(f'Dir::Etc::preferencesparts "{prefs}";\nDir::State::lists "{lists}";\n'
                                    'Dir::Cache::pkgcache "";\nDir::Cache::srcpkgcache "";\n')
    check(data)
    host.save(stage, data)


def main(action, boot, digest, *, proxy=None):
    if proxy:
        target = proxy.target()
        check_health = proxy.check
    else:
        target = 'j2-svpi3bmf'
        check_health = check
    counts = dict(count=23, family_count=18) if proxy else dict(count=24)
    stage = Path.cwd()
    require(stage.parent == Path('/var/tmp') and stage.name.startswith('netdata-proxy-' if proxy else 'netdata-pi3-') and
            stage.stat().st_uid == os.geteuid() == 0 and stage.stat().st_mode & 0o077 == 0, 'stage')
    require(host.BOOT.read_text().strip() == boot and socket.gethostname().lower() == target, 'target')
    require(host.digest(stage / 'review.json') == digest, 'review')
    review = json.loads((stage / 'review.json').read_text())
    if proxy:
        require(review['inventory_key'] == target.removeprefix('j1-sv'), 'proxy review')
        if action == 'prepare':
            return prepare(stage, boot, review, observe=proxy.observe, check=check_health,
                           release='bookworm', version='2.13.1')
    if action == 'prepare':
        return prepare(stage, boot, review)
    data = json.loads((stage / 'state.json').read_text())
    require(data['boot'] == boot, 'admission drift')
    if action == 'restore':
        print(host.restore(stage, data))
        return
    if action == 'controls':
        check_health(data)
        host.controls(stage, data)
        host.publish(stage, data)
        return
    host.masked()
    require(all(host.identity(Path(k)) == v for k, v in data['owned'].items()), 'control drift')
    if action == 'enter':
        check_health(data)
        host.idle()
        require(host.inventory() == data['inventory'] and
                all(host.active(t) == 'inactive' for t in host.TIMERS), 'package state drift')
        (stage / 'entered').touch(exist_ok=False)
        return
    require(action in ('installed', 'final') and (stage / 'entered').is_file(), 'phase')
    host.idle()
    require(not os.path.lexists(host.POLICY), 'temporary policy remains')
    family = host.verify_added(data['inventory'], host.inventory(), review['archives_sha256'],
                               action == 'final', **counts)
    if action == 'installed':
        run('apt-mark', 'hold', *family)
    host.verify_added(data['inventory'], host.inventory(), review['archives_sha256'], True, **counts)
    require(set(run('apt-mark', 'showhold').splitlines()) == set(data['holds']) | set(family), 'holds')
    if action == 'installed':
        (stage / 'holds-verified').touch(exist_ok=False)
    else:
        require(all(host.active(t) == v for t, v in data['timers'].items()), 'timers')
    for name in ('netdata.conf', 'stream.conf', 'ssl/parent-ca.pem'):
        f = Path('/etc/netdata') / name
        require(not f.is_symlink() and f.stat().st_uid == 0 and f.group() == 'netdata' and
                f.stat().st_mode & 0o7777 == 0o640 and host.digest(f) == data['hashes'][f.name], name)
    require(not any('netdata' in g.gr_mem and g.gr_name != 'netdata' for g in grp.getgrall()), 'groups')
    require(not list(Path('/etc').glob('cron*/*netdata*')) and
            Path('/etc/netdata/.opt-out-from-anonymous-statistics').read_bytes() == b'', 'cron or telemetry')
    check_health(data, action)
    if action == 'installed':
        host.save(stage, data)


if __name__ == '__main__':
    os.umask(0o077)
    main(*sys.argv[1:])
