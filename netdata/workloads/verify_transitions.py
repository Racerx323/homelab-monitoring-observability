"""Attended J1-SVMF rule verification. Requires scoped permission."""
import hashlib
import json
from pathlib import Path
import runpy
import socket
import sqlite3
import subprocess
import time


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def command(*args):
    return subprocess.check_output(args, text=True, timeout=12).strip()


def main():
    timer = 'fleet-snapshot.timer'
    guard = 'w057-restore'
    host = socket.gethostname()
    require(host == 'J1-SVMF', 'identity')
    boot = Path('/proc/sys/kernel/random/boot_id').read_text()
    print('admitted', host, boot.strip(), flush=True)
    script = Path('/usr/local/lib/netdata-fleet/collect.py')
    rules = Path('/etc/netdata/health.d/fleet.conf')
    require(hashlib.sha256(script.read_bytes()).hexdigest() ==
            'f37f052964eb79d361f83122fdafdc11738463dc0c1de9c8449a42edf478a393', 'collector')
    require(hashlib.sha256(rules.read_bytes()).hexdigest() ==
            '91d10c371f15b73e3b175676e9e6fbfa7a5f0b751700d605dd45091ea10d3b55', 'rules')
    require('script to execute on alarm = /usr/bin/true' in
            Path('/etc/netdata/netdata.conf').read_text(), 'silent')
    pid = command('systemctl', 'show', 'netdata', '-p', 'MainPID', '--value')
    db = sqlite3.connect('file:/var/cache/netdata/netdata-meta.db?mode=ro', uri=True)
    missing, stale = 'fleet_missing_workload', 'fleet_stale_snapshot'
    expected = {(h, key): (value, 1) for h in (host, 'j2-svpi4mf', 'j2-svpi3bmf')
                for key, value in ((missing, 0), (stale, 1))}

    def observe():
        require(Path('/proc/sys/kernel/random/boot_id').read_text() == boot and
                command('systemctl', 'show', 'netdata', '-p', 'MainPID', '--value') == pid, 'continuity')
        peers = command('ss', '-Hnt', 'state', 'established', 'sport', '=', ':19999')
        require(all('[fd36:5aa8:6971:1::'+ip+']:' in peers for ip in ('75', '170')), 'streams')
        rows = db.execute("""select host.hostname,l.name,d.new_value,d.new_status from health_log l
                join host using(host_id) join health_log_detail d on d.transition_id=l.last_transition_id
                where l.name glob 'fleet_*'""").fetchall()
        actual = {(h, k): (v, s) for h, k, v, s in rows}
        print(int(time.time()), sorted(actual.items()), flush=True)
        require(len(rows) == 6 and actual.keys() == expected.keys(), 'rule drift')
        require(all(actual[k] == expected[k] for k in expected if k[0] != host), 'Child alarm')
        return actual

    require(observe() == expected, 'baseline')
    require(command('systemctl', 'is-active', timer) == 'active', 'timer')
    module = runpy.run_path(str(script))
    names = module['STORES'][host.lower()]
    data = module['containers']((*names, 'absent-w057-test'))
    require(data.pop('absent_w057_test') == {'present': 0} and
            data['inventory']['missing'] == 1 and all(data[n.replace('-', '_')]['running']
                                                       for n in names), 'inventory')
    command('systemd-run', '--unit='+guard, '--on-active=5min', '--timer-property=AccuracySec=1s',
            '/usr/bin/systemctl', 'start', timer)
    require(command('systemctl', 'is-active', guard+'.timer') == 'active', 'guard')
    start = time.monotonic()
    try:
        command('systemctl', 'stop', timer)
        require(command('systemctl', 'show', 'fleet-snapshot.service', '-p', 'ActiveState',
                        '--value') == 'inactive', 'sampler busy')
        module['publish'](host.lower(), data)
        seen = False
        while time.monotonic() - start < 180:
            time.sleep(6)
            actual = observe()
            seen |= actual[host, missing] == (1, 4)
            if not seen:
                require(time.monotonic() - start < 120, 'missing timeout')
            if actual[host, stale] == (0, 4):
                require(seen, 'missing not detected')
                print('both critical transitions observed', flush=True)
                break
        else:
            raise RuntimeError('stale timeout')
    finally:
        command('systemctl', 'start', timer)
        require(command('systemctl', 'is-active', timer) == 'active', 'timer recovery')
        command('systemctl', 'stop', guard+'.timer')
        print('timer restored', flush=True)
    while time.monotonic() - start < 300:
        time.sleep(6)
        snapshot = json.loads(Path('/run/netdata-workload/metrics.json').read_text())
        if (observe() == expected and snapshot['charts']['inventory']['missing'] == 0
                and 0 <= time.time() - snapshot['epoch'] <= 40):
            print('all clear and fresh', flush=True)
            return
    raise RuntimeError('recovery timeout')


if __name__ == '__main__':
    main()
