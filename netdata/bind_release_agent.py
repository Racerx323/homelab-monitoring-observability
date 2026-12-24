"""Bind the release checker to an already loaded, explicitly enrolled public key."""
import os
from pathlib import Path
import secrets
import stat
import subprocess
import sys


def owned(path, kind):
    info = path.lstat()
    if info.st_uid != os.getuid() or info.st_mode & 0o077 or not kind(info.st_mode):
        raise PermissionError('unsafe release agent metadata')


def bind(pin, directory, enroll=False):
    source = Path(os.environ['SSH_AUTH_SOCK'])
    if not source.is_absolute():
        raise PermissionError('agent socket path')
    owned(source.parent, stat.S_ISDIR)
    owned(source, stat.S_ISSOCK)
    owned(pin.parent, stat.S_ISDIR)
    owned(directory, stat.S_ISDIR)
    keys = [b' '.join(line.split()[:2]) for line in
            subprocess.check_output(['/usr/bin/ssh-add', '-L'], timeout=4).splitlines()]
    if enroll:
        if len(keys) != 1 or not keys[0].startswith(b'ssh-ed25519 '):
            raise PermissionError('expected exactly one reviewed identity')
        with pin.open('xb') as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(keys[0]+b'\n')
    owned(pin, stat.S_ISREG)
    if pin.read_bytes().strip() not in keys:
        raise PermissionError('reviewed public identity not loaded')
    link = directory/'netdata-release-agent'
    if os.path.lexists(link) and not link.is_symlink():
        raise PermissionError('unexpected runtime entry')
    temp = directory/('netdata-agent-'+secrets.token_hex(8))
    temp.symlink_to(source)
    temp.replace(link)


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--enroll']):
        sys.exit('usage: bind_release_agent.py [--enroll]')
    bind(Path.home()/'.local/state/netdata-release/identity.pub',
         Path('/run/user')/str(os.getuid()), bool(sys.argv[1:]))
