import configparser
from pathlib import Path
import sys
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap_parent as guard
import render


class Bootstrap(unittest.TestCase):
    def test_configuration(self):
        review = yaml.safe_load((ROOT.parent / 'changes/2026-12-14-netdata/parent-review.yaml').read_text())
        normal = render.render('svmf', review['access'])
        original = normal['netdata.conf'].encode().removesuffix(b'\n[plugins]\n    statsd = no\n')
        self.assertEqual(normal['netdata.conf'].encode(), guard.lan(original))
        self.assertEqual(guard.digest(normal['stream.conf'].encode()), guard.STREAM)
        isolated = guard.bootstrap(original)
        before, after = configparser.ConfigParser(), configparser.ConfigParser()
        before.read_string(normal['netdata.conf'])
        after.read_string(isolated.decode())
        self.assertEqual(after['plugins']['statsd'], 'no')
        web = after['web']
        self.assertEqual(web['bind to'], '127.0.0.1:19998=dashboard^SSL=force')
        for field in ('allow connections from', 'allow dashboard from', 'allow streaming from'):
            self.assertEqual(web[field], '!localhost !*')
        for key in ('bind to', 'allow connections from', 'allow dashboard from'):
            web[key] = before['web'][key]
        self.assertEqual(before, after)
        self.assertEqual(guard.digest(original), review['render_sha256']['netdata.conf'])
        with self.assertRaises(ValueError):
            guard.bootstrap(isolated)

    def test_sockets(self):
        def row(addr, pid=42):
            return f'LISTEN 0 128 {addr} *:* users:(("netdata",pid={pid},fd=5))\n'
        good = row('127.0.0.1:19998')
        guard.listeners(good + row('*:443', 99), 42, 'bootstrap')
        for addr in ('127.0.0.1:8125', '[::1]:8125'):
            with self.assertRaises(ValueError):
                guard.listeners(good + row(addr), 42, 'bootstrap')
            with self.assertRaises(ValueError):
                guard.check_udp(row(addr).replace('LISTEN', 'UNCONN'), 42)
        guard.check_udp(row('127.0.0.1:53', 99).replace('LISTEN', 'UNCONN'), 42)
        lan = ''.join(map(row, guard.LAN))
        guard.listeners(lan, 42, 'lan')
        for bad in ('', lan, row('*:19998'), row('[::]:19998'), row(guard.LOOPBACK, 43),
                    good + row('127.0.0.1:19999'), good + row('*:20000')):
            with self.assertRaises(ValueError):
                guard.listeners(bad, 42, 'bootstrap')
        with self.assertRaises(ValueError):
            guard.listeners(good, 42, 'lan')
