import io
import json
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from types import SimpleNamespace
from unittest.mock import patch

from collector import collect, combine, read_record
from observer import attendance_prompt, store


class AttendancePrompt(unittest.TestCase):
    def test_only_answer_is_case_insensitive(self):
        fields = ("Test-Case", "Id", "aB")
        for answer in ("yes", "YES", "Yes", "no", "", "y", "yes "):
            with self.subTest(answer=answer), patch("observer.attend") as attend, patch(
                    "builtins.input", side_effect=(*fields, answer)):
                if answer in ("yes", "YES", "Yes"):
                    self.assertTrue(attendance_prompt())
                    attend.assert_called_once_with(*fields)
                else:
                    self.assertFalse(attendance_prompt())
                    attend.assert_not_called()


class Pilot(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "operation.db"
        self.policy = dict(operation="pilot", incident="test-1", identities={
            "worker_boot": "a", "monitor_boot": "b", "worker": "c", "monitor": "d"},
            end=3600, heartbeat=60, stall=420, receipt_age=90, lead=300,
            window=1920, recovery_page=1200, warning_lead=30, ack=300, fallback=30, backup=60,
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
        self.assertIsNone(store(self.path, 419)["incident"])
        state = store(self.path, 420)
        self.assertEqual(state["alerts"]["primary/capture-stalled"]["event"], 420)
        self.assertTrue(state["hold"])
        resumed = self.report(421, segment=1, committed=421)
        self.assertTrue(resumed["hold"])
        self.assertEqual(resumed["incident"]["first"], 420)

    def test_recovery_first_poll(self):
        for outcome, paired in (("failed", True), ("failed", False), ("complete", True)):
            with self.subTest(outcome=outcome, paired=paired):
                path = self.path.with_name(outcome + str(paired))
                store(path, 1, self.policy)
                store(path, 2, operation="pilot", tick=True)
                worker = dict(operation="pilot", role="worker", utc=22, boot="a", invocation="c",
                              active=False, phase="recovery", measurement=outcome, restart=15,
                              cleanup=True, local_health="pending")
                monitor = dict(operation="pilot", role="monitor", utc=22, boot="b",
                               invocation="d", active=True) if paired else None
                report = combine("pilot", worker, monitor, 22)
                state = store(path, 22, operation="pilot", report=report)
                self.assertEqual(state["recovery"], 15 + 1920)
                self.assertEqual("primary/worker-exit" in state["alerts"], outcome == "failed")
                if outcome == "failed":
                    self.assertEqual(state["outcome"], "failed")
                    self.assertTrue(state["hold"])
                    self.assertIn("primary/measurement-failed", state["alerts"])
                    if paired:
                        self.assertNotIn("backup/worker-exit", store(path, 51)["alerts"])
                        self.assertIn("backup/worker-exit", store(path, 52)["alerts"])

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

    def test_late_final_cannot_bridge_observer_loss(self):
        recovery = dict(restart=5, measurement="failed", cleanup=True)
        self.report(6, phase="recovery", **recovery)
        for now, stamp in ((100, 10), (101, 101)):
            state = self.report(now, utc=stamp, phase="final", local_health="verified",
                                attended=True, fresh_client=True, **recovery)
            self.assertEqual(state["alerts"]["primary/observer-loss"]["event"], 66)
            self.assertTrue(state["hold"])
            self.assertIsNone(state["final"])
            self.assertEqual(state["outcome"], "failed")
        self.assertIn("primary/recovery-overdue", store(self.path, 1205)["alerts"])
        self.assertIn("primary/deadline-expired", store(self.path, 1925)["alerts"])

    def test_collector_and_independent_timer(self):
        worker = dict(operation="pilot", role="worker", utc=19, boot="a", invocation="c",
                      active=True, phase="capture", receipt=10, segment=1, committed=15)
        monitor = dict(operation="pilot", role="monitor", utc=20, boot="b", invocation="d",
                       active=True)
        with patch("collector.subprocess.run") as ssh:
            ssh.side_effect = [SimpleNamespace(stdout=json.dumps(row).encode())
                               for row in (worker, monitor)] + [None]
            collect("pilot")
            self.assertEqual([call.args[0][-2] for call in ssh.call_args_list],
                             ["worker", "monitor", "ingest"])
            pair = read_record(io.BytesIO(ssh.call_args.kwargs["input"]))
        report = combine("pilot", pair["worker"], pair["monitor"], 21)
        with self.assertRaises(ValueError):
            store(self.path, 1, operation="wrong", tick=True)
        store(self.path, 10, operation="pilot", tick=True)
        for invalid in (dict(worker, phase="final"), dict(worker, utc=0),
                        dict(worker, operation="other")):
            with self.assertRaises(ValueError):
                combine("pilot", invalid, monitor, 31)
        with self.assertRaises(ValueError):
            store(self.path, 21, operation="pilot", report=combine(
                "pilot", worker, dict(monitor, boot="unknown"), 21))
        state = store(self.path, 21, operation="pilot", report=report)
        self.assertEqual(state["heartbeat"], 19)
        with self.assertRaises(ValueError):
            store(self.path, 22, operation="pilot", report=report)
        for now in range(30, 81, 10):
            state = store(self.path, now, operation="pilot", tick=True)
        self.assertTrue(state["hold"])
        self.assertEqual(state["alerts"]["primary/observer-loss"]["event"], 79)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT utc, heartbeat, held FROM history "
                                        "WHERE kind='tick' ORDER BY rowid DESC LIMIT 1").fetchone(),
                             (80, 19, 1))

    def test_worker_only_recovery_and_early_warning(self):
        worker = dict(operation="pilot", role="worker", utc=19, boot="a", invocation="c",
                      active=False, phase="recovery", measurement="failed", restart=15,
                      cleanup=False, local_health="failed")
        with patch("collector.subprocess.run") as ssh:
            ssh.side_effect = [SimpleNamespace(stdout=json.dumps(worker).encode()),
                               subprocess.TimeoutExpired("monitor", 5), None]
            collect("pilot")
            pair = read_record(io.BytesIO(ssh.call_args.kwargs["input"]))
        report = combine("pilot", pair["worker"], pair["monitor"], 25)
        store(self.path, 10, operation="pilot", tick=True)
        with self.assertRaises(ValueError):
            store(self.path, 25, operation="pilot", report=dict(report, identities={}))
        state = store(self.path, 25, operation="pilot", report=report)
        self.assertEqual((state["heartbeat"], state["receipt"], state["recovery"]), (0, 0, 1935))
        self.assertTrue(state["hold"])
        for reason in ("monitor-unavailable", "measurement-failed", "cleanup-failed", "local-health-failed"):
            self.assertIn("primary/" + reason, state["alerts"])
        self.assertNotIn("primary/monitor-exit", state["alerts"])
        with self.assertRaises(ValueError):
            store(self.path, 26, operation="pilot", report=report)
        self.assertIn("primary/observer-loss", store(self.path, 60)["alerts"])
        key = "primary/recovery-overdue"
        self.assertNotIn(key, store(self.path, 1184)["alerts"])
        self.assertEqual(store(self.path, 1190)["alerts"][key]["event"], 1185)
        self.assertIn("primary/deadline-expired", store(self.path, 1935)["alerts"])

    def test_worker_gap_and_partial_capture_never_grant_acceptance(self):
        store(self.path, 1, operation="pilot", tick=True)
        s = store(self.path, 2, operation="pilot", worker_unavailable=True)
        self.assertIn("primary/worker-unavailable", s["alerts"])
        self.assertNotIn("primary/worker-exit", s["alerts"])
        worker = dict(operation="pilot", role="worker", utc=3, boot="a", invocation="c",
                      active=False, phase="capture", receipt=3, segment=10, committed=3)
        state = store(self.path, 4, operation="pilot", report=combine("pilot", worker, None, 4))
        self.assertEqual((state["heartbeat"], state["segment"], state["receipt"]), (0, 0, 0))
        self.assertIn("primary/worker-exit", state["alerts"])
        state = self.report(6, phase="final", restart=5, cleanup=True, measurement="complete",
                            attended=True, fresh_client=True, local_health="verified")
        self.assertIsNone(state["final"])
        self.assertTrue(state["hold"])

    def test_candidate_warning_preserves_attended_deadline(self):
        path = self.path.with_name("early.db")
        store(path, 0, dict(self.policy, warning_lead=60))
        report = dict(operation="pilot", identities=self.policy["identities"], phase="recovery",
                      monitor=True, measurement="failed", restart=5, cleanup=True)
        for now in range(5, 1146, 20):
            state = store(path, now, report=dict(report, utc=now))
        key = "primary/recovery-overdue"
        self.assertEqual(state["alerts"][key]["event"], 1145)
        self.assertEqual(state["recovery"], 1925)
        self.assertNotIn("primary/warning-unconfirmed", store(path, 1205)["alerts"])
        self.assertIn("primary/warning-unconfirmed", store(path, 1206)["alerts"])
        self.assertIsNone(store(path, 1925)["final"])

    def test_warning_allowance_required(self):
        for lead in (None, 11, 1200):
            with self.assertRaises(ValueError):
                store(self.path.with_suffix(".invalid"), 0, dict(self.policy, warning_lead=lead))

    def test_late_tick_keeps_original_warning_time(self):
        self.report(10, phase="recovery", restart=5, measurement="complete", cleanup=True)
        state = store(self.path, 1210)
        self.assertEqual(state["alerts"]["primary/recovery-overdue"]["event"], 1175)
        self.assertIn("primary/warning-unconfirmed", state["alerts"])
        self.assertEqual(state["recovery"], 1925)

    def test_collector_cannot_attest_final_health(self):
        worker = dict(operation="pilot", role="worker", utc=20, boot="a", invocation="c",
                      active=False, phase="recovery", measurement="failed", restart=15,
                      cleanup=True, local_health="verified", fresh_client=True, attended=True)
        monitor = dict(operation="pilot", role="monitor", utc=21, boot="b", invocation="d",
                       active=True)
        report = combine("pilot", worker, monitor, 22)
        self.assertFalse({"local_health", "fresh_client", "attended"} & report.keys())
        store(self.path, 10, operation="pilot", tick=True)
        state = store(self.path, 22, operation="pilot", report=report)
        self.assertEqual(state["recovery"], 1935)
        self.assertTrue(state["hold"])
        self.assertIsNone(state["final"])

    def test_timer_gap_survives_fresh_reports(self):
        store(self.path, 1, operation="pilot", tick=True)
        self.report(30)
        self.report(60)
        state = store(self.path, 61, operation="pilot", tick=True)
        self.assertIn("primary/timer-gap", state["alerts"])
        self.assertNotIn("primary/observer-loss", state["alerts"])
        state = self.report(65, phase="final", restart=62, measurement="complete",
                            cleanup=True, attended=True, fresh_client=True, local_health="verified")
        self.assertTrue(state["hold"])
        self.assertIsNone(state["final"])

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
        self.assertTrue(state["hold"])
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
