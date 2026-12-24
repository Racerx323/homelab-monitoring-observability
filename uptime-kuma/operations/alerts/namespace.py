"""Bind a new alert unit to the current rootful Kuma network namespace."""
import os
from pathlib import Path
import re
import subprocess


def namespace():
    output = subprocess.check_output(
        ['/usr/bin/podman', 'inspect', '--type', 'container', '--format',
         '{{.State.Running}} {{.HostConfig.NetworkMode}} {{.NetworkSettings.SandboxKey}} {{.State.Pid}}',
         'uptime-kuma'], timeout=10, text=True)
    matched = re.fullmatch(r'true bridge (/run/netns/netns-[a-f0-9-]+) ([1-9][0-9]*)\n', output)
    if not matched:
        raise ValueError('Kuma network mismatch')
    path, pid = matched.groups()
    if not os.path.samefile(path, f'/proc/{pid}/ns/net') or os.path.samefile(path, '/proc/self/ns/net'):
        raise ValueError('unsafe namespace')
    running = subprocess.check_output(
        ['/usr/bin/podman', 'ps', '--format', '{{.Names}}'], timeout=10, text=True).splitlines()
    if 'uptime-kuma' not in running:
        raise ValueError('Kuma no longer running')
    for other in running:
        if other != 'uptime-kuma':
            other_pid = subprocess.check_output(
                ['/usr/bin/podman', 'inspect', '--type', 'container', '--format',
                 '{{.State.Pid}}', other], timeout=10, text=True).strip()
            if not other_pid.isdecimal() or os.path.samefile(path, f'/proc/{other_pid}/ns/net'):
                raise ValueError('shared or unknown namespace')
    return path


if __name__ == '__main__':
    link = Path('/run/kuma-alerts-network/netns')
    link.symlink_to(namespace())
    if os.readlink(link) != namespace():
        raise RuntimeError('namespace changed')
