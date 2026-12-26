"""Native Parent TLS handoff. Exchange complete directories, never restore the old key."""
import base64
import ctypes
import fcntl
import grp
import hashlib
import json
import os
from pathlib import Path
import pwd
import socket
import ssl
import subprocess
import sys
import tempfile
import time

BASE = Path('/etc/netdata')
LIVE = BASE / 'ssl'
PEERS = {'[fd36:5aa8:6971:1::' + n + ']' for n in ('53', '54', '75', '170')}


def require(value, label):
    if not value:
        raise ValueError(label)


def exchange(a, b):
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.renameat2(-100, os.fsencode(a), -100, os.fsencode(b), 2):
        raise OSError(ctypes.get_errno(), 'TLS exchange failed')
    for parent in (a.parent, b.parent):
        sync(parent)


def sync(path):
    fd = os.open(path, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def cmd(*args):
    return subprocess.check_output(args, timeout=15, text=True).strip()


def peers():
    rows = cmd('ss', '-Hnt', 'state', 'established', 'sport', '=', ':19999').splitlines()
    return [row.split()[3].rsplit(':', 1)[0] for row in rows]


def complete(rows):
    return len(rows) == len(PEERS) and set(rows) == PEERS


def prop(name):
    return cmd('systemctl', 'show', 'netdata.service', '-p', name, '--value')


def controls():
    return dict(boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
                config=[hashlib.sha256((BASE / n).read_bytes()).hexdigest()
                        for n in ('netdata.conf', 'stream.conf')],
                services=[cmd('systemctl', 'show', n, '-p', 'InvocationID', '--value')
                          for n in ('apache2', 'webmin', 'apprise-sidecar')])


def identity(folder):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(folder / 'parent.pem', folder / 'parent.key', password=b'')
    leaf = cmd('openssl', 'x509', '-in', str(folder / 'parent.pem'), '-outform', 'PEM')
    return hashlib.sha256(ssl.PEM_cert_to_DER_cert(leaf)).hexdigest()


def rotate(packet, access):
    os.umask(0o077)
    require(socket.gethostname() == 'J1-SVMF' and os.geteuid() == 0, 'target')
    lock = os.open(BASE, os.O_DIRECTORY | os.O_NOFOLLOW)
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    group = grp.getgrnam('netdata')
    access.membership(pwd.getpwnam('netdata'), group, pwd.getpwall(), grp.getgrall())
    access.inspect(Path('/'), 'installed', 0, group.gr_gid)
    start = controls()
    invocation = prop('InvocationID')
    require(invocation and all(start['services']) and prop('ActiveState') == 'active'
            and prop('NRestarts') == '0' and complete(peers()), 'baseline')
    previous = packet['previous']
    target = packet['identity']
    require(identity(LIVE) == previous and previous != target, 'generation')
    require(not cmd('systemctl', 'list-jobs', '--no-legend', '--no-pager'), 'pending jobs')
    print(json.dumps(dict(phase='admitted', state=start, service=invocation)), flush=True)
    if 'pair' not in packet:
        return
    require(packet['config'] == start['config'], 'config drift')
    backup = Path(tempfile.mkdtemp(prefix='.rotation-', dir=BASE))
    candidate = backup / 'pair'
    candidate.mkdir()
    os.chown(candidate, 0, group.gr_gid)
    candidate.chmod(0o750)
    for name in ('parent.pem', 'parent.key'):
        data = base64.b64decode(packet['pair'][name], validate=True)
        with (candidate / name).open('xb') as stream:
            os.fchown(stream.fileno(), 0, group.gr_gid)
            os.fchmod(stream.fileno(), 0o640)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        require((candidate / name).read_bytes() == data, 'candidate readback')
        access.metadata(candidate / name, 0, False, group.gr_gid, 0o640)
    access.metadata(candidate, 0, True, group.gr_gid, 0o750)
    for folder in (candidate, backup, BASE):
        sync(folder)
    require(identity(candidate) == target and identity(LIVE) == previous, 'staged identities')
    require(controls() == start and invocation == prop('InvocationID') and complete(peers()), 'drift')
    print(json.dumps(dict(phase='staged', protected=backup.name)), flush=True)
    subprocess.run(['systemctl', 'stop', 'netdata.service'], timeout=155, check=True)
    require(prop('ActiveState') == 'inactive' and not peers() and controls() == start, 'stop')
    access.inspect(Path('/'), 'installed', 0, group.gr_gid)
    require(identity(LIVE) == previous and identity(candidate) == target, 'stop drift')
    exchange(LIVE, candidate)
    access.inspect(Path('/'), 'installed', 0, group.gr_gid)
    require(identity(LIVE) == target and identity(candidate) == previous and controls() == start, 'exchange')
    print('new pair installed, previous pair protected', flush=True)
    subprocess.run(['systemctl', 'start', 'netdata.service'], timeout=95, check=True)
    current = prop('InvocationID')
    require(current and current != invocation, 'new service invocation')
    for attempt in range(25):
        rows = peers()
        print('stream count', len(rows), flush=True)
        require(set(rows) <= PEERS and len(rows) == len(set(rows)), 'unexpected peer')
        if complete(rows):
            break
        if attempt < 24:
            time.sleep(5)
    require(complete(rows) and prop('ActiveState') == 'active' and prop('NRestarts') == '0'
            and controls() == start and current == prop('InvocationID'), 'stream recovery')
    print(json.dumps(dict(phase='reconnected', service=current, count=len(rows))), flush=True)
