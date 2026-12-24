#!/usr/bin/python3
"""Check the current master binding without invoking a contact or SMTP."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import stat
import sys


def read(path, mode, links=1):
    for parent in path.parents:
        info = parent.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
            raise ValueError('parent')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid or info.st_gid or
                info.st_nlink != links or stat.S_IMODE(info.st_mode) != mode or info.st_size > 1048576):
            raise ValueError('metadata')
        data = stream.read(1048577)
        after = path.lstat()
        if (not os.path.samestat(after, info) or after.st_ctime_ns != info.st_ctime_ns
                or len(data) != info.st_size):
            raise ValueError('changed')
        return data, info


def check(expected):
    if os.geteuid() != pwd.getpwnam('munin').pw_uid:
        raise ValueError('identity')
    base = Path('/var/lib/munin-ntp-contact-control')
    raw, info = read(base/'lock', 0o644)
    with (base/'lock').open('rb') as lock:
        if raw or os.fstat(lock.fileno()) != info:
            raise ValueError('lock')
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        raw = read(base/'enabled.json', 0o644)[0]
        if len(raw) > 4096:
            raise ValueError('oversize marker')
        marker = json.loads(raw)
        if not isinstance(marker, dict) or set(marker) != set(expected) | {'operation_id', 'worker_sha256', 'config_identity'}:
            raise ValueError('marker')
        identity = marker['config_identity']
        if not isinstance(identity, list) or len(identity) != 2 or any(type(i) is not int for i in identity):
            raise ValueError('identity')
        for key, path, mode, links in (
                ('config_sha256', '/etc/munin/munin.conf', 0o644, 2),
                ('gate_sha256', '/usr/local/libexec/munin-ntp-contact-gate.py', 0o755, 1),
                ('helper_sha256', '/usr/local/libexec/munin-ntp-mailrise.py', 0o755, 1)):
            data, current = read(Path(path), mode, links)
            if not hashlib.sha256(data).hexdigest() == expected[key] == marker[key]:
                raise ValueError('digest')
            if key == 'config_sha256' and [current.st_dev, current.st_ino] != marker['config_identity']:
                raise ValueError('configuration identity')


def report(code):
    from http.client import HTTPSConnection
    from contextlib import closing

    if code == 3:
        return  # A busy lock cannot renew health. Kuma detects silence.
    token = (Path(os.environ['CREDENTIALS_DIRECTORY'])/'push-token').read_bytes().removesuffix(b'\n')
    if not re.fullmatch(rb'[A-Za-z0-9_-]{10,128}', token):
        raise ValueError('credential')
    status = 'up' if code == 0 else 'down'
    with closing(HTTPSConnection('uptime.local.theama.co', timeout=10)) as client:
        client.request('GET', '/api/push/' + token.decode('ascii') + '?status=' + status +
                       '&msg=Munin-contact-' + status)
        response = client.getresponse()
        body = response.read(4097)
        if response.status != 200 or len(body) > 4096 or json.loads(body) != {'ok': True}:
            raise ValueError('push rejected')


def main():
    parser = argparse.ArgumentParser()
    for key in ('config_sha256', 'gate_sha256', 'helper_sha256'):
        parser.add_argument(key)
    parser.add_argument('--report', action='store_true')
    expected = vars(parser.parse_args())
    send = expected.pop('report')
    try:
        if not all(re.fullmatch('[0-9a-f]{64}', h) for h in expected.values()):
            raise ValueError('expected inputs')
        check(expected)
    except BlockingIOError:
        print('UNKNOWN contact lock busy')
        code = 3
    except (OSError, ValueError, TypeError, KeyError):
        print('CRITICAL contact binding unavailable or changed')
        code = 2
    else:
        print('OK reviewed contact binding')
        code = 0
    if send:
        try:
            report(code)
        except Exception:
            # Transport exceptions can contain the credential-bearing URL.
            print('UNKNOWN private monitor submission failed')
            return code or 3
    return code


if __name__ == '__main__':
    sys.exit(main())
