"""Offline calculations only. No operation timing or target actions."""
import unittest
from test_pilot import row
import pilot_cost as cost


def slot(i):
    t = i * 300
    pair = {}
    for host in cost.HOSTS:
        r = row(host, t)
        r.update(cpu=[i, 0, 0, 9*i, 0, 0, 0, 0], disk='disk',
                 sectors_and_busy_ms=[0, 0, 3000*i], temperature_mC=50000,
                 free_bytes={p: 20 * 2**30 for p in ('/', '/var/log', '/var/lib', '/var/cache')})
        r['vm'].update(pswpin=0, pswpout=0)
        r['units']['netdata.service'].update(LoadState='loaded', InvocationID='agent',
            CPUUsageNSec=30000000000*i, MemoryCurrent=100*2**20, NRestarts='0')
        for name, item in r['workloads'].items():
            item.update(container=name, path='/' + name)
        pair[host] = r
    return dict(index=i, scheduled=t, errors={}, samples=pair)


class Costs(unittest.TestCase):
    def test_full_and_gap(self):
        records = [slot(i) for i in range(289)]
        result = cost.report(records, 0)
        self.assertEqual(result['review'], [])
        for host in cost.HOSTS:
            self.assertEqual(result['hosts'][host]['metrics']['core_pct']['p95'], 10)
        del records[10]
        result = cost.report(records, 0)
        self.assertEqual(result['missing'], [10])
        self.assertEqual(result['hosts'][cost.PILOT]['intervals'], 286)

    def test_drift(self):
        for field, value in [('InvocationID', 'new'), ('CPUUsageNSec', -1)]:
            a, b = slot(0), slot(1)
            b['samples'][cost.PILOT]['units']['netdata.service'][field] = value
            result = cost.report([a, b], 0)
            self.assertNotIn('core_pct', result['hosts'][cost.PILOT]['metrics'])
            self.assertTrue(result['review'])

    def test_failure_keeps_cost_and_excludes_context(self):
        records = [slot(i) for i in range(5)]
        r = records[1]['samples'][cost.PILOT]
        r['units']['nautobot-protection.service']['ActiveState'] = 'active'
        r['health']['-6'][0] = 503
        series, evidence = cost.summarize(records, 0)
        self.assertIn([1, cost.PILOT, 'HTTPS'], evidence['review'])
        self.assertIn('core_pct', series[cost.PILOT][1][1])
        self.assertNotIn('https-6_ms', series[cost.PILOT][1][1])
        self.assertFalse(series[cost.PILOT][2][2])
        self.assertTrue(series[cost.PILOT][3][2])
        records[3]['samples'][cost.PILOT]['health']['-4'][0] = 503
        result = cost.report(records, 0, reference=series)
        self.assertIsNone(result['hosts'][cost.PILOT]['matched_context']['busy_pct'])
