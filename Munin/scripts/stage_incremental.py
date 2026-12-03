#!/usr/bin/python3
"""Receive a reviewed Munin archive before its publisher is available on the host."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import stat
import sys


def receive(stage, reuse, digest, size):
    if os.geteuid() != 0 or stage.parent != Path('/var/lib'):
        raise ValueError('root and a direct /var/lib staging directory required')
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', stage.name):
        raise ValueError('invalid staging directory name')
    if not re.fullmatch(r'[a-f0-9]{64}', digest) or size <= 0:
        raise ValueError('reviewed archive digest and positive byte count required')
    private = stage / 'private'
    if not reuse:
        stage.mkdir(mode=0o755)
        stage.chmod(0o755)
        private.mkdir(mode=0o700)
    for path, mode in ((stage, 0o755), (private, 0o700)):
        st = path.lstat()
        if st.st_uid or st.st_gid or st.st_mode != (stat.S_IFDIR | mode):
            raise ValueError(f'unexpected ownership, mode or type: {path}')
    if set(stage.iterdir()) != {private} or any(private.iterdir()):
        raise ValueError('unexpected staging contents')
    path = private / 'payload.tar'
    # Exclusive creation also guards the interval after the directory read.
    with path.open('xb') as out:
        remaining = size
        while remaining:
            chunk = sys.stdin.buffer.read(min(remaining, 65536))
            if not chunk:
                raise ValueError('short archive; retain partial transfer for review')
            out.write(chunk)
            remaining -= len(chunk)
        if sys.stdin.buffer.read(1):
            raise ValueError('oversize archive; retain transfer for review')
        out.flush()
        os.fsync(out.fileno())
    sha = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            sha.update(chunk)
    if sha.hexdigest() != digest:
        raise ValueError('archive readback mismatch; retain transfer for review')
    print(digest, path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('fresh', 'reuse-empty'))
    parser.add_argument('stage', type=Path)
    parser.add_argument('sha256')
    parser.add_argument('bytes', type=int)
    args = parser.parse_args()
    os.umask(0o077)
    receive(args.stage, args.mode == 'reuse-empty', args.sha256, args.bytes)
