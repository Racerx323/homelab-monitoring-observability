"""Add only the workload files. Caller owns admission, enabling and verification."""
from pathlib import Path
import grp
import os
import pwd
import socket
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ROLES = {'j1-svmf': ('rootful', 'root'), 'j2-svpi3bmf': ('rootful', 'root'),
         'j2-svpi4mf': ('rootless', 'nautobot'), 'j1-svpihole0': ('proxy', 'caddy'),
         'j1-svpihole00': ('proxy', 'caddy')}
RUNTIME = Path('/run/netdata-workload')
PLUGIN = Path('/usr/libexec/netdata/plugins.d/fleet.plugin')
UNIT = Path('/etc/systemd/system')
TIMER = UNIT / 'fleet-snapshot.timer'


def require(value):
    if not value:
        raise RuntimeError('workload admission or ownership mismatch')


def files(node):
    profile, owner = ROLES[node]
    require(owner != 'nautobot' or pwd.getpwnam(owner).pw_uid == 999)
    return {
        Path('/usr/local/lib/netdata-fleet/collect.py'): (ROOT/'collect.py').read_bytes(),
        UNIT/'fleet-snapshot.service': (ROOT/'fleet-snapshot.service').read_bytes(),
        UNIT/'fleet-snapshot.service.d/owner.conf': (ROOT/(profile+'.conf')).read_bytes(),
        TIMER: (ROOT/TIMER.name).read_bytes(),
        Path('/etc/tmpfiles.d/netdata-workload.conf'):
            f'd {RUNTIME} 2750 {owner} netdata -\n'.encode(),
        PLUGIN: (ROOT/PLUGIN.name).read_bytes(),
    }


def trusted(directory):
    for path in (directory, *directory.parents):
        info = path.lstat()
        require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o022)


def verify(items):
    for path, data in items.items():
        trusted(path.parent)
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == info.st_gid == 0
                and stat.S_IMODE(info.st_mode) == (0o755 if path == PLUGIN else 0o644)
                and path.read_bytes() == data)


def main(node, boot, action):
    require(os.getuid() == os.getgid() == 0 and node in ROLES)
    require(socket.gethostname().split('.')[0].lower() == node)
    require(Path('/proc/sys/kernel/random/boot_id').read_text().strip() == boot)
    require(action in ('install', 'verify', 'remove'))
    uid = pwd.getpwnam(ROLES[node][1]).pw_uid
    group = grp.getgrnam('netdata').gr_gid
    items = files(node)
    dirs = [next(iter(items)).parent, UNIT/'fleet-snapshot.service.d']
    if action == 'install':
        for path in [*dirs, *items, RUNTIME]:
            trusted(path.parent.parent if path.parent in dirs else path.parent)
            require(not os.path.lexists(path))
        os.umask(0o022)
        for path in dirs:
            path.mkdir(mode=0o755)
        for path, data in items.items():
            with path.open('xb') as out:
                out.write(data)
                out.flush()
                os.fchmod(out.fileno(), 0o755 if path == PLUGIN else 0o644)
        subprocess.run(['systemd-tmpfiles', '--create', '/etc/tmpfiles.d/netdata-workload.conf'],
                       check=True, timeout=10)
    verify(items)
    state = RUNTIME.lstat()
    require(stat.S_ISDIR(state.st_mode) and state.st_uid == uid and state.st_gid == group
            and stat.S_IMODE(state.st_mode) == 0o2750)
    if action == 'remove':
        for unit in ('fleet-snapshot.timer', 'fleet-snapshot.service'):
            require(subprocess.check_output(['systemctl', 'show', '-p', 'ActiveState', '--value', unit],
                                            timeout=5).strip() == b'inactive')
        require(not os.path.lexists(UNIT/'timers.target.wants'/TIMER.name))
        require(not list(RUNTIME.iterdir()))
        for path in reversed(items):
            path.unlink()
        for path in dirs + [RUNTIME]:
            path.rmdir()


if __name__ == '__main__':
    main(*sys.argv[1:])
