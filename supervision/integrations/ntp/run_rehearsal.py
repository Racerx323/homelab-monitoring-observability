"""Coordinate one explicitly approved receiver-free transport check."""
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HOSTS = {'collector': ('pi@svmf.local.theama.co', 'J1-SVMF'),
         'worker': ('ama@10.1.0.51', 'j2-svntp1'),
         'monitor': ('ama@10.1.3.204', 'j2-svnjn2gbdev'),
         'ingest': ('ama@10.1.3.75', 'j2-svpi3bmf')}
FILES = ('native.py', 'observer.py', 'collector.py', 'rehearse_transport.py')
ROOT = '/run/w023-check'
PROBE = """
import json,os,sys,socket,time,subprocess,hashlib,base64,shutil,pwd
from pathlib import Path
def check(ok):
    if not ok:
        raise ValueError('remote guard')
check(socket.gethostname().split('.')[0]==host and os.geteuid()==0)
root=Path('/run/w023-check')
actual=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
os.environ['PATH']='/usr/sbin:/usr/bin:/sbin:/bin'
def trusted(path):
    f=Path(path).resolve(strict=True)
    check(f.is_file() and os.access(f,os.X_OK))
    for component in [f,*f.parents]:
        st=component.stat()
        check(st.st_uid==0 and not st.st_mode & 0o022)
    return str(f)
paths=['/usr/bin/python3','/bin/systemctl']
if role in ('worker','monitor'):
    paths+=['/bin/sleep','/usr/bin/systemd-run','/bin/sh']
if role in ('ingest','collector'):
    paths.append('/usr/bin/systemd-run')
commands=['ssh','ssh-keygen','runuser','ip'] if role=='collector' else ['useradd','userdel','runuser']
if action in ('check','setup'):
    for name in commands:
        path=shutil.which(name)
        check(path)
        paths.append(path)
    resolved={p:trusted(p) for p in paths}
    if role in ('worker','monitor'):
        subprocess.run(['/bin/sleep','0'],check=True,timeout=3)

if action=='check':
    check(not root.exists() and not root.is_symlink())
    check(Path('/run/dbus/system_bus_socket').exists())
    check(sys.version_info >= (3,8))
    check('TZ' not in os.environ)
    resolved['local_zone']=time.strftime('%Z %z')
    check(subprocess.check_output(['timedatectl','show','-p','NTPSynchronized','--value'],text=True).strip()=='yes')
    if role!='worker':
        source=subprocess.check_output(['timedatectl','show-timesync','-p','ServerAddress','--value'],text=True).strip()
        check(source=='10.1.0.50')
    if role!='collector':
        try:pwd.getpwnam('w023'+role)
        except KeyError:pass
        else:raise ValueError('existing login')
        pin=' '.join(Path('/etc/ssh/ssh_host_ed25519_key.pub').read_text().split()[:2])
        check(pin==payload['pin'])
        if role!='ingest':
            unit='w023-'+role+'.service'
            status=subprocess.run(['/bin/systemctl','show',unit,'-p','LoadState','--value'],capture_output=True,text=True)
            check(status.returncode in (0,4) and status.stdout.strip()=='not-found')
    else:
        pwd.getpwnam('operation-supervision')
        for ip in ['10.1.0.51','10.1.3.204','10.1.3.75']:
            route=subprocess.check_output(['ip','route','get',ip],text=True)
            check(' src 10.1.3.83 ' in route)
    print(json.dumps(dict(boot=actual, paths=resolved, utc=time.time(), monotonic=time.monotonic())))
else:
    check(actual==boot)
    marker=root/'.owner'
    binding=json.dumps([boot,role,operation,stage])
    if action=='close' and not root.exists():
        check(not root.is_symlink())
        if role!='collector':
            try:pwd.getpwnam('w023'+role)
            except KeyError:pass
            else:raise ValueError('unbound login')
        print(json.dumps(dict(closed=role)))
        sys.exit(0)
    if action=='setup':
        check('TZ' not in os.environ)
        root.mkdir(mode=0o755)
        marker.write_text(binding)
        marker.chmod(0o600)
        root.chmod(0o755)
        for name,value in files.items():
            f=root/name
            f.write_bytes(base64.b64decode(value))
            f.chmod(0o644)
    check(root.resolve()==root and root.stat().st_uid==0 and not root.stat().st_mode & 0o022)
    check(not marker.is_symlink() and marker.stat().st_uid==0 and marker.read_text()==binding)
    if action!='setup':
        check(payload.get('operation',operation)==operation and payload.get('stage',stage)==stage)
    if action=='close':
        allowed=set(hashes)|{'.owner',role,role+'.scheduled',role+'/pending',role+'/samples',role+'.json',role+'.uid',role+'.auth',role+'.invocation',
            role+'-login',role+'-login/.ssh',role+'-login/.ssh/authorized_keys'}
        names={'collector':['ssh_config','known_hosts','worker','monitor','ingest','worker.pub','monitor.pub','ingest.pub'],
               'ingest':['test.db','test.db-journal','test.db-shm','test.db-wal']}.get(role,[role+'-ready.json'])
        allowed.update(role+'/'+item for item in names)
        for p in root.rglob('*'):
            check(str(p.relative_to(root)) in allowed and not p.is_symlink() and (p.is_file() or p.is_dir()))
        if not (root/(role+'.json')).exists():
            check(not (root/role).exists() and not (root/(role+'-login')).exists())
            check(all(p.name in set(hashes)|{'.owner'} for p in root.iterdir()))
            shutil.rmtree(root)
            print(json.dumps(dict(closed=role)))
            sys.exit(0)
    for name,value in hashes.items():
        f=root/name
        check(not f.is_symlink() and f.stat().st_uid==0 and hashlib.sha256(f.read_bytes()).hexdigest()==value)
    result=subprocess.check_output(['/usr/bin/python3','-IB',str(root/'rehearse_transport.py'),role,action],
                                    text=True,input=json.dumps(payload),timeout=40)
    if action=='close':
        shutil.rmtree(root)
        check(not root.exists())
        if role!='collector':
            try:pwd.getpwnam('w023'+role)
            except KeyError:pass
            else:raise ValueError('login remains')
    print(result.strip())
"""


def check(ok):
    if not ok:
        raise ValueError('rehearsal mismatch')


def verify_duration(state, samples, ids, op, digest):
    check(state['identities'] == ids and state['phase'] == 'preparing'
          and state['operation'] == op and state['stage'] == digest)
    rows = state['history']
    check(all(not held and kind in ('arm', 'tick', 'report') for _, kind, _, held in rows))
    ticks = [row[0] for row in rows if row[1] == 'tick']
    reports = [row[2] for row in rows if row[1] == 'report']
    check(len(reports) == len(samples) == 5 and len(ticks) >= 9)
    check(all(0 < b - a < 60 for a, b in zip(reports, reports[1:])))
    check(reports[-1] - reports[0] >= 60 and max(b-a for a,b in zip(ticks, ticks[1:])) < 60)
    check(all(0 < elapsed < 15 for _, elapsed in samples))
    print('matched rounds', len(reports), 'span', reports[-1]-reports[0], 'ticks', len(ticks),
          'worst seconds', max(t for _, t in samples), flush=True)


def run(folder, digest, live):
    bundle = (folder / 'review.json').read_bytes()
    check(hashlib.sha256(bundle).hexdigest() == digest)
    review = json.loads(bundle)
    op = review['operation']
    check(re.fullmatch('TEST-W023-[A-Z0-9]{6,16}', op))
    files = {name: (folder / name).read_bytes() for name in (*FILES, 'run_rehearsal.py')}
    check({k: hashlib.sha256(v).hexdigest() for k, v in files.items()} == review['hashes'])
    check(Path(__file__).resolve() == (folder / 'run_rehearsal.py').resolve())
    pins = review['pins']
    check(len(set(pins.values())) == 3)
    base = dict(operation=op, stage=digest, expires=int(time.time()) + 540)
    boots = {}
    evidence = folder / ('execution' if live else 'preflight')
    evidence.mkdir(mode=0o700)

    def call(role, action, data):
        addr, host = HOSTS[role]
        args = ['ssh', '-T', '-oBatchMode=yes', '-oPreferredAuthentications=publickey', '-oConnectTimeout=6', '-oControlPath=none',
                '-oStrictHostKeyChecking=yes', '-oUpdateHostKeys=no', '-oClearAllForwardings=yes',
                '-oForwardAgent=no']
        if role == 'worker':
            args += ['-oHostKeyAlias=10.1.0.137', '-oHostKeyAlgorithms=ssh-ed25519',
                     '-i', str(Path.home() / '.ssh/ed25519')]
        inputs = dict(host=host, boot=boots.get(role), operation=op, stage=digest, role=role, action=action, payload=data,
                      hashes={k: review['hashes'][k] for k in FILES},
                      files={k: base64.b64encode(files[k]).decode() for k in FILES} if action == 'setup' else {})
        script = ''.join(k + '=' + repr(v) + '\n' for k, v in inputs.items()) + PROBE
        start = time.time()
        result = subprocess.run(args + [addr, 'cd / && sudo -n /usr/bin/python3 -IB -'],
                                text=True, input=script, capture_output=True, timeout=53)
        (evidence / (role + '-' + action)).write_text(json.dumps(dict(start=start, end=time.time(),
            rc=result.returncode, out=result.stdout, err=result.stderr)))
        print(role, action, result.returncode, flush=True)
        result.check_returncode()
        return json.loads(result.stdout)

    with ThreadPoolExecutor(4) as pool:
        tasks = {r: pool.submit(call, r, 'check', dict(pin=pins.get(r))) for r in HOSTS}
        boots = {r: t.result()['boot'] for r, t in tasks.items()}
    if not live:
        return
    # Register before SSH so interrupted setup enters the same guarded close path.
    completed = []
    try:
        completed.append('collector')
        keys = call('collector', 'setup', base)
        check(set(keys) == set(pins) and len(set(keys.values())) == 3)
        ids = {}
        for role in ('worker', 'monitor'):
            completed.append(role)
            row = call(role, 'setup', dict(base, key=keys[role]))
            check(row['operation'] == op and row['boot'] == boots[role] and row['stage'] == digest)
            ids[role] = row['invocation']
            ids[role + '_boot'] = row['boot']
        check(time.time() < base['expires'] - 300)
        completed.append('ingest')
        armed = call('ingest', 'setup', dict(base, key=keys['ingest'], identities=ids))
        check(armed['tick'] > 0)
        check(call('ingest', 'schedule', {}) == {'started': 'ingest'})
        time.sleep(2)
        check(call('collector', 'schedule', pins) == {'started': 'collector'})
        completed.remove('collector')
        completed.append('collector')
        time.sleep(98)
        samples = call('collector', 'samples', {})
        state = call('ingest', 'history', {})
        verify_duration(state, samples, ids, op, digest)
    finally:
        failed = []
        for role in reversed(completed):
            try:
                check(call(role, 'close', base) == {'closed': role})
            except Exception:
                failed.append(role)
        if failed:
            raise RuntimeError('reconcile incomplete cleanup: ' + ', '.join(failed))


if __name__ == '__main__':
    os.umask(0o077)
    path, digest, mode = sys.argv[1:]
    check(mode in ('preflight', 'execute'))
    run(Path(path), digest, mode == 'execute')
