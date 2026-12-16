"""Checked same-directory configuration replacement for the attended pilot."""
from contextlib import suppress
import os
from pathlib import Path
import stat
import tempfile


def read_config(path, owner):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or
            (info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)) != (*owner, 0o640)
            or os.listxattr(path, follow_symlinks=False)):
        raise ValueError('unexpected configuration metadata')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as source:
        if not os.path.samestat(info, os.fstat(source.fileno())):
            raise ValueError('configuration replaced during open')
        data = source.read()
        if os.fstat(source.fileno()).st_ctime_ns != info.st_ctime_ns:
            raise ValueError('configuration changed during read')
    return info.st_dev, info.st_ino, info.st_ctime_ns, data


def replace_bytes(path, original, candidate, owner, *, restore, guard):
    """Caller binds verified original bytes, trusted directory and live guard."""
    if path.name != 'netdata.conf' or not original or type(restore) is not bool:
        raise ValueError('unexpected configuration input')
    expected, desired = (candidate, original) if restore else (original, candidate)
    if guard() is not True:
        raise ValueError('guard failed')
    current = read_config(path, owner)
    if restore and current[-1] == original:
        return False
    if current[-1] != expected:
        raise ValueError('configuration drift')
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.pilot-')
    temp = Path(name)
    try:
        with os.fdopen(fd, 'wb') as out:
            out.write(desired)
            out.flush()
            os.fchown(out.fileno(), *owner)
            os.fchmod(out.fileno(), 0o640)
            os.fsync(out.fileno())
        staged = read_config(temp, owner)
        if staged[-1] != desired:
            raise ValueError('staged content mismatch')
        if guard() is not True:
            raise ValueError('guard failed')
        if read_config(temp, owner) != staged or read_config(path, owner) != current:
            raise ValueError('configuration changed during staging')
        os.replace(temp, path)
        if read_config(path, owner)[-1] != desired:
            raise ValueError('configuration readback')
        return True
    finally:
        with suppress(FileNotFoundError):
            temp.unlink()
