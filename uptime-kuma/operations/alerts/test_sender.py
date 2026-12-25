import json
import unittest
from unittest.mock import patch

import sender
import namespace


class Sender(unittest.TestCase):
    def test_namespace(self):
        state = 'true bridge /run/netns/netns-abcd 100\n'
        with patch.object(namespace.subprocess, 'check_output', side_effect=[
                state, 'uptime-kuma\n', state, 'uptime-kuma\nother\n', '101', state]), patch.object(
                namespace.os.path, 'samefile', side_effect=[True, False, True, False, True, True, True]):
            self.assertEqual(namespace.namespace(), '/run/netns/netns-abcd')
            with self.assertRaises(ValueError):
                namespace.namespace()
            with self.assertRaises(ValueError):
                namespace.namespace()

    def test_route(self):
        with patch.object(sender, 'authorization', return_value='synthetic'), patch.object(
                sender, 'HTTPSConnection') as client:
            for code in (200, 424, 301, 401, 503):
                connection = client.return_value
                connection.getresponse.return_value.status = code
                data = json.dumps(dict(body='line\n"quote"', type='failure', format='text'))
                self.assertEqual(sender.deliver(data), code if code in (200, 424) else 502)
                client.assert_called_once_with('apprise.local.theama.co', timeout=12)
                connection.request.assert_called_once()
                self.assertEqual(connection.request.call_args.args[:2], ('POST', '/notify/apprise'))
                sent = json.loads(connection.request.call_args.args[2])
                self.assertEqual(sent, dict(json.loads(data), title='Uptime Kuma DOWN'))
                client.reset_mock()
            connection.getresponse.return_value.status = 200
            sender.deliver(json.dumps(dict(body='Recovered', type='success', format='text')))
            self.assertEqual(json.loads(connection.request.call_args.args[2])['title'], 'Uptime Kuma UP')
            client.reset_mock()
            with self.assertRaises(ValueError):
                sender.deliver(json.dumps(dict(body='x', type='success', format='text', title='override')))
            with self.assertRaises(ValueError):
                sender.deliver('{"url":"other"}')
            client.assert_not_called()

    def test_systemd_credential(self):
        from types import SimpleNamespace
        from pathlib import Path
        st = SimpleNamespace(st_mode=0o100440, st_uid=0, st_gid=0, st_nlink=1)
        path = Path('/run/credentials/kuma-alerts.service')
        self.assertTrue(sender.private_credential(st, path))
        self.assertFalse(sender.private_credential(st, Path('/tmp')))
        for key, value in [('st_mode', 0o100444), ('st_gid', 1000),
                           ('st_uid', 1000), ('st_nlink', 2)]:
            altered = SimpleNamespace(**(vars(st) | {key: value}))
            self.assertFalse(sender.private_credential(altered, path))
