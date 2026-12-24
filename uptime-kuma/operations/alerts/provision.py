"""One-time Pi 3 staging from a private stdin pipe. No rotation."""
import os
from pathlib import Path
import re
import secrets
import socket
import stat
import subprocess
import sys


def require(ok):
    if not ok:
        raise RuntimeError('Pi 3 staging stopped')


def stage(mode, boot):
    directory = Path('/etc/kuma-alerts')
    path = directory/'apprise-password'
    boot_id = Path('/proc/sys/kernel/random/boot_id')
    require(os.getuid() == 0 and socket.gethostname().lower() == 'j2-svpi3bmf')
    require(boot_id.read_text().strip() == boot and not os.path.lexists(directory))
    require(subprocess.run(['systemctl', 'is-active', '--quiet', 'uptime-kuma']).returncode == 0)
    require('system.posix_acl_default' not in os.listxattr('/etc'))
    if mode == 'check':
        print('ready')
        return
    require(mode == 'stage' and not sys.stdin.isatty())
    value = sys.stdin.buffer.read(50)
    require(re.fullmatch(rb'[a-zA-Z0-9_-]{48}', value))
    os.umask(0o077)
    directory.mkdir(mode=0o700)
    with path.open('xb') as f:
        os.fchmod(f.fileno(), 0o400)
        f.write(value)
        f.flush()
        os.fsync(f.fileno())
    for p, mode in ((directory, 0o700), (path, 0o400)):
        info = p.lstat()
        require(info.st_uid == info.st_gid == 0 and stat.S_IMODE(info.st_mode) == mode)
        require('system.posix_acl_access' not in os.listxattr(p))
    require(path.stat().st_nlink == 1 and secrets.compare_digest(path.read_bytes(), value))
    require(boot_id.read_text().strip() == boot)
    print('verified')


if __name__ == '__main__':
    stage(*sys.argv[1:])
