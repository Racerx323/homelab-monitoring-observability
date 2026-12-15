"""Offline observation admission, interval and native comparison boundaries."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import native_compare as native
import pilot_observe as obs
import pilot_sample as sample


def row(host, timestamp, boot='1' * 36):
    pilot = host == sample.PILOT
    backup = 'nautobot-protection' if pilot else 'uptime-kuma-backup'
    workloads = {'nautobot-' + name: {'running': True} for name in
                 ('web', 'worker', 'scheduler', 'postgresql', 'redis')} if pilot else {}
    units = {name + '.service': {'ActiveState': 'active'} for name in workloads}
    units[backup + '.service'] = dict(LoadState='loaded', ActiveState='inactive', Result='success')
    units[backup + '.timer'] = {'ActiveState': 'active'}
    units['netdata.service'] = dict(LoadState='not-found' if pilot else 'loaded', ActiveState='active')
    return dict(host=host, boot=boot, utc=timestamp, failed_count=0, throttling='throttled=0x0',
                health={'-4': [200, .1, 0], '-6': [200, .1, 0]}, units=units, workloads=workloads,
                vm={'oom_kill': 0}, memory_kib={'MemAvailable': 6000000})


class Pilot(unittest.TestCase):
    def test_schedule(self):
        clock = [0]

        def wait(seconds):
            clock[0] += seconds

        with tempfile.TemporaryFile('w+') as log, patch.object(obs, 'collect',
                side_effect=lambda h, *args: row(h, clock[0])), patch.object(obs.time, 'sleep', wait), \
                patch.object(obs.time, 'monotonic', lambda: clock[0]), patch.object(obs.time, 'time', lambda: clock[0]):
            obs.observe(300, None, None, log)
            log.seek(0)
            rows = [json.loads(line) for line in log]
            self.assertEqual([r['scheduled'] for r in rows], list(range(300, 86701, 300)))
            self.assertTrue(all(set(r['samples']) == set(obs.TARGETS) for r in rows))

    def test_identity_and_time(self):
        h = sample.PILOT
        r = row(h, 300)
        self.assertFalse(obs.check(r, h, 'initial', 300))
        self.assertFalse(obs.check(row(h, 300, '2' * 36), h, 'initial', 300))
        for host, boot, at in [(sample.PARENT, 'initial', 300), (h, '2' * 36, 300), (h, 'initial', 0)]:
            with self.assertRaises(ValueError):
                obs.check(r, host, boot, at)
        with patch.object(sample.socket, 'gethostname', return_value=h):
            with self.assertRaisesRegex(ValueError, 'boot mismatch'):
                sample.sample(h, 'not-the-current-boot')

    def test_protection(self):
        r = row(sample.PILOT, 300)
        r['units']['nautobot-web.service']['ActiveState'] = 'inactive'
        r['health']['-4'] = [503, .1, 0]
        with self.assertRaises(ValueError):
            obs.check(r, sample.PILOT, 'initial', 300)
        r['units']['nautobot-protection.service']['ActiveState'] = 'activating'
        self.assertTrue(obs.check(r, sample.PILOT, 'initial', 300))
        r['workloads']['nautobot-redis']['running'] = False
        with self.assertRaises(ValueError):
            obs.check(r, sample.PILOT, 'initial', 300)

    def test_missed_slot(self):
        with tempfile.TemporaryFile('w+') as log, patch.object(obs, 'collect') as collector, \
                patch.object(obs.time, 'time', return_value=100), patch.object(obs.time, 'sleep'):
            with self.assertRaisesRegex(RuntimeError, 'slot 0'):
                obs.observe(0, None, None, log)
            collector.assert_not_called()
            log.seek(0)
            self.assertIn('controller', json.load(log)['errors'])

    def test_native_drift(self):
        with self.assertRaisesRegex(ValueError, 'sources drift'):
            native.pilot_sources({'/etc/apt/sources.list': 'changed'})
        with patch.object(native.socket, 'gethostname', return_value='j1-svmf'):
            with self.assertRaisesRegex(ValueError, 'pilot hostname'):
                native.state(True)
        with patch.object(native.socket, 'gethostname', return_value='j2-svpi4mf'), \
                patch.object(native, 'run', side_effect=['active', '999', 'active\n' * 5, 'changed']):
            with self.assertRaisesRegex(ValueError, 'inventory drift'):
                native.state(True)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, 'pilot members'):
                native.compare(Path(tmp), io.BytesIO(), [], (), True)
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                native.receive(io.BytesIO(b'x'), Path(tmp) / 'file', 1, '0' * 64)
