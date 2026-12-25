import io
from pathlib import Path
import runpy
import subprocess
import unittest
from unittest.mock import patch


serve = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'unbound/netdata-unbound.py'))['serve']


class StatsOnly(unittest.TestCase):
    @patch('subprocess.run')
    def test_fixed_command(self, run):
        output = io.BytesIO()
        for line in (b'UBCT1 stats\n', b'UBCT1 stop\n', b'UBCT1 stats_noreset extra\n', b''):
            serve(io.BytesIO(line), output)
        run.assert_not_called()
        run.return_value.stdout = b'total.num.queries=42\n'
        serve(io.BytesIO(b'UBCT1 stats_noreset\nUBCT1 stop\n'), output)
        run.assert_called_once_with(
            ['/usr/sbin/unbound-control', '-s', '/run/unbound.ctl', 'stats_noreset'],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, timeout=2, check=True)
        self.assertEqual(output.getvalue(), run.return_value.stdout)
