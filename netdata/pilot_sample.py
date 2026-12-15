"""One read-only host sample. Send on stdin to isolated Python with a fixed host role."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

BOOT = Path('/proc/sys/kernel/random/boot_id')
PILOT = 'j2-svpi4mf'
PARENT = 'j1-svmf'


def read(*args, optional=False):
    p = subprocess.run(args, text=True, capture_output=True, timeout=7)
    if p.returncode and not optional:
        raise RuntimeError(f'{args[0]} exited {p.returncode}')
    return p.stdout.strip()


def counters(path):
    return {k: int(v) for k, v in (line.split() for line in path.read_text().splitlines())}


def sample(host, previous):
    boot = BOOT.read_text().strip()
    if (host not in (PILOT, PARENT) or socket.gethostname().lower() != host
            or previous not in ('initial', boot)):
        raise ValueError('host or boot mismatch')
    os.chdir('/')
    os.environ['LC_ALL'] = 'C'
    pilot = host == PILOT
    mem = {s.split(':')[0]: int(s.split()[1]) for s in Path('/proc/meminfo').read_text().splitlines()
           if s.split(':')[0] in ('MemAvailable', 'SwapFree', 'SwapTotal')}
    vm = counters(Path('/proc/vmstat'))
    disk = 'sda' if pilot else 'nvme0n1'
    diskstats = next(s.split()[3:] for s in Path('/proc/diskstats').read_text().splitlines()
                     if s.split()[2] == disk)
    result = dict(host=host, boot=boot, utc=time.time(), memory_kib=mem,
                  cpu=list(map(int, Path('/proc/stat').read_text().splitlines()[0].split()[1:9])),
                  vm={k: vm[k] for k in ('pswpin', 'pswpout', 'oom_kill')},
                  disk=disk, sectors_and_busy_ms=[int(diskstats[i]) for i in (2, 6, 9)],
                  units={}, workloads={}, health={})
    for mount in ('/', '/var/log', '/var/lib', '/var/cache'):
        fs = os.statvfs(mount)
        result.setdefault('free_bytes', {})[mount] = fs.f_bavail * fs.f_frsize
    result['temperature_mC'] = int(Path('/sys/class/thermal/thermal_zone0/temp').read_text())
    result['throttling'] = read('vcgencmd', 'get_throttled')
    result['failed_count'] = len(read('systemctl', '--failed', '--no-legend', '--plain').splitlines())
    owner = []
    if pilot:
        uid = read('id', '-u', 'nautobot')
        owner = ['runuser', '-u', 'nautobot', '--', 'env', 'XDG_RUNTIME_DIR=/run/user/' + uid]
    app = ['nautobot-' + n for n in ('web', 'worker', 'scheduler', 'postgresql', 'redis')]
    backup = 'nautobot-protection' if pilot else 'uptime-kuma-backup'
    units = ['munin-node', 'netdata'] + (app if pilot else ['apprise-api', 'mailrise', 'apache2'])
    for name in units + [backup, backup + '.timer']:
        user = pilot and name.startswith('nautobot-')
        unit = name if name.endswith('.timer') else name + '.service'
        fields = ('LoadState,ActiveState,SubState,NRestarts,Result,ExecMainStatus,'
                  'ExecMainExitTimestampMonotonic,LastTriggerUSecMonotonic,MemoryCurrent,CPUUsageNSec,InvocationID')
        raw = read(*(owner if user else []), 'systemctl', *(['--user'] if user else []),
                   'show', unit, '--property=' + fields, optional=True)
        props = dict(line.split('=', 1) for line in raw.splitlines())
        if 'LoadState' not in props or 'ActiveState' not in props:
            raise ValueError('missing unit observation: ' + unit)
        result['units'][unit] = props
    if pilot:
        names = set(read(*owner, 'podman', 'ps', '--format', '{{.Names}}').splitlines())
        for name in app:
            if name not in names:
                result['workloads'][name] = {'running': False}
                continue
            info = read(*owner, 'podman', 'inspect', '--format',
                        '{{.State.Pid}} {{.RestartCount}}', name, optional=True)
            if not info or info.split()[0] == '0':
                result['workloads'][name] = {'running': False, 'transition': True}
                continue
            pid, restarts = info.split()
            path = Path('/proc') / str(int(pid)) / 'cgroup'
            cg = path.read_text().strip().removeprefix('0::')
            if not cg.startswith('/user.slice/') or '/' + name + '.service/' not in cg:
                raise ValueError('unexpected workload mapping')
            base = Path('/sys/fs/cgroup' + cg)
            result['workloads'][name] = dict(running=True, pid=int(pid), restarts=int(restarts),
                memory=int((base / 'memory.current').read_text()), events=counters(base / 'memory.events'),
                cpu_usec=counters(base / 'cpu.stat')['usage_usec'])
            if path.read_text().strip() != '0::' + cg:
                raise ValueError('workload changed while reading')
    url = 'https://nautobot.local.theama.co/health/' if pilot else 'https://netdata.local.theama.co/'
    for family in ('-4', '-6'):
        probe = subprocess.run(['curl', '-q', family, '--noproxy', '*', '--max-time', '5', '-s',
                                '-o', '/dev/null', '-w', '%{http_code} %{time_total}', url],
                               capture_output=True, text=True, timeout=7)
        code, seconds = probe.stdout.split()
        result['health'][family] = [int(code), float(seconds), probe.returncode]
    if BOOT.read_text().strip() != boot:
        raise ValueError('boot changed during sample')
    return result


if __name__ == '__main__':
    print(json.dumps(sample(*sys.argv[1:])))
