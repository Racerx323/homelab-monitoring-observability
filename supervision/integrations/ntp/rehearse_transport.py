"""Single-use, preparation-only W-023 exercise. Never publish an admission."""
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import socket
import sqlite3
import subprocess
import sys
import time

BASE = Path('/run/w023-check')
ROLES = ('worker', 'monitor', 'ingest')
HOSTS = dict(worker='j2-svntp1', monitor='j2-svnjn2gbdev', ingest='j2-svpi3bmf', collector='J1-SVMF')
IPS = dict(worker='10.1.0.51', monitor='10.1.3.204', ingest='10.1.3.75')
LAB = socket.gethostname() == 'w023-lab' and Path('/run/.containerenv').is_file()
BOOT = Path('/proc/sys/kernel/random/boot_id')
sys.path.insert(0, str(BASE))
import collector
import native
import observer


def check(ok):
    if not ok:
        raise ValueError('rehearsal guard')


def run(*args, data=None, timeout=10):
    return subprocess.check_output(args, input=data, text=True, timeout=timeout).strip()


def public(key):
    check(re.fullmatch(r'ssh-ed25519 [A-Za-z0-9+/]{68}', key))
    return key


def keyfile(path):
    return public(' '.join(path.read_text().split()[:2]))


def as_user(role, action, payload):
    return run('runuser', '-u', account(role), '--', '/usr/bin/python3', '-IB',
               str(BASE / 'rehearse_transport.py'), role, action,
               data=json.dumps(payload), timeout=25)


def account(role):
    return 'operation-supervision' if role == 'collector' else 'w023' + role


def owner(role):
    return pwd.getpwnam(account(role))


def source(role, root, policy):
    unit = 'w023-' + role + '.service'
    run('/usr/bin/systemd-run', '--quiet', '--unit=' + unit, '--property=Type=exec',
        '--description=' + policy['operation'] + '-' + policy['stage'],
        '--property=User=' + account(role), '--property=WorkingDirectory=' + str(root),
        '--property=RuntimeMaxSec=480', '--property=PrivateNetwork=yes',
        '--property=NoNewPrivileges=yes', '--property=ProtectSystem=strict',
        '--property=ProtectHome=yes', '--property=PrivateDevices=yes',
        '/bin/sleep', '470')
    state = native.unit(unit)
    check(state['ActiveState'] == 'active' and state['WorkingDirectory'] == str(root))
    (BASE / (role + '.invocation')).write_text(state['InvocationID'])
    if not LAB:
        for prop in ('PrivateNetwork', 'PrivateDevices', 'NoNewPrivileges'):
            check(run('/bin/systemctl', 'show', unit, '-p', prop, '--value') == 'yes')
    ready = dict(operation=policy['operation'], stage=policy['stage'],
                 boot=BOOT.read_text().strip(), invocation=state['InvocationID'])
    check(re.fullmatch('[0-9a-f]{32}', ready['invocation']))
    path = root / (role + '-ready.json')
    path.write_text(json.dumps(ready))
    os.chown(path, owner(role).pw_uid, -1)
    return ready


def key_expiry(epoch):
    # OpenSSH 8.2 parses local wall time only. Reject ambiguous fall-back times.
    check(type(epoch) is int and 'TZ' not in os.environ)
    wall = time.localtime(epoch)
    for dst in (0, 1):
        candidate = time.mktime((*wall[:8], dst))
        if time.localtime(candidate)[:6] == wall[:6]:
            check(candidate == epoch)
    check(time.mktime(wall) == epoch)
    return time.strftime('%Y%m%d%H%M%S', wall)


def prepare(role, root, policy):
    name = account(role)
    home = BASE / (role + '-login')
    if role != 'collector':
        key = public(policy['key'])
        home.mkdir(mode=0o755)
        home.chmod(0o755)
        (home / '.ssh').mkdir(mode=0o755)
        (home / '.ssh').chmod(0o755)
        run('useradd', '--system', '--no-create-home', '--no-user-group', '--gid', 'nogroup',
            '--no-log-init', '--comment', policy['operation'] + '-' + policy['stage'], '--home-dir', str(home), '--shell', '/bin/sh', name)
        check(owner(role).pw_dir == str(home))
        (BASE / (role + '.uid')).write_text(str(owner(role).pw_uid))
    user = owner(role)
    root.mkdir(mode=0o700)
    os.chown(root, user.pw_uid, user.pw_gid)
    if role == 'collector':
        return json.loads(as_user(role, 'keys', {}))
    addr = '127.0.0.1' if LAB else '10.1.3.83'
    expiry = key_expiry(policy['expires'])
    forced = f'/usr/bin/python3 -IB {BASE}/rehearse_transport.py {role} restricted'
    line = f'restrict,from="{addr}",expiry-time="{expiry}",command="{forced}" {key}\n'
    auth = home / '.ssh/authorized_keys'
    (BASE / (role + '.auth')).write_text(hashlib.sha256(line.encode()).hexdigest())
    auth.write_text(line)
    auth.chmod(0o644)
    if role != 'ingest':
        return source(role, root, policy)
    return json.loads(as_user(role, 'arm', policy))


def restricted(role, root, op):
    check(os.environ.get('SSH_ORIGINAL_COMMAND') == '/usr/bin/false')
    check(not os.environ.get('SSH_TTY'))
    if role in ('worker', 'monitor'):
        row = native.sample(root, role, op, None, rehearsal=True)
        check(row['active'])
        return row
    check(role == 'ingest')
    pair = collector.read_record(sys.stdin.buffer)
    check(set(pair) == {'worker', 'monitor'} and all(pair.values()))
    now = int(time.time())
    report = collector.combine(op, pair['worker'], pair['monitor'], now)
    check(report['phase'] == 'preparing' and report['worker'] and report['monitor'])
    state = observer.store(root / 'test.db', now, operation=op, report=report)
    observer.admission(state, now)
    return {}


def configure(root, data):
    config = root / 'ssh_config'
    lines = ['Host *', '    GlobalKnownHostsFile /dev/null', '    CheckHostIP no',
             '    UserKnownHostsFile ' + str(root / 'known_hosts'), '    RequestTTY no',
             '    PreferredAuthentications publickey', '    PasswordAuthentication no',
             '    KbdInteractiveAuthentication no', '    CanonicalizeHostname no', '    ProxyCommand none', '    HostKeyAlgorithms ssh-ed25519']
    pins = []
    for role in ROLES:
        addr = '127.0.0.1' if LAB else IPS[role]
        pins.append(role + ' ' + public(data[role]))
        lines.extend(['Host ' + role, '    HostName ' + addr, '    HostKeyAlias ' + role,
                      '    User ' + account(role), '    IdentityFile ' + str(root / role)])
    with config.open('x') as stream:
        stream.write('\n'.join(lines) + '\n')
    (root / 'known_hosts').write_text('\n'.join(pins) + '\n')
    return {}


def transport(root, data):
    configure(root, data)
    start = time.monotonic()
    collector.collect_with_config(root / 'ssh_config')
    return dict(elapsed=time.monotonic() - start)


def timer(role, spec, start):
    check(role in ('collector', 'ingest') and os.geteuid() == 0)
    name = 'w023-' + spec['operation'] + '-' + role
    label = spec['operation'] + '-' + spec['stage']
    if not start:
        for suffix in ('.timer', '.service'):
            unit = name + suffix
            info = run('/bin/systemctl', 'show', unit, '-p', 'LoadState,Description')
            props = dict(line.split('=', 1) for line in info.splitlines())
            if props['LoadState'] != 'not-found':
                check(props['Description'] == label)
                run('/bin/systemctl', 'stop', unit)
                check(run('/bin/systemctl', 'show', unit, '-p', 'ActiveState', '--value') in
                      ('inactive', 'failed'))
        return
    offsets = range(1, 82, 20) if role == 'collector' else range(1, 112, 10)
    for suffix in ('.timer', '.service'):
        check(run('/bin/systemctl', 'show', name + suffix, '-p', 'LoadState', '--value') == 'not-found')
    check(spec['expires'] - time.time() > 150)
    run('/usr/bin/systemd-run', '--quiet', '--unit=' + name, '--description=' + label,
        *('--on-active=%ds' % n for n in offsets), '--timer-property=AccuracySec=1s',
        '--timer-property=Description=' + label, '--property=Type=oneshot',
        '--property=TimeoutStartSec=' + ('17' if role == 'collector' else '8'),
        '--property=User=' + account(role), '--property=NoNewPrivileges=yes',
        '--property=WorkingDirectory=' + str(BASE / role),
        '/usr/bin/python3', '-IB', str(BASE / 'rehearse_transport.py'), role, 'scheduled')
    check(run('/bin/systemctl', 'is-active', name + '.timer') == 'active')


def scheduled(role, root, op):
    check(role in ('collector', 'ingest'))
    marker = root / 'pending'
    with marker.open('x') as f:
        f.write(str(time.time()))
    start = time.monotonic()
    if role == 'collector':
        collector.collect_with_config(root / 'ssh_config')
    else:
        observer.store(root / 'test.db', int(time.time()), operation=op, tick=True)
    elapsed = time.monotonic() - start
    check(elapsed < (15 if role == 'collector' else 8))
    with (root / 'samples').open('a') as f:
        f.write(json.dumps([int(time.time()), elapsed]) + '\n')
    marker.unlink()
    return {}


def manager_only(uid):
    # After SSH exits, logind can retain the user manager and its PAM helper.
    busy = False
    for proc in Path('/proc').iterdir():
        if not proc.name.isdecimal():
            continue
        try:
            if proc.stat().st_uid != uid:
                continue
            groups = (proc / 'cgroup').read_text().splitlines()
            check(any(('user@%d.service' % uid) in line.split(':', 2)[-1].split('/')
                      for line in groups))
            busy = True
        except (FileNotFoundError, ProcessLookupError):
            continue
    return busy


def wait_for_logout(user):
    end = time.monotonic() + 16
    while manager_only(user.pw_uid):
        if time.monotonic() >= end:
            raise TimeoutError('user manager still active after revocation')
        time.sleep(.25)
    check(pwd.getpwnam(user.pw_name) == user)


def retire(role, root, spec):
    home = BASE / (role + '-login')
    label = spec['operation'] + '-' + spec['stage']
    uid = BASE / (role + '.uid')
    auth = home / '.ssh/authorized_keys'
    try:
        user = owner(role)
    except KeyError:
        check(not uid.exists() and not auth.exists() and not root.exists())
        return
    check(user.pw_dir == str(home) and user.pw_gecos == label and user.pw_shell == '/bin/sh')
    if uid.exists():
        check(uid.read_text() == str(user.pw_uid))
    else:
        check(not root.exists() and not auth.exists())
    if auth.exists():
        check(auth.resolve() == auth and auth.stat().st_uid == 0)
        check(hashlib.sha256(auth.read_bytes()).hexdigest() == (BASE / (role + '.auth')).read_text())
    unit = 'w023-' + role + '.service'
    if role != 'ingest':
        state = run('/bin/systemctl', 'show', unit, '-p',
                    'LoadState,ActiveState,InvocationID,Description,User,WorkingDirectory')
        props = dict(line.split('=', 1) for line in state.splitlines())
        if props['LoadState'] != 'not-found':
            check(props['Description'] == label and props['User'] == account(role)
                  and props['WorkingDirectory'] == str(root))
            marker = BASE / (role + '.invocation')
            if marker.exists() and props['ActiveState'] == 'active':
                check(props['InvocationID'] == marker.read_text())
            run('/bin/systemctl', 'stop', unit)
        check(run('/bin/systemctl', 'show', unit, '-p', 'ActiveState', '--value') == 'inactive')
    auth.unlink(missing_ok=True)
    wait_for_logout(user)
    run('userdel', account(role))


def execute(role, action, data):
    root = BASE / role
    check(role in HOSTS and (LAB or socket.gethostname().split('.')[0] == HOSTS[role]))
    if action == 'setup':
        check(os.geteuid() == 0 and 0 < data['expires'] - time.time() <= 600)
        check(re.fullmatch('TEST-W023-[A-Z0-9]{6,16}', data['operation']))
        spec = BASE / (role + '.json')
        with spec.open('x') as stream:
            json.dump({k: data[k] for k in ('operation', 'expires', 'stage')}, stream)
        spec.chmod(0o644)
        return prepare(role, root, data)
    spec = json.loads((BASE / (role + '.json')).read_text())
    op = spec['operation']
    if action == 'close':
        check(os.geteuid() == 0 and all(spec[k] == data[k] for k in spec))
        check(set(spec) == {'operation', 'stage', 'expires'})
        if (BASE / (role + '.scheduled')).exists():
            timer(role, spec, False)
        if role != 'collector':
            retire(role, root, spec)
        return dict(closed=role)
    check(time.time() < spec['expires'] and (owner(role).pw_uid == os.geteuid() or action == 'schedule'))
    if action == 'schedule':
        check(os.geteuid() == 0 and role in ('collector', 'ingest'))
        if role == 'collector':
            as_user(role, 'configure', data)
        (BASE / (role + '.scheduled')).touch(exist_ok=False)
        timer(role, spec, True)
        return dict(started=role)
    if action == 'scheduled':
        return scheduled(role, root, op)
    if action == 'configure' and role == 'collector':
        return configure(root, data)
    if action == 'samples':
        check(not (root / 'pending').exists())
        return [json.loads(l) for l in (root / 'samples').read_text().splitlines()]
    if action == 'restricted':
        return restricted(role, root, op)
    if action == 'keys' and role == 'collector':
        for name in ROLES:
            run('ssh-keygen', '-q', '-t', 'ed25519', '-N', '', '-f', str(root / name))
        return {name: keyfile(root / (name + '.pub')) for name in ROLES}
    if action == 'run' and role == 'collector':
        return transport(root, data)
    db = root / 'test.db'
    now = int(time.time())
    check(role == 'ingest')
    if action == 'arm':
        policy = dict(operation=op, incident='REHEARSAL', stage=spec['stage'],
                      identities=data['identities'], end=spec['expires'], heartbeat=60,
                      stall=420, receipt_age=420, lead=300, window=1920, recovery_page=1200,
                      warning_lead=30, ack=300, fallback=30, backup=60, loss_limit=180, exit_limit=180)
        observer.store(db, now, policy)
        observer.store(db, now, operation=op, tick=True)
        return dict(tick=now)
    if action in ('verify', 'history'):
        with sqlite3.connect(db.as_uri() + '?mode=ro', uri=True) as conn:
            state = json.loads(conn.execute('select data from state').fetchone()[0])
        check('issued' not in state and not any(a['severity'] == 'critical' for a in state['alerts'].values()))
        result = observer.admission(state, now)
        if action == 'history':
            result.update(history=conn.execute('select utc,kind,heartbeat,held from history order by rowid').fetchall())
        return result
    raise ValueError('invalid action')


if __name__ == '__main__':
    os.umask(0o077)
    os.environ['PATH'] = '/usr/sbin:/usr/bin:/sbin:/bin'
    role, action = sys.argv[1:]
    if action in ('run', 'verify', 'history', 'samples') and os.geteuid() == 0:
        result = json.loads(as_user(role, action, json.load(sys.stdin)))
    else:
        result = execute(role, action, {} if action in ('restricted', 'scheduled') else json.load(sys.stdin))
    print(json.dumps(result))
