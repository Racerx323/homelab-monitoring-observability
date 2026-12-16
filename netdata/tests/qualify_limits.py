"""Replay W-043 locally, including the backup transition and HTTP failure."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from child_limits import evaluate
from unittest.mock import patch
import child_host


def replay(path):
    records = [json.loads(line) for line in path.read_text().splitlines() if line.strip()][1:]
    if [r['index'] for r in records] != list(range(102)):
        raise ValueError('unexpected retained coverage')
    samples = [r['samples']['j2-svpi4mf'] for r in records]
    decisions = []
    for first, last in zip(samples, samples[1:]):
        try:
            decisions.append(evaluate(first, last))
        except ValueError as exc:
            decisions.append([str(exc)])
    if (decisions[:99] != [[]] * 99 or 'protection running' not in decisions[99]
            or decisions[100] != ['HTTPS check failed']):
        raise ValueError('unexpected admission decisions')
    first, last = samples[:2]
    for field, value, reason in [
        ('temperature_mC', 75000, 'temperature'),
        ('memory_kib', {'MemAvailable': 3 * 1024**2 - 1}, 'memory'),
        ('free_bytes', dict(last['free_bytes'], **{'/': 12 * 1024**3 - 1}), 'space'),
        ('vm', dict(last['vm'], pswpout=last['vm']['pswpout'] + 1), 'OOM or swap activity'),
        ('health', dict(last['health'], **{'-6': [200, 1.01, 0]}), 'latency'),
        ('cpu', [a + b for a, b in zip(first['cpu'], [70, 0, 0, 30, 0, 0, 0, 0])], 'CPU'),
        ('cpu', [a + b for a, b in zip(first['cpu'], [0, 0, 0, 95, 5, 0, 0, 0])], 'I/O')]:
        if reason not in evaluate(first, last | {field: value}):
            raise ValueError('missing hold for ' + field)
    for load, state in [('masked', 'inactive'), ('loaded', 'active')]:
        def with_agent(row):
            unit = dict(LoadState=load, ActiveState=state)
            return row | {'units': row['units'] | {'netdata.service': unit}}

        if evaluate(with_agent(first), with_agent(last), agent_load=load):
            raise ValueError('healthy interval rejected')
        try:
            evaluate(with_agent(first), last, agent_load=load)
        except ValueError as exc:
            if str(exc) not in ('unexpected Agent activity', 'pilot installation changed'):
                raise
        else:
            raise ValueError('state drift accepted')
    # Replay both sides of mask creation. A healthy sample can take over two seconds.
    data = dict(sample=first, boot=first['boot'])
    for masked in (False, True):
        units = last['units'].copy()
        if masked:
            units['netdata.service'] = dict(LoadState='masked', ActiveState='inactive')
        with patch.object(child_host, 'sample', return_value=last | {'units': units}), \
                patch.object(child_host, 'run', return_value=''), \
                patch.object(child_host.time, 'time', side_effect=[last['utc'], last['utc'] + 3]):
            child_host.observe(data, masked)
    print('101 historical intervals and seven limit checks passed')


if __name__ == '__main__':
    replay(Path(sys.argv[1]))
