"""Local W-041 checks. No SSH, container runtime or service manager."""
from copy import deepcopy
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_pilot import row, sample
import pilot_window as window
from render import WORKLOADS

NAMES = ['nautobot-' + role for role in WORKLOADS]


class Window(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        output = []
        for i, name in enumerate(NAMES, 1):
            cid = f'{i:064x}'
            output.append(f'{name} {cid} {i} 0 true')
            path = f'/user.slice/user-42.slice/user@42.service/app.slice/{name}.service/libpod-payload-{cid}'
            directory = self.root / path[1:]
            directory.mkdir(parents=True)
            (self.root / str(i)).mkdir()
            (self.root / str(i) / 'cgroup').write_text('0::' + path)
            (directory / 'cpu.stat').write_text('usage_usec 100')
            (directory / 'memory.stat').write_text('file 100')
            (directory / 'memory.current').write_text('1048576')
            (directory / 'memory.events').write_text('oom_kill 0')
        self.output = '\n'.join(output)
        with patch.object(sample, 'read', return_value=self.output):
            self.payload = sample.payloads([], '42', NAMES, self.root, self.root)

    def test_sweep(self):
        with patch.object(sample, 'read', side_effect=[self.output, self.output.replace(' 1 0', ' 1 1')]):
            with self.assertRaisesRegex(ValueError, 'changed'):
                sample.payloads([], '42', NAMES, self.root, self.root)
        with patch.object(sample, 'read', return_value=self.output.replace('0001 ', '0009 ')):
            with self.assertRaisesRegex(ValueError, 'mismatch'):
                sample.payloads([], '42', NAMES, self.root, self.root)

    def boundary(self, index):
        utc = 1000 + index * 60
        r = row(sample.PILOT, utc) | deepcopy(self.payload)
        r.update(sweep_start=utc * 10**9, sweep_end=utc * 10**9 + 5000, sweep_utc=utc * 10**9,
                 disk='sda', sectors_and_busy_ms=[0, 0, index], temperature_mC=55000,
                 free_bytes={p: 15 * 2**30 for p in ('/', '/var/lib', '/var/cache', '/var/log')},
                 cpu=[index, 0, 0, 99 * index, 0, 0, 0, 0], vm=dict(oom_kill=0, pswpin=0, pswpout=0))
        for item in r['workloads'].values():
            item['cpu_usec'] += index * 30000000
        unit = r['units']['netdata.service']
        if index in (2, 3, 4):
            unit.update(LoadState='loaded', InvocationID='a' * 32, NRestarts='0')
        else:
            unit.update(LoadState='masked', ActiveState='inactive')
        return r

    def test_window(self):
        rows = [self.boundary(i) for i in range(6)]
        boot = rows[0]['boot']
        pairs = window.compare(rows, boot)
        self.assertEqual(len(pairs), 2)
        for pair in pairs:
            self.assertEqual(set(pair['values']), set(NAMES))
            for values in pair['values'].values():
                self.assertEqual((values['cpu_percent'], values['memory_mib']), (50, 1))
        self.assertEqual(window.compare(rows[:-1], boot, complete=False), pairs)
        with self.assertRaises(ValueError):
            window.compare(rows[:-1], boot)
        bad = deepcopy(rows)
        bad[3]['workloads'][NAMES[0]]['pid'] += 100
        with self.assertRaisesRegex(ValueError, 'workload changed'):
            window.compare(bad, boot)
        bad = deepcopy(rows)
        item = bad[3]['workloads'][NAMES[0]]
        item['container'] = 'f' * 64
        item['path'] = item['path'][:-64] + item['container']
        with self.assertRaisesRegex(ValueError, 'identity drift'):
            window.compare(bad, boot)
        for i, change in [(2, dict(boot='2' * 36)), (1, dict(host=sample.PARENT)),
                          (3, dict(sweep_utc=1120 * 10**9)), (4, dict(sweep_end=1241 * 10**9)),
                          (2, dict(vm=dict(rows[2]['vm'], pswpin=1)))]:
            bad = deepcopy(rows)
            bad[i].update(change)
            with self.assertRaises(ValueError):
                window.compare(bad, boot)
        for i, change in [(2, dict(ActiveState='inactive')), (3, dict(InvocationID='b' * 32)),
                          (3, dict(LoadState='masked')), (5, dict(ActiveState='active'))]:
            bad = deepcopy(rows)
            bad[i]['units']['netdata.service'].update(change)
            with self.assertRaises(ValueError):
                window.compare(bad, boot)

    def test_restore(self):
        file = self.root / 'netdata.conf'
        original = b'[plugins]\n    statsd = no\n'
        file.write_bytes(original)
        file.chmod(0o640)
        owner = os.getuid(), os.getgid()

        def change(restore, guard=lambda: True):
            return window.replace_config(file, original, window.identity(self.payload),
                                         owner, restore=restore, guard=guard)

        self.assertTrue(change(False))
        candidate = file.read_bytes()
        self.assertTrue(candidate.startswith(original + b'\n[plugin:cgroups]'))
        self.assertTrue(change(True))
        self.assertEqual(file.read_bytes(), original)
        self.assertFalse(change(True))
        self.assertTrue(change(False))
        with self.assertRaisesRegex(ValueError, 'guard'):
            change(True, iter([True, False]).__next__)
        self.assertEqual(file.read_bytes(), candidate)

        def drift():
            file.write_bytes(b'foreign')
            return True

        with self.assertRaisesRegex(ValueError, 'changed'):
            change(True, self.second(drift))
        self.assertEqual(file.read_bytes(), b'foreign')
        with self.assertRaisesRegex(ValueError, 'drift'):
            change(True)
        self.assertFalse(list(self.root.glob('.pilot-*')))
        alias = self.root / 'alias'
        os.link(file, alias)
        with self.assertRaisesRegex(ValueError, 'metadata'):
            change(True)
        alias.unlink()
        file.chmod(0o644)
        with self.assertRaisesRegex(ValueError, 'metadata'):
            change(True)
        file.unlink()
        file.symlink_to(self.root / '1/cgroup')
        with self.assertRaisesRegex(ValueError, 'metadata'):
            change(True)

    @staticmethod
    def second(action):
        calls = iter([lambda: True, action])
        return lambda: next(calls)()
