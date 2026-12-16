"""Bounded pre-start receiver checks. No sender secret or actual node identity."""
import hashlib
import http.client
import socket
import ssl
import sys
from uuid import uuid4

NAME = 'svmf.local.theama.co'
ROUTES = [('10.1.3.83', '10.1.2.170'), ('fd36:5aa8:6971:1::83', 'fd36:5aa8:6971:1::170')]


def stream_denied(reply, label):
    expected = {
        'dashboard-stream': b'You need to be authorized to access this resource',
        'wrong-key': b'You are not permitted to access this. Check the logs for more info.',
    }
    return reply.rstrip(b'\r\n') == expected[label]


def probe(address, source, leaf, context, port, request, label):
    with socket.create_connection((address, port), timeout=5) as sock:
        if sock.getsockname()[0] != source:
            raise ValueError('unexpected route')
        if context:
            with context.wrap_socket(sock, server_hostname=NAME) as tls:
                if hashlib.sha256(tls.getpeercert(binary_form=True)).hexdigest() != leaf:
                    raise ValueError('unexpected leaf')
                tls.sendall(request)
                if label in ('dashboard-stream', 'wrong-key'):
                    with tls.makefile('rb') as f:
                        reply = f.read(256)
                    denied = stream_denied(reply, label)
                    print(source, port, label, tls.version(), 'exact denial', denied, flush=True)
                    if not denied:
                        raise ValueError('unexpected stream reply')
                    return
                response = http.client.HTTPResponse(tls)
                response.begin()
                status = response.status
                print(source, port, label, tls.version(), status, flush=True)
                if status not in (401, 403, 412, 451):
                    raise ValueError('unexpected response')
        else:
            try:
                sock.sendall(request)
                reply = sock.recv(128)
            except ConnectionResetError:
                reply = b''
            print(source, port, label, 'closed' if not reply else reply[:12], flush=True)
            if reply and not reply.startswith((b'HTTP/1.1 400', b'HTTP/1.1 403', b'HTTP/1.1 426')):
                raise ValueError('unexpected plaintext response')


def main(leaf):
    if socket.gethostname().lower() != 'j2-svpi4mf':
        raise ValueError('wrong pilot')
    trusted = ssl.create_default_context(cafile='/etc/netdata/ssl/parent-ca.pem')
    empty = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    headers = f' HTTP/1.1\r\nHost: {NAME}\r\nConnection: close\r\n\r\n'
    stream = (f'STREAM key={uuid4()}&hostname=validation&machine_guid={uuid4()}'
              f'&update_every=1&os=linux&ver=1{headers}').encode()
    metrics = ('GET /api/v3/allmetrics' + headers).encode()
    for address, source in ROUTES:
        for port in (19998, 19999):
            probe(address, source, leaf, trusted, port, metrics, 'metrics')
        probe(address, source, leaf, trusted, 19998, stream, 'dashboard-stream')
        probe(address, source, leaf, trusted, 19999, stream, 'wrong-key')
        probe(address, source, leaf, None, 19999, stream, 'plaintext')
        try:
            probe(address, source, leaf, empty, 19999, stream, 'empty-trust')
        except ssl.SSLCertVerificationError as error:
            print(source, 'empty-trust', error.verify_code, flush=True)
            if error.verify_code not in (18, 19, 20, 21):
                raise
        else:
            raise ValueError('empty trust accepted')


if __name__ == '__main__':
    main(sys.argv[1])
