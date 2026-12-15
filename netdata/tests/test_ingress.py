"""Exercise workstation outcomes on loopback only."""
import contextlib
import io
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import socket
import ssl
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_ingress as ingress


class Ingress(unittest.TestCase):
    def test_tcp_boundaries(self):
        for family, address in ((socket.AF_INET, '127.0.0.1'), (socket.AF_INET6, '::1')):
            with socket.socket(family) as listener, ThreadPoolExecutor(max_workers=1) as pool:
                listener.settimeout(5)
                listener.bind((address, 0))
                port = listener.getsockname()[1]
                self.assertEqual(ingress.check(address, port, 'bootstrap')['outcome'], 'refused')
                listener.listen()
                self.assertEqual(ingress.check(address, port, 'bootstrap')['outcome'], 'connected')
                listener.accept()[0].close()

                def close_before_tls():
                    conn, _ = listener.accept()
                    with conn:
                        conn.settimeout(5)
                        self.assertTrue(conn.recv(4096))

                job = pool.submit(close_before_tls)
                self.assertEqual(ingress.check(address, port, 'workstation')['outcome'], 'closed before TLS')
                job.result()

    def test_inconclusive_or_open_fails(self):
        for error in (TimeoutError(), OSError(101, 'network unreachable'), ssl.SSLCertVerificationError()):
            with patch.object(ingress, 'check', side_effect=error), patch.object(
                    sys, 'argv', ['probe', 'workstation']), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(ingress.main(), 1)
                self.assertIn('unverified', out.getvalue())
        with patch.object(ingress, 'check', return_value={'outcome': 'TLS accepted'}), patch.object(
                sys, 'argv', ['probe', 'workstation']), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ingress.main(), 1)
