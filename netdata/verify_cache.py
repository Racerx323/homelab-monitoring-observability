"""Check a private, dedicated APT archive directory against a reviewed mapping."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys


def require_private(path, directory=False):
    info = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if (not kind(info.st_mode) or info.st_uid != os.geteuid()
            or info.st_mode & (0o077 if directory else 0o022)):
        raise ValueError(f'unsafe archive path: {path.name}')


def selection(lines):
    filenames = []
    for line in lines:
        if line.startswith('Conf '):
            continue
        match = re.fullmatch(r'Inst ([a-z0-9.+-]+)(?::arm64)? \(([^ ]+) .*?\[(arm64|all)\]\)(?: \[.*\])?', line)
        if not match:
            raise ValueError('expected a new installation with no removals or upgrades')
        filenames.append('_'.join(match.groups()) + '.deb')
    return sorted(filenames)


def verify(directory, expected, lines):
    if not directory.is_absolute() or directory.resolve(strict=True) != directory:
        raise ValueError('expected a canonical archive directory')
    require_private(directory, directory=True)
    if not expected or not isinstance(expected, dict):
        raise ValueError('empty or invalid archive review')
    if selection(lines) != sorted(expected):
        raise ValueError('reviewed APT selection differs from archive manifest')
    actual = set()
    for entry in directory.iterdir():
        if entry.name == 'lock':
            require_private(entry)
        elif entry.name == 'partial':
            if not stat.S_ISDIR(entry.lstat().st_mode) or any(entry.iterdir()):
                raise ValueError('unsafe or nonempty partial directory')
        else:
            actual.add(entry.name)
    if actual != set(expected):
        raise ValueError(f'archive set mismatch: missing={len(set(expected)-actual)} '
                         f'unexpected={len(actual-set(expected))}')
    for name, digest in expected.items():
        if not re.fullmatch(r'[a-z0-9][a-z0-9.+-]*_[A-Za-z0-9.+~%-]+_(arm64|all)\.deb', name):
            raise ValueError('invalid reviewed archive name')
        path = directory / name
        require_private(path)
        with path.open('rb') as stream:
            observed = hashlib.file_digest(stream, 'sha256').hexdigest()
        if observed != digest:
            raise ValueError(f'{name}: expected {digest}, observed {observed}')
    return len(actual)


if __name__ == '__main__':
    try:
        count = verify(Path(sys.argv[1]), json.loads(sys.argv[2]), json.loads(sys.argv[3]))
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
    print(f'Verified {count} archive hashes')
