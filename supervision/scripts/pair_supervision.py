"""Monitoring credential pairing. Use only after both edge admissions."""
import os
import re
import secrets
import stat

ACCOUNT = b"monitoring-supervision"
KUMA = b"kuma-weekly"


def require(value):
    if not value:
        raise PermissionError("supervision pairing stopped")


def metadata(path, mode, gid, directory=False):
    st = path.lstat()
    require(st.st_uid == os.geteuid() and st.st_gid == gid and stat.S_IMODE(st.st_mode) == mode)
    require(stat.S_ISDIR(st.st_mode) if directory else stat.S_ISREG(st.st_mode) and st.st_nlink == 1)
    require(not {"system.posix_acl_access", "system.posix_acl_default"} & set(os.listxattr(path)))


def validate(line, account=ACCOUNT):
    require(account in (ACCOUNT, KUMA))
    require(re.fullmatch(account + rb" \$2b\$12\$[./A-Za-z0-9]{53}\n", line))


def sender_stage(etc, account=ACCOUNT):
    import bcrypt
    gid = os.getegid()
    parent = etc.lstat()
    require(stat.S_ISDIR(parent.st_mode) and parent.st_uid == os.geteuid()
            and not parent.st_mode & 0o022 and "system.posix_acl_default" not in os.listxattr(etc))
    require(account in (ACCOUNT, KUMA))
    password = secrets.token_urlsafe(36).encode("ascii")
    private = etc / "operation-supervision"
    if account == KUMA:
        metadata(private, 0o700, gid, True)
        peer = private / "apprise-password"
        metadata(peer, 0o400, gid)
        existing = peer.read_bytes()
        require(re.fullmatch(rb"[!-~]{24,72}", existing))
        require(not secrets.compare_digest(password, existing))
        private = etc / "kuma-release-check"
    private.mkdir(mode=0o700)
    metadata(private, 0o700, gid, True)
    path = private / "apprise-password"
    digest = bcrypt.hashpw(password, bcrypt.gensalt(rounds=12))
    with path.open("xb") as out:
        os.fchmod(out.fileno(), 0o400)
        out.write(password)
        out.flush()
        os.fsync(out.fileno())
    metadata(path, 0o400, gid)
    for folder in (private, etc):
        fd = os.open(folder, os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    require(bcrypt.checkpw(path.read_bytes(), digest))
    return account + b" " + digest + b"\n"


def issue(etc, account=ACCOUNT):
    import bcrypt
    line = sender_stage(etc, account)
    validate(line, account)
    folder = "kuma-release-check" if account == KUMA else "operation-supervision"
    require(bcrypt.checkpw((etc / folder / "apprise-password").read_bytes(),
                           line.split()[1]))
    return line * 2


def transfer(data, received, retained, account=ACCOUNT):
    size = len(account) + 62
    require(len(data) == 2 * size and secrets.compare_digest(data[:size], data[size:]))
    validate(data[:size], account)
    first, second = os.fstat(received), os.fstat(retained)
    require(stat.S_ISFIFO(first.st_mode) and stat.S_ISFIFO(second.st_mode)
            and not os.path.samestat(first, second))
    require(os.write(received, data[:size]) == size and os.write(retained, data[size:]) == size)


def remote(boot, account=ACCOUNT):
    import resource
    import socket
    import sys
    from pathlib import Path

    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.umask(0o077)
    require(socket.gethostname().split(".")[0] == "j2-svpi3bmf")
    require(os.geteuid() == os.getegid() == 0)
    require(Path("/proc/sys/kernel/random/boot_id").read_text().strip() == boot)
    require(not os.isatty(1))
    sys.stdout.buffer.write(issue(Path("/etc"), account))


def main():
    import argparse
    import hashlib
    from pathlib import Path
    import resource
    import runpy
    import subprocess
    import yaml

    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", nargs=2, metavar=("REVIEWED_PAIR", "REVIEWED_OUTER"))
    parser.add_argument("--kuma", action="store_true")
    args = parser.parse_args()
    account = KUMA if args.kuma else ACCOUNT
    scope = "kuma-credential-only" if args.kuma else "supervision-credential-only"
    here = Path(__file__).resolve()
    root = here.parents[3] / "homelab-server-configs"
    runner = root / "Nautobot/ansible/scripts/run-weekly-sender.py"
    outer = root / "Caddy/scripts/run-serving-health-deployment-outer.sh"
    spec = root / "Caddy/manifests/serving-health-operation.yaml"
    files = [here, runner, outer, spec, root / "Caddy/scripts/weekly_credential.py",
             root / "Caddy/scripts/apply-serving-health-deployment.sh"]
    def identity():
        return hashlib.sha256(scope.encode() + b"".join(
            hashlib.sha256(f.read_bytes()).digest() for f in files)).hexdigest()
    digest = identity()
    if not args.stage:
        print(digest)
        return
    require(args.stage == [digest, hashlib.sha256(outer.read_bytes()).hexdigest()])
    plan = yaml.safe_load(spec.read_bytes())
    require(plan.get("scope") == scope and
            plan.get("status") == "defined-unexecuted")
    ssh = ["/usr/bin/ssh", "-T", "-oBatchMode=yes", "-oStrictHostKeyChecking=yes",
           "-oUpdateHostKeys=no", "-oControlPath=none", "-oForwardAgent=no",
           "-oClearAllForwardings=yes", "-oConnectTimeout=6", "ama@10.1.3.75"]
    meta = subprocess.check_output(ssh + ["hostname -s && cat /proc/sys/kernel/random/boot_id"],
                                   timeout=12).decode().splitlines()
    require(len(meta) == 2 and meta[0] == "j2-svpi3bmf" and re.fullmatch("[0-9a-f-]{36}", meta[1]))
    source = here.read_bytes().split(b'\nif __name__ == "__main__":')[0]

    def send(received, retained):
        require(identity() == digest)
        program = source + f"\nremote({meta[1]!r}, {account!r})\n".encode()
        result = subprocess.run(ssh + ["sudo", "-n", "/usr/bin/python3", "-IB", "-"],
                                input=program, capture_output=True, timeout=35)
        require(result.returncode == 0 and not result.stderr)
        transfer(result.stdout, received, retained, account)

    env = {"HOME": str(Path.home()), "PATH": "/usr/bin:/bin", "SSH_AUTH_SOCK": os.environ["SSH_AUTH_SOCK"]}
    runpy.run_path(str(runner))["coordinate"](send, env=env)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise SystemExit("Hold. Inspect the dispatcher and both proxies before proceeding.") from None
