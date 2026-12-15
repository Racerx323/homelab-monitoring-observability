"""Check only the reviewed Parent addresses. Never send an HTTP or stream request."""
import argparse
import json
import socket
import ssl
import sys
import time

ADDRESSES = ('10.1.3.83', 'fd36:5aa8:6971:1::83')


def check(address, port, phase):
    result = dict(address=address, port=port, phase=phase, outcome='unmeasured')
    family = socket.AF_INET6 if ':' in address else socket.AF_INET
    with socket.socket(family, socket.SOCK_STREAM) as sock:
        sock.settimeout(4)
        try:
            sock.connect((address, port))
        except ConnectionRefusedError:
            result.update(outcome='refused', source=sock.getsockname()[0])
            return result
        result.update(source=sock.getsockname()[0], outcome='connected')
        if phase == 'bootstrap':
            return result
        context = ssl.create_default_context()
        try:
            with context.wrap_socket(sock, server_hostname='svmf.local.theama.co'):
                result['outcome'] = 'TLS accepted'
        except (ssl.SSLEOFError, ConnectionResetError):
            result['outcome'] = 'closed before TLS'
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['bootstrap', 'workstation'])
    phase = parser.parse_args().phase
    for address in ADDRESSES:
        for port in (19998, 19999):
            start = time.monotonic()
            try:
                result = check(address, port, phase)
            except OSError as exc:
                result = dict(address=address, port=port, phase=phase, outcome='unverified',
                              error=type(exc).__name__, errno=exc.errno)
            result['elapsed_ms'] = round((time.monotonic() - start) * 1000)
            print(json.dumps(result), flush=True)
            if result['outcome'] not in ('refused', 'closed before TLS'):
                return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
