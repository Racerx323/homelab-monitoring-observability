"""Install one reviewed pair of receiver files on the existing Parent."""
import base64
import hashlib
import json
import os
from pathlib import Path
import socket
import stat
import subprocess
import sys
import time

FILES = ('stream.conf', 'netdata.conf')


def require(value):
    if not value:
        raise RuntimeError('receiver admission or recovery mismatch')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(target, data):
    meta = target.lstat()
    require(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1 and meta.st_uid == 0
            and target.group() == 'netdata' and stat.S_IMODE(meta.st_mode) == 0o640
            and target.read_bytes() == data)


def replace(target, old, new):
    check(target, old)
    tmp = target.with_suffix('.proxy-new')
    with tmp.open('xb') as f:
        os.fchown(f.fileno(), 0, target.stat().st_gid)
        os.fchmod(f.fileno(), 0o640)
        f.write(new)
        f.flush()
        os.fsync(f.fileno())
    check(tmp, new)
    check(target, old)
    tmp.replace(target)


def healthy():
    peers = subprocess.check_output(['ss', '-Hnt', 'state', 'established', 'sport', '=', ':19999'], text=True)
    return (len(peers.splitlines()) == 2 and
            all('[fd36:5aa8:6971:1::'+s+']:' in peers for s in ('75', '170')))


def restart():
    subprocess.run(['systemctl', 'restart', 'netdata'], check=True, timeout=90)
    for _ in range(24):
        if healthy():
            return
        time.sleep(5)
    raise RuntimeError('prior streams missing')


def main(boot, pin):
    os.umask(0o077)
    packet = sys.stdin.buffer.read()
    require(digest(packet) == pin)
    bootfile = Path('/proc/sys/kernel/random/boot_id')
    require(socket.gethostname() == 'J1-SVMF' and bootfile.read_text().strip() == boot and healthy())
    old, new = [{Path('/etc/netdata')/k: base64.b64decode(row[k], validate=True)
                 for k in FILES} for row in json.loads(packet)]
    for path in old:
        check(path, old[path])
        require(not os.path.lexists(path.with_suffix('.proxy-new')))
    changed = []
    try:
        for path in old:
            replace(path, old[path], new[path])
            changed.append(path)
            check(path, new[path])
        restart()
        require(bootfile.read_text().strip() == boot)
        print('receiver verified, prior streams recovered')
    except Exception:
        require(bootfile.read_text().strip() == boot)
        for path in reversed(changed):
            replace(path, new[path], old[path])
            check(path, old[path])
        if changed:
            restart()
            print('previous receiver restored')
        raise


if __name__ == '__main__':
    main(*sys.argv[1:])
