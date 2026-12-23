"""Read one operation's local evidence for a restricted SSH source command."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import time


def record(path):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as file:
        info = os.fstat(file.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                or info.st_mode & 0o022 or info.st_size > 16384):
            raise ValueError("untrusted record")
        return json.loads(file.read(16385))


def unit(name):
    command = ["/bin/systemctl"]
    output = subprocess.check_output(command + ["show", name,
        "--property=InvocationID,ActiveState,Result,ExecMainStatus,ExecMainCode,WorkingDirectory"],
        text=True, timeout=2)
    return dict(line.split("=", 1) for line in output.splitlines())


def clock_budget(clock, start, deadline, now):
    """Bound restart UTC across the entire approved holdover interval."""
    keys = ("monotonic", "valid_until", "earliest", "latest", "reference_error",
            "relative_ppm", "timer_error", "max_error")
    if any(type(clock[k]) not in (float, int) or not math.isfinite(clock[k]) for k in keys):
        raise ValueError("invalid clock measurement")
    anchor, end = clock["monotonic"], clock["valid_until"]
    if (not 0 < anchor <= start <= now <= end or end < deadline
            or not 0 < clock["earliest"] <= clock["latest"]
            or min(clock["reference_error"], clock["relative_ppm"], clock["timer_error"]) <= 0
            or not 0 < clock["max_error"] < 30):
        raise ValueError("unbounded clock interval")
    midpoint = (clock["earliest"] + clock["latest"]) / 2
    error = math.fsum(((clock["latest"] - clock["earliest"]) / 2,
                       clock["reference_error"], clock["timer_error"],
                       (end - anchor) * clock["relative_ppm"] / 1_000_000))
    if error > clock["max_error"]:
        raise ValueError("clock budget exceeded")
    return math.floor(midpoint + (start - anchor) - error)


def recovery(root, host, window, clock, verifier, now):
    cleanup = root / "cleanup"
    start = window["start"]
    if (not 0 < start <= now or window["deadline"] != start + 1920
            or not window["service"] or clock["boot"] != host["boot"]
            or not 0 < clock["monotonic"] <= now
            or not 0 < clock["earliest"] <= clock["latest"]
            or not now <= clock["valid_until"] < math.inf):
        raise ValueError("unbound restart clock")
    restart = clock_budget(clock, start, window["deadline"], now)
    restored = all(record(cleanup / name) == host
                   for name in ("receiver-restored.json", "service-started.json"))
    failed = (cleanup / "verification-failed.json").exists()
    status = "pending"
    if (failed or not restored or verifier["ActiveState"] == "failed"
            or now >= window["deadline"]):
        status = "failed"
    elif (cleanup / "verifier-exit.json").exists():
        result = record(cleanup / "verifier-exit.json")
        invocation = result["verifier"]
        status = "failed"
        if (re.fullmatch("[0-9a-f]{32}", invocation)
                and result["host"] == host and result["window"] == window
                and (result["result"], result["code"], result["status"]) == ("success", "exited", "0")
                and verifier.get("InvocationID") in (None, "", invocation)
                and record(cleanup / "verification.intent") == dict(host=host, verifier=invocation)
                and (cleanup / "local-health.json").exists()):
            health = record(cleanup / "local-health.json")
            if (health["host"] == host and health["window"] == window
                    and health["verifier"] == invocation and health["service"] == window["service"]
                    and start <= health["checked"] <= result["ended"] <= now
                    and result["ended"] < window["deadline"]):
                status = "recorded"
    return dict(phase="recovery", restart=restart, cleanup=restored,
                measurement="complete" if (root / "baseline/completed.json").exists() else "failed",
                local_health=status, service=window["service"])


def sample(root, role, operation, clock_path, *, rehearsal=False):
    ready = record(root / (role + "-ready.json"))
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    worker = role == "worker"
    name = "ntp-receiver-baseline.service" if worker else "ntp-receiver-monitor.service"
    restart = root / "cleanup/restart.json"
    try:
        if rehearsal:
            name = "w023-" + role + ".service"
        props = unit(name)
    except subprocess.CalledProcessError as error:
        if error.returncode != 4 or not worker or not restart.exists():
            raise
        props = {"ActiveState": "inactive", "InvocationID": "", "WorkingDirectory": ""}
    unloaded = (worker and restart.exists() and props["ActiveState"] == "inactive"
                and not props["InvocationID"] and not props["WorkingDirectory"])
    if (ready["operation"] != operation or ready["boot"] != boot
            or not ready["invocation"] or (not unloaded and (
                props["InvocationID"] != ready["invocation"]
                or props["WorkingDirectory"] != str(root)))):
        raise ValueError("unit or operation drift")
    row = dict(ready, role=role, utc=int(time.time()), active=props["ActiveState"] == "active")
    if not worker:
        return row
    if rehearsal:
        # No baseline or recovery paths are accessible to the exercise.
        return dict(row, phase="preparing")
    host = record(root / "host.json")
    if host["boot"] != boot:
        raise ValueError("worker reboot")
    baseline = root / "baseline"
    if (root / "admission.json").exists():
        admitted = record(root / "admission.json")
        if admitted["host"] != host or admitted["unit"] != ready["invocation"]:
            raise ValueError("worker admission changed")
    elif restart.exists() or (baseline / "started.json").exists():
        raise ValueError("missing worker admission")
    clock = record(clock_path)
    if (clock["operation"] != operation or clock["worker"] != ready["invocation"]
            or clock["boot"] != boot):
        raise ValueError("clock belongs to another operation")
    # A late first report must not move the bound. Worker readiness is
    # strictly after launch, so this also covers its entire runtime.
    origin = row.pop("ready_mono")
    now = time.monotonic()
    if type(origin) not in (int, float) or not 0 < origin <= now:
        raise ValueError("invalid worker readiness time")
    clock_budget(clock, now, origin + 56 * 3600 + 360 + 1920, now)
    if restart.exists():
        try:
            verifier = unit("ntp-receiver-verification.service")
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            verifier = {"ActiveState": "unknown"}
        window = record(restart)
        row.update(recovery(root, host, window, clock, verifier, time.monotonic()))
        if row["local_health"] == "recorded":
            service = unit("timeservice.service")
            if service["ActiveState"] != "active" or service["InvocationID"] != window["service"]:
                row["local_health"] = "failed"
    elif (baseline / "started.json").exists():
        if record(baseline / "started.json")["host"] != host:
            raise ValueError("capture identity mismatch")
        receipt = root / "monitor.json"
        monitoring = receipt.exists()
        latest = record(receipt if monitoring else root / "binary-after.ok")
        if (latest["operation"] != operation or latest["target"] != boot
                or latest["phase"] != ("monitor" if monitoring else "binary-after")):
            raise ValueError("receipt identity mismatch")
        progress = baseline / "progress.json"
        committed = record(progress) if progress.exists() else dict(segment=-1, committed=0)
        row.update(phase="capture", receipt=int(latest["utc"]),
                   segment=committed["segment"], committed=committed["committed"])
    else:
        row.update(phase="preparing")
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("role", choices=("worker", "monitor"))
    parser.add_argument("operation")
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    if (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}", args.operation)
            or args.root.resolve() != args.root or args.root.stat().st_uid != os.geteuid()
            or args.root.stat().st_mode & 0o077):
        parser.error("private operation root required")
    anchor = Path("/etc/operation-supervision") / args.operation / "clock.json"
    print(json.dumps(sample(args.root, args.role, args.operation, anchor)))
