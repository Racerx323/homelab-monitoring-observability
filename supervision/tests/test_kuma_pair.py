"""Exercise both Monitoring sender identities in a disposable private directory."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import bcrypt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pair_supervision as pair


class KumaPair(unittest.TestCase):
    def test_separate_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            previous = pair.issue(root)
            peer = root / "operation-supervision/apprise-password"
            original = peer.read_bytes()
            with patch.object(pair.secrets, "token_urlsafe", return_value=original.decode()):
                with self.assertRaises(PermissionError):
                    pair.issue(root, pair.KUMA)
            data = pair.issue(root, pair.KUMA)
            password = (root / "kuma-release-check/apprise-password").read_bytes()
            self.assertEqual(peer.read_bytes(), original)
            self.assertFalse(bcrypt.checkpw(password, previous.split()[1]))
            self.assertFalse(bcrypt.checkpw(original, data.split()[1]))
            with self.assertRaises(FileExistsError):
                pair.issue(root, pair.KUMA)
            a, b = os.pipe()
            c, d = os.pipe()
            try:
                with self.assertRaises(PermissionError):
                    pair.transfer(previous, b, d, pair.KUMA)
                with self.assertRaises(PermissionError):
                    pair.transfer(data, b, d)
                pair.transfer(data, b, d, pair.KUMA)
                for fd in (a, c):
                    line = os.read(fd, 128)
                    pair.validate(line, pair.KUMA)
                    self.assertEqual(line * 2, data)
            finally:
                for fd in (a, b, c, d):
                    os.close(fd)

    def test_kuma_coordinator(self):
        import runpy
        repo = Path(__file__).resolve().parents[3] / 'homelab-server-configs'
        coordinate = runpy.run_path(str(repo/'Nautobot/ansible/scripts/run-weekly-sender.py'))['coordinate']
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            pair.issue(base)
            evidence = base / 'evidence'
            evidence.mkdir(mode=0o700)
            env = dict(PATH='/usr/bin:/bin', HOME=tmp, CADDY_WEEKLY_OFFLINE_CHECK='1',
                       CADDY_KUMA_OFFLINE_CHECK='1', CADDY_WEEKLY_TEST_HANDOFF='1',
                       CADDY_PRODUCTION_PATH_EVIDENCE_ROOT=str(evidence))

            def send(received, retained):
                pair.transfer(pair.issue(base, pair.KUMA), received, retained, pair.KUMA)

            coordinate(send, mode='--production-path-test', env=env)
            raw = (evidence/'raw/weekly-pair.txt').read_text()
            for node in ('node-a', 'node-b'):
                self.assertIn('kuma-verify ' + node + ' passed', raw)
