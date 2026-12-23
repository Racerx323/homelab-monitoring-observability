"""Disposable systemd+OpenSSH integration. Run only in the documented lab."""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time


def source_file(name):
    base = Path(__file__).resolve().parents[1]
    folder = 'scripts' if name in ('collector.py', 'observer.py') else 'integrations/ntp'
    return base / folder / name


def test_controller_unwinds_pending_role():
    import hashlib
    import runpy
    import tempfile
    from unittest.mock import patch

    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        runner = folder / 'run_rehearsal.py'
        shutil.copyfile(source_file(runner.name), runner)
        spec = runpy.run_path(str(runner))
        for name in spec['FILES']:
            shutil.copyfile(source_file(name), folder / name)
        review = folder / 'review.json'
        review.write_text(json.dumps(dict(
            operation='TEST-W023-UNWIND', pins=dict(worker='a', monitor='b', ingest='c'),
            hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir()})))
        digest = hashlib.sha256(review.read_bytes()).hexdigest()
        order = []

        def fake(args, **kwargs):
            import ast
            tree = ast.parse(kwargs['input'])
            args_in = {node.targets[0].id: ast.literal_eval(node.value)
                       for node in tree.body[:9] if isinstance(node, ast.Assign)}
            role, action = args_in['role'], args_in['action']
            if action == 'check':
                result = dict(boot=role)
            elif action == 'close':
                order.append(role)
                result = dict(closed=role)
            elif role == 'collector':
                result = dict(worker='k1', monitor='k2', ingest='k3')
            elif role == 'worker':
                result = dict(operation='TEST-W023-UNWIND', boot=role, stage=digest, invocation='i')
            else:
                assert role == 'monitor' and action == 'setup'
                return subprocess.CompletedProcess(args, 1, '', 'test interruption')
            return subprocess.CompletedProcess(args, 0, json.dumps(result), '')

        with patch.object(subprocess, 'run', fake):
            try:
                spec['run'](folder, digest, True)
            except subprocess.CalledProcessError:
                assert order == ['monitor', 'worker', 'collector']
            else:
                raise AssertionError('unexpected success')


def retirement_limits(t):
    from unittest.mock import patch
    from types import SimpleNamespace
    user = SimpleNamespace(pw_uid=123, pw_name='test')
    with patch.object(t, 'manager_only', return_value=True), \
            patch.object(time, 'monotonic', side_effect=[0, 16]):
        try:
            t.wait_for_logout(user)
        except TimeoutError:
            pass
        else:
            raise AssertionError('unbounded retirement')
    # The current test process is outside user@UID.service.
    try:
        t.manager_only(os.getuid())
    except ValueError:
        pass
    else:
        raise AssertionError('unrelated process not rejected')
    # America/Chicago repeats 01:30 at the end of daylight saving.
    for dst in (0, 1):
        stamp = int(time.mktime((2026, 11, 1, 1, 30, 0, 0, 0, dst)))
        try:
            t.key_expiry(stamp)
        except ValueError:
            pass
        else:
            raise AssertionError('ambiguous expiry accepted')
    print('timeout, unrelated process and repeated hour rejected', flush=True)


def main():
    if (socket.gethostname() != 'w023-lab' or not Path('/run/.containerenv').is_file()
            or set(os.listdir('/sys/class/net')) != {'lo'}):
        raise RuntimeError('disposable lab required')
    root = Path('/run/w023-check')
    root.mkdir(mode=0o755)
    for name in ('collector', 'native', 'observer', 'rehearse_transport'):
        shutil.copyfile(source_file(name + '.py'), root / (name + '.py'))
    sys.path.insert(0, str(root))
    import rehearse_transport as t
    t.run('useradd', '-r', '-M', 'operation-supervision')
    t.run('ssh-keygen', '-A')
    t.run('systemctl', 'stop', 'ssh.socket', 'ssh.service')
    t.run('ln', '-sf', '/usr/share/zoneinfo/America/Chicago', '/etc/localtime')
    time.tzset()
    retirement_limits(t)
    focal = Path('/opt/focal/usr/sbin/sshd')
    if focal.exists():
        for lib in ('libssl.so.1.1', 'libcrypto.so.1.1'):
            shutil.copyfile('/opt/focal/usr/lib/x86_64-linux-gnu/' + lib, '/usr/lib/' + lib)
        Path('/run/sshd').mkdir(exist_ok=True, mode=0o755)
        t.run(str(focal), '-f', '/dev/null', '-oUsePAM=yes', '-oPasswordAuthentication=no',
              '-oListenAddress=127.0.0.1', '-h', '/etc/ssh/ssh_host_ed25519_key')
    else:
        t.run('systemctl', 'reset-failed', 'ssh')
        t.run('systemctl', 'start', 'ssh')
    pin = t.keyfile(Path('/etc/ssh/ssh_host_ed25519_key.pub'))
    base = dict(operation='TEST-W023-ISOLATED', stage='isolated', expires=int(time.time()) + 300)
    keys = t.execute('collector', 'setup', base)
    assert len(set(keys.values())) == 3
    # The network-disabled container supplies the outer sandbox.
    # Test SSH against live manager identities without nested namespaces.
    from unittest.mock import patch
    def fixture_run(*args, **kwargs):
        if args[0] == '/usr/bin/systemd-run':
            args = tuple(a for a in args if not a.startswith((
                '--property=Private', '--property=Protect')))
        return original(*args, **kwargs)
    original = t.run
    # Reproduce R1 before launch and interrupt again before the ready record.
    for point in ('key', 'unit'):
        role = 'monitor'
        params = dict(base, key=keys[role], operation='TEST-W023-' + point.upper() + 'CHECK')
        def interrupt(*args, **kwargs):
            if args[0] == '/usr/bin/systemd-run':
                if point == 'unit':
                    fixture_run(*args, **kwargs)
                raise InterruptedError(point)
            return original(*args, **kwargs)
        with patch.object(t, 'run', interrupt):
            try:
                t.execute(role, 'setup', params)
            except InterruptedError as exc:
                assert str(exc) == point
            else:
                raise AssertionError('interruption absent')
        home = root / 'monitor-login'
        auth = home / '.ssh/authorized_keys'
        uid = root / 'monitor.uid'
        for path in (uid, auth):
            saved = path.read_bytes()
            path.write_bytes(saved + b'X')
            try:
                t.execute(role, 'close', params)
            except ValueError:
                assert auth.exists() and t.owner(role).pw_dir == str(home)
            else:
                raise AssertionError('drift accepted')
            path.write_bytes(saved)
        t.execute(role, 'close', params)
        assert not auth.exists()
        assert t.run('/bin/systemctl', 'show', 'w023-monitor.service',
                     '-p', 'ActiveState', '--value') == 'inactive'
        try:
            t.owner(role)
        except KeyError:
            pass
        else:
            raise AssertionError('login remains')
        for directory in (home, root / role):
            shutil.rmtree(directory)
        for path in root.glob('monitor.*'):
            path.unlink()
        print('retired after', point, flush=True)
    sources = {}
    for role in ('worker', 'monitor'):
        with patch.object(t, 'run', fixture_run):
            sources[role] = t.execute(role, 'setup', dict(base, key=keys[role]))
    # Hold everything except the expiry token constant on the isolated server.
    auth = root / 'monitor-login/.ssh/authorized_keys'
    valid = auth.read_text()
    client = ['runuser', '-u', 'operation-supervision', '--', 'ssh', '-F', '/dev/null',
              '-oBatchMode=yes', '-oIdentitiesOnly=yes', '-oStrictHostKeyChecking=yes',
              '-oUserKnownHostsFile=' + str(root / 'collector/pins'),
              '-i', str(root / 'collector/monitor'), 'w023monitor@127.0.0.1', '/usr/bin/false']
    pins = root / 'collector/pins'
    pins.write_text('127.0.0.1 ' + pin + '\n')
    pins.chmod(0o644)
    current = t.key_expiry(base['expires'])
    old = time.strftime('%Y%m%d%H%M%SZ', time.gmtime(base['expires']))
    for token, expected in [(old, 255 if focal.exists() else 0),
                            (t.key_expiry(int(time.time()) - 60), 255), (current, 0)]:
        auth.write_text(valid.replace(current, token))
        result = subprocess.run(client, capture_output=True, timeout=7)
        print('expiry', 'utc' if token == old else 'valid' if token == current else 'expired',
              result.returncode, flush=True)
        assert result.returncode == expected, result.stderr[:160]
        if not expected:
            assert json.loads(result.stdout) == dict(sources['monitor'], role='monitor',
                active=True, utc=json.loads(result.stdout)['utc'])
    pins.unlink()
    ids = {}
    for role, row in sources.items():
        ids[role] = row['invocation']
        ids[role + '_boot'] = row['boot']
    t.execute('ingest', 'setup', dict(base, key=keys['ingest'], identities=ids))
    time.sleep(1.1)  # First sample must be newer than the armed heartbeat.
    t.execute('ingest', 'schedule', {})
    time.sleep(2)
    t.execute('collector', 'schedule', dict.fromkeys(t.ROLES, pin))
    print('scheduled', flush=True)
    time.sleep(98)
    result = json.loads(t.as_user('ingest', 'history', {}))
    import runpy
    samples = json.loads(t.as_user('collector', 'samples', {}))
    runpy.run_path(str(source_file('run_rehearsal.py')))['verify_duration'](
        result, samples, ids, base['operation'], base['stage'])
    assert result['identities'] == ids and result['phase'] == 'preparing'
    cfg = root / 'collector/ssh_config'
    ssh = ['runuser', '-u', 'operation-supervision', '--', 'ssh', '-T', '-F', str(cfg),
           '-oIdentitiesOnly=yes', '-oBatchMode=yes', '-oStrictHostKeyChecking=yes']
    for args, expected in [(['worker', 'id'], 1),
                           (['-l', 'w023monitor', 'worker', '/usr/bin/false'], 255)]:
        result = subprocess.run(ssh + args, capture_output=True, timeout=5)
        assert result.returncode == expected and not result.stdout, result.returncode
    print('forced command and cross-account refusal verified', flush=True)
    start = time.monotonic()
    for role in ('ingest', 'monitor', 'worker', 'collector'):
        if role != 'collector':
            uid = t.owner(role).pw_uid
            print(role, 'manager', t.run('systemctl', 'show', f'user@{uid}.service',
                  '-p', 'ActiveState', '--value'), flush=True)
        t.execute(role, 'close', base)
    print('retirement seconds', round(time.monotonic() - start, 2), flush=True)
    print('closed')
    shutil.rmtree(root)
    # Check the actual remote envelope on an empty operation tree.
    import base64
    import hashlib
    import runpy
    probe = runpy.run_path(str(source_file('run_rehearsal.py')))
    files = {n: source_file(n).read_bytes() for n in probe['FILES']}
    values = dict(host='w023-lab', role='monitor', operation=base['operation'],
                  stage=base['stage'], boot=t.BOOT.read_text().strip(),
                  hashes={n: hashlib.sha256(v).hexdigest() for n, v in files.items()},
                  files={n: base64.b64encode(v).decode() for n, v in files.items()})
    def invoke(action, params):
        script = ''.join(k + '=' + repr(v) + '\n' for k, v in
                         dict(values, action=action, payload=params).items()) + probe['PROBE']
        return subprocess.run(['/usr/bin/python3', '-IB', '-'], text=True, input=script,
                              capture_output=True, timeout=40)
    # Fail before login creation with an invalid key. A foreign entry must stop close.
    bad = invoke('setup', dict(base, key='invalid'))
    assert bad.returncode and (root / 'monitor.json').is_file(), bad.stderr
    extra = root / 'foreign'
    extra.touch()
    assert invoke('close', base).returncode and extra.exists()
    extra.unlink()
    result = invoke('close', base)
    assert not result.returncode and not root.exists(), result.stderr
    print('guarded remote partial cleanup verified')


if __name__ == '__main__':
    test_controller_unwinds_pending_role()
    main()
