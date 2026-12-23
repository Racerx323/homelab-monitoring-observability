"""Exercise real credential separation with disposable inputs only."""
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import runpy
import tempfile
import subprocess
import tarfile
import unittest
import io

import bcrypt
import pair_supervision as p


class Pair(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The inactive pair transaction was retired after W-065. Exercise
        # its published sources without switching the operator checkout.
        repo = Path(__file__).resolve().parents[3] / "homelab-server-configs"
        archive = subprocess.check_output([
            "git", "-C", str(repo), "archive", "4717835d124fbb627d5c6cba2b5614067af20f90",
            "Caddy", "Nautobot/ansible/scripts/run-weekly-sender.py",
        ], timeout=30)
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.root = Path(scratch.name) / repo.name
        with tarfile.open(fileobj=io.BytesIO(archive)) as files:
            files.extractall(cls.root, filter="data")

    def test_private_pair_and_conflict(self):
        phase = runpy.run_path(str(self.root / "Caddy/scripts/weekly_credential.py"))["supervision_phase"]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            edges = []
            for node in ("a", "b"):
                private = base / node / "caddy/private"
                private.mkdir(parents=True)
                private.chmod(0o750)
                weekly = private / "apprise-weekly.users"
                weekly.write_bytes(b"nautobot-weekly $2b$12$" + b"a"*53 + b"\n")
                weekly.chmod(0o640)
                edges.append(private)
            def invoke(edge, action, data=b""):
                fd = os.open(edge.parent, os.O_DIRECTORY)
                try:
                    phase(fd, os.getgid(), "supervision-" + action, io.BytesIO(data))
                finally:
                    os.close(fd)
            for edge in edges:
                invoke(edge, "preflight")
            line = p.sender_stage(base)
            p.validate(line)
            password = (base / "operation-supervision/apprise-password").read_bytes()
            for edge in edges:
                previous = (edge / "apprise-weekly.users").read_bytes()
                with self.assertRaises(PermissionError):
                    invoke(edge, "stage", line + previous)
                invoke(edge, "stage", line * 2)
                invoke(edge, "verify", line * 2)
                self.assertTrue(bcrypt.checkpw(password, (edge / "monitoring-supervision.users").read_bytes().split()[1]))
                self.assertEqual((edge / "apprise-weekly.users").read_bytes(), previous)
                with self.assertRaises(PermissionError):
                    invoke(edge, "preflight")
                with self.assertRaises(PermissionError):
                    p.validate(line.replace(p.ACCOUNT, b"kuma-weekly"))
            with self.assertRaises(FileExistsError):
                p.sender_stage(base)

    def test_coordinated_admission(self):
        coordinate = runpy.run_path(str(self.root / "Nautobot/ansible/scripts/run-weekly-sender.py"))["coordinate"]
        with tempfile.TemporaryDirectory() as tmp:
            evidence = Path(tmp) / "evidence"
            evidence.mkdir(mode=0o700)
            env = dict(PATH="/usr/bin:/bin", HOME=tmp, CADDY_WEEKLY_OFFLINE_CHECK="1",
                       CADDY_SUPERVISION_OFFLINE_CHECK="1", CADDY_WEEKLY_TEST_HANDOFF="1",
                       CADDY_PRODUCTION_PATH_EVIDENCE_ROOT=str(evidence))

            def send(received, retained):
                p.transfer(p.issue(Path(tmp)), received, retained)

            coordinate(send, mode="--production-path-test", env=env)
            self.assertIn("weekly-pair", (evidence / "decisions/weekly-pair.tsv").read_text())
