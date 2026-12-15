import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bind_parent import checked, verify_state


class Binding(unittest.TestCase):
    def test_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'receipt'
            path.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'digest drift'):
                checked(path, '0' * 64)

    def test_baseline_and_recovery(self):
        before = 'dpkg\tarm64\t1\tii \n'
        expected = {'netdata': ['2.13.0', 'arm64']}
        installed = before + 'netdata\tarm64\t2.13.0\thi \n'
        verify_state(expected, before, before, False)
        verify_state(expected, before, installed, True)
        for prior, actual, reverse in [
                (installed, installed, False),
                (before, installed, False),
                (before, before, True),
                (before, installed.replace('2.13.0', '2.12.0'), True),
                (before, installed.replace('hi ', 'iU '), True),
                (before, installed + 'other\tarm64\t1\tii \n', True)]:
            with self.assertRaises(ValueError):
                verify_state(expected, prior, actual, reverse)
