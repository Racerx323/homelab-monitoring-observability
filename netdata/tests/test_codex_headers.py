import io
from pathlib import Path
import stat
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import codex_headers as helper


class Headers(unittest.TestCase):
    @patch.object(helper.subprocess, 'run')
    def test_single_lookup(self, run):
        run.return_value.stdout = b'example-not-a-token\n'
        self.assertEqual(helper.headers(), {'Authorization': 'Bearer example-not-a-token'})
        args, kwargs = run.call_args
        self.assertEqual(args[0][1:4], ['secrets', 'get', 'NETDATA_CLOUD_MCP_TOKEN'])
        self.assertEqual(set(kwargs['env']), {'HOME', 'PATH'})
        self.assertTrue(kwargs['check'])

    @patch.object(helper.subprocess, 'run')
    def test_closed(self, run):
        with patch.object(sys, 'argv', ['helper']), patch.object(helper.os, 'fstat') as info, \
                patch('sys.stdout', new_callable=io.StringIO) as out, \
                patch('sys.stderr', new_callable=io.StringIO) as err:
            info.return_value.st_mode = stat.S_IFREG
            self.assertEqual(helper.main(), 1)
            run.assert_not_called()
            info.return_value.st_mode = stat.S_IFIFO
            for bad in (b'', b'example-not-a-token\r\nOther: value', b'example-not-a-token\n\n'):
                run.return_value.stdout = bad
                self.assertEqual(helper.main(), 1)
            run.side_effect = subprocess.TimeoutExpired('example-not-a-token', 12)
            self.assertEqual(helper.main(), 1)
            self.assertEqual(out.getvalue(), '')
            self.assertNotIn('example-not-a-token', err.getvalue())
