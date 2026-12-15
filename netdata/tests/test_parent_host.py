"""Local qualification of W-029 state transitions. Never call the system manager."""
from contextlib import ExitStack
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import parent_host as host


class ParentHost(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.stage = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.boot = self.stage / 'boot'
        self.boot.write_text('current')
        self.mask = self.stage / 'netdata.service'
        self.previous = self.stage / 'prior.timer'
        self.previous.symlink_to('/dev/null')
        self.files = self.stage / 'etc'
        self.files.mkdir()
        self.states = {'timer': 'active'}
        self.data = dict(start=int(time.time()), boot='current', inventory='before', stopped=[],
                         timers=self.states.copy(), owned={}, masks=[str(self.previous)], hashes={})
        for name in ('key', 'source'):
            (self.stage / name).write_text(name)
            self.data['hashes'][name] = host.digest(self.stage / name)

        def command(*args):
            self.assertEqual(args[0], 'systemctl')
            if args[1] in ('start', 'stop'):
                self.states[args[2]] = 'active' if args[1] == 'start' else 'inactive'
            else:
                self.assertEqual(args[1], 'daemon-reload')

        stack.enter_context(patch.multiple(host, BOOT=self.boot, MASKS=(self.previous, self.mask),
                                         POLICY=self.stage / 'policy', SOURCE=self.files / 'source',
                                         KEY=self.files / 'key', run=command, active=self.states.get,
                                         idle=lambda: None, absent=lambda: None, masked=lambda: None,
                                         inventory=lambda: 'before'))

    def test_pre_apt_and_reboot(self):
        host.continuity('current', self.data['start'], 1200)
        with patch.object(host, 'inventory', return_value='drift'), self.assertRaises(ValueError):
            host.controls(self.stage, self.data)
        self.assertEqual(self.states, {'timer': 'active'})
        self.assertFalse(self.mask.is_symlink())
        host.controls(self.stage, self.data)
        host.publish(self.stage, self.data)
        self.boot.write_text('changed')
        with self.assertRaisesRegex(ValueError, 'boot changed'):
            host.restore(self.stage, self.data)
        self.assertTrue(self.mask.is_symlink())
        self.boot.write_text('current')
        self.assertEqual(host.restore(self.stage, self.data), 'restored')
        self.assertEqual(self.states, {'timer': 'active'})
        self.assertTrue(self.previous.is_symlink())
        self.assertFalse(self.mask.is_symlink())
        self.assertFalse(list(self.files.iterdir()))

    def test_drift_and_uncertainty(self):
        host.controls(self.stage, self.data)
        host.publish(self.stage, self.data)
        (self.files / 'source').write_text('foreign')
        with self.assertRaisesRegex(ValueError, 'foreign control'):
            host.restore(self.stage, self.data)
        self.assertTrue(self.mask.is_symlink())
        (self.files / 'source').write_text('source')
        (self.stage / 'entered').touch()
        with self.assertRaisesRegex(ValueError, 'retain masks'):
            host.restore(self.stage, self.data)
        self.assertEqual(self.states['timer'], 'inactive')
        (self.stage / 'holds-verified').touch()
        self.assertEqual(host.restore(self.stage, self.data), 'contained')
        self.assertTrue(self.mask.is_symlink())
        self.assertEqual((self.files / 'source').read_text(), 'source')

    def test_complete_inventory(self):
        manifest = ROOT.parent / 'changes/2026-12-14-netdata/parent-review.yaml'
        archives = yaml.safe_load(manifest.read_text())['archives_sha256']
        before = 'dpkg\tarm64\t1\tii \n'
        current = before
        for file in archives:
            name, version, arch = file[:-4].split('_')
            status = 'hi ' if name.startswith('netdata') else 'ii '
            current += f'{name}\t{arch}\t{version}\t{status}\n'
        self.assertEqual(len(host.verify_added(before, current, archives, True)), 17)
        with self.assertRaises(ValueError):
            host.verify_added(before, current.replace('hi ', 'ii ', 1), archives, True)
        with self.assertRaises(ValueError):
            host.verify_added(before, current[len(before):], archives, True)
