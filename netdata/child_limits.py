"""Evaluate two pilot samples against an explicit expected Agent state. Does not collect or authorize."""
import json
from pathlib import Path
import sys

from pilot_observe import check


def evaluate(first, last, *, agent_load='not-found', end_load=None):
    reasons = []
    elapsed = last['utc'] - first['utc']
    if not 55 <= elapsed <= 330 or first['disk'] != last['disk']:
        raise ValueError('invalid measurement interval or disk')
    if end_load is not None and (agent_load, end_load) not in (
            ('masked', 'loaded'), ('loaded', 'masked')):
        raise ValueError('unsupported phase transition')
    for row, load in ((first, agent_load), (last, agent_load if end_load is None else end_load)):
        agent = row['units']['netdata.service']
        if load not in ('not-found', 'masked', 'loaded'):
            raise ValueError('unknown pilot phase')
        if load != 'not-found':
            expected = 'active' if load == 'loaded' else 'inactive'
            if agent['ActiveState'] != expected:
                raise ValueError('unexpected Agent activity')
        if check(row, 'j2-svpi4mf', first['boot'], row['utc'], agent_load=load):
            reasons.append('workload paused')
        if row['units']['nautobot-protection.service']['ActiveState'] != 'inactive':
            reasons.append('protection running')
        if row['memory_kib']['MemAvailable'] < 3 * 1024**2:
            reasons.append('memory')
        if min(row['free_bytes'][p] for p in ('/', '/var/lib', '/var/cache', '/var/log')) < 12 * 1024**3:
            reasons.append('space')
        if row['temperature_mC'] >= 75000:
            reasons.append('temperature')
        if any(not 0 < v[1] <= 1 for v in row['health'].values()):
            reasons.append('latency')
    for name in ('web', 'worker', 'scheduler', 'postgresql', 'redis'):
        old = first['workloads']['nautobot-' + name]
        new = last['workloads']['nautobot-' + name]
        if not old['running'] or not new['running']:
            reasons.append('workload paused')
        elif (old['pid'] != new['pid'] or old['restarts'] != new['restarts']
              or old['events']['oom_kill'] != new['events']['oom_kill']):
            reasons.append('workload changed')
    if any(first['vm'][k] != last['vm'][k] for k in ('oom_kill', 'pswpin', 'pswpout')):
        reasons.append('OOM or swap activity')
    cpu = [b - a for a, b in zip(first['cpu'], last['cpu'], strict=True)]
    busy = last['sectors_and_busy_ms'][2] - first['sectors_and_busy_ms'][2]
    if len(cpu) != 8 or min(cpu) < 0 or sum(cpu) <= 0 or busy < 0:
        raise ValueError('invalid counters')
    if (sum(cpu) - sum(cpu[3:5])) * 100 >= 70 * sum(cpu):
        reasons.append('CPU')
    if cpu[4] * 100 >= 5 * sum(cpu) or busy >= 0.20 * elapsed * 1000:
        reasons.append('I/O')
    return sorted(set(reasons))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('expected two pilot sample files')
    issues = evaluate(*(json.loads(Path(file).read_text()) for file in sys.argv[1:]))
    print(json.dumps({'holds': issues}))
    sys.exit(bool(issues))
