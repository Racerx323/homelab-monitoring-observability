"""One authorized W-021 publisher bootstrap. Never replace or enroll a key."""
import grp
import os
from pathlib import Path
import pwd
import socket
import stat
import subprocess

ACCOUNT = "operation-publisher"
HOME = Path("/var/lib/operation-publisher")
KEY = HOME / "w021_ed25519"
SHELL = "/usr/sbin/nologin"


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def metadata(path, owner, group, mode):
    info = path.lstat()
    require((info.st_uid, info.st_gid, info.st_mode) == (owner, group, mode),
            f"unexpected metadata: {path}")


def provision():
    require(os.geteuid() == 0 and socket.gethostname() == "j2-svpi3bmf", "wrong host or user")
    os.umask(0o077)
    for tool in ("/usr/sbin/useradd", SHELL, "/usr/bin/ssh-keygen", "/usr/bin/passwd"):
        require(os.access(tool, os.X_OK), "missing prerequisite")
    parent = HOME.parent.lstat()
    require(stat.S_ISDIR(parent.st_mode) and parent.st_uid == 0 and not parent.st_mode & 0o022,
            "untrusted parent")
    require(not os.path.lexists(HOME), "existing publisher directory")
    for lookup in (pwd.getpwnam, grp.getgrnam):
        try:
            lookup(ACCOUNT)
        except KeyError:
            continue
        raise RuntimeError("account or group already exists")
    require(not any(ACCOUNT in g.gr_mem for g in grp.getgrall()), "existing membership")
    print("preflight passed", flush=True)
    subprocess.run(["/usr/sbin/useradd", "--system", "--user-group", "--no-create-home",
                    "--no-log-init", "--home-dir", str(HOME), "--shell", SHELL, ACCOUNT], check=True)
    account = pwd.getpwnam(ACCOUNT)
    uid, gid = account.pw_uid, account.pw_gid
    status = subprocess.check_output(["/usr/bin/passwd", "-S", ACCOUNT], text=True).split()
    require(uid > 0 and gid > 0 and grp.getgrnam(ACCOUNT).gr_gid == gid and
            account.pw_shell == SHELL and account.pw_dir == str(HOME) and status[1] == "L"
            and set(os.getgrouplist(ACCOUNT, gid)) == {gid}, "account check failed")
    print("locked account verified", flush=True)
    HOME.mkdir(mode=0o700)
    os.chown(HOME, uid, gid)
    metadata(HOME, uid, gid, stat.S_IFDIR | 0o700)
    run_as = dict(user=uid, group=gid, extra_groups=[], cwd=HOME, stdin=subprocess.DEVNULL,
                  env={"HOME": str(HOME), "PATH": "/usr/bin:/bin", "LC_ALL": "C"})
    subprocess.run(["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "W-021",
                    "-f", str(KEY)], check=True, **run_as)
    public = KEY.with_suffix(".pub")
    metadata(KEY, uid, gid, stat.S_IFREG | 0o600)
    os.chmod(public, 0o600, follow_symlinks=False)
    metadata(public, uid, gid, stat.S_IFREG | 0o600)
    require(set(HOME.iterdir()) == {KEY, public}, "unexpected publisher files")
    fingerprint = subprocess.check_output(["/usr/bin/ssh-keygen", "-E", "sha256", "-lf",
                                           str(public)], text=True, **run_as).split()
    require(fingerprint[0] == "256" and fingerprint[1].startswith("SHA256:")
            and fingerprint[-1] == "(ED25519)", "unexpected key type")
    print("private directory and pair verified", fingerprint[1], flush=True)


if __name__ == "__main__":
    provision()
