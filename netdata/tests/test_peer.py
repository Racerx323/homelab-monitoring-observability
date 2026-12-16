from pathlib import Path
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import prepare_peer as peer


class Peer(unittest.TestCase):
    def test_receiver(self):
        key = str(uuid4())
        peers = {peer.CHILD: {'sources': peer.SOURCES, 'key': key}}
        child = peer.render(peer.CHILD, {'peers': peers})
        before = peer.render('svmf', {'admins': peer.ADMINS, 'peers': {}})
        after = peer.render('svmf', {'admins': peer.ADMINS, 'peers': peers})
        self.assertEqual(peer.verify_pair(before, after, child), key)
        for name, old, new in [('netdata.conf', 'allow dashboard from =', 'allow dashboard from = *'),
                               ('stream.conf', key, str(uuid4())),
                               ('stream.conf', peer.SOURCES[0], '*')]:
            changed = dict(after)
            self.assertIn(old, changed[name])
            changed[name] = changed[name].replace(old, new)
            with self.assertRaises(ValueError):
                peer.verify_pair(before, changed, child)
        a, b = [{n: x[n] for n in peer.FILES} for x in (before, after)]
        self.assertEqual(peer.recovery_state(a, a, b), 'baseline')
        self.assertEqual(peer.recovery_state(b, a, b), 'paired')
        for name in peer.FILES:
            with self.assertRaises(ValueError):
                peer.recovery_state({**a, name: b[name]}, a, b)

    def test_child(self):
        row = 'LISTEN 0 128 {} *:* users:(("netdata",pid=42,fd=7))'
        tcp = '\n'.join(row.format(ip + ':19999') for ip in ('127.0.0.1', '[::1]'))
        args = dict(host=peer.CHILD, active=True, unit=('active', 'disabled'),
                    masks=('masked', 'masked'), pid=42, tcp=tcp, udp='')
        for _ in range(2):
            boot = str(uuid4())
            args.update(admitted_boot=boot, boot=boot)
            peer.check_child(**args)
        for change in [dict(host='svmf'), dict(boot=str(uuid4())), dict(pid=43),
                       dict(tcp=tcp.replace('127.0.0.1', '*')),
                       dict(tcp=tcp + '\n' + row.format('*:8125')),
                       dict(udp='UNCONN 0 0 *:8125 *:*'), dict(masks=('masked', 'enabled'))]:
            with self.assertRaises(ValueError):
                peer.check_child(**{**args, **change})
        args.update(active=False, unit=('inactive', 'masked'), pid=0)
        with self.assertRaises(ValueError):
            peer.check_child(**args)
        peer.check_child(**{**args, 'tcp': ''})
