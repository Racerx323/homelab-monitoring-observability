import hashlib
import io
import json
import contextlib
from pathlib import Path
import socket
import ssl
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_parent_tls import verify
import probe_parent
import check_ingress


class ParentTLS(unittest.TestCase):
    def test_rotation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def openssl(*args):
                subprocess.run(['openssl', *args], cwd=root, capture_output=True,
                               timeout=15, check=True)

            def issue(name, issuer, san=None):
                openssl('req', '-new', '-newkey', 'ec', '-pkeyopt', 'ec_paramgen_curve:P-256',
                        '-nodes', '-subj', '/CN=' + name, '-out', name + '.csr',
                        '-keyout', name + '.key')
                ext = ('basicConstraints=critical,CA:TRUE' if not san else
                       'basicConstraints=CA:FALSE\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:' + san)
                (root / 'extensions').write_text(ext + '\n')
                sign = (['-CA', issuer + '.crt', '-CAkey', issuer + '.key', '-CAcreateserial']
                        if issuer else ['-signkey', name + '.key'])
                openssl('x509', '-req', '-days', '2', '-in', name + '.csr',
                        '-out', name + '.crt', '-extfile', 'extensions', *sign)

            def stage(name, chain=True):
                leaf = (root / (name + '.crt')).read_text()
                for dest, data in [('parent.key', (root / (name + '.key')).read_text()),
                                   ('parent.pem', leaf + ((root / 'issuer.crt').read_text() if chain else '')),
                                   ('parent-ca.pem', (root / 'root.crt').read_text())]:
                    (root / dest).write_text(data)
                    (root / dest).chmod(0o600)
                return hashlib.sha256(ssl.PEM_cert_to_DER_cert(leaf)).hexdigest()

            issue('root', None)
            issue('issuer', 'root')
            issue('old', 'issuer', '*.local.theama.co')
            issue('new', 'issuer', '*.local.theama.co')
            issue('wrong', 'issuer', 'other.example.org')
            old = stage('old')
            server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            server.load_cert_chain(root / 'parent.pem', root / 'parent.key')
            client = ssl.create_default_context(cafile=str(root / 'parent-ca.pem'))
            with socket.socket() as listener, patch.object(probe_parent, 'ADDRESS', '127.0.0.1'):
                listener.settimeout(5)
                listener.bind(('127.0.0.1', 0))
                listener.listen()
                port = listener.getsockname()[1]

                def serve(path=None, status=412, body=b'You need to be authorized to access this resource'):
                    conn, _ = listener.accept()
                    conn.settimeout(5)
                    with server.wrap_socket(conn, server_side=True) as tls:
                        request = tls.recv(1024)
                        if path is None:
                            self.assertFalse(request)
                            return
                        self.assertTrue(request.startswith(f'GET {path} HTTP/1.1'.encode()))
                        self.assertNotIn(b'Authorization:', request)
                        tls.sendall(f'HTTP/1.1 {status} Test\r\nContent-Type: text/plain; charset=utf-8\r\n'
                                    f'Content-Length: {len(body)}\r\nConnection: close\r\n\r\n'.encode() + body)

                with ThreadPoolExecutor(max_workers=1) as pool:
                    connect = socket.create_connection

                    def route(endpoint, timeout):
                        self.assertIn(endpoint[1], (19998, 19999))
                        return connect(('127.0.0.1', port), timeout)

                    for source in ('10.1.0.53', '10.1.0.54'):
                        # Exercise the CLI sequence without routing outside loopback.
                        def serve_all():
                            for path in (None, None, '/api/v3/allmetrics', '/api/v3/functions'):
                                serve(path)

                        class ClientSocket(socket.socket):
                            def getsockname(self):
                                return source, port

                        def local_route(endpoint, timeout):
                            sock = route(endpoint, timeout)
                            wrapped = ClientSocket(fileno=sock.detach())
                            wrapped.settimeout(timeout)
                            return wrapped

                        job = pool.submit(serve_all)
                        with patch.object(socket, 'create_connection', local_route), patch.object(
                                ssl, 'create_default_context', return_value=client), patch.object(
                                sys, 'argv', ['probe', source, old]), contextlib.redirect_stdout(io.StringIO()) as out:
                            self.assertEqual(probe_parent.main(), 0)
                        job.result()
                        results = [json.loads(x) for x in out.getvalue().splitlines()]
                        self.assertEqual([r['port'] for r in results], [19998, 19999, 19998, 19998])
                        self.assertTrue(all(r['denial_verified'] for r in results[2:]))
                        self.assertNotIn('authorized to access', out.getvalue())

                    path = probe_parent.PROTECTED[0]
                    for status in (200, 302, 401, 403, 412, 451, 500):
                        body = b'x' * len(probe_parent.DENIAL) if status == 412 else probe_parent.DENIAL
                        job = pool.submit(serve, path, status, body)
                        result = probe_parent.probe(client, '127.0.0.1', port, old, path)
                        job.result()
                        self.assertFalse(result['denial_verified'])
                        self.assertEqual(result['status'], status)
                    job = pool.submit(serve)
                    with self.assertRaisesRegex(ValueError, 'unexpected leaf'):
                        probe_parent.probe(client, '127.0.0.1', port, '0' * 64)
                    job.result()
                    with self.assertRaisesRegex(ValueError, 'source drift'):
                        probe_parent.probe(client, '10.1.0.53', port, old)
                    listener.accept()[0].close()
                    job = pool.submit(serve)
                    with patch.object(ssl, 'create_default_context', return_value=client):
                        self.assertEqual(check_ingress.check('127.0.0.1', port, 'workstation')['outcome'],
                                         'TLS accepted')
                    job.result()
            verify(root, old)
            new = stage('new')
            verify(root, new)
            with self.assertRaisesRegex(ValueError, 'unexpected leaf'):
                verify(root, old)
            (root / 'parent.key').chmod(0o644)
            with self.assertRaisesRegex(ValueError, 'unsafe'):
                verify(root, new)
            stage('new')
            with (root / 'parent-ca.pem').open('ab') as bundle:
                bundle.write((root / 'new.key').read_bytes())
            with self.assertRaisesRegex(ValueError, 'only public'):
                verify(root, new)
            stage('new', chain=False)
            with self.assertRaises(ssl.SSLCertVerificationError):
                verify(root, new)
            with self.assertRaises(ssl.SSLCertVerificationError):
                verify(root, stage('wrong'))
            stage('new')
            (root / 'parent.key').write_bytes((root / 'old.key').read_bytes())
            with self.assertRaises(ssl.SSLError):
                verify(root, new)
            stage('old')
            verify(root, old)
