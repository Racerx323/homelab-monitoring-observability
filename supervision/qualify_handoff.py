"""Offline W-006 timing rehearsal against the sibling Notification checkout."""
import sys
import unittest
from pathlib import Path

import test_observer
from observer import store

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "homelab-notification/supervision"))
import delivery
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


class Handoff(unittest.TestCase):
    setUp = test_observer.Pilot.setUp
    report = test_observer.Pilot.report

    def reply(self, now, key, status):
        alert = store(self.path, now)["alerts"][key]
        role = alert["role"]
        route = "mailrise" if role == "backup" else "apprise-api"
        request = delivery.prepare(alert, role, route)
        keys = {r: Ed25519PrivateKey.generate() for r in ("primary", "backup")}
        roster = {r: (r, k.public_key().public_bytes_raw()) for r, k in keys.items()}
        signature = keys[role].sign(delivery.encode(dict(request=request, status=status)))
        event = delivery.verify(request, roster, status, signature)
        return store(self.path, now, delivery=event)

    def test_early_exit(self):
        # Offset 1 is 19:26:23 UTC on December 13. Recovery started 14 s later.
        self.report(1, worker=False)
        self.reply(8, "primary/worker-exit", "received")
        recovery = dict(phase="recovery", measurement="failed", restart=15, cleanup=True)
        for now in (15, 65, 111, 161, 211, 261):
            self.report(now, monitor=now < 111, **recovery)
        self.assertIn("primary/monitor-exit", store(self.path, 111+150)["alerts"])
        self.assertEqual(store(self.path, 301)["incident"]["escalation"], 301)
        self.reply(302, "primary/worker-exit", "ack")
        state = self.reply(361, "backup/worker-exit", "received")
        self.assertNotIn("missed", state["alerts"]["backup/worker-exit"])
        self.assertIsNone(state["incident"]["ack"])
        self.assertIn("backup/recovery-overdue", store(self.path, 1215)["alerts"])
        state = store(self.path, 1935)
        self.assertEqual(state["outcome"], "failed")
        self.assertIsNone(state["final"])
        self.assertIn("primary/deadline-expired", state["alerts"])

    def test_attendance_does_not_erase_failure(self):
        self.report(1, worker=False)
        self.reply(5, "primary/worker-exit", "ack")
        state = self.report(30, phase="final", local_health="verified", measurement="failed", restart=15,
                            cleanup=True, fresh_client=True, attended=True)
        self.assertEqual(state["outcome"], "failed")
        self.assertEqual(state["final"], "recovery-verified")
        self.assertIsNone(store(self.path, 301)["incident"]["escalation"])


if __name__ == "__main__":
    unittest.main()
