"""Offline W-006 timing rehearsal against the sibling Notification checkout."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import test_observer
from observer import store, pending, dispatch_once, dispatch_incidents, grant_id, scheduled_pass, attend, session_uid
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "homelab-notification/supervision"))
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

    def test_operational_alert_grant(self):
        self.check_confirmation(95)

    def test_before_escalation(self):
        self.check_confirmation(70)

    def check_confirmation(self, sent):
        directory = self.path.parent / "pilot"
        directory.mkdir(mode=0o700)
        path = directory / "incident.db"
        target = dict(actor="operator", route="apprise-api", role="primary",
                      host=delivery.HOST, port=443, key="apprise")
        grant = dict(kind="incident-v1", operation="pilot", incident="test-1",
                     start=0, expires=180, events=["observer-loss"], targets={"primary": target})
        approved = delivery.encode(grant)
        policy = dict(self.policy, staffing="solo", automatic_safe_state_verified=True,
                      requires_human_recovery=False, recovery_evidence="offline",
                      solo_login=dict(uid=1001, actor="operator", expires=400),
                      alert_grant=grant_id(approved))
        for invalid in (dict(policy, staffing="paired"),
                        dict(policy, solo_login=dict(policy["solo_login"], uid=0)),
                        dict(policy, solo_login=dict(policy["solo_login"], expires=0))):
            with self.assertRaises(ValueError):
                store(path, 0, invalid)
            self.assertFalse(path.exists())
        store(path, 0, policy)
        for tick in range(1, 62, 10):
            store(path, tick, tick=True)
        with patch("observer.time.time", return_value=sent), patch("delivery.HTTPSConnection") as https:
            https.return_value.getresponse.return_value.status = 200
            for drift in (dict(grant, incident="other"), dict(grant, events=["worker-exit"]),
                          dict(grant, targets={"primary": dict(target, key="changed")})):
                with self.assertRaises(PermissionError):
                    dispatch_incidents(path, path.parent, delivery, delivery.encode(drift))
            https.assert_not_called()
            with patch("observer.STATE_ROOT", self.path.parent), patch.dict(
                    os.environ, CREDENTIALS_DIRECTORY=str(self.path.parent)):
                credential = self.path.parent / "incident"
                credential.write_bytes(delivery.encode(dict(grant, operation="other")))
                with self.assertRaises(PermissionError):
                    scheduled_pass("pilot", delivery)
                with self.assertRaises(ValueError):
                    scheduled_pass("../pilot", delivery)
                https.assert_not_called()
                password = self.path.parent / delivery.ACCOUNT
                password.write_bytes(b"p"*32)
                password.chmod(0o400)
                credential.write_bytes(approved)
                self.assertEqual(scheduled_pass("pilot", delivery), {"primary/observer-loss": "accepted"})
                self.assertEqual(scheduled_pass("pilot", delivery), {})
            https.return_value.request.assert_called_once()
        snapshot = store(path, sent)
        self.assertNotIn("received", snapshot["alerts"]["primary/observer-loss"])
        self.assertEqual((snapshot["last_tick"], snapshot["heartbeat"]), (61, 0))
        with patch("observer.time.time", return_value=180), self.assertRaises(PermissionError):
            dispatch_incidents(path, path.parent, delivery, approved)

        key = "primary/observer-loss"
        challenge = snapshot["previews"][key]["challenge"]
        with patch("observer.STATE_ROOT", self.path.parent), patch("observer.session_uid", return_value=1001) as uid, \
                patch("observer.time.time", return_value=96) as clock:
            for wrong in (("other", challenge), ("test-1", "0"*32)):
                with self.assertRaises((ValueError, PermissionError)):
                    attend("pilot", *wrong)
            uid.return_value = 1002
            with self.assertRaises(PermissionError):
                attend("pilot", "test-1", challenge)
            uid.return_value = 1001
            clock.return_value = 400
            with self.assertRaises(PermissionError):
                attend("pilot", "test-1", challenge)
            clock.return_value = sent + 1
            confirmed = attend("pilot", "test-1", challenge)
            proof = confirmed["alerts"][key]
            self.assertEqual((proof["received"], proof["ack"], proof["login_uid"]), (sent + 1, sent + 1, 1001))
            self.assertEqual(confirmed["incident"]["escalation"], snapshot["incident"]["escalation"])
            self.assertEqual(confirmed["incident"]["ack"], sent + 1 if sent < 90 else None)
            self.assertTrue(confirmed["hold"])
            with self.assertRaises(PermissionError):
                attend("pilot", "test-1", challenge)

    def test_login_requires_matching_audit_and_sudo_identity(self):
        with patch("observer.Path.read_text", return_value="1001") as login, \
                patch.dict(os.environ, SUDO_UID="1001"), patch("observer.os.geteuid", return_value=999), \
                patch("pwd.getpwuid") as account:
            account.return_value.pw_name = "operation-supervision"
            self.assertEqual(session_uid(), 1001)
            for invalid in ("4294967295", "0", "1002"):
                login.return_value = invalid
                with self.assertRaises(PermissionError):
                    session_uid()

    def test_receipt_boundaries(self):
        def receipt(key):
            return dict(key=key, status="received", actor=key.split("/")[0],
                        operation="pilot", incident="test-1")

        for delay in (0, 1):
            with self.subTest(late=delay):
                path = self.path.with_name("limit-" + str(delay))
                store(path, 0, self.policy)
                store(path, 61)
                state = store(path, 96)
                backup = "backup/observer-loss"
                self.assertEqual(state["alerts"][backup]["receipt_due"], 150)
                state = store(path, 150 + delay, delivery=receipt(backup))
                self.assertEqual(bool(state["alerts"][backup].get("missed")), bool(delay))
                solo = path.with_suffix(".solo")
                store(solo, 0, dict(self.policy, staffing="solo", automatic_safe_state_verified=True,
                                    requires_human_recovery=False, recovery_evidence="offline"))
                store(solo, 1, report=dict(operation="pilot", identities=self.policy["identities"],
                                            phase="capture", worker=False, monitor=True,
                                            receipt=1, committed=1, segment=1, utc=1))
                key = "primary/worker-exit"
                store(solo, 61 + delay, delivery=receipt(key))
                self.assertEqual(bool(store(solo, 63)["alerts"][key].get("missed")), bool(delay))
                key = "primary/observer-loss"
                store(solo, 181 + delay, delivery=receipt(key))
                self.assertEqual(bool(store(solo, 183)["alerts"][key].get("missed")), bool(delay))

    def test_independent_consumption(self):
        routes = {"primary": ("operator", "apprise-api"), "backup": ("backup", "mailrise")}
        key = "primary/observer-loss"
        first = pending(self.path, 61, delivery, routes)[key]
        self.assertEqual(first, pending(self.path, 62, delivery, routes)[key])
        target = dict(actor="operator", route="apprise-api", role="primary")
        approved = delivery.encode([first, target])
        with patch("observer.time.time", return_value=63), patch.object(delivery, "send_once") as transport:
            with self.assertRaises(PermissionError):
                dispatch_once(self.path, self.path.parent, delivery, key, target, b"")
            transport.assert_not_called()
            transport.return_value = "unknown"
            dispatch_once(self.path, self.path.parent, delivery, key, target, approved)
            self.assertNotIn(key, pending(self.path, 63, delivery, routes))
            with self.assertRaises(ValueError):
                dispatch_once(self.path, self.path.parent, delivery, key, target, approved)
            transport.assert_called_once()
        state = store(self.path, 64)
        self.assertEqual(state["alerts"][key]["attempt"], "unknown")
        self.assertNotIn("received", state["alerts"][key])

    def test_failed_handoff_escalates_without_replay(self):
        routes = {"primary": ("operator", "apprise-api"), "backup": ("backup", "mailrise")}
        self.report(1, worker=False)
        key = "primary/worker-exit"
        request = pending(self.path, 2, delivery, routes)[key]
        target = dict(actor="operator", route="apprise-api", role="primary")
        with patch("observer.time.time", return_value=3), patch.object(delivery, "send_once", return_value="failed"):
            dispatch_once(self.path, self.path.parent, delivery, key, target, delivery.encode([request, target]))
        previews = pending(self.path, 4, delivery, routes)
        self.assertNotIn(key, previews)
        self.assertIn("backup/worker-exit", previews)

    def test_ack_alone_does_not_prove_receipt(self):
        self.report(1, worker=False)
        self.reply(5, "primary/worker-exit", "ack")
        self.assertIn("backup/worker-exit", store(self.path, 31)["alerts"])

    def test_exit_silence(self):
        self.report(1, worker=False)
        self.assertNotIn("backup/worker-exit", store(self.path, 30)["alerts"])
        state = store(self.path, 31)
        self.assertEqual(state["alerts"]["backup/worker-exit"]["receipt_due"], 91)
        state = self.reply(45, "backup/worker-exit", "received")
        self.assertNotIn("missed", state["alerts"]["primary/worker-exit"])
        self.assertIsNone(state["incident"]["ack"])

    def test_early_exit(self):
        # Offset 1 is 19:26:23 UTC on December 13. Recovery started 14 s later.
        self.report(1, worker=False)
        self.reply(8, "primary/worker-exit", "received")
        recovery = dict(phase="recovery", measurement="failed", restart=15, cleanup=True)
        for now in (15, 65, 111, 161, 211, 261):
            self.report(now, monitor=now < 111, **recovery)
        self.assertIn("primary/monitor-exit", store(self.path, 111+150)["alerts"])
        self.assertEqual(store(self.path, 301)["incident"]["escalation"], 161)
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
        self.reply(4, "primary/worker-exit", "received")
        self.reply(5, "primary/worker-exit", "ack")
        state = self.report(30, phase="final", local_health="verified", measurement="failed", restart=15,
                            cleanup=True, fresh_client=True, attended=True)
        self.assertEqual(state["outcome"], "failed")
        self.assertEqual(state["final"], "recovery-verified")
        self.assertIsNone(store(self.path, 301)["incident"]["escalation"])


if __name__ == "__main__":
    unittest.main()
