"""Attended first installation of the silent Parent workload rules."""
import hashlib
import os
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys
import time


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def check(boot, pid):
    require(socket.gethostname() == 'J1-SVMF' and Path('/proc/sys/kernel/random/boot_id').read_text() == boot, 'identity')
    require(subprocess.check_output(['systemctl', 'show', 'netdata', '-p', 'MainPID', '--value']) == pid
            and int(pid) > 1, 'Agent')
    peers = subprocess.check_output(['ss', '-Hnt', 'state', 'established', 'sport', '=', ':19999'], text=True)
    require(all('[fd36:5aa8:6971:1::'+addr+']:' in peers for addr in ('170', '75')), 'streams')
    require('script to execute on alarm = /usr/bin/true' in Path('/etc/netdata/netdata.conf').read_text(), 'policy')


def install(data, identity):
    require(hashlib.sha256(data).hexdigest() == identity, 'review')
    target = Path('/etc/netdata/health.d/fleet.conf')
    require(target.parent.resolve() == target.parent and not any(target.parent.iterdir()), 'health directory')
    boot = Path('/proc/sys/kernel/random/boot_id').read_text()
    pid = subprocess.check_output(['systemctl', 'show', 'netdata', '-p', 'MainPID', '--value'])
    check(boot, pid)
    db = sqlite3.connect('file:/var/cache/netdata/netdata-meta.db?mode=ro', uri=True)
    names = {('fleet_missing_workload', 0), ('fleet_stale_snapshot', 1)}
    expected = {(h, n, v) for h in ('J1-SVMF', 'j2-svpi4mf', 'j2-svpi3bmf') for n, v in names}
    query = """select host.hostname,l.name,d.new_value,d.new_status from health_log l
               join host using(host_id) join health_log_detail d on d.transition_id=l.last_transition_id
               where l.name glob 'fleet_*'"""
    require(not db.execute(query).fetchall(), 'old alerts')
    with target.open('xb') as f:
        inode = os.fstat(f.fileno()).st_ino
        f.write(data)
        os.fchmod(f.fileno(), 0o644)
        os.fsync(f.fileno())
    try:
        require(target.read_bytes() == data, 'readback')
        subprocess.run(['netdatacli', 'reload-health'], check=True, timeout=15)
        for _ in range(18):
            time.sleep(10)
            check(boot, pid)
            rows = db.execute(query).fetchall()
            print(time.time(), rows, flush=True)
            if {(h, n, v) for h, n, v, s in rows if s == 1} == expected and len(rows) == 6:
                print('Six clear instances')
                return
        raise RuntimeError('clear evidence missing')
    except BaseException:
        require(target.lstat().st_ino == inode and target.read_bytes() == data and
                Path('/proc/sys/kernel/random/boot_id').read_text() == boot, 'manual reconciliation')
        target.unlink()
        subprocess.run(['netdatacli', 'reload-health'], check=True, timeout=15)
        check(boot, pid)
        print('matching rules removed, streams present')
        raise


if __name__ == '__main__':
    install(bytes.fromhex(sys.argv[1]), sys.argv[2])
