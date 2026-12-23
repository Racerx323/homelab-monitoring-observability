"""Evaluate trusted operation reports. One private database per operation."""
import json
import hashlib
import os
import re
import stat
import sqlite3
import time
from contextlib import closing
from pathlib import Path


def store(path, now, policy=None, *, operation=None, tick=False, handoff=None, **event):
    """Serialize observer, timer and verified notification updates across restarts."""
    path = Path(path)
    if type(now) is not int or now < 0:
        raise ValueError("invalid UTC epoch")
    if policy is not None:
        if (not policy["incident"] or not policy["operation"] or not all(policy["identities"].get(k)
                    for k in ("worker_boot", "monitor_boot", "worker", "monitor"))
                or policy["heartbeat"] + policy["fallback"] + policy["backup"] > policy["loss_limit"]
                or type(policy.get("warning_lead")) is not int
                or not 11 < policy["warning_lead"] < policy["recovery_page"] <= 1200
                or policy["window"] != 1920
                or policy["end"] <= now or any(type(policy[k]) is not int or policy[k] <= 0
                for k in ("heartbeat", "stall", "receipt_age", "lead", "window", "recovery_page",
                          "ack", "fallback", "backup", "loss_limit", "exit_limit"))):
            raise ValueError("incomplete timing or identity policy")
        if policy.get("staffing", "paired") not in ("solo", "paired"):
            raise ValueError("unknown staffing")
        if policy.get("staffing") == "solo" and (
                policy.get("automatic_safe_state_verified") is not True
                or policy.get("requires_human_recovery") is not False
                or not str(policy.get("recovery_evidence") or "").strip()):
            raise ValueError("independent recovery proof required")
        if "solo_login" in policy:
            binding = policy["solo_login"]
            if (policy.get("staffing") != "solo" or not isinstance(binding, dict)
                    or set(binding) != {"uid", "actor", "expires"}
                    or type(binding["uid"]) is not int or not 0 < binding["uid"] < 4294967295
                    or not isinstance(binding["actor"], str)
                    or not re.fullmatch(r"[A-Za-z0-9_.-]{1,96}", binding["actor"])
                    or type(binding["expires"]) is not int or binding["expires"] <= now):
                raise ValueError("invalid solo login binding")
        path.touch(mode=0o600, exist_ok=False)
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True)) as db:
        db.execute("BEGIN IMMEDIATE")
        if policy is not None:
            db.execute("CREATE TABLE state (data TEXT NOT NULL)")
            db.execute("CREATE TABLE history (utc INTEGER, kind TEXT, heartbeat INTEGER, "
                       "phase TEXT, deadline INTEGER, held INTEGER)")
            state = dict(policy=policy, heartbeat=now, progress=now, segment=-1,
                         receipt=now, armed=now, phase="armed", alerts={}, incident=None,
                         recovery=None, outcome=None, final=None, last=now)
            db.execute("INSERT INTO state VALUES ('')")
        else:
            state = json.loads(db.execute("SELECT data FROM state").fetchone()[0])
        if operation is not None:
            if state["policy"]["operation"] != operation:
                raise ValueError("wrong operation database")
            if not tick and not event.get("worker_unavailable"):
                if "last_tick" not in state:
                    raise ValueError("independent timer has not started")
                report = event["report"]
                partial = report.get("monitor") is None
                expected = state["policy"]["identities"]
                if partial:
                    expected = {k: expected[k] for k in ("worker", "worker_boot")}
                if (report["identities"] != expected
                        or report["utc"] <= state.get("partial_utc", -1)
                        or report.get("stage") != state["policy"].get("stage")
                        or report["phase"] == "preparing" and state["phase"] not in ("armed", "preparing")
                        or report["utc"] <= state["heartbeat"]
                        or state["phase"] == "recovery" and report["phase"] == "capture"):
                    raise ValueError("unexpected identity, replay or phase regression")
        if "attendance" in event:
            now = int(time.time())  # Include any wait for the database lock.
        if now < state["last"]:
            raise ValueError("scheduler clock regressed")
        state["last"] = now
        if tick or "last_tick" in state:
            last_tick = state.get("last_tick", state["armed"])
            if not state["final"] and now - last_tick >= state["policy"]["heartbeat"]:
                state.setdefault("timer_gap", last_tick + state["policy"]["heartbeat"])
            if tick:
                state["last_tick"] = now
        evaluate(state, now, **event)
        if handoff is not None:
            handoff(state)
        if state["phase"] == "preparing" and "report" in event and "partial_utc" not in state:
            # A tick during transport cannot attest a prior observation.
            # Retain the last actual timer event at or before that observation.
            row = db.execute("SELECT utc FROM history WHERE kind='tick' AND utc<=? "
                             "ORDER BY rowid DESC LIMIT 1", (state["heartbeat"],)).fetchone()
            state["observed_tick"] = row[0] if row else None
        db.execute("UPDATE state SET data=?", (json.dumps(state),))
        kind = ("arm" if policy is not None else "tick" if tick else
                "worker-gap" if event.get("worker_unavailable") else
                "partial" if "report" in event and event["report"].get("monitor", True) is None else
                "handoff" if handoff is not None else
                "report" if "report" in event else "delivery" if "delivery" in event or "attendance" in event else "evaluation")
        db.execute("INSERT INTO history VALUES (?,?,?,?,?,?)",
                   (now, kind, state["heartbeat"], state["phase"], state["recovery"],
                    bool(state.get("hold") or (state["incident"] or {}).get("hold"))))
        db.commit()
        return state


def grant_id(approved):
    """Private integrity binding for a separately reviewed authorization."""
    return hashlib.sha256(approved).hexdigest()


def check_grant(state, grant, approved):
    policy = state["policy"]
    roles = {"primary"} if policy.get("staffing") == "solo" else {"primary", "backup"}
    if (state["final"] or set(grant["targets"]) != roles
            or any(policy[k] != grant[k] for k in ("operation", "incident"))
            or ("solo_login" in policy and
                policy["solo_login"]["actor"] != grant["targets"]["primary"]["actor"])
            or policy.get("alert_grant") != grant_id(approved)):
        raise PermissionError("incident grant does not match armed operation")


def pending(path, now, adapter, routes, *, approved=None):
    """Prepare stable private previews independently of the collector. Never send."""
    previews = {}

    def prepare(state):
        grant = None
        if approved is not None:
            grant = adapter.incident_policy(approved, now)
            check_grant(state, grant, approved)
        for key, alert in state["alerts"].items():
            if grant is not None and (alert["severity"] != "critical" or alert["reason"] not in grant["events"]):
                continue
            if any(k in alert for k in ("attempt", "received", "ack", "failed")):
                continue
            actor, route = routes[alert["role"]]
            request = adapter.prepare(alert, actor, route)
            saved = state.setdefault("previews", {})
            previous = saved.get(key)
            if previous and all(previous[k] == request[k] for k in ("actor", "route", "message")):
                request = previous
            saved[key] = request
            previews[key] = request

    store(path, now, handoff=prepare)
    return previews


STATE_ROOT = Path("/var/lib/operation-supervision")


def incident_database(operation):
    """Use only the fixed instance and its private state."""
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}", operation):
        raise ValueError("invalid operation")
    directory = STATE_ROOT / operation
    database = directory / "incident.db"
    for path, expected in ((directory, stat.S_ISDIR), (database, stat.S_ISREG)):
        info = path.lstat()
        if not expected(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
            raise PermissionError("unsafe dispatch state")
    return database


def session_uid():
    """Require a personal Linux login through the dedicated sudo command."""
    import pwd
    uid = int(Path("/proc/self/loginuid").read_text().strip())
    if (not 0 < uid < 4294967295 or str(uid) != os.environ.get("SUDO_UID")
            or uid == os.geteuid() or pwd.getpwuid(os.geteuid()).pw_name != "operation-supervision"):
        raise PermissionError("unverified login")
    return uid


def attendance_prompt():
    operation = input("Operation (exact case): ")
    incident = input("Incident (exact case): ")
    challenge = input("Alert challenge: ")
    answer = input("Received and attending this incident? [yes/no] ")
    if not answer.isascii() or answer.lower() != "yes":
        return False
    attend(operation, incident, challenge)
    return True


def attend(operation, incident, challenge):
    """Record one authenticated solo confirmation in the timer transaction."""
    database = incident_database(operation)
    uid = session_uid()
    if not re.fullmatch("[0-9a-f]{32}", challenge):
        raise ValueError("invalid attempt")
    return store(database, int(time.time()), attendance=(operation, incident, challenge, uid))


def confirm_attendance(state, now, attendance):
    operation, incident, challenge, uid = attendance
    policy = state["policy"]
    binding = policy.get("solo_login")
    if (policy.get("staffing") != "solo" or not binding or state["final"] or not state["incident"]
            or policy["operation"] != operation or policy["incident"] != incident
            or type(binding["uid"]) is not int or binding["uid"] != uid
            or type(binding["expires"]) is not int or now >= binding["expires"]):
        raise PermissionError("inactive or unassigned session")
    matches = [(key, req) for key, req in state.get("previews", {}).items()
               if req["challenge"] == challenge]
    if len(matches) != 1:
        raise ValueError("unknown or ambiguous attempt")
    key, req = matches[0]
    alert = state["alerts"][key]
    message = req["message"]
    if (alert.get("attempt") != "accepted" or "failed" in alert or "ack" in alert
            or alert["severity"] != "critical" or alert["role"] != "primary"
            or key != "primary/" + message["reason"] or message["operation"] != operation
            or message["incident"] != incident or any(alert.get(k) != v for k, v in message.items())
            or req["actor"] != binding["actor"] or alert.get("actor", req["actor"]) != req["actor"]):
        raise PermissionError("invalid or consumed confirmation")
    alert.setdefault("received", now)
    alert.update(ack=now, actor=req["actor"], login_uid=uid, challenge=challenge)


def scheduled_pass(operation, adapter):
    """Use only the systemd instance, its protected credential and existing private state."""
    database = incident_database(operation)
    directory = database.parent
    credential = Path(os.environ["CREDENTIALS_DIRECTORY"]) / "incident"
    approved = credential.read_bytes()
    if adapter.incident_policy(approved, time.time())["operation"] != operation:
        raise PermissionError("wrong dispatch instance")
    return dispatch_incidents(database, directory, adapter, approved)


def dispatch_incidents(path, directory, adapter, approved):
    """One independent pass over eligible alerts. No discovery, scheduling or retries."""
    now = int(time.time())
    grant = adapter.incident_policy(approved, now)
    routes = {role: (dest["actor"], dest["route"]) for role, dest in grant["targets"].items()}
    previews = pending(path, now, adapter, routes, approved=approved)
    results = {}
    for key, request in previews.items():
        message = request["message"]
        target = grant["targets"][message["role"]]
        results[key] = dispatch_once(path, directory, adapter, key, target, approved, incident=True)
    return results


def dispatch_once(path, directory, adapter, key, target, approved, *, incident=False):
    """Claim before external I/O. An interrupted attempt stays unknown."""
    def claim(state):
        alert = state["alerts"][key]
        request = state.get("previews", {}).get(key)
        if not request or any(k in alert for k in ("attempt", "received", "ack", "failed")):
            raise ValueError("no pending preview")
        current = adapter.prepare(alert, target["actor"], target["route"])
        current["challenge"] = request["challenge"]
        if request != current or target["role"] != alert["role"]:
            raise PermissionError("stale notification")
        if incident:
            check_grant(state, adapter.incident_policy(approved, state["last"]), approved)
            adapter.check_incident(request, target, approved, state["last"])
        elif approved != adapter.encode([request, target]):
            raise PermissionError("unapproved notification")
        alert["attempt"] = "unknown"

    state = store(path, int(time.time()), handoff=claim)
    request = state["previews"][key]
    status = adapter.send_once(directory, request, target, approved=approved, incident=incident)

    def finish(snapshot):
        snapshot["alerts"][key]["attempt"] = status

    event = {}
    if status == "failed":
        event["delivery"] = dict(key=key, status=status, operation=request["message"]["operation"],
                                 incident=request["message"]["incident"])
    store(path, int(time.time()), handoff=finish, **event)
    return status


def admission(state, now):
    """Export only from a trusted, freshly read timer-host transaction."""
    p = state["policy"]
    if (state["phase"] != "preparing" or not p.get("stage") or state["incident"]
            or state.get("hold") or not state["armed"] <= state["last_tick"] <= now
            or not 0 <= now - state["last_tick"] <= 30
            or type(state.get("observed_tick")) is not int
            or not now - 30 <= state["observed_tick"] <= state["heartbeat"] <= now
            or now >= p["end"]):
        raise ValueError("independent supervision is not ready")
    return dict(operation=p["operation"], incident=p["incident"], stage=p["stage"],
                identities=p["identities"], phase="preparing", tick=state["observed_tick"],
                observed=state["heartbeat"])


def issue_admission(path, approved, reserve):
    """Consume one local export from the timer owner. Never contact a target."""
    receipt_utc = approved["receipt_utc"]
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=rw", uri=True)) as db:
        db.execute("BEGIN IMMEDIATE")
        state = json.loads(db.execute("SELECT data FROM state").fetchone()[0])
        now = time.time()
        if (type(receipt_utc) not in (int, float) or type(reserve) not in (int, float)
                or not 0 < reserve < 45 or not 0 <= now - receipt_utc < 45 - reserve):
            raise ValueError("insufficient original receipt lifetime")
        if (state["policy"] != approved or state["last"] > now
                or state["armed"] < int(receipt_utc) or "issued" in state):
            raise ValueError("wrong, stale or consumed admission")
        decision = admission(state, now)
        skew = approved["transfer_clock_error"]
        if type(skew) not in (float, int) or not 0 < skew < reserve:
            raise ValueError("missing cross-host clock margin")
        expires = min(receipt_utc + 45, decision["tick"] + 30, approved["end"])
        if now + reserve >= expires:
            raise ValueError("insufficient time for protected publication")
        decision.update(receipt_utc=receipt_utc,
                        expires=expires - skew)
        publication(decision)
        now = int(now)
        state["issued"] = dict(utc=now, receipt=receipt_utc, decision=decision)
        state["last"] = now
        db.execute("UPDATE state SET data=?", (json.dumps(state),))
        db.execute("INSERT INTO history VALUES (?,?,?,?,?,?)",
                   (now, "issue", state["heartbeat"], state["phase"], state["recovery"], 0))
        db.commit()
        return decision


def publication(decision):
    """Return one canonical payload and expected private receiver acknowledgement."""
    data = json.dumps(decision, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    if len(data) > 4096:
        raise ValueError("oversize admission decision")
    return data, dict(operation=decision["operation"], incident=decision["incident"],
                      decision=hashlib.sha256(data).hexdigest())


def evaluate(s, now, report=None, delivery=None, worker_unavailable=False, attendance=None):
    p = s["policy"]
    if s["final"] and report is not None:
        raise ValueError("already finalized")
    if s["recovery"] and not s["final"] and now >= s["recovery"]:
        s["hold"] = True
    if report is not None and delivery is not None:
        raise ValueError("one input at a time")

    def alert(reason, at, critical=True):
        if reason in ("observer-loss", "worker-exit", "monitor-exit", "capture-stalled"):
            s["hold"] = True
        if critical:
            if s["incident"] is None:
                s["incident"] = dict(first=at, ack=None, escalation=None)
            incident = s["incident"]
            incident["first"] = min(at, incident["first"])
        key = "primary/" + reason
        if key not in s["alerts"]:
            s["alerts"][key] = dict(operation=p["operation"], incident=p["incident"],
                event=at, detected=now, phase=s["phase"], progress=s["progress"],
                reason=reason, severity="critical" if critical else "info",
                action="attend" if critical else "review", role="primary",
                deadline=s["recovery"] or p["end"])

    def recovery_failure(row, observed):
        # Cleanup can start and finish between two polls. Preserve a failed
        # worker's exit even when the first observation is during recovery.
        s["outcome"] = "failed"
        if row.get("worker") is False:
            alert("worker-exit", observed)
        alert("measurement-failed", observed)

    if worker_unavailable and not s["final"]:
        s["hold"] = True
        s.setdefault("worker_gap", now)
        alert("worker-unavailable", now)
    if "timer_gap" in s:
        s["hold"] = True
        alert("timer-gap", s["timer_gap"])

    # Check the previous lease before accepting a late heartbeat.
    expiry = s["heartbeat"] + p["heartbeat"]
    if not s["final"] and (now > expiry or (now == expiry and
            (report is None or report.get("monitor") is None))):
        alert("observer-loss", s["heartbeat"] + p["heartbeat"])
    if s["phase"] == "capture" and now >= s["progress"] + p["stall"]:
        alert("capture-stalled", s["progress"] + p["stall"])
    if not s["recovery"] and now >= p["end"] - p["lead"]:
        alert("restoration-due", p["end"] - p["lead"], False)

    if s["phase"] == "capture" and now > s["receipt"] + p["receipt_age"]:
        alert("receipt-expired", s["receipt"] + p["receipt_age"])

    def warn():
        if s["recovery"] and not s["final"]:
            limit = s["recovery"] - p["window"] + p["recovery_page"]
            due = limit - p["warning_lead"]
            if now >= due:
                alert("recovery-overdue", due)
                receipts = [s["alerts"].get(role + "/recovery-overdue", {}).get("received", limit + 1)
                            for role in ("primary", "backup")]
                if now > limit and min(receipts) > limit:
                    s["hold"] = True
                    alert("warning-unconfirmed", limit)

    warn()
    if report is not None and "monitor" in report and report["monitor"] is None:
        # Partial observations are negative evidence only. Never renew a lease.
        r = report
        at = r["utc"]
        if (s["phase"] == "recovery" and r["phase"] != "recovery"
                or r["operation"] != p["operation"] or r.get("stage") != p.get("stage")
                or r["identities"] != {k: p["identities"][k] for k in ("worker", "worker_boot")}
                or type(at) is not int or not 0 <= now - at <= 30
                or at <= max(s["heartbeat"], s.get("partial_utc", -1))
                or r["phase"] not in ("preparing", "capture", "recovery")):
            raise ValueError("untrusted worker evidence")
        s["partial_utc"] = at
        s["hold"] = True
        if r["phase"] == "recovery":
            start = r["restart"]
            if type(start) is not int or not 0 < start <= at:
                raise ValueError("unbound restart")
            if s["recovery"] and start + p["window"] != s["recovery"]:
                alert("deadline-drift", at)
            else:
                s["recovery"] = start + p["window"]
                s["phase"] = "recovery"
            if r["measurement"] == "failed":
                recovery_failure(r, at)
            if r["cleanup"] is False:
                alert("cleanup-failed", at)
            if r.get("local_health") == "failed":
                alert("local-health-failed", at)
        else:
            if r["worker"] is False:
                s["outcome"] = "failed"
                alert("worker-exit", at)
            if r["phase"] == "capture" and now > r["receipt"] + p["receipt_age"]:
                alert("receipt-expired", r["receipt"] + p["receipt_age"])
        alert("monitor-unavailable", at)
        report = None

    if report is not None:
        r = report
        required = {"utc", "operation", "identities", "phase", "monitor"}
        if r.get("phase") == "preparing":
            required.update(("worker", "stage"))
        elif r.get("phase") == "capture":
            required.update(("worker", "receipt", "segment", "committed"))
        else:
            required.update(("restart", "measurement", "cleanup"))
            if r.get("phase") == "final":
                required.update(("attended", "fresh_client"))
        if not required.issubset(r):
            alert("missing-evidence", now)
            r = dict(utc=None)
        at = r["utc"]
        if (type(at) is not int or not s["heartbeat"] <= at <= now
                or r["operation"] != p["operation"] or r["identities"] != p["identities"]):
            alert("identity-or-time-drift", now)
        elif r["phase"] not in ("preparing", "capture", "recovery", "final"):
            alert("invalid-phase", now)
        else:
            if at < expiry <= now:
                alert("observer-loss", expiry)
            s["heartbeat"] = at
            alert("utc-day-" + str(at // 86400), at, False)
            if r["phase"] == "preparing" and s["phase"] in ("armed", "preparing"):
                s["phase"] = "preparing"
                for role in ("worker", "monitor"):
                    if r[role] is not True:
                        alert(role + "-exit", at)
                        s.update(hold=True, outcome="failed")
            elif r["phase"] == "capture" and s["phase"] in ("armed", "preparing", "capture"):
                if s["phase"] in ("armed", "preparing"):
                    if r["segment"] == -1:
                        s["progress"] = at
                    alert("started", at, False)
                s["phase"] = "capture"
                for unit in ("worker", "monitor"):
                    if r[unit] is not True:
                        alert(unit + "-exit", at)
                        s["outcome"] = "failed"
                if (type(r["receipt"]) is not int or not s["receipt"] <= r["receipt"] <= at
                        or at - r["receipt"] > p["receipt_age"]):
                    alert("receipt-invalid", at)
                elif type(r["segment"]) is not int or r["segment"] < s["segment"]:
                    alert("segment-regression", at)
                else:
                    s["receipt"] = r["receipt"]
                    if r["segment"] > s["segment"]:
                        if type(r["committed"]) is int and s["progress"] <= r["committed"] <= at:
                            s.update(segment=r["segment"], progress=r["committed"])
                        else:
                            alert("progress-invalid", at)
            elif r["phase"] in ("recovery", "final"):
                s["phase"] = "recovery"
                s["hold"] = True
                if r["monitor"] is not True:
                    alert("monitor-exit", at)
                if r.get("service"):
                    if s.setdefault("service", r["service"]) != r["service"]:
                        alert("local-health-failed", at)
                    s["verifier"] = r.get("local_health", "pending")
                start = r["restart"]
                if type(start) is not int or not 0 < start <= at:
                    alert("restart-unverified", at)
                elif s["recovery"] and start + p["window"] != s["recovery"]:
                    alert("deadline-drift", at)
                else:
                    s["recovery"] = start + p["window"]
                    warn()
                    if r["measurement"] != "complete":
                        recovery_failure(r, at)
                    if r["cleanup"] is not True:
                        alert("cleanup-failed", at)
                    else:
                        alert("cleanup-complete", at, False)
                        if r.get("local_health") == "failed":
                            alert("local-health-failed", at)
                        if r["phase"] == "final":
                            if (r["attended"] is True and r["fresh_client"] is True
                                    and r.get("local_health") == "verified"
                                    and now < s["recovery"]
                                    and "partial_utc" not in s and "worker_gap" not in s
                                    and "timer_gap" not in s
                                    and "primary/observer-loss" not in s["alerts"]
                                    and "primary/local-health-failed" not in s["alerts"]
                                    and "primary/cleanup-failed" not in s["alerts"]):
                                s["hold"] = False
                                s["final"] = "recovery-verified"
                                s["outcome"] = s["outcome"] or "complete"
                                alert("final-" + s["outcome"], at, False)
                            else:
                                alert("acceptance-missing", at)
            else:
                alert("phase-regression", at)
    if now >= p["end"] and not s["recovery"]:
        alert("restoration-unconfirmed", p["end"])
    if s["recovery"] and not s["final"]:
        warn()
        if now >= s["recovery"]:
            s["hold"] = True
            alert("deadline-expired", s["recovery"])

    if attendance is not None:
        confirm_attendance(s, now, attendance)

    if delivery:
        # Only the authenticated Notification adapter may supply these records.
        a = s["alerts"][delivery["key"]]
        if delivery["key"] != a["role"] + "/" + a["reason"]:
            raise ValueError("wrong route")
        if delivery["operation"] != p["operation"] or delivery["incident"] != p["incident"]:
            raise ValueError("wrong operation or incident")
        if delivery["status"] in ("failed", "received", "ack"):
            a.setdefault(delivery["status"], now)
            if delivery["status"] in ("ack", "received"):
                a.setdefault("actor", delivery["actor"])
        else:
            raise ValueError("invalid delivery status")

    incident = s["incident"]
    if incident:
        due = incident["first"] + p["ack"]
        for key, a in list(s["alerts"].items()):
            if a["role"] != "primary" or a["severity"] != "critical":
                continue
            if "ack" in a and a["ack"] < due and incident["ack"] is None and incident["escalation"] is None:
                incident["ack"] = a["ack"]
            urgent = a["reason"] in ("recovery-overdue", "deadline-expired", "monitor-unavailable", "worker-unavailable")
            immediate = "failed" in a or urgent
            receipt_required = a["reason"] in ("observer-loss", "worker-exit", "monitor-exit")
            triggers = []
            if immediate:
                triggers.append(a["event"] if urgent else a["failed"])
            if receipt_required and (
                    "received" not in a or a["received"] > a["event"] + p["fallback"]):
                triggers.append(a["event"] + p["fallback"])
            if incident["ack"] is None:
                triggers.append(max(due, a["event"]))
            if triggers and now >= min(triggers):
                if incident["escalation"] is None:
                    incident["escalation"] = now
                if p.get("staffing") == "solo":
                    incident["hold"] = True
                    a.setdefault("escalated", now)
                    continue
                backup = "backup/" + a["reason"]
                if backup not in s["alerts"]:
                    s["alerts"][backup] = {**{k:v for k,v in a.items() if k not in
                                              ("failed", "received", "ack", "actor", "missed", "attempt")}, "role":"backup",
                                           "escalated":now, "receipt_due":min(triggers)+p["backup"]}

    # Preserve missed limits even when proof arrives later.
    for key, item in s["alerts"].items():
        if item["role"] == "backup":
            if now > item["receipt_due"] and item.get("received", now + 1) > item["receipt_due"]:
                item["missed"] = True
        elif item["reason"] in ("observer-loss", "worker-exit", "monitor-exit"):
            loss = item["reason"] == "observer-loss"
            limit = p["loss_limit"] - p["heartbeat"] if loss else p["exit_limit"]
            deadline = item["event"] + limit
            backup = s["alerts"].get("backup/" + item["reason"], {})
            if now > deadline and min(item.get("received", now+1),
                                       backup.get("received", now+1)) > deadline:
                item["missed"] = True


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Evaluate a previously armed operation once")
    parser.add_argument("database", type=Path, nargs="?")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview-routes", type=Path, help="private role to actor and route map")
    mode.add_argument("--dispatch", metavar="OP", help="one authorized systemd dispatch pass")
    mode.add_argument("--attend", action="store_true", help="confirm receipt and attendance for a solo alert")
    args = parser.parse_args()
    if args.attend:
        if args.database is not None:
            parser.error("attendance requires a fixed instance database")
        try:
            if not attendance_prompt():
                parser.exit(1, "No confirmation recorded.\n")
        except Exception:
            parser.exit(1, "Attendance unconfirmed. Reconcile private state.\n")
        print("Attendance recorded. Existing holds and deadlines still apply.")
    elif args.dispatch is not None:
        if args.database is not None:
            parser.error("dispatch requires a fixed instance database")
        import delivery
        try:
            results = scheduled_pass(args.dispatch, delivery)
        except Exception:
            parser.exit(1, "dispatch stopped; reconcile private state and authority\n")
        if any(value != "accepted" for value in results.values()):
            parser.exit(1, "unconfirmed transport; reconcile private state\n")
    else:
        if args.database is None:
            parser.error("database required")
        if args.preview_routes:
            import delivery
            routes = json.loads(args.preview_routes.read_text())
            output = pending(args.database, int(time.time()), delivery, routes)
        else:
            output = store(args.database, int(time.time()))["alerts"]
        print(json.dumps(output, sort_keys=True))
