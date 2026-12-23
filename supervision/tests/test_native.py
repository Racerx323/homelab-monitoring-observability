"""Offline native reporting checks. No local or remote service queries."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integrations/ntp"))
import tempfile
import unittest
from unittest.mock import patch

from collector import combine
from native import clock_budget, sample
from observer import admission, issue_admission, publication, store


class Boundary(unittest.TestCase):
    def test_native_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.check_rounds(Path(tmp))

    def check_rounds(self, root):
        def put(name, data):
            (root / name).write_text(json.dumps(data))

        boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        host = dict(boot=boot, device="receiver")
        ids = dict(worker_boot=boot, monitor_boot=boot, worker="a"*32, monitor="b"*32)
        db = root / "incident.db"
        policy = dict(operation="pilot", incident="one", stage="review", identities=ids, receipt_utc=96.5,
                      transfer_clock_error=0.25,
                      end=5000, heartbeat=60, stall=420, receipt_age=420, lead=300,
                      window=1920, recovery_page=1200, warning_lead=30, ack=300, fallback=30, backup=60,
                      loss_limit=180, exit_limit=60)
        store(db, 100, policy)
        store(db, 101, operation="pilot", tick=True)
        put("host.json", host)
        for role in ("worker", "monitor"):
            put(role + "-ready.json", dict(boot=boot, invocation=ids[role],
                                          operation="pilot", stage="review", ready_mono=1))

        def props(name):
            if name == "ntp-receiver-baseline.service" and (root / "cleanup/restart.json").exists():
                return dict(ActiveState="inactive", InvocationID="", WorkingDirectory="")
            if name == "timeservice.service":
                return dict(ActiveState="active", InvocationID="s")
            if "verification" in name:
                return dict(ActiveState="inactive", Result="success", ExecMainCode="1",
                            InvocationID="", ExecMainStatus="0", WorkingDirectory=str(root))
            return dict(InvocationID=ids["monitor" if name == "ntp-receiver-monitor.service" else "worker"],
                        ActiveState="active", WorkingDirectory=str(root))

        def submit(now, received=None):
            with patch("native.unit", props), patch("native.time.time", return_value=now), \
                    patch("native.time.monotonic", return_value=now - 100):
                pair = [sample(root, role, "pilot", root / "clock.json")
                        for role in ("worker", "monitor")]
            return store(db, received or now, operation="pilot", report=combine("pilot", *pair, received or now))

        store(db, 104, operation="pilot", tick=True)
        anchor = dict(operation="pilot", worker=ids["worker"], boot=boot,
                      monotonic=1, earliest=100.9, latest=101.1, valid_until=203881,
                      reference_error=0.01, relative_ppm=20, timer_error=0.02, max_error=5)
        for delta in (dict(valid_until=203880), dict(relative_ppm=30), dict(worker="other")):
            put("clock.json", anchor | delta)
            with self.assertRaises(ValueError):
                submit(103, received=105)
        put("clock.json", anchor)
        ready = submit(103, received=105)
        self.assertEqual(admission(ready, 105)["tick"], 101)
        with patch("observer.time.time", return_value=105.5):
            with self.assertRaises(ValueError):
                issue_admission(db, policy | dict(stage="drift"), 2)
            with self.assertRaises(ValueError):
                issue_admission(db, policy, 26)
            with self.assertRaises(ValueError):
                issue_admission(db, policy, 36)
            decision = issue_admission(db, policy, 2)
            self.assertEqual(decision["identities"], ids)
            payload, ack = publication(decision)
            self.assertEqual(json.loads(payload)["expires"], 130.75)
            self.assertEqual(ack["incident"], policy["incident"])
            with self.assertRaises(ValueError):
                issue_admission(db, policy, 2)
        with self.assertRaises(ValueError):
            admission(ready, 135)
        put("admission.json", dict(host=host, unit=ids["worker"]))
        (root / "baseline").mkdir()
        put("baseline/started.json", dict(host=host))
        put("binary-after.ok", dict(operation="pilot", target=boot, phase="binary-after", utc=105))
        put("baseline/checks.json", [])
        self.assertEqual(submit(106)["segment"], -1)
        put("baseline/progress.json", dict(segment=0, committed=108))
        put("monitor.json", dict(operation="pilot", target=boot, phase="monitor", utc=109))
        state = submit(110)
        self.assertEqual((state["progress"], state["receipt"]), (108, 109))
        (root / "cleanup").mkdir()
        for name in ("receiver-restored.json", "service-started.json"):
            put("cleanup/" + name, host)
        window = dict(start=12, deadline=1932, service="s")
        put("cleanup/restart.json", window)
        for delta in (dict(valid_until=1931), dict(relative_ppm=100), dict(max_error=float("nan"))):
            with self.assertRaises(ValueError):
                clock_budget(anchor | delta, 12, 1932, 16)
        put("clock.json", anchor | dict(boot="other"))
        with self.assertRaises(ValueError):
            submit(115)
        put("clock.json", anchor)
        verifier = "e" * 32
        put("cleanup/verification.intent", dict(host=host, verifier=verifier))
        put("cleanup/local-health.json", dict(host=host, service="s", window=window,
                                              verifier=verifier, checked=14))
        recovered = submit(115)
        self.assertEqual(recovered["verifier"], "pending")
        self.assertIn("primary/worker-exit", recovered["alerts"])
        exit_record = dict(host=host, window=window, verifier=verifier, ended=15,
                           result="success", code="exited", status="0")
        put("cleanup/verifier-exit.json", exit_record)
        state = submit(116)
        self.assertEqual((state["recovery"], state["verifier"]), (2027, "recorded"))
        self.assertTrue(state["hold"])
        self.assertIsNone(state["final"])
        put("cleanup/verifier-exit.json", exit_record | dict(status="1"))
        self.assertEqual(submit(118)["verifier"], "failed")
        put("cleanup/verification-failed.json", {})
        self.assertIn("primary/local-health-failed", submit(120)["alerts"])
