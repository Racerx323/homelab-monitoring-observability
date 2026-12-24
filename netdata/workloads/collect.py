#!/usr/bin/python3
"""One local sample. Run only as the workload owner via the matching timer."""
import json
import math
import os
import pwd
from pathlib import Path
import re
import socket
import subprocess
import tempfile
import time

STORES = {
    'j1-svmf': ('apprise-api', 'apprise-sidecar', 'mailrise'),
    'j2-svpi3bmf': ('uptime-kuma',),
    'j2-svpi4mf': tuple('nautobot-' + x for x in ('redis', 'postgresql', 'web', 'worker', 'scheduler')),
}
PROXIES = {'j1-svpihole0', 'j1-svpihole00'}


def native(*args):
    return subprocess.check_output(args, timeout=10, text=True, stderr=subprocess.DEVNULL)


def resources(container_id):
    # Refuse host totals or a PID reused outside this container's scope.
    pid = int(native('/usr/bin/podman', 'inspect', '--type', 'container',
                     '--format', '{{.State.Pid}}', container_id))
    if pid <= 0 or not re.fullmatch('[a-f0-9]{64}', container_id):
        raise ValueError('invalid container identity')
    proc = Path('/proc') / str(pid) / 'cgroup'
    membership = proc.read_text()
    path = next((line[3:] for line in membership.splitlines() if line.startswith('0::/')), '')
    if '..' in path.split('/') or container_id not in path:
        raise ValueError('no matching unified container scope')
    base = Path('/sys/fs/cgroup') / path.lstrip('/')
    cpu = dict(line.split() for line in (base / 'cpu.stat').read_text().splitlines())
    values = {'cpu_usec': int(cpu['usage_usec']),
              'memory_bytes': int((base / 'memory.current').read_text()),
              'tasks': int((base / 'pids.current').read_text())}
    if membership != proc.read_text():
        raise ValueError('scope changed')
    return values


def containers(names):
    # Never export IDs, image names, commands, annotations or health log content.
    inventory = json.loads(native('/usr/bin/podman', 'ps', '-a', '--format', 'json'))
    known = {n: row for row in inventory for n in row['Names'] if n in names}
    charts = {'inventory': {'containers': len(inventory), 'expected': len(names),
                            'missing': len(names) - len(known),
                            'unmapped': len(inventory) - len(known),
                            'pods': len({r['Pod'] for r in inventory if r.get('Pod')}),
                            'images_in_use': len({r['ImageID'] for r in inventory if r.get('ImageID')})}}
    missing = [name for name, row in known.items() if 'Restarts' not in row]
    if missing:
        counts = native('/usr/bin/podman', 'inspect', '--type', 'container',
                        '--format', '{{.RestartCount}}', *[known[name]['Id'] for name in missing])
        if len(counts.splitlines()) != len(missing):
            raise ValueError('container changed during sampling')
        for name, count in zip(missing, counts.splitlines()):
            known[name]['Restarts'] = int(count)
    for name in names:
        row = known.get(name)
        key = name.replace('-', '_')
        if not row:
            charts[key] = {'present': 0}
            continue
        state = row['State']
        status = row['Status']
        metrics = {'present': 1, 'running': int(state == 'running'),
                   'paused': int(state == 'paused'), 'exited': int(row['Exited']),
                   'restarts': int(row['Restarts']), 'exit_code': int(row['ExitCode']),
                   'healthy': int('(healthy)' in status), 'unhealthy': int('(unhealthy)' in status),
                   'starting': int('(health: starting)' in status or '(starting)' in status)}
        if state == 'running':
            try:
                for kind, value in resources(row['Id']).items():
                    charts.setdefault(kind, {})[key] = value
                metrics['resources_available'] = 1
            except (ValueError, OSError, KeyError, subprocess.SubprocessError):
                metrics['resources_available'] = 0
        charts[key] = metrics
    return charts


def caddy(text):
    charts = {}
    simple = {'caddy_http_requests_total': ('requests', 'total'),
              'caddy_http_request_errors_total': ('errors', 'total'),
              'caddy_http_requests_in_flight': ('active', 'requests'),
              'caddy_config_last_reload_successful': ('reload', 'successful'),
              'caddy_config_last_reload_success_timestamp_seconds': ('reload_time', 'timestamp'),
              'go_goroutines': ('runtime', 'goroutines'),
              'process_resident_memory_bytes': ('memory', 'resident')}
    for line in text.splitlines():
        if not line or line.startswith('#'):
            continue
        family, _, raw = line.rpartition(' ')
        metric = family.partition('{')[0]
        if metric in simple:
            chart, key = simple[metric]
        elif metric == 'caddy_reverse_proxy_upstreams_healthy':
            chart, key = 'upstreams', 'healthy' if float(raw) == 1 else 'unhealthy'
        elif metric in ('caddy_http_request_duration_seconds_count', 'caddy_http_request_duration_seconds_sum'):
            if metric.endswith('_sum'):
                chart, key = 'duration', 'microseconds'
            else:
                code = re.search(r'(?:[{,])code="([1-5])[0-9]{2}"', family)
                chart, key = 'responses', code[1] + 'xx' if code else 'other'
        elif metric in ('caddy_http_request_size_bytes_sum', 'caddy_http_response_size_bytes_sum'):
            chart, key = 'traffic', 'request' if 'request_' in metric else 'response'
        else:
            continue
        value = float(raw)
        if not math.isfinite(value) or value < 0:
            raise ValueError('invalid metric')
        if chart == 'upstreams':
            value = 1
        if chart == 'duration':
            value *= 1000000
        group = charts.setdefault(chart, {})
        group[key] = group.get(key, 0) + round(value)
    if not {'requests', 'upstreams', 'responses', 'duration', 'reload'} <= charts.keys():
        raise ValueError('missing Caddy counters')
    charts['upstreams'].setdefault('unhealthy', 0)
    charts['upstreams'].setdefault('healthy', 0)
    for key in ('1xx', '2xx', '3xx', '4xx', '5xx'):
        charts['responses'].setdefault(key, 0)
    return charts


def sample(host):
    if host in STORES:
        return containers(STORES[host])
    if host not in PROXIES:
        raise ValueError('unregistered host')
    return caddy(native('/usr/bin/curl', '-q', '--noproxy', '*', '--fail', '--silent',
                        '--max-time', '5', '--unix-socket', '/run/caddy-admin/admin.sock',
                        'http://localhost/metrics'))


def publish(host, data):
    target = Path('/run/netdata-workload/metrics.json')
    with tempfile.NamedTemporaryFile(mode='w', dir=target.parent, delete=False) as out:
        json.dump({'host': host, 'epoch': int(time.time()), 'charts': data}, out)
        os.fchmod(out.fileno(), 0o640)
    os.replace(out.name, target)


if __name__ == '__main__':
    host = socket.gethostname().split('.')[0].lower()
    owner = ('caddy' if host in PROXIES else
             'nautobot' if host == 'j2-svpi4mf' else 'root')
    if host not in STORES and host not in PROXIES:
        raise SystemExit('unknown workload host')
    if os.geteuid() != pwd.getpwnam(owner).pw_uid:
        raise SystemExit('workload owner mismatch')
    publish(host, sample(host))
