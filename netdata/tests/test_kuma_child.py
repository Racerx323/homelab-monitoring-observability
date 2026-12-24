"""W-007 memory phase decisions. No host or package operations."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kuma_child


class InstallationPressure(unittest.TestCase):
    def setUp(self):
        self.data = dict(start=0, boot='boot', row=self.row(24538))

    @staticmethod
    def row(out, oom=0, kuma='original'):
        return dict(kuma=kuma, counters=dict(pswpout=out, oom_kill=oom))

    def check(self, row, phase):
        with patch.object(kuma_child.host, 'continuity'), patch.object(kuma_child, 'observe', return_value=row):
            kuma_child.check(self.data, phase)

    def test_spike_then_stable(self):
        self.check(self.row(24538), 'admission')
        self.check(self.row(39743), 'installed')
        self.check(self.row(39743), 'final')
        with self.assertRaisesRegex(ValueError, 'continued swap-out'):
            self.check(self.row(39744), 'final')

    def test_other_limits_unchanged(self):
        with self.assertRaisesRegex(ValueError, 'before installation'):
            self.check(self.row(24539), 'admission')
        with self.assertRaisesRegex(ValueError, 'OOM'):
            self.check(self.row(39743, oom=1), 'installed')
        with self.assertRaisesRegex(ValueError, 'Kuma restarted'):
            self.check(self.row(39743, kuma='replacement'), 'installed')
