"""Bounded W-021 native exercise, one separately approved incident per run."""
import argparse
import json
import os
from pathlib import Path
import pwd
import subprocess
import time

import delivery
import observer

CASES = {"TEST-EXIT2": ("J", "monitor-exit"),
         "TEST-STALL2": ("K", "capture-stalled")}


def emit(*args):
    print(int(time.time()), *args, flush=True)


def source(op, role, child, boot, at, committed):
    row = dict(operation=op, role=role, boot=boot, invocation=str(child.pid),
               active=child.poll() is None, utc=at)
    if role == "worker":
        row.update(phase="capture", segment=0, committed=committed, receipt=at)
    return row


def policy(op, boot, children, now):
    incident, reason = CASES[op]
    expires = now + 600
    target = dict(role="primary", actor="Aaron", route="apprise-api",
                  host=delivery.HOST, port=443, key="apprise")
    grant = delivery.encode(dict(kind="incident-v1", operation=op, incident=incident,
                                 start=now, expires=expires, events=[reason], targets={"primary": target}))
    delivery.incident_policy(grant, now)
    ids = {role: str(child.pid) for role, child in children.items()}
    ids.update(worker_boot=boot, monitor_boot=boot)
    settings = dict(operation=op, incident=incident, identities=ids, end=expires+600,
                    heartbeat=60, stall=420, receipt_age=90, lead=300, window=1920,
                    recovery_page=1200, warning_lead=30, ack=300, fallback=30,
                    backup=60, loss_limit=180, exit_limit=180, staffing="solo",
                    automatic_safe_state_verified=True, requires_human_recovery=False,
                    recovery_evidence="Bounded sleep processes and independent stop timer for "+op,
                    solo_login=dict(uid=pwd.getpwnam("ama").pw_uid, actor="Aaron", expires=expires),
                    alert_grant=observer.grant_id(grant))
    return settings, grant


def manager(*args):
    return subprocess.check_output(["/usr/bin/systemctl", *args], text=True, timeout=12).strip()


def run(op):
    if os.geteuid() or os.uname().nodename.split(".")[0] != "j2-svpi3bmf":
        raise PermissionError("wrong execution context")
    os.umask(0o077)
    account = pwd.getpwnam("operation-supervision")
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    private = Path("/etc/operation-supervision") / op
    directory = observer.STATE_ROOT / op
    db = directory / "incident.db"
    timers = [f"operation-{name}@{op}.timer" for name in ("deadline", "dispatch")]
    stop = "w021-stop-" + op
    if manager("list-units", "--all", "--no-legend", "operation-*@*"):
        raise RuntimeError("other supervision instance")
    for root in (directory.parent, private.parent):
        if root.resolve() != root or root.stat().st_uid or root.stat().st_mode & 0o022:
            raise PermissionError("untrusted parent")
    if os.path.lexists(directory) or os.path.lexists(private):
        raise FileExistsError("consumed operation")
    children = {}
    active = False
    grant_path = private / "incident.approved"
    try:
        private.mkdir(mode=0o700)
        directory.mkdir(mode=0o700)
        os.chown(directory, account.pw_uid, account.pw_gid)
        subprocess.run(["systemd-run", "--unit="+stop, "--on-active=565s",
                        "--timer-property=AccuracySec=1s", "/usr/bin/systemctl", "stop", *timers],
                       timeout=12, check=True)
        if manager("is-active", stop+".timer") != "active":
            raise RuntimeError("missing independent stop")
        active = True
        for role in ("worker", "monitor"):
            children[role] = subprocess.Popen(["/usr/bin/sleep", "550"], user=account.pw_uid,
                                              group=account.pw_gid, extra_groups=[])
        now = int(time.time())
        settings, grant = policy(op, boot, children, now)
        with grant_path.open("xb") as out:
            out.write(grant)
        grant_path.chmod(0o400)
        # Only the service account writes test state or opens SQLite.
        def as_service(code, data=""):
            return subprocess.check_output(["runuser", "-u", account.pw_name, "--",
                "/usr/bin/python3", "-EsB", "-c", code, str(db)], input=data, text=True, timeout=6)
        as_service("import observer,sys,time,json;observer.store(sys.argv[1],int(time.time()),json.load(sys.stdin))",
                   json.dumps(settings))
        manager("start", timers[0])
        time.sleep(4)
        def inspect():
            raw = as_service("import sqlite3,sys;print(sqlite3.connect('file:'+sys.argv[1]+'?mode=ro',"
                             "uri=True).execute('select data from state').fetchone()[0])")
            return json.loads(raw)
        if "last_tick" not in inspect():
            raise RuntimeError("deadline timer missing")
        manager("start", timers[1])
        time.sleep(4)
        if manager("show", timers[1][:-5]+"service", "-p", "Result", "--value") != "success":
            raise RuntimeError("dispatch readiness")
        start = time.monotonic()
        committed = int(time.time())
        reason = CASES[op][1]
        exited = None
        last = None
        while time.monotonic()-start < 525:
            if reason.endswith("-exit") and exited is None and time.monotonic()-start >= 10:
                child = children[reason.split("-")[0]]
                before = time.time()
                child.terminate()
                if child.wait(timeout=2) != -15:
                    raise RuntimeError("unexpected exit")
                exited = time.time()
                emit("exit", reason, before, exited)
            at = int(time.time())
            pair = {role: source(op, role, child, boot, at, committed) for role, child in children.items()}
            if sum(not r["active"] for r in pair.values()) != int(exited is not None):
                raise RuntimeError("unexpected child state")
            if last != at:
                subprocess.run(["runuser", "-u", account.pw_name, "--", "/usr/bin/python3",
                                "-EsB", "collector.py", "ingest", op], input=json.dumps(pair),
                               text=True, timeout=6, check=True)
                last = at
            state = inspect()
            if state.get("timer_gap") or state["segment"] != 0 or state["progress"] != committed:
                raise RuntimeError("timing or segment drift")
            alerts = [v for v in state["alerts"].values() if v["severity"] == "critical"]
            if alerts:
                if len(alerts) != 1 or alerts[0]["reason"] != reason:
                    raise RuntimeError("unexpected critical event")
                alert = alerts[0]
                emit(reason, "event", alert["event"], "detected", alert["detected"],
                     "attempt", alert.get("attempt"), "receipt", alert.get("received"),
                     "ack", alert.get("ack"), "escalation", state["incident"]["escalation"])
                if alert.get("attempt") == "failed" or (at-alert["detected"] > 12 and
                                                         alert.get("attempt") != "accepted"):
                    raise RuntimeError("failed or uncertain attempt")
                if (reason == "capture-stalled" and alert["event"] != committed + 420
                        or state["incident"]["escalation"] is not None):
                    raise RuntimeError("late or escalated alert")
                if alert.get("ack"):
                    if (alert["ack"] != alert["received"] or alert["login_uid"] != settings["solo_login"]["uid"]
                            or not state["hold"] or alert["ack"] > (exited or committed+420)+179):
                        raise RuntimeError("unqualified response")
                    emit("confirmed", reason)
                    return
                time.sleep(3)
            else:
                emit("healthy", "fixed-progress", committed, "tick", state["last_tick"])
                time.sleep(10 if reason.endswith("-exit") or at-committed >= 400 else 20)
        raise TimeoutError("test window")
    finally:
        for child in children.values():
            if child.poll() is None:
                child.terminate()
            child.wait(timeout=3)
        if active:
            manager("stop", timers[1], timers[0])
            for _ in range(15):
                if all(manager("show", unit, "-p", "ActiveState", "--value") == "inactive"
                       for timer in timers for unit in (timer, timer[:-5]+"service")):
                    break
                time.sleep(1)
            else:
                raise RuntimeError("unit still active")
            manager("stop", stop+".timer")
            if grant_path.exists():
                if grant_path.read_bytes() != grant:
                    raise RuntimeError("grant drift")
                grant_path.rename(private / "incident.retired")
            emit("inactive", op)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=CASES)
    run(parser.parse_args().case)
