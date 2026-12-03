#!/usr/bin/python3
"""Export Munin publisher state or retire manifest-listed staging duplicates."""
import argparse
import base64
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import socket
import stat
import sys
import tarfile

LIMIT = 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(path, row):
    st = path.lstat()
    if (st.st_mode, st.st_uid, st.st_gid, st.st_dev, st.st_ino) != (
            int(row['mode'], 8), row['uid'], row['gid'], row['dev'], row['ino']):
        raise ValueError(f'identity or metadata changed: {path}')
    if stat.S_ISDIR(st.st_mode):
        return
    if st.st_nlink != row['nlink']:
        raise ValueError(f'link count changed: {path}')
    if stat.S_ISLNK(st.st_mode):
        if os.readlink(path) != row['target']:
            raise ValueError(f'link changed: {path}')
        return
    if not stat.S_ISREG(st.st_mode) or st.st_size != row['bytes'] or st.st_size > LIMIT:
        raise ValueError(f'unexpected file type or size: {path}')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
        if not os.path.samestat(st, os.fstat(f.fileno())):
            raise ValueError(f'replaced during open: {path}')
        data = f.read(st.st_size + 1)
    if digest(data) != row['sha256'] or path.lstat().st_ctime_ns != st.st_ctime_ns:
        raise ValueError(f'content changed: {path}')
    return data


def archive(state, rows):
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode='w', format=tarfile.USTAR_FORMAT) as tar:
        for path, row in sorted(rows.items()):
            if not path.is_relative_to(state):
                continue
            data = check(path, row)
            info = tarfile.TarInfo(str(path.relative_to(state)))
            info.uid, info.gid = row['uid'], row['gid']
            info.mode = stat.S_IMODE(int(row['mode'], 8))
            info.mtime = row['mtime_ns'] // 10**9
            if data is not None:
                info.size = len(data)
            elif 'target' in row:
                info.type, info.linkname = tarfile.SYMTYPE, row['target']
            else:
                info.type = tarfile.DIRTYPE
            tar.addfile(info, io.BytesIO(data) if data is not None else None)
    if output.tell() > LIMIT:
        raise ValueError('archive exceeds reviewed budget')
    return output.getvalue()


def verify(raw, state, rows):
    if len(raw) > LIMIT:
        raise ValueError('archive too large')
    expected = {str(p.relative_to(state)): r for p, r in rows.items() if p.is_relative_to(state)}
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as tar:
        for member in tar:
            row = expected.pop(member.name)
            mode = int(row['mode'], 8)
            if (member.uid, member.gid, member.mode, member.mtime) != (
                    row['uid'], row['gid'], stat.S_IMODE(mode), row['mtime_ns'] // 10**9):
                raise ValueError('archive metadata mismatch')
            if stat.S_ISREG(mode):
                if not member.isfile() or member.size != row['bytes'] or digest(tar.extractfile(member).read()) != row['sha256']:
                    raise ValueError('archive content mismatch')
            elif stat.S_ISLNK(mode):
                if not member.issym() or member.linkname != row['target']:
                    raise ValueError('archive symlink mismatch')
            elif not member.isdir() or not stat.S_ISDIR(mode):
                raise ValueError('archive type mismatch')
    if expected:
        raise ValueError('incomplete archive')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['export', 'verify', 'retire'])
    p.add_argument('contract', help='base64-encoded reviewed contract')
    p.add_argument('contract_sha256')
    p.add_argument('--boot', help='boot ID observed at this operation’s fresh admission')
    p.add_argument('--archive-sha256')
    p.add_argument('--file', help='one exact stage-relative duplicate to remove')
    args = p.parse_args()
    data = base64.b64decode(args.contract, validate=True)
    if digest(data) != args.contract_sha256:
        p.error('contract digest mismatch')
    spec = json.loads(data)
    state, stage = Path(spec['state']), Path(spec['stage'])
    rows = {Path(r['path']): r for r in spec['rows']}
    if args.action == 'verify':
        raw = sys.stdin.buffer.read(LIMIT + 1)
        verify(raw, state, rows)
        print(digest(raw))
        return
    if socket.gethostname() != spec['host'] or os.geteuid() != 0:
        p.error('host or user mismatch')
    boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    if boot != args.boot:
        p.error('operation boot discontinuity')
    for parent in (state.parent, *state.parent.parents, stage.parent, *stage.parent.parents):
        st = parent.lstat()
        if not stat.S_ISDIR(st.st_mode) or st.st_uid or st.st_mode & 0o022:
            p.error('unsafe parent')
    fd = os.open(state, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        check(state, rows[state])
        check(stage, rows[stage])
        if not os.path.samestat(os.fstat(fd), state.lstat()):
            p.error('state lock identity changed')
        names = spec['retire']
        prior = []
        if args.action == 'retire':
            if args.file not in names:
                p.error('unknown retirement destination')
            prior = [stage / n for n in names[:names.index(args.file)]]
        for path, row in rows.items():
            if path in prior:
                if os.path.lexists(path):
                    p.error('previous retirement still present')
                continue
            if not (path.is_relative_to(state) or path.is_relative_to(stage)):
                p.error('out-of-scope path')
            check(path, row)
            if stat.S_ISDIR(int(row['mode'], 8)):
                expected = {k for k in rows if k.parent == path and k not in prior}
                if set(path.iterdir()) != expected:
                    p.error(f'unexpected directory contents: {path}')
        for name, (dev, ino, links, _) in spec['installed'].items():
            st = Path(name).lstat()
            if (st.st_dev, st.st_ino, st.st_nlink) != (dev, ino, links):
                p.error(f'installed proof identity mismatch: {name}')
        raw = archive(state, rows)
        verify(raw, state, rows)
        if args.action == 'export':
            sys.stdout.buffer.write(raw)
            return
        if digest(raw) != args.archive_sha256:
            p.error('live state differs from verified export')
        path = stage / args.file
        if path == stage or not path.is_relative_to(stage) or '..' in path.parts:
            p.error('unsafe destination')
        row = rows[path]
        if row['nlink'] != 1 or row['uid'] or row['gid'] or not stat.S_ISREG(int(row['mode'], 8)):
            p.error('not an owned single-link file')
        check(path, row)
        path.unlink()
        directory = os.open(path.parent, os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        if os.path.lexists(path):
            p.error('removal readback failed')
        print(json.dumps({'retired': str(path), 'sha256': row['sha256'], 'boot': boot}))
    finally:
        os.close(fd)


if __name__ == '__main__':
    main()
