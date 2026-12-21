import importlib.util
import base64
import os
import ssl
import json
import hashlib
import runpy
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "operations/application-upgrade"))
import release
import store_backup
import upgrade

spec = importlib.util.spec_from_file_location("nightly", HERE / "operations/nightly-backup/receive.py")
nightly = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nightly)


class LauncherChecks(unittest.TestCase):
    def test_interactive_candidate_handoff(self):
        # Stub only the playbook and discovery boundaries; exercise the launcher
        # against real private candidate files, including a post-review edit.
        launcher = runpy.run_path(str(HERE / "operations/application-upgrade/kuma-upgrade"))["main"]
        for answer in ("", "changed", "y"):
            with self.subTest(answer=answer), tempfile.TemporaryDirectory() as tmp:
                phases = []
                candidate = None

                def phase(mode, path, selection):
                    nonlocal candidate
                    phases.append(mode)
                    candidate = path
                    if mode == "prepare":
                        self.assertEqual(selection, "2.5.13")
                        path.write_text(json.dumps({"old": {"release": "2.5.12"},
                                                    "new": {"release": selection, "image": "test-pin"}}))
                    else:
                        self.assertEqual(selection, hashlib.sha256(path.read_bytes()).hexdigest())
                        path.with_suffix(".receipt.json").write_text(json.dumps({
                            "state": "accepted", "candidate_sha256": selection, "pages": [], "down": []}))
                    return 0

                def confirm(prompt):
                    if answer == "changed":
                        candidate.write_text("{}")
                        return "y"
                    return answer

                info = json.dumps({"tag_name": "2.5.13", "draft": False, "prerelease": False})
                with patch.dict(launcher.__globals__, EVIDENCE=Path(tmp), phase=phase,
                                pins=lambda: {"release": "2.5.12"}, request=lambda url: (200, info)), \
                        patch.object(sys, "argv", ["kuma-upgrade"]), patch.object(sys.stdin, "isatty", return_value=True), \
                        patch("builtins.input", side_effect=confirm), patch("builtins.print"):
                    if answer == "changed":
                        with self.assertRaisesRegex(ValueError, "changed"):
                            launcher()
                    else:
                        self.assertEqual(launcher(), 0)
                self.assertEqual(phases, ["prepare", "apply"] if answer == "y" else ["prepare"])


class ReleaseChecks(unittest.TestCase):
    def test_discovery_and_delivery(self):
        with tempfile.TemporaryDirectory() as work:
            state = Path(work) / "last.json"
            info = {"prerelease": False, "draft": False, "tag_name": "2.5.10", "html_url": "notes"}
            image = {"local_image_id": "image", "image": "digest"}
            pending = state.with_suffix(".pending")
            password = Path(work) / "kuma-weekly"
            with patch.object(release, "installed", return_value="2.5.9"), patch.object(
                    release, "installed_id", return_value="image"), patch.object(release, "STATE", state), patch.object(
                    release, "request", side_effect=lambda url: (200, json.dumps(info).encode())), patch.object(
                    release, "candidate", return_value=image), patch.dict(os.environ, CREDENTIALS_DIRECTORY=work), patch.object(
                    release, "HTTPSConnection") as https:
                release.check(True)
                self.assertFalse(state.exists())
                with self.assertRaises(FileNotFoundError):
                    release.check(False)
                password.write_bytes(b"x"*32)
                password.chmod(0o644)
                with self.assertRaises(PermissionError):
                    release.check(False)
                password.chmod(0o400)
                https.assert_not_called()
                conn = https.return_value
                conn.connect.side_effect = ssl.SSLCertVerificationError()
                with self.assertRaises(ssl.SSLCertVerificationError):
                    release.check(False)
                self.assertFalse(pending.exists())
                conn.request.assert_not_called()
                conn.connect.side_effect = None
                for code in (302, 401, 403, 503):
                    conn.getresponse.return_value.status = code
                    with self.assertRaises(RuntimeError):
                        release.check(False)
                    self.assertTrue(pending.exists())
                    self.assertFalse(state.exists())
                    with self.assertRaisesRegex(RuntimeError, "unresolved"):
                        release.check(False, confirmation=True)
                    pending.unlink()  # simulate a reviewed rejection
                self.assertEqual(conn.request.call_count, 4)
                conn.getresponse.return_value.status = 200
                conn.request.reset_mock()
                release.check(False)
                release.check(False)
                conn.request.assert_called_once()
                self.assertEqual(https.call_args.args, ("apprise.local.theama.co", 443))
                self.assertTrue(https.call_args.kwargs["context"].check_hostname)
                method, path, payload, headers = conn.request.call_args.args
                self.assertEqual((method, path), ("POST", "/notify/apprise"))
                self.assertEqual(base64.b64decode(headers["Authorization"].split()[1]), b"kuma-weekly:" + b"x"*32)
                update = json.loads(payload)
                self.assertEqual(update["format"], "text")
                self.assertIn("\n\nNext step\n\n- ", update["body"])
                self.assertIn("\n\nRelease notes\nnotes", update["body"])
                prior = state.read_bytes()
                release.check(False, confirmation=True)
                confirmation = json.loads(conn.request.call_args.args[2])
                self.assertIn("delivery test", confirmation["title"])
                self.assertIn("- Installed version: 2.5.9\n- Latest stable version: 2.5.10", confirmation["body"])
                self.assertTrue(confirmation["body"].endswith("\n\nRelease notes\nnotes"))
                self.assertNotIn("digest", confirmation["body"])
                self.assertEqual(state.read_bytes(), prior)
                info["tag_name"] = "2.5.9"
                release.check(False)
                self.assertEqual(conn.request.call_count, 2)
                info["prerelease"] = True
                with self.assertRaises(ValueError):
                    release.check(False)
                info["prerelease"] = False
                image.update(local_image_id="changed", image="replacement")
                conn.getresponse.side_effect = TimeoutError()
                with self.assertRaises(TimeoutError):
                    release.check(False)
                with self.assertRaisesRegex(RuntimeError, "unresolved"):
                    release.check(False)
                self.assertEqual(conn.request.call_count, 3)
                self.assertIn("image changed", json.loads(conn.request.call_args.args[2])["title"])
                self.assertNotIn("x"*32, pending.read_text())
                pending.unlink()
                conn.getresponse.side_effect = None
                with patch.object(release.os, "replace", side_effect=OSError), self.assertRaises(OSError):
                    release.check(False)
                self.assertEqual(prior, state.read_bytes())
                with self.assertRaisesRegex(RuntimeError, "unresolved"):
                    release.check(False)
                self.assertEqual(conn.request.call_count, 4)
                fd = os.open(work, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    release.fcntl.flock(fd, release.fcntl.LOCK_EX)
                    with self.assertRaises(BlockingIOError):
                        release.check(False)
                finally:
                    os.close(fd)

    def test_missing_arm64(self):
        responses = [(200, b'{"token":"example"}'), (200, b'{"manifests":[]}')]
        with patch.object(release, "request", side_effect=responses), self.assertRaisesRegex(ValueError, "arm64"):
            release.candidate("2.5.10")


def populate(data):
    data.mkdir()
    with sqlite3.connect(data / "kuma.db") as db:
        db.executescript("""
            CREATE TABLE monitor(id,name,type,active,interval,retry_interval,maxretries,timeout);
            INSERT INTO monitor VALUES(1,'DNS','dns',1,1,1,0,1),(2,'paused','http',0,1,1,0,1);
            CREATE TABLE status_page(id,slug,title,published);
            INSERT INTO status_page VALUES(1,'one','The fleet',1),(2,'empty','Empty',0);
            CREATE TABLE "group"(id,status_page_id,name,weight);
            INSERT INTO "group" VALUES(3,1,'services',100);
            CREATE TABLE monitor_group(group_id,monitor_id,weight);
            INSERT INTO monitor_group VALUES(3,1,8);
            CREATE TABLE notification(id);
            INSERT INTO notification VALUES(4);
            CREATE TABLE monitor_notification(monitor_id,notification_id);
            INSERT INTO monitor_notification VALUES(1,4);
            CREATE TABLE heartbeat(id,monitor_id,time,status);
            INSERT INTO heartbeat VALUES(1,1,'2000-01-01 00:00:00',1);
        """)


class UpgradeChecks(unittest.TestCase):
    def exercise(self, failure):
        with tempfile.TemporaryDirectory() as work:
            base = Path(work)
            data = base / "data"
            populate(data)
            root = base / "run"
            root.mkdir()
            offnode = base / "offnode"
            offnode.mkdir()
            quad = base / "kuma.container"
            old = {"release": "2.5.9", "local_image_id": "sha256:old"}
            new = {"release": "2.5.10", "local_image_id": "sha256:new", "image": "candidate"}
            quad.write_text("Image=sha256:old\nPull=never\n")
            initial = upgrade.inventory(data)
            active = []
            native = upgrade.run

            def run(*args, **kwargs):
                if args[0] in ("du", "tar"):
                    return native(*args, **kwargs)
                results = {"hostname": "j2-svpi3bmf", "uname": "aarch64"}
                if args[:2] == ("podman", "ps"):
                    return ""
                if "{{.Size}}" in args:
                    return "4096"
                if "{{.Store.GraphRoot}}" in args:
                    return str(base)
                if "inspect" in args:
                    return '[{"Architecture":"arm64","Id":"sha256:new"}]'
                if "Requires" in args:
                    return "uptime-kuma-firewall.service uptime-kuma-startup-permit.service"
                if "ActiveState" in args:
                    return "inactive"
                return results.get(args[0], "0")

            def handoff(where, event, timeout=600):
                if event == "backup-verified":
                    record = json.loads((root / "backup-ready").read_text())
                    if failure == "backup":
                        record["sha256"] = "wrong"
                    with (root / "data.tar").open("rb") as source:
                        store_backup.receive(offnode, "a" * 32, record, source, nightly.check_restore)
                    (where / event).write_text(record["sha256"])

            def start(image, rows):
                active.append(image)
                if image == new and failure == "candidate":
                    with sqlite3.connect(data / "kuma.db") as db:
                        db.execute("UPDATE monitor_group SET monitor_id=2")
                if upgrade.inventory(data) != rows:
                    raise ValueError("inventory changed")
                return {"down": []}

            with patch.multiple(upgrade, QUAD=quad, DATA=data), patch.object(upgrade, "installed", return_value=old["release"]), \
                    patch.object(upgrade, "installed_id", return_value=old["local_image_id"]), patch.object(upgrade, "run", side_effect=run), \
                    patch.object(upgrade, "pages"), patch.object(upgrade, "start_check", side_effect=start), \
                    patch.object(upgrade, "wait_ack", side_effect=handoff), patch("time.clock_gettime", return_value=600):
                if failure:
                    with self.assertRaises(ValueError):
                        upgrade.transaction(root, old, new)
                else:
                    upgrade.transaction(root, old, new)
            result = json.loads((root / "result").read_text())
            self.assertEqual(result["state"], "restored" if failure else "accepted")
            self.assertEqual(active[-1], old if failure else new)
            self.assertIn(active[-1]["local_image_id"], quad.read_text())
            self.assertEqual(upgrade.inventory(data), initial)
            self.assertEqual(bool(list(offnode.glob("upgrade-*.tar"))), failure != "backup")
            self.assertEqual((base / "run-failed-data").exists(), failure == "candidate")

    def test_success(self):
        self.exercise(None)

    def test_rejected_archive(self):
        self.exercise("backup")

    def test_candidate_failure(self):
        self.exercise("candidate")

    def test_stale_then_fresh_down(self):
        with tempfile.TemporaryDirectory() as work:
            data = Path(work) / "data"
            populate(data)
            with patch.object(upgrade, "DATA", data), patch.object(upgrade, "installed", return_value="v"), \
                    patch.object(upgrade, "installed_id", return_value="id"), patch.object(upgrade, "pages"), \
                    patch.object(upgrade, "urlopen") as response:
                response.return_value.__enter__.return_value.status = 200
                args = ({"release": "v", "local_image_id": "id"}, upgrade.inventory(data), -1000, "2026-01-01")
                with self.assertRaisesRegex(TimeoutError, "fresh"):
                    upgrade.verify(*args)
                with sqlite3.connect(data / "kuma.db") as db:
                    db.execute("INSERT INTO heartbeat VALUES(2,1,'2026-01-02',0)")
                self.assertEqual(upgrade.verify(*args)["down"], [1])


if __name__ == "__main__":
    unittest.main()
