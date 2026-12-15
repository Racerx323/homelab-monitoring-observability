"""Create a single private Netdata bootstrap file. Does not contact Cloud."""
import getpass
import os
from pathlib import Path
import sys
import tempfile
import uuid
import warnings


def stage(parent, token, room):
    if not token or not token.isascii() or not token.isprintable() or any(c.isspace() for c in token):
        raise ValueError('invalid Space token format')
    room_id = str(uuid.UUID(room))
    if room_id != room.lower() or not uuid.UUID(room).int:
        raise ValueError('expected a single Room UUID')
    directory = Path(tempfile.mkdtemp(prefix='netdata-claim-', dir=parent))
    target = directory / 'claim.conf'
    try:
        with target.open('x', encoding='ascii') as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write('[global]\n    url = https://app.netdata.cloud\n'
                         f'    token = {token}\n    rooms = {room_id}\n    insecure = no\n')
    except Exception:
        target.unlink(missing_ok=True)
        directory.rmdir()
        raise
    return target


if __name__ == '__main__':
    if len(sys.argv) != 1 or not sys.stdin.isatty():
        sys.exit('Use a private interactive terminal without arguments.')
    parent = Path.home() / '.local/share'
    if parent.resolve() != parent or parent.stat().st_uid != os.getuid() or parent.stat().st_mode & 0o022:
        sys.exit('Unsafe staging parent.')
    os.umask(0o077)
    warnings.simplefilter('error', getpass.GetPassWarning)
    try:
        room = getpass.getpass('Room UUID (hidden): ')
        token = getpass.getpass('Space claim token (hidden): ')
        print(stage(parent, token, room))
    except (OSError, ValueError, EOFError, getpass.GetPassWarning):
        sys.exit('Claim staging failed. Check terminal, Room UUID and token format privately.')
