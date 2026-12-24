"""Bookworm DNS proxy admission and continuity for one masked installation."""
import os
from pathlib import Path
import socket
import sys

import kuma_child
import parent_host as host
from parent_host import require, run


def target():
    name = socket.gethostname().lower()
    require(name in ('j1-svpihole0', 'j1-svpihole00'), 'unexpected proxy')
    return name


def observe():
    name = target()
    require('VERSION_CODENAME=bookworm' in Path('/etc/os-release').read_text().splitlines()
            and run('dpkg', '--print-architecture').strip() == 'arm64', 'platform')
    services = {}
    for service in ('caddy', 'keepalived', 'pihole-FTL', 'unbound', 'munin-node', 'netdata-stream-source'):
        require(host.active(service) == 'active', service)
        services[service] = run('systemctl', 'show', service, '-p', 'InvocationID', '--value').strip()
    run('/usr/local/libexec/netdata-stream-source', 'check')
    addresses = run('ip', '-o', 'addr', 'show', 'dev', 'eth0').split()
    for vip in ('10.1.0.55', '10.1.0.56', 'fd36:5aa8:6971:1::55', 'fd36:5aa8:6971:1::56'):
        require(any(a.split('/')[0] == vip for a in addresses) == (name == 'j1-svpihole0'), 'HA drift')
    require(run('dig', '+short', '+time=2', '+tries=1', '@127.0.0.1', 'svmf.local.theama.co',
                'AAAA').strip() == 'fd36:5aa8:6971:1::83', 'DNS')
    run('curl', '-qfsS', '--noproxy', '*', '-o', '/dev/null', '--max-time', '4',
        'https://proxy.local.theama.co/')
    require(run('timedatectl', 'show', '-p', 'NTPSynchronized', '--value').strip() == 'yes', 'clock')
    require(not run('ss', '-H', '-lntu', 'sport = :8125 or sport = :19998 or sport = :19999'), 'listener')
    mem = int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])
    temp = int(Path('/sys/class/thermal/thermal_zone0/temp').read_text())
    print('available KiB', mem, 'temperature mC', temp, flush=True)
    require(mem >= 2*1024**2 and temp < 75000 and host.shutil.disk_usage('/').free >= 8*host.GIB, 'capacity')
    return dict(services=services, oom=int(Path('/proc/vmstat').read_text().split('oom_kill ')[1].split()[0]))


def check(data, phase='admission'):
    host.continuity(data['boot'], data['start'], 1200)
    require(observe() == data['row'], 'service restart or OOM')


if __name__ == '__main__':
    os.umask(0o077)
    kuma_child.main(*sys.argv[1:], proxy=sys.modules[__name__])
