from datetime import datetime, timedelta
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fleet_release as fleet


class Weekly(unittest.TestCase):
    def test_check(self):
        now = datetime(2026, 12, 28, 9, 15, tzinfo=fleet.ZONE)
        healthy = {name: ['1', '1'] for name in fleet.HOSTS}
        with tempfile.TemporaryDirectory() as folder, patch.object(fleet, 'send') as send, patch.object(
                fleet, 'inspect', return_value=healthy) as inspect:
            state = Path(folder)
            fleet.check(state, now - timedelta(minutes=1))
            inspect.assert_not_called()
            fleet.check(state, now)
            send.assert_not_called()
            inspect.return_value = dict(healthy, unknown=None)
            self.assertEqual(fleet.check(state, now + timedelta(days=7)), 1)
            fleet.check(state, now + timedelta(days=8))
            send.assert_called_once()
            inspect.return_value = healthy
            fleet.check(state, now + timedelta(days=14))
            self.assertIn('recovered', send.call_args.args[0])
            inspect.return_value = dict(healthy, child=['1', '2'])
            send.side_effect = TimeoutError()
            with self.assertRaises(TimeoutError):
                fleet.check(state, now + timedelta(days=21))
            with self.assertRaises(RuntimeError):
                fleet.check(state, now + timedelta(days=22))
            self.assertEqual(send.call_count, 3)


class PatchWave(unittest.TestCase):
    def test_delta(self):
        from upgrade_wave import patch_delta
        text = 'Inst netdata [2.1.1] (2.1.2 local [arm64])\nConf netdata (2.1.2 local [arm64])'
        self.assertEqual(patch_delta(text, {'netdata'}, '2.1.1', '2.1.2'), text.splitlines())
        for bad in (text+'\nRemv other', text.replace('2.1.2', '2.1.1')):
            with self.assertRaises(ValueError):
                patch_delta(bad, {'netdata'}, '2.1.1', '2.1.2')

    def test_stop(self):
        import fleet_upgrade as upgrade
        wave = {'hosts': {name: {'stage': 'sample', 'review': '{"delta": []}'} for name in fleet.HOSTS}}
        with tempfile.TemporaryDirectory() as folder, patch.object(upgrade, 'remote') as remote, patch.object(
                upgrade, 'streams', return_value=True), patch.object(upgrade, 'stage') as stage:
            marker = Path(folder)/'consumed'
            upgrade.execute(wave, marker, lambda _: '')
            remote.assert_not_called()
            self.assertFalse(marker.exists())
            stage.side_effect = [None, None, None, RuntimeError()]
            with self.assertRaises(RuntimeError):
                upgrade.execute(wave, marker, lambda _: 'APPLY')
            self.assertEqual(stage.call_count, 4)
            with self.assertRaises(FileExistsError):
                upgrade.execute(wave, marker, lambda _: 'APPLY')
