"""Evaluate trusted operation reports. One private database per operation."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def store(path, now, policy=None, **event):
    """Serialize observer, timer and verified notification updates across restarts."""
    path = Path(path)
    if type(now) is not int or now < 0:
        raise ValueError("invalid UTC epoch")
    if policy is not None:
        if (not policy["incident"] or not policy["operation"] or not all(policy["identities"].get(k)
                    for k in ("worker_boot", "monitor_boot", "worker", "monitor"))
                or policy["heartbeat"] + policy["fallback"] + policy["backup"] > policy["loss_limit"]
                or policy["recovery_page"] >= policy["window"]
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
        path.touch(mode=0o600, exist_ok=False)
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True)) as db:
        db.execute("BEGIN IMMEDIATE")
        if policy is not None:
            db.execute("CREATE TABLE state (data TEXT NOT NULL)")
            state = dict(policy=policy, heartbeat=now, progress=now, segment=-1,
                         receipt=now, phase="armed", alerts={}, incident=None,
                         recovery=None, outcome=None, final=None, last=now)
            db.execute("INSERT INTO state VALUES ('')")
        else:
            state = json.loads(db.execute("SELECT data FROM state").fetchone()[0])
        if now < state["last"]:
            raise ValueError("scheduler clock regressed")
        state["last"] = now
        evaluate(state, now, **event)
        db.execute("UPDATE state SET data=?", (json.dumps(state),))
        db.commit()
        return state


def evaluate(s, now, report=None, delivery=None):
    p = s["policy"]
    if s["final"] and report is not None:
        raise ValueError("already finalized")
    if s["recovery"] and not s["final"] and now >= s["recovery"]:
        s["hold"] = True
    if report is not None and delivery is not None:
        raise ValueError("one input at a time")

    def alert(reason, at, critical=True):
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

    # Check the previous lease before accepting a late heartbeat.
    expiry = s["heartbeat"] + p["heartbeat"]
    if not s["final"] and (now > expiry or (now == expiry and report is None)):
        alert("observer-loss", s["heartbeat"] + p["heartbeat"])
    if s["phase"] == "capture" and now >= s["progress"] + p["stall"]:
        alert("capture-stalled", s["progress"] + p["stall"])
    if not s["recovery"] and now >= p["end"] - p["lead"]:
        alert("restoration-due", p["end"] - p["lead"], False)

    if s["phase"] == "capture" and now > s["receipt"] + p["receipt_age"]:
        alert("receipt-expired", s["receipt"] + p["receipt_age"])
    if report is not None:
        r = report
        required = {"utc", "operation", "identities", "phase", "monitor"}
        if r.get("phase") == "capture":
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
        elif r["phase"] not in ("capture", "recovery", "final"):
            alert("invalid-phase", now)
        else:
            if at < expiry <= now:
                alert("observer-loss", expiry)
            s["heartbeat"] = at
            alert("utc-day-" + str(at // 86400), at, False)
            if r["phase"] == "capture" and s["phase"] in ("armed", "capture"):
                if s["phase"] == "armed":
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
                start = r["restart"]
                if type(start) is not int or not 0 < start <= at:
                    alert("restart-unverified", at)
                elif s["recovery"] and start + p["window"] != s["recovery"]:
                    alert("deadline-drift", at)
                else:
                    s["recovery"] = start + p["window"]
                    if now >= start + p["recovery_page"] and not s["final"]:
                        alert("recovery-overdue", start + p["recovery_page"])
                    if r["measurement"] != "complete":
                        s["outcome"] = "failed"
                        alert("measurement-failed", at)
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
        due = s["recovery"] - p["window"] + p["recovery_page"]
        if now >= due:
            alert("recovery-overdue", due)
        if now >= s["recovery"]:
            s["hold"] = True
            alert("deadline-expired", s["recovery"])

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
            immediate = "failed" in a or a["reason"] in ("recovery-overdue", "deadline-expired")
            fallback = a["reason"] == "observer-loss" and "received" not in a
            triggers = []
            if immediate:
                triggers.append(a["event"] if a["reason"] in ("recovery-overdue", "deadline-expired") else a["failed"])
            if fallback or (a["reason"] == "observer-loss" and
                            a.get("received", 0) > a["event"] + p["fallback"]):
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
                                              ("failed", "received", "ack", "actor", "missed")}, "role":"backup",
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
    import time

    parser = argparse.ArgumentParser(description="Evaluate a previously armed operation once")
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    snapshot = store(args.database, int(time.time()))
    print(json.dumps(snapshot["alerts"], sort_keys=True))
