"""Offline accounting for paired pilot measurements. No service or acceptance actions."""
import argparse
from collections import Counter
import json
from math import ceil, isfinite
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo
from datetime import datetime

from pilot_sample import PILOT, PARENT
from render import WORKLOADS

HOSTS = (PILOT, PARENT)
ZONE = ZoneInfo('America/Chicago')


def stats(values):
    if not values:
        return None
    ordered = sorted(values)
    return dict(n=len(values), minimum=ordered[0], median=median(ordered),
                p95=ordered[ceil(.95 * len(ordered)) - 1], maximum=ordered[-1])


def interval(a, b):
    seconds = b['utc'] - a['utc']
    if not (a['host'] == b['host'] and a['boot'] == b['boot'] and a['disk'] == b['disk']
            and 270 <= seconds <= 335):
        raise ValueError('interval continuity')
    cpu = [y - x for x, y in zip(a['cpu'], b['cpu'], strict=True)]
    disk = [y - x for x, y in zip(a['sectors_and_busy_ms'], b['sectors_and_busy_ms'], strict=True)]
    if len(cpu) != 8 or len(disk) != 3 or min(cpu + disk) < 0 or not sum(cpu):
        raise ValueError('host counter reset')
    result = dict(busy_pct=100 * (sum(cpu) - sum(cpu[3:5])) / sum(cpu),
                  iowait_pct=100 * cpu[4] / sum(cpu), disk_busy_pct=disk[2] / (10 * seconds),
                  available_mib=b['memory_kib']['MemAvailable'] / 1024,
                  temperature_c=b['temperature_mC'] / 1000)
    for family in ('-4', '-6'):
        code, latency, rc = b['health'][family]
        if code == 200 and rc == 0 and isfinite(latency) and latency > 0:
            result['https' + family + '_ms'] = latency * 1000
    for mount in ('/', '/var/log', '/var/lib', '/var/cache'):
        result['free_gib_' + mount] = b['free_bytes'][mount] / 2**30
        result['growth_mib_' + mount] = (a['free_bytes'][mount] - b['free_bytes'][mount]) / 2**20
    for k in ('pswpin', 'pswpout', 'oom_kill'):
        result[k] = b['vm'][k] - a['vm'][k]
    return result


def agent(a, b):
    previous, current = (r['units']['netdata.service'] for r in (a, b))
    elapsed = b['utc'] - a['utc']
    delta = int(current['CPUUsageNSec']) - int(previous['CPUUsageNSec'])
    memory = int(current['MemoryCurrent'])
    if (a['host'] != b['host'] or a['boot'] != b['boot'] or not 0 < elapsed <= 335
            or not previous['InvocationID'] or previous['InvocationID'] != current['InvocationID']
            or previous['ActiveState'] != 'active' or current['ActiveState'] != 'active'
            or delta < 0 or memory < 0 or previous['NRestarts'] != current['NRestarts']):
        raise ValueError('Agent discontinuity')
    return dict(core_pct=delta / (elapsed * 10**7), agent_mib=memory / 2**20)


def phase(sample):
    unit = 'nautobot-protection' if sample['host'] == PILOT else 'uptime-kuma-backup'
    return sample['units'][unit + '.service']['ActiveState']


def summarize(records, start, baseline=False):
    """Retain physical costs even for failed application checks. Never interpolate."""
    holds = []
    series = {h: {} for h in HOSTS}
    prior = {}
    seen = set()
    identities = {}
    names = {'nautobot-' + n for n in WORKLOADS}
    last_slot = -1
    for rec in records:
        i = rec['index']
        if type(i) is not int or i not in range(289) or i <= last_slot or rec['scheduled'] != start + 300 * i:
            raise ValueError('duplicate or off-grid slot')
        last_slot = i
        seen.add(i)
        bad = bool(rec['errors'])
        if rec['errors']:
            holds.append([i, 'reported failure'])
        for host in HOSTS:
            r = rec['samples'].get(host)
            if not r or r['host'] != host or not -2 <= r['utc'] - rec['scheduled'] <= 30:
                bad = True
                holds.append([i, host, 'missing or late'])
                prior.pop(host, None)
                continue
            unit = r['units']['netdata.service']
            measured = host == PARENT or not baseline
            identity = (r['boot'], r['disk'], unit.get('InvocationID'))
            if not baseline and (r['host'] == PILOT and set(r['workloads']) == names):
                for name, w in r['workloads'].items():
                    ident = (w.get('container'), w.get('path'))
                    if not all(ident) or identities.setdefault(name, ident) != ident:
                        bad = True
                        holds.append([i, name, 'payload identity unavailable or changed'])
            if identities.setdefault(host, identity) != identity:
                holds.append([i, host, 'identity changed'])
                bad = True
            if measured and (unit['ActiveState'] != 'active' or not unit.get('InvocationID')):
                bad = True
                holds.append([i, host, 'inactive Agent'])
            if set(r['health']) != {'-4', '-6'} or any(
                    code != 200 or rc or not isfinite(t) or t <= 0 for code, t, rc in r['health'].values()):
                holds.append([i, host, 'HTTPS'])
                bad = True
            if phase(r) != 'inactive':
                bad = True
                holds.append([i, host, 'backup requires correlation'])
            if r['failed_count'] or r['throttling'] != 'throttled=0x0':
                bad = True
                holds.append([i, host, 'service or throttle'])
            if host == PILOT and (set(r['workloads']) != names or
                                  not all(w['running'] for w in r['workloads'].values())):
                bad = True
                holds.append([i, host, 'workload unavailable'])
            if host in prior and prior[host][0] == i - 1:
                old = prior[host][1]
                try:
                    values = interval(old, r)
                    if any(values[k] != 0 for k in ('pswpin', 'pswpout', 'oom_kill')):
                        bad = True
                        holds.append([i, host, 'swap or OOM'])
                    if measured:
                        try:
                            values.update(agent(old, r))
                        except (ValueError, TypeError, KeyError):
                            bad = True
                            holds.append([i, host, 'Agent discontinuity'])
                except (ValueError, KeyError, TypeError) as exc:
                    bad = True
                    holds.append([i, host, str(exc)])
                else:
                    clock = datetime.fromtimestamp(rec['scheduled'], ZONE).strftime('%H:%M')
                    series[host][i] = (clock, values, not prior[host][2])
            prior[host] = i, r, False
        if bad:
            for host in HOSTS:
                if i in series[host]:
                    clock, values, _ = series[host][i]
                    series[host][i] = (clock, values, False)
                if host in prior:
                    prior[host] = i, prior[host][1], True
    paired = series[PILOT].keys() & series[PARENT].keys()
    for host in HOSTS:
        for i in series[host].keys() - paired:
            clock, values, _ = series[host][i]
            series[host][i] = (clock, values, False)
    return series, dict(paired_intervals=len(paired), slots=len(seen), missing=sorted(set(range(289)) - seen), review=holds)


def report(records, start, baseline=False, reference=None):
    series, evidence = summarize(records, start, baseline)
    evidence['hosts'] = {}
    for host, entries in series.items():
        metrics = {key: stats([v[key] for _, v, _ in entries.values() if key in v])
                   for key in sorted({k for _, v, _ in entries.values() for k in v})}
        evidence['hosts'][host] = dict(intervals=len(entries), metrics=metrics)
        if reference:
            def unique(data):
                counts = Counter(t for t, _, _ in data.values())
                return {t: v for t, v, eligible in data.values() if eligible and counts[t] == 1}
            prior, current = unique(reference[host]), unique(entries)
            shared = prior.keys() & current.keys()
            evidence['hosts'][host]['matched_context'] = {
                k: stats([current[t][k] - prior[t][k] for t in shared])
                for k in ('busy_pct', 'available_mib', 'disk_busy_pct', 'iowait_pct')}
    return evidence


def load(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream if line.strip()]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('--day', type=Path)
    parser.add_argument('--start', type=int)
    args = parser.parse_args()
    if bool(args.day) != (args.start is not None):
        parser.error('supply day and independently admitted start together')
    rows = load(args.baseline)[1:]
    start = rows[0]['scheduled']
    if args.day is not None:
        base, _ = summarize(rows, start, baseline=True)
        result = report(load(args.day), args.start, reference=base)
    else:
        result = report(rows, start, baseline=True)
    print(json.dumps(result, allow_nan=False, sort_keys=True))
