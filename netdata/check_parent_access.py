"""Inspect Linux account and path metadata without opening any TLS files."""
import argparse
import errno
import grp
import os
from pathlib import Path
import pwd
import stat
import sys


def membership(account, group, users, groups):
    if (account.pw_uid == 0 or group.gr_gid == 0 or account.pw_gid != group.gr_gid
            or set(group.gr_mem) - {'netdata'}):
        raise ValueError('unexpected Netdata service identity or group access')
    members = [u for u in users if u.pw_gid == group.gr_gid or u.pw_uid == account.pw_uid
               or u.pw_name == 'netdata']
    aliases = [g for g in groups if g.gr_gid == group.gr_gid or g.gr_name == 'netdata']
    if members != [account] or aliases != [group]:
        raise ValueError('unapproved primary group member or identity alias')


def metadata(path, owner, directory, group=None, mode=None):
    info = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if (not kind(info.st_mode) or info.st_uid != owner or info.st_mode & 0o022
            or (not directory and info.st_nlink != 1)
            or (group is not None and info.st_gid != group)
            or (mode is not None and stat.S_IMODE(info.st_mode) != mode)):
        raise ValueError(f'unexpected ownership, type or permissions: {path}')
    for attribute in ('system.posix_acl_access', 'system.posix_acl_default'):
        try:
            os.getxattr(path, attribute, follow_symlinks=False)
        except OSError as exc:
            if exc.errno != errno.ENODATA:
                raise
        else:
            raise ValueError(f'extended ACL requires review: {path}')


def inspect(root, phase, owner, group):
    base = root / 'etc/netdata'
    for path in (root, root / 'etc', base):
        metadata(path, owner, True)
    tls = base / 'ssl'
    initial = phase == 'initial'
    metadata(tls, owner, True, owner if initial else group, 0o755 if initial else 0o750)
    expected = {'parent.pem', 'parent.key'} if phase == 'installed' else set()
    if {p.name for p in tls.iterdir()} != expected:
        raise ValueError('unexpected TLS directory contents')
    for name in expected:
        metadata(tls / name, owner, False, group, 0o640)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('initial', 'ready', 'installed'))
    phase = parser.parse_args().phase
    try:
        if os.geteuid() != 0:
            raise ValueError('root required for target metadata inspection')
        group = grp.getgrnam('netdata')
        membership(pwd.getpwnam('netdata'), group, pwd.getpwall(), grp.getgrall())
        inspect(Path('/'), phase, 0, group.gr_gid)
    except (KeyError, OSError, ValueError) as exc:
        sys.exit(f'{phase}: TLS access held: {exc}')
    print(f'{phase}: Netdata group and TLS metadata checked')
