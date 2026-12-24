"""Exercise the exact pilot window in an empty disposable network namespace."""
from pathlib import Path
import os
import socket
import subprocess
import time
import sys

RULES = Path(__file__).resolve().parents[1] / 'stream-window.nft'
PEERS = ('10.1.3.83', 'fd36:5aa8:6971:1::83')


def run(*args):
    subprocess.run(args, check=True, timeout=4)


def check(blocked):
    for host in PEERS:
        for port in (19998, 19999):
            try:
                with socket.create_connection((host, port), timeout=1):
                    pass
            except ConnectionRefusedError:
                if blocked and port == 19999:
                    continue
                raise
            if blocked and port == 19999:
                raise RuntimeError('stream unexpectedly passed')


def main():
    own = os.readlink('/proc/self/ns/net')
    if len(sys.argv) == 1:
        os.execvp('unshare', ['unshare', '-Urn', sys.executable, '-IB', __file__, own])
    if own == sys.argv[1] or socket.if_nameindex() != [(1, 'lo')]:
        raise RuntimeError('requires private loopback-only namespace')
    run('ip', 'link', 'set', 'lo', 'up')
    listeners = []
    for host in PEERS:
        run('ip', 'address', 'add', host + ('/128' if ':' in host else '/32'), 'dev', 'lo')
        for port in (19998, 19999):
            listeners.append(socket.create_server((host, port),
                             family=socket.AF_INET6 if ':' in host else socket.AF_INET))
    check(False)
    run('nft', '-c', '-f', str(RULES))
    start = time.monotonic()
    run('nft', '-f', str(RULES))
    check(True)
    print('both streams refused, controls reachable', flush=True)
    time.sleep(max(0, start + 58 - time.monotonic()))
    check(True)
    time.sleep(4)
    check(False)
    print('unattended expiry verified', round(time.monotonic()-start, 2))
    run('nft', 'delete', 'table', 'inet', 'netdata_pilot_window')


if __name__ == '__main__':
    main()
