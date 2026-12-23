"""One W-021 collection round or restricted timer-host input. No arming or delivery."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import time

from observer import store

LIMIT = 8192


def read_record(stream):
    data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("oversize supervision input")
    record = json.loads(data)
    if not isinstance(record, dict):
        raise ValueError("expected one record")
    return record


def combine(operation, worker, monitor, now):
    """Recheck both authenticated observations on the timer host."""
    identities = {}
    for role, row in (("worker", worker), ("monitor", monitor)):
        if role == "monitor" and row is None:
            continue
        if (not isinstance(row, dict) or row.get("operation") != operation
                or row.get("role") != role or type(row.get("utc")) is not int
                or not 0 <= now - row["utc"] <= 30
                or type(row.get("active")) is not bool):
            raise ValueError("invalid source or observation time")
        for field, key in (("boot", role + "_boot"), ("invocation", role)):
            if not isinstance(row.get(field), str) or not row[field]:
                raise ValueError("missing source identity")
            identities[key] = row[field]
    at = worker["utc"] if monitor is None else min(worker["utc"], monitor["utc"])
    report = dict(operation=operation, identities=identities, utc=at,
                  monitor=None if monitor is None else monitor["active"], phase=worker["phase"])
    if monitor is None:
        report["stage"] = worker.get("stage")
    elif worker.get("stage") or monitor.get("stage"):
        if not worker.get("stage") or worker["stage"] != monitor.get("stage"):
            raise ValueError("different reviewed stages")
        report["stage"] = worker["stage"]
    if worker["phase"] == "preparing":
        if not report.get("stage"):
            raise ValueError("missing stage")
        report["worker"] = worker["active"]
    elif worker["phase"] == "capture":
        report["worker"] = worker["active"]
        for key in ("receipt", "committed", "segment"):
            value = worker[key]
            if type(value) is not int or value < (-1 if key == "segment" else 0):
                raise ValueError("invalid capture evidence")
            report[key] = value
        if max(report["committed"], report["receipt"]) > at:
            raise ValueError("evidence newer than observation pair")
    elif worker["phase"] == "recovery":
        if (type(worker.get("restart")) is not int or not 0 < worker["restart"] <= at
                or worker.get("measurement") not in ("failed", "complete")
                or type(worker.get("cleanup")) is not bool):
            raise ValueError("incomplete recovery evidence")
        report.update(worker=worker["active"], restart=worker["restart"], measurement=worker["measurement"],
                      cleanup=worker["cleanup"])
        if worker.get("local_health") in ("pending", "recorded", "failed"):
            report["local_health"] = worker["local_health"]
        if worker.get("service"):
            report["service"] = worker["service"]
    else:
        raise ValueError("collector cannot submit acceptance")
    return report


def collect(operation):
    collect_with_config(Path("/etc/operation-supervision") / operation / "ssh_config")


def collect_with_config(config):
    """Read both sources and deliver one pair through a reviewed SSH configuration."""
    ssh = ["/usr/bin/ssh", "-T", "-F", str(config), "-oBatchMode=yes",
           "-oStrictHostKeyChecking=yes", "-oUpdateHostKeys=no",
           "-oClearAllForwardings=yes", "-oForwardAgent=no", "-oConnectTimeout=3",
           "-oIdentitiesOnly=yes", "-oIdentityAgent=none", "-oConnectionAttempts=1", "-oControlMaster=no", "-oControlPath=none"]
    records = {}
    for role in ("worker", "monitor"):
        # The forced commands return one bounded JSON object and exit.
        try:
            result = subprocess.run([*ssh, role, "/usr/bin/false"], stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, check=True, timeout=5)
            if len(result.stdout) > LIMIT:
                raise ValueError("oversize source")
            records[role] = json.loads(result.stdout)
            if not isinstance(records[role], dict):
                raise ValueError("invalid source")
        except (subprocess.SubprocessError, OSError, ValueError):
            records[role] = None
            if role == "worker":
                break
    payload = json.dumps(records).encode()
    if len(payload) > LIMIT:
        raise ValueError("oversize observation pair")
    subprocess.run([*ssh, "ingest", "/usr/bin/false"], input=payload, stdout=subprocess.DEVNULL,
                   check=True, timeout=5)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("collect", "ingest", "tick"))
    parser.add_argument("operation")
    args = parser.parse_args()
    op = args.operation
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}", op):
        parser.error("invalid operation")
    if args.mode == "collect":
        collect(op)
        return
    path = Path("/var/lib/operation-supervision") / op / "incident.db"
    if args.mode == "tick":
        store(path, int(time.time()), operation=op, tick=True)
    else:
        pair = read_record(sys.stdin.buffer)
        now = int(time.time())
        if pair == {"worker": None}:
            store(path, now, operation=op, worker_unavailable=True)
            return
        report = combine(op, pair["worker"], pair["monitor"], now)
        store(path, now, operation=op, report=report)


if __name__ == "__main__":
    main()
