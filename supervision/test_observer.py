import tempfile
import unittest
from pathlib import Path

from observer import store


class Pilot(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "operation.db"
        self.policy = dict(operation="pilot", incident="test-1", identities={
            "worker_boot": "a", "monitor_boot": "b", "worker": "c", "monitor": "d"},
            end=3600, heartbeat=60, stall=420, receipt_age=90, lead=300,
            window=1920, recovery_page=1200, ack=300, fallback=30, backup=60,
            loss_limit=180, exit_limit=60)
        store(self.path, 0, self.policy)
        self.report(0)

    def report(self, now, **changes):
        report = dict(operation="pilot", identities=self.policy["identities"], utc=now,
                      phase="capture", worker=True, monitor=True, receipt=now,
                      committed=0, segment=0)
        report.update(changes)
        return store(self.path, now, report=report)

    def test_loss_restart_and_late_proof(self):
        self.assertEqual(store(self.path, 60)["incident"]["first"], 60)
        key = "backup/observer-loss"
        self.assertEqual(store(self.path, 90)["alerts"][key]["receipt_due"], 150)
        event = dict(key=key, status="received", actor="backup",
                     operation="pilot", incident="test-1")
        s = store(self.path, 151, delivery=event)
        self.assertTrue(s["alerts"][key]["missed"])
        self.assertNotIn("missed", store(self.path, 180)["alerts"]["primary/observer-loss"])

    def test_stall(self):
        for now in range(50, 420, 50):
            self.report(now)
        self.assertEqual(store(self.path, 420)["incident"]["first"], 420)

    def test_failure_and_deadlines(self):
        self.report(1, monitor=False)
        event = dict(key="primary/monitor-exit", status="failed",
                     operation="pilot", incident="test-1")
        self.assertEqual(store(self.path, 2, delivery=event)["incident"]["escalation"], 2)
        r = dict(phase="recovery", measurement="failed", restart=3, cleanup=False)
        self.assertIn("primary/cleanup-failed", self.report(4, **r)["alerts"])
        self.assertIn("primary/deadline-drift", self.report(5, **dict(r, restart=4))["alerts"])
        self.assertIn("backup/recovery-overdue", store(self.path, 1203)["alerts"])
        self.assertIn("primary/deadline-expired", store(self.path, 1923)["alerts"])

    def test_normal(self):
        for now in range(50, 3600, 50):
            self.report(now, segment=now//300, committed=now//300*300)
        r = dict(phase="final", local_health="verified", restart=3599, attended=True, fresh_client=True,
                 measurement="complete", cleanup=True)
        state = self.report(3600, **r)
        self.assertIsNone(state["incident"])
        self.assertEqual(state["outcome"], "complete")
        self.assertIn("primary/restoration-due", state["alerts"])

    def test_drift_and_missing_evidence(self):
        state = self.report(5, identities={})
        self.assertIn("primary/identity-or-time-drift", state["alerts"])
        self.assertEqual(state["heartbeat"], 0)
        state = store(self.path, 10, report={})
        self.assertIn("primary/missing-evidence", state["alerts"])
        self.assertIn("primary/observer-loss", store(self.path, 60)["alerts"])

    def test_observer_loss_after_transport_acceptance(self):
        self.report(1, worker=False)
        state = store(self.path, 91)
        self.assertEqual(state["incident"]["first"], 1)
        self.assertEqual(state["alerts"]["backup/observer-loss"]["receipt_due"], 151)
        state = store(self.path, 182)
        self.assertTrue(state["alerts"]["primary/observer-loss"]["missed"])
        self.assertTrue(state["alerts"]["backup/observer-loss"]["missed"])

    def test_solo(self):
        path = self.path.parent / "solo.db"
        policy = dict(self.policy, staffing="solo", requires_human_recovery=False)
        with self.assertRaises(ValueError):
            store(path, 0, policy)
        policy.update(automatic_safe_state_verified=True, recovery_evidence="test-case")
        with self.assertRaises(ValueError):
            store(path, 0, dict(policy, requires_human_recovery=True))
        store(path, 0, policy)
        state = store(path, 90)
        self.assertTrue(state["incident"]["hold"])
        self.assertFalse(any(key.startswith("backup/") for key in state["alerts"]))
        self.assertTrue(store(path, 181)["alerts"]["primary/observer-loss"]["missed"])

    def test_no_acceptance_without_local_health(self):
        report = dict(phase="final", restart=1, measurement="failed", cleanup=True,
                      fresh_client=True, attended=True)
        for now, extra in [(5, {}), (10, {"local_health": "failed"}),
                           (15, {"local_health": "verified"})]:
            state = self.report(now, **report, **extra)
            self.assertTrue(state["hold"])
            self.assertIsNone(state["final"])
        self.assertIn("primary/local-health-failed", state["alerts"])
