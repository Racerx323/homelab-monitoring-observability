"""First svmf installation only. All persistent changes need an admitted baseline."""
import fcntl
import grp
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import socket
import stat
import subprocess
import sys
import time

BOOT = Path('/proc/sys/kernel/random/boot_id')
UNITS = ('netdata.service', 'netdata-updater.service', 'netdata-updater.timer')
MASKS = tuple(Path('/etc/systemd/system') / unit for unit in UNITS)
TIMERS = ('apt-daily.timer', 'apt-daily-upgrade.timer')
SOURCE = Path('/etc/apt/sources.list.d/netdata.sources')
KEY = Path('/usr/share/keyrings/netdata-archive-keyring.gpg')
POLICY = Path('/usr/sbin/policy-rc.d')
ABSENT = (SOURCE, KEY, POLICY, Path('/var/lib/systemd/deb-systemd-helper-masked/netdata.service'),
          *map(Path, ['/etc/netdata', '/var/lib/netdata', '/var/cache/netdata', '/var/log/netdata']))
SERVICES = ('apache2', 'webmin', 'munin-node', 'mailrise', 'apprise-api')
GIB = 1024**3


def require(ok, message):
    if not ok:
        raise ValueError(message)


def run(*args, timeout=45):
    result = subprocess.run(args, text=True, capture_output=True, timeout=timeout)
    if result.returncode or result.stderr:
        raise ValueError(f'{args[0]} status={result.returncode} diagnostics={result.stderr[:250]}')
    return result.stdout


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def continuity(boot, start, limit):
    require(BOOT.read_text().strip() == boot, 'boot changed, manual reconciliation required')
    elapsed = time.time() - start
    require(0 <= elapsed < limit, f'window elapsed={elapsed:.1f} limit={limit}')


def inventory():
    return run('dpkg-query', '-W', '-f=${Package}\\t${Architecture}\\t${Version}\\t${db:Status-Abbrev}\\n')


def idle():
    for lock in ('/var/lib/dpkg/lock', '/var/lib/dpkg/lock-frontend',
                 '/var/lib/apt/lists/lock', '/var/cache/apt/archives/lock'):
        if os.path.exists(lock):
            with open(lock, 'r+') as stream:
                fcntl.lockf(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
    for name in TIMERS:
        require(active(name.replace('.timer', '.service')) == 'inactive', f'busy {name}')
    require(not run('dpkg', '--audit'), 'dpkg audit residue')


def active(unit):
    return run('systemctl', 'show', '-p', 'ActiveState', '--value', unit).strip()


def health(start):
    require(socket.gethostname().lower() == 'j1-svmf' and run('dpkg', '--print-architecture').strip() == 'arm64'
            and 'VERSION_CODENAME=bookworm' in Path('/etc/os-release').read_text().splitlines(), 'wrong host or OS')
    addresses = run('ip', '-o', 'addr', 'show', 'dev', 'eth0').split()
    require({'10.1.3.83/22', 'fd36:5aa8:6971:1::83/64'} <= set(addresses), 'eth0 drift')
    require(run('timedatectl', 'show', '-p', 'NTPSynchronized', '--value').strip() == 'yes', 'clock')
    require(not run('systemctl', '--failed', '--no-legend', '--plain').strip(), 'failed units')
    for service in SERVICES:
        require(active(service + '.service') == 'active', 'inactive ' + service)
    ports = {line.split()[3].rsplit(':', 1)[1] for line in run('ss', '-Hlnt').splitlines()}
    require({'80', '443', '10000'} <= ports and not {'19998', '19999'} & ports, 'listener drift')
    run('curl', '-q', '-fsS', '--noproxy', '*', '-m', '5', '-o', '/dev/null',
        'http://127.0.0.1:8000/status')
    for port in (8025, 4949, 443, 10000):
        with socket.create_connection(('127.0.0.1', port), timeout=3):
            pass
    for path in ('/', '/etc', '/usr', '/var', '/var/tmp', '/var/lib/dpkg', '/tmp'):
        free = shutil.disk_usage(path).free
        require(free >= 4 * GIB, f'{path} free={free}')
    memory = int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])
    require(memory >= 2 * 1024**2, f'MemAvailable KiB={memory}')
    require(not run('journalctl', '-k', '--since', '@' + str(start), '-p', 'err',
                    '--quiet', '--no-pager').strip(), 'new kernel errors')
    return {k: int(v) for k, v in (row.split() for row in Path('/proc/vmstat').read_text().splitlines())
            if k in ('pswpin', 'pswpout')}


def absent():
    for path in ABSENT:
        require(not os.path.lexists(path), f'unmanaged {path}')
    for path in MASKS:
        require(not os.path.lexists(path) or (path.is_symlink() and os.readlink(path) == '/dev/null'),
                f'foreign unit {path}')
    for unit in UNITS:
        require(active(unit) == 'inactive', f'active {unit}')
        require(not os.path.lexists(Path('/run/systemd/system', unit)), f'runtime override {unit}')
        require(not any(Path(p, unit + '.d').exists() for p in ('/etc/systemd/system', '/run/systemd/system')),
                f'unit overrides {unit}')
    require(all(x.pw_name != 'netdata' for x in pwd.getpwall()) and
            all(x.gr_name != 'netdata' for x in grp.getgrall()), 'existing account')
    require(not list(Path('/etc').glob('cron*/*netdata*')), 'existing cron')
    for path in [Path('/etc/apt/sources.list'), *SOURCE.parent.glob('*.list'), *SOURCE.parent.glob('*.sources')]:
        if path.is_file():
            source = path.read_text().lower()
            require('netdata' not in source, 'pre-existing Netdata origin')
            require(not re.search(r'(trusted|allow-insecure|allow-weak)\s*[:=]\s*(yes|true|1)', source),
                    'unverified source')
    require(not list(Path('/var/lib/apt/lists').glob('*netdata*')), 'pre-existing Netdata lists')


def baseline(start):
    boot = BOOT.read_text().strip()
    continuity(boot, start, 1200)
    first = health(start)
    idle()
    absent()
    time.sleep(60)
    require(first == health(start), 'swap activity')
    idle()
    absent()
    timers = {name: active(name) for name in TIMERS}
    require(set(timers.values()) <= {'active', 'inactive'}, 'unstable timers')
    data = dict(boot=boot, start=start, inventory=inventory(), timers=timers, swap=first,
                absent=list(map(str, ABSENT)), masks=[str(p) for p in MASKS if p.is_symlink()],
                holds=run('apt-mark', 'showhold').splitlines(), auto=run('apt-mark', 'showauto').splitlines(),
                selections=run('dpkg', '--get-selections'), groups=run('getent', 'group'),
                users=run('getent', 'passwd'))
    continuity(boot, start, 1200)
    return data


def identity(path):
    info = path.lstat()
    return [info.st_dev, info.st_ino, info.st_uid, info.st_gid, info.st_mode,
            os.readlink(path) if path.is_symlink() else digest(path)]


def masked():
    for unit, path in zip(UNITS, MASKS):
        require(os.readlink(path) == '/dev/null' and active(unit) == 'inactive' and
                run('systemctl', 'show', '-p', 'LoadState', '--value', unit).strip() == 'masked',
                'containment ' + unit)


def save(stage, data):
    tmp = stage / 'state.new'
    tmp.write_text(json.dumps(data))
    tmp.replace(stage / 'state.json')
    require(json.loads((stage / 'state.json').read_text()) == data, 'recovery readback')


def controls(stage, data):
    idle()
    absent()
    require(inventory() == data['inventory'], 'baseline drift')
    continuity(data['boot'], data['start'], 1200)
    for timer, original in data['timers'].items():
        require(active(timer) == original, 'timer drift')
        if original == 'active':
            run('systemctl', 'stop', timer)
            data['stopped'].append(timer)
            save(stage, data)
    idle()
    for path in MASKS:
        if str(path) not in data['masks']:
            path.symlink_to('/dev/null')
            data['owned'][str(path)] = identity(path)
            save(stage, data)
    run('systemctl', 'daemon-reload')
    masked()


def publish(stage, data):
    for path in (KEY, SOURCE):
        src = stage / path.name
        require(digest(src) == data['hashes'][path.name], 'source input drift')
        with path.open('xb') as output:
            output.write(src.read_bytes())
            os.fchmod(output.fileno(), 0o644)
        data['owned'][str(path)] = identity(path)
        save(stage, data)
        require(digest(path) == digest(src), 'published input drift')


def check_window(stage, data):
    continuity(data['boot'], data['start'], 1200)
    require(data['swap'] == health(data['start']), 'swap activity')
    require(int(run('du', '-sb', stage).split()[0]) <= 2 * GIB, 'scratch limit')
    masked()
    for path, expected in data['owned'].items():
        require(identity(Path(path)) == expected, 'owned control drift ' + path)
    require(all(active(t) == 'inactive' for t in TIMERS), 'timer restarted')
    require(inventory() == data['inventory'], 'package baseline drift')


def indexes(stage, data, *, guard=check_window, hook='parent_host.py'):
    require(hook in ('parent_host.py', 'child_host.py'), 'unknown package hook')
    lists = stage / 'lists'
    lists.mkdir()
    # Permit _apt traversal only. State files remain 0600 and archives 0700.
    stage.chmod(0o711)
    lists.chmod(0o755)
    (lists / 'partial').mkdir()
    require(not any(token in run('apt-config', 'dump').lower() for token in
                    ('allowinsecurerepositories "true"', 'allowunauthenticated "true"')),
            'insecure APT defaults')
    cfg = stage / 'apt.conf'
    cfg.write_text(f'Dir::State::lists "{lists}/";\nDir::Cache::pkgcache "";\n'
                   'Dir::Cache::srcpkgcache "";\n'
                   f'DPkg::Pre-Invoke {{ "/usr/bin/python3 {stage}/{hook} entering {stage}"; }};\n'
                   f'DPkg::Post-Invoke {{ "/usr/bin/python3 {stage}/{hook} configured {stage}"; }};\n')
    os.environ['APT_CONFIG'] = str(cfg)
    update = stage / 'update.conf'
    update.write_text('#clear APT::Update::Post-Invoke;\n#clear APT::Update::Post-Invoke-Success;\n'
                      '#clear APT::Update::Pre-Invoke;\n')
    effective = run('apt-config', 'dump')
    require(str(lists) + '/' in effective and f'{stage}/{hook} entering {stage}' in effective,
            'isolated APT configuration missing')
    parts = stage / 'parts'
    parts.mkdir()
    for src in SOURCE.parent.iterdir():
        if src.suffix in ('.list', '.sources'):
            shutil.copyfile(src, parts / src.name)
    for path in (KEY, SOURCE):
        require(digest(stage / path.name) == data['hashes'][path.name], 'source drift')
    (stage / KEY.name).chmod(0o644)
    (parts / SOURCE.name).write_text((stage / SOURCE.name).read_text().replace(str(KEY), str(stage / KEY.name)))
    opts = ['-o', f'Dir::Etc::sourceparts={parts}/']
    run('apt-get', *opts, '-c', update, '--error-on=any', 'update', timeout=300)
    signed_hashes(data, opts)
    guard(stage, data)
    publish(stage, data)
    signed_hashes(data, [])
    guard(stage, data)


def signed_hashes(data, opts):
    for filename, expected in data['archives'].items():
        name, version, arch = filename[:-4].split('_')
        records = run('apt-cache', *opts, 'show', name + '=' + version).strip().split('\n\n')
        require(records and all('SHA256: ' + expected in r.splitlines() and
                                'Architecture: ' + arch in r.splitlines() for r in records),
                'signed index mismatch ' + name)


def restore(stage, data):
    continuity(data['boot'], data['start'], 2700)
    idle()
    require(not os.path.lexists(POLICY), 'package policy requires reconciliation')
    entered = (stage / 'entered').exists()
    if entered:
        masked()
        for path, expected in data['owned'].items():
            require(identity(Path(path)) == expected, 'foreign control ' + path)
        # A partial installation can leave an unheld package family.
        # Do not release automatic updates until all holds are verified.
        require((stage / 'holds-verified').exists(), 'retain masks and timers for manual reconciliation')
    else:
        require(inventory() == data['inventory'], 'uncertain package state')
        for path, expected in data['owned'].items():
            require(identity(Path(path)) == expected, 'foreign control ' + path)
        for path in reversed(list(data['owned'])):
            Path(path).unlink()
        if data['owned']:
            run('systemctl', 'daemon-reload')
    for timer in reversed(data['stopped']):
        if active(timer) == 'inactive':
            run('systemctl', 'start', timer)
    require(all(active(t) == state for t, state in data['timers'].items()), 'timer restore')
    if not entered:
        absent()
        require([str(p) for p in MASKS if p.is_symlink()] == data['masks'], 'mask restore')
    return 'contained' if entered else 'restored'


def verify_added(before, current, archives, held, *, count=22, family_count=17):
    def rows(value):
        result = {}
        for line in value.splitlines():
            name, arch, version, status = line.split('\t')
            require((name, arch) not in result, 'duplicate package')
            result[name, arch] = (version, status)
        return result
    expected = rows(before)
    family = []
    for filename in archives:
        name, version, arch = filename[:-4].split('_')
        require(not any(n == name for n, _ in expected), 'existing package ' + name)
        if name == 'netdata' or name.startswith('netdata-'):
            family.append(name)
        expected[name, arch] = (version, 'hi ' if held and name in family else 'ii ')
    require(len(family) == family_count and len(archives) == count and expected == rows(current), 'installed set drift')
    return family


def verify_install(stage, data, final):
    continuity(data['boot'], data['start'], 2700 if final else 1800)
    require((stage / 'entered').is_file(), 'missing package admission marker')
    masked()
    idle()
    require(not os.path.lexists(POLICY), 'policy residue')
    require(health(data['start']) == data['swap'], 'swap activity')
    for path, expected in data['owned'].items():
        require(identity(Path(path)) == expected, 'control drift ' + path)
    for name in ('netdata.conf', 'stream.conf', 'ssl/parent.pem'):
        path = Path('/etc/netdata') / name
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_uid == 0 and info.st_gid == grp.getgrnam('netdata').gr_gid
                and stat.S_IMODE(info.st_mode) == 0o640 and digest(path) == data['hashes'][path.name],
                'config drift ' + name)
    require(Path('/etc/netdata/.opt-out-from-anonymous-statistics').read_bytes() == b'', 'telemetry opt-out')
    # Both public keys stay in memory. Never include the private file in a receipt.
    ssl = Path('/etc/netdata/ssl')
    require(run('openssl', 'pkey', '-in', ssl / 'parent.key', '-passin', 'pass:', '-pubout') ==
            run('openssl', 'x509', '-in', ssl / 'parent.pem', '-pubkey', '-noout'), 'TLS key mismatch')
    family = verify_added(data['inventory'], inventory(), data['archives'], final)
    if not final:
        run('apt-mark', 'hold', *family)
    verify_added(data['inventory'], inventory(), data['archives'], True)
    require(set(run('apt-mark', 'showhold').splitlines()) == set(data['holds']) | set(family), 'hold drift')
    require(not list(Path('/etc').glob('cron*/*netdata*')), 'review cron')
    if not final:
        continuity(data['boot'], data['start'], 1800)
        (stage / 'holds-verified').touch(exist_ok=False)
    if final:
        require(all(active(t) == state for t, state in data['timers'].items()), 'timer drift')


def main():
    os.umask(0o077)
    os.environ['LC_ALL'] = 'C'
    require(os.geteuid() == 0, 'root required')
    action, argument = sys.argv[1:3]
    if action == 'baseline':
        print(json.dumps(baseline(int(argument))))
        return
    stage = Path(argument)
    require(re.fullmatch(r'/var/tmp/netdata-[a-zA-Z0-9_]+', argument) and
            stage.resolve(strict=True) == stage and stage.stat().st_uid == 0 and
            not stage.stat().st_mode & 0o022, 'unsafe staging')
    data = json.loads((stage / 'state.json').read_text())
    continuity(data['boot'], data['start'], 2700)
    if action == 'prepare':
        require(digest(stage / 'parent_host.py') == data['host_sha256'], 'host helper drift')
        require(digest(stage / 'state.json') == sys.argv[3], 'baseline receipt drift')
        continuity(data['boot'], data['start'], 1200)
        require(data['swap'] == health(data['start']), 'baseline pressure')
        controls(stage, data)
        indexes(stage, data)
    elif action == 'configured':
        continuity(data['boot'], data['start'], 1800)
        require((stage / 'entered').exists(), 'missing dpkg entry')
        masked()
    elif action == 'entering':
        if not (stage / 'entered').exists():
            check_window(stage, data)
            require(digest(POLICY) == data['denial'], 'policy drift')
            (stage / 'entered').touch(exist_ok=False)
    elif action == 'restore':
        print(restore(stage, data))
    elif action in ('installed', 'final'):
        verify_install(stage, data, action == 'final')
    else:
        raise ValueError('unknown phase')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
        sys.exit(f'{sys.argv[1]} held: {error}')
