#!/usr/bin/python3
"""Publish one Munin role from a reviewed manifest and recover only owned changes."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import stat

from install_ntp_node import atomic, secure, sha


def sync_dir(path):
    fd = os.open(path, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def safe_parent(path):
    for parent in path.parents:
        st = parent.lstat()
        if not stat.S_ISDIR(st.st_mode) or st.st_uid or st.st_mode & 0o022:
            raise ValueError(f"unsafe directory {parent}")


def exists(path):
    return os.path.lexists(path)


def same_inode(a, b):
    return exists(a) and exists(b) and os.path.samestat(a.lstat(), b.lstat())


def matches(path, item, before):
    key = item['baseline'] if before else item.get('sha256')
    if key == 'absent' or not exists(path):
        return key == 'absent' and not exists(path)
    st = path.lstat()
    if st.st_uid or st.st_gid:
        return False
    if 'target' in item:
        return stat.S_ISLNK(st.st_mode) and os.readlink(path) == item['target']
    return (stat.S_ISREG(st.st_mode) and stat.S_IMODE(st.st_mode) == int(item['mode'], 8)
            and sha(secure(path)[0]) == (key['sha256'] if before else key))


def entries(spec, role):
    files = [x for x in spec['files'] if x['role'] == role]
    links = [x for x in spec['links'] if x['role'] == role]
    readers = {'ntp_health', 'ntp_jobs', 'ntp_statistics', 'ntp_storage'}
    names = readers if role == 'node' else {'ntp_transport_j2_svntp'}
    lib = Path('/usr/local/munin/lib/plugins')
    expected = {str(lib / n): ('0755', True) for n in names}
    if role == 'node':
        expected[str(lib / 'ntp_metrics.py')] = ('0644', True)
        expected['/etc/munin/plugin-conf.d/ntp'] = ('0644', False)
    else:
        expected['/etc/munin/plugin-conf.d/ntp-transport-j2-svntp.conf'] = ('0644', True)
        expected['/etc/munin/munin.conf'] = ('0644', False)
    actual = {x['destination']: (x['mode'], x['baseline'] == 'absent') for x in files}
    if actual != expected or len(files) != len(expected):
        raise ValueError('unexpected publication files, modes or baseline kinds')
    link_set = {(x['path'], x['target'], x['baseline']) for x in links}
    if link_set != {('/etc/munin/plugins/' + n, str(lib / n), 'absent') for n in names} or len(links) != len(names):
        raise ValueError('unexpected enabled links')
    items = sorted(files + links, key=lambda x: x.get('destination') == '/etc/munin/munin.conf')
    return [(Path(x['destination'] if 'destination' in x else x['path']), x) for x in items]


def run(args):
    if not args.manifest.is_absolute() or '..' in args.manifest.parts:
        raise ValueError('absolute manifest path required')
    raw = secure(args.manifest)[0]
    if sha(raw) != args.digest or not re.fullmatch('[0-9a-f]{64}', args.digest):
        raise ValueError('manifest digest mismatch')
    spec = json.loads(raw)
    rows = entries(spec, args.role)
    state = Path('/var/lib') / ('munin-onboarding-' + args.role + '-' + args.digest)
    safe_parent(state)
    if args.action == 'prepare':
        state.mkdir(mode=0o700)
        sync_dir(state.parent)
    st = state.lstat()
    if not stat.S_ISDIR(st.st_mode) or st.st_uid or stat.S_IMODE(st.st_mode) != 0o700:
        raise ValueError('unsafe operation state')
    lock = os.open(state, os.O_DIRECTORY | os.O_NOFOLLOW)
    contact_lock = None
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.action == 'prepare':
            for i, (dest, row) in enumerate(rows):
                safe_parent(dest)
                if dest.parent.stat().st_dev != st.st_dev or not matches(dest, row, True):
                    raise ValueError(f'baseline or filesystem mismatch at {dest}')
                proof = state / f'candidate-{i}'
                if 'target' in row:
                    proof.symlink_to(row['target'])
                else:
                    data = secure(args.manifest.parent / row['sha256'])[0]
                    if sha(data) != row['sha256']:
                        raise ValueError(f'input digest mismatch for {dest}')
                    atomic(proof, data, int(row['mode'], 8))
                if row['baseline'] != 'absent':
                    if dest.lstat().st_nlink != 1:
                        raise ValueError(f'shared baseline at {dest}')
                    atomic(state / f'before-{i}', secure(dest)[0], int(row['mode'], 8))
                    if not matches(state / f'before-{i}', row, True):
                        raise ValueError(f'backup verification failed at {dest}')
            atomic(state / 'ready', raw)
            return
        if secure(state / 'ready')[0] != raw:
            raise ValueError('missing verified admission')
        if args.action == 'contact-binding':
            if args.role != 'master' or (state / 'recovering').exists():
                raise ValueError('active master publication required')
            dest, row = rows[-1]
            proof = state / f'candidate-{len(rows)-1}'
            data, info = secure(dest)
            if (not matches(dest, row, False) or sha(data) != row['sha256']
                    or info.st_nlink != 2 or not os.path.samestat(info, proof.lstat())
                    or not os.path.samestat(info, dest.lstat())):
                raise ValueError('published configuration proof mismatch')
            print(json.dumps({'config_identity': [info.st_dev, info.st_ino], 'config_sha256': row['sha256']}))
            return
        sequence = list(enumerate(rows))
        recovering = args.action == 'recover'
        if args.role == 'master':
            dest, row = rows[-1]
            restoring_config = (recovering and (state / f'intent-{len(rows)-1}').exists()
                                and not matches(dest, row, True))
            if args.action == 'register' or restoring_config:
                control = Path('/var/lib/munin-ntp-contact-control')
                # Serialize with enable/withdraw while checking the marker and replacing the config.
                if exists(control):
                    lock_path = control / 'lock'
                    data, info = secure(lock_path)
                    if data or info.st_gid or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o644:
                        raise ValueError('unsafe contact lock')
                    contact_lock = os.open(lock_path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                    fcntl.flock(contact_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    if not os.path.samestat(info, os.fstat(contact_lock)) or not os.path.samestat(info, lock_path.lstat()):
                        raise ValueError('contact lock replaced')
                if exists(control / 'enabled.json'):
                    raise ValueError('withdraw the active contact marker before changing its pinned configuration')
        if recovering:
            if not (state / 'recovering').exists():
                atomic(state / 'recovering', b'recovery started\n')
            sequence.reverse()
        elif (state / 'recovering').exists():
            raise ValueError('recovery already started')
        for i, (dest, row) in sequence:
            config = dest == Path('/etc/munin/munin.conf')
            if not recovering and config != (args.action == 'register'):
                continue
            safe_parent(dest)
            proof = state / f'candidate-{i}'
            intent = state / f'intent-{i}'
            if recovering and not intent.exists():
                continue
            if not matches(proof, row, False):
                raise ValueError(f'candidate changed for {dest}')
            if recovering:
                if matches(dest, row, True):
                    continue
                if not same_inode(dest, proof):
                    raise ValueError(f'foreign destination at {dest}')
                if row['baseline'] == 'absent':
                    dest.unlink()
                else:
                    backup = state / f'before-{i}'
                    if not matches(backup, row, True):
                        raise ValueError(f'backup changed for {dest}')
                    restored = state / f'restore-{i}'
                    atomic(restored, secure(backup)[0], int(row['mode'], 8))
                    os.replace(restored, dest)
            else:
                if intent.exists() or not matches(dest, row, True):
                    raise ValueError(f'changed or already attempted: {dest}')
                if config and any(not same_inode(p, state / f'candidate-{j}') or not matches(p, r, False)
                                  for j, (p, r) in enumerate(rows) if p != dest):
                    raise ValueError('master transport publication incomplete')
                atomic(intent, b'publication attempted\n')
                if row['baseline'] == 'absent':
                    os.link(proof, dest, follow_symlinks=False)
                else:
                    pending = state / f'publish-{i}'
                    os.link(proof, pending)
                    os.replace(pending, dest)
            sync_dir(dest.parent)
            if not matches(dest, row, recovering):
                raise ValueError(f'readback failed at {dest}')
            print(args.action, dest, flush=True)
    finally:
        if contact_lock is not None:
            os.close(contact_lock)
        os.close(lock)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'publish', 'register', 'recover', 'contact-binding'])
    parser.add_argument('role', choices=['node', 'master'])
    parser.add_argument('manifest', type=Path)
    parser.add_argument('digest')
    args = parser.parse_args()
    if os.geteuid() or (args.action == 'register' and args.role != 'master'):
        parser.error('requires root; register is master-only')
    os.umask(0o077)
    run(args)
