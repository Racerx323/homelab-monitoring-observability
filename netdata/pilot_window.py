"""Local pilot review primitives. No launcher, service commands or host access."""
from pilot_file import replace_bytes
from child_limits import evaluate
from render import WORKLOADS, pilot_cgroups


def identity(row):
    paths = {}
    for role in WORKLOADS:
        item = row['workloads']['nautobot-' + role]
        path = item['path']
        if path.rsplit('libpod-payload-', 1)[-1] != item['container']:
            raise ValueError('container mismatch')
        paths[role] = path
    selection = dict(uid=row['uid'], paths=paths)
    pilot_cgroups(selection)
    return selection


def compare(rows, boot, *, complete=True):
    """Masked minute, start, two active intervals, then containment."""
    phases = [r['units']['netdata.service']['LoadState'] for r in rows]
    if len(rows) < 2 or phases[:2] != ['masked', 'masked'] or not boot:
        raise ValueError('incomplete admission')
    if 'loaded' in phases:
        start = phases.index('loaded')
        run = phases[start:-1] if complete else phases[start:]
        if any(v != 'loaded' for v in run) or any(v != 'masked' for v in phases[:start]):
            raise ValueError('unexpected phase change')
    if complete and (phases[-1] != 'masked' or phases.count('loaded') < 3):
        raise ValueError('incomplete window')
    admitted = identity(rows[0])
    intervals = []
    invocation = None
    for i, (row, phase) in enumerate(zip(rows, phases)):
        if phase not in ('masked', 'loaded') or set(row['workloads']) != {'nautobot-' + r for r in WORKLOADS}:
            raise ValueError('unexpected phase or role')
        if row['boot'] != boot or identity(row) != admitted:
            raise ValueError('identity drift')
        for item in row['workloads'].values():
            if (item['pid'] <= 0 or item['restarts'] < 0 or item['cpu_usec'] < 0
                    or item['memory'] < 0 or item['memory_stat']['file'] < 0):
                raise ValueError('invalid payload counters')
        if not 0 <= row['sweep_end'] - row['sweep_start'] < 10**9:
            raise ValueError('counter sweep exceeds one chart tick')
        if not 0 <= row['sweep_utc'] / 10**9 - row['utc'] <= 30:
            raise ValueError('stale sample')
        unit = row['units']['netdata.service']
        if phase == 'loaded':
            active = unit['InvocationID']
            if not active or active != (invocation or active) or int(unit['NRestarts']):
                raise ValueError('Agent restarted')
            invocation = active
        if not i:
            continue
        old = rows[i - 1]
        previous = phases[i - 1]
        elapsed = row['sweep_start'] - old['sweep_start']
        if (not 55 <= elapsed / 10**9 <= 90 or
                abs(row['sweep_utc'] - old['sweep_utc'] - elapsed) >= 10**9):
            raise ValueError('unsynchronized interval')
        issues = evaluate(old, row, agent_load=previous, end_load=phase if phase != previous else None)
        if issues:
            raise ValueError(', '.join(issues))
        values = {}
        for name, item in row['workloads'].items():
            delta = item['cpu_usec'] - old['workloads'][name]['cpu_usec']
            if delta < 0:
                raise ValueError('invalid payload counters')
            values[name] = dict(cpu_percent=delta * 100000 / elapsed,
                                memory_mib=item['memory'] / 2**20, memory_stat=item['memory_stat'])
        if previous == phase == 'loaded':
            intervals.append(dict(start=old['sweep_utc'], end=row['sweep_utc'], values=values))
    return intervals


def replace_config(path, original, selection, owner, *, restore, guard):
    suffix = '\n[plugin:cgroups]\n    enable by default cgroups matching = '
    candidate = original + (suffix + pilot_cgroups(selection) + '\n').encode()
    return replace_bytes(path, original, candidate, owner, restore=restore, guard=guard)
