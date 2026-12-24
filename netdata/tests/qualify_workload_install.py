"""Non-production workload reader and installer check, no running Agent required."""
from pathlib import Path
import subprocess
import time

src = Path(__file__).resolve().parents[1] / 'workloads'
cmd = ['podman', 'run', '-d', '--rm', '--network=none', '--pull=never', '--systemd=always',
       '--hostname=j1-svpihole0', '-v', f'{src}:/source:ro',
       'localhost/munin-master-validation:bookworm', '/sbin/init']
container = subprocess.check_output(cmd, text=True, timeout=30).strip()


def run(*args, ok=True):
    result = subprocess.run(['podman', 'exec', container, *args], text=True,
                            capture_output=True, timeout=20)
    if (result.returncode == 0) != ok:
        raise RuntimeError((args[0], result.stderr[-450:]))
    return result.stdout.strip()


try:
    for _ in range(30):
        if run('systemctl', 'show', '-p', 'SystemState', '--value') in ('running', 'degraded'):
            break
        time.sleep(.2)
    for user in ('netdata', 'caddy'):
        run('useradd', '-r', '-U', user)
    run('mkdir', '-p', '/usr/libexec/netdata/plugins.d', '/usr/local/lib')
    call = ['python3', '-IB', '/source/install.py', 'j1-svpihole0',
            run('cat', '/proc/sys/kernel/random/boot_id')]
    run(*call, 'install')
    run(*call, 'verify')
    run(*call, 'install', ok=False)
    run('systemctl', 'daemon-reload')
    run('systemd-analyze', 'verify', 'fleet-snapshot.service', 'fleet-snapshot.timer')
    assert run('systemctl', 'show', '-p', 'User', '--value', 'fleet-snapshot.service') == 'caddy'
    reader = ['runuser', '-u', 'netdata', '--']
    file = '/run/netdata-workload/metrics.json'
    for count in (1, 2):
        run('runuser', '-u', 'caddy', '--', 'python3', '-IBc',
            "import runpy;runpy.run_path('/source/collect.py')['publish']('j1-svpihole0',"
            "{'requests':{'total':%d}})" % count)
        assert run('stat', '-c', '%U:%G:%a', file) == 'caddy:netdata:640'
        run(*reader, 'test', '-w', file, ok=False)
        run(*reader, 'test', '-w', '/run/netdata-workload', ok=False)
        assert run(*reader, 'python3', '-IBc',
                   "import runpy;print(runpy.run_path('/usr/libexec/netdata/plugins.d/fleet.plugin')"
                   "['read']()['requests']['total'])") == str(count)
    run(*call, 'remove', ok=False)
    run('mv', file, '/run/retained-sample')
    run(*call, 'remove')
    run('test', '!', '-e', '/usr/libexec/netdata/plugins.d/fleet.plugin')
    print('installation, owner selection, read-only handoff, overwrite refusal and recovery passed')
finally:
    subprocess.run(['podman', 'rm', '-f', container], check=True, timeout=20)
