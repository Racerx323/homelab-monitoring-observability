#!/usr/bin/python3
"""Save the private monitor token from Aaron's terminal for the reviewed master stage."""
import getpass
import os
from pathlib import Path
import re
import sys
import warnings
from urllib.parse import urlsplit


def main():
    if not sys.stdin.isatty():
        raise SystemExit("Use an interactive terminal.")
    warnings.simplefilter('error', getpass.GetPassWarning)
    url = urlsplit(getpass.getpass("Private Kuma Push URL (hidden): "))
    match = re.fullmatch(r'/api/push/([a-zA-Z0-9_-]{10,128})', url.path)
    if url.scheme != 'https' or url.netloc != 'uptime.local.theama.co' or not match or url.fragment:
        raise ValueError
    parent = Path.home()/'.local/share/munin-contact-check'
    os.umask(0o077)
    parent.mkdir(mode=0o700, exist_ok=True)
    info = parent.lstat()
    if not parent.is_dir() or parent.is_symlink() or info.st_uid != os.geteuid() or info.st_mode & 0o077:
        raise PermissionError
    with (parent/'push-token').open('xb') as handle:
        os.fchmod(handle.fileno(), 0o400)
        handle.write(match[1].encode('ascii'))
    print('Private token saved. No connection or service change.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, getpass.GetPassWarning):
        raise SystemExit('Check the HTTPS origin, private directory and any existing token. No overwrite.') from None
