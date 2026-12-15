"""Read-only checks from an authorized proxy. Never emit credentials or response bodies."""
import argparse
import hashlib
import http.client
import json
import re
import socket
import ssl
import sys
import time

NAME = 'svmf.local.theama.co'
ADDRESS = '10.1.3.83'
PROTECTED = ('/api/v3/allmetrics', '/api/v3/functions')


# v2.13.0 web_client_permission_denied() and HTTP_ACCESS_PERMISSION_DENIED_HTTP_CODE.
DENIAL = b'You need to be authorized to access this resource'


def missing_bearer(response):
    if (response.status != 412 or response.headers.get_content_type() != 'text/plain'
            or len(response.headers.get_all('Content-Type', [])) != 1
            or response.getheader('Location') is not None
            or response.getheader('Content-Encoding', 'identity').lower() != 'identity'):
        return False
    lengths = response.headers.get_all('Content-Length', [])
    if response.getheader('Transfer-Encoding') is not None and not response.chunked:
        return False
    if lengths and (lengths != [str(len(DENIAL))] or response.chunked):
        return False
    return response.read(len(DENIAL) + 1) == DENIAL


def probe(context, source, port, expected, path=None):
    started = time.monotonic()
    result = dict(port=port, check=path or 'tls', expected_source=source, expected_leaf=expected)
    with socket.create_connection((ADDRESS, port), timeout=5) as sock:
        result['source'] = sock.getsockname()[0]
        if result['source'] != source:
            raise ValueError(f"source drift {result['source']}")
        with context.wrap_socket(sock, server_hostname=NAME) as tls:
            leaf = hashlib.sha256(tls.getpeercert(binary_form=True)).hexdigest()
            result.update(leaf=leaf, protocol=tls.version(), expiry=tls.getpeercert()['notAfter'])
            if leaf != expected:
                raise ValueError(f'unexpected leaf {leaf}')
            if path:
                request = f'GET {path} HTTP/1.1\r\nHost: {NAME}:{port}\r\nConnection: close\r\n\r\n'
                tls.sendall(request.encode('ascii'))
                with http.client.HTTPResponse(tls) as response:
                    response.begin()
                    result.update(status=response.status, expected_status=412, denial_verified=False)
                    try:
                        result['denial_verified'] = missing_bearer(response)
                    except (OSError, http.client.HTTPException) as exc:
                        result['error'] = type(exc).__name__
    result['elapsed_ms'] = round((time.monotonic() - started) * 1000)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', choices=['10.1.0.53', '10.1.0.54'])
    parser.add_argument('leaf', type=str.lower)
    args = parser.parse_args()
    if not re.fullmatch('[0-9a-f]{64}', args.leaf):
        parser.error('expected approved SHA-256 DER fingerprint')
    context = ssl.create_default_context(cafile='/etc/ssl/certs/ca-certificates.crt')
    context.hostname_checks_common_name = False
    for port, path in [(19998, None), (19999, None), *((19998, p) for p in PROTECTED)]:
        started = time.monotonic()
        try:
            result = probe(context, args.source, port, args.leaf, path)
        except (ValueError, OSError, http.client.HTTPException) as exc:
            detail = str(exc) if isinstance(exc, (ValueError, ssl.SSLCertVerificationError)) else type(exc).__name__
            print(json.dumps(dict(port=port, check=path or 'tls', expected_source=args.source,
                                  expected_leaf=args.leaf, error=detail[:180],
                                  elapsed_ms=round((time.monotonic() - started) * 1000))), flush=True)
            return 1
        print(json.dumps(result), flush=True)
        if path and not result['denial_verified']:
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
