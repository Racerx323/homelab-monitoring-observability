import base64
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import proxy_receiver as receiver


class Receiver(unittest.TestCase):
    def test_existing_peers(self):
        with patch.object(receiver.subprocess, 'check_output') as ss:
            ss.return_value = '[fd36:5aa8:6971:1::75]:1234\n'
            self.assertFalse(receiver.healthy())
            ss.return_value += '[fd36:5aa8:6971:1::170]:4567\n'
            self.assertTrue(receiver.healthy())

    def test_restart_failure(self):
        payload = json.dumps([{k: base64.b64encode(x).decode() for k in receiver.FILES}
                              for x in (b'old', b'new')]).encode()
        with patch.object(receiver.sys, 'stdin') as stdin, patch.object(receiver.socket, 'gethostname',
                return_value='J1-SVMF'), patch.object(receiver, 'healthy', return_value=True), patch.object(
                receiver, 'check') as check, patch.object(receiver, 'replace') as change, patch.object(
                receiver, 'restart', side_effect=[RuntimeError('start'), None]), patch.object(
                receiver.os.path, 'lexists', return_value=False), patch.object(Path, 'read_text', return_value='boot'):
            for boot, reason in [('other', 'mismatch'), ('boot', 'drift'), ('boot', 'start')]:
                stdin.buffer = io.BytesIO(payload)
                check.side_effect = RuntimeError('drift') if reason == 'drift' else None
                with self.assertRaisesRegex(RuntimeError, reason):
                    receiver.main(boot, receiver.digest(payload))
                if reason != 'start':
                    change.assert_not_called()
            self.assertEqual([c.args[1:] for c in change.call_args_list],
                             [(b'old', b'new')]*2 + [(b'new', b'old')]*2)
