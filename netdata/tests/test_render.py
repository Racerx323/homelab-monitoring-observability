import configparser
from fnmatch import fnmatchcase
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from uuid import uuid4

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render


def parse(text):
    config = configparser.ConfigParser()
    config.read_string(text)
    return config


class Fleet(unittest.TestCase):
    def setUp(self):
        self.pilot = 'j2-svpi4mf'
        self.peer = {'key': str(uuid4()), 'sources': ['10.1.2.170', 'fd36:5aa8:6971:1::170']}
        self.access = {'admins': ['10.1.0.10'], 'peers': {self.pilot: self.peer}}

    def test_parent(self):
        result = render.render('svmf', self.access)
        web = parse(result['netdata.conf'])['web']
        self.assertEqual(web['bearer token protection'], 'yes')
        self.assertEqual(web['allow dashboard from'], '10.1.0.10')
        self.assertEqual(set(web['bind to'].split()), {
            f'{ip}:{port}={service}^SSL=force'
            for ip in ('10.1.3.83', '[fd36:5aa8:6971:1::83]')
            for port, service in [(19998, 'dashboard'), (19999, 'streaming')]})
        receiver = parse(result['stream.conf'])[self.peer['key']]
        self.assertEqual(receiver['allow from'].split(), self.peer['sources'])
        self.access['peers'].clear()
        empty = render.render('svmf', self.access)
        self.assertEqual(parse(empty['stream.conf']).sections(), ['stream'])
        self.assertEqual(parse(empty['netdata.conf'])['web']['allow streaming from'], '!localhost !*')

    def test_children(self):
        for path in (render.INVENTORY / 'hosts').glob('*.yaml'):
            name = path.stem
            if name == 'svmf' or 'netdata' not in render.read(path):
                continue
            result = render.render(name, {'peers': {name: self.peer}})
            config = parse(result['netdata.conf'])
            self.assertEqual(config['plugins']['statsd'], 'no')
            self.assertEqual(config['web']['bind to'], '127.0.0.1:19999=dashboard [::1]:19999=dashboard')
            self.assertEqual(config['db']['retention'], '300' if name.startswith(('j2-svntp', 'j2-svpi3')) else '3600')
            stream = parse(result['stream.conf'])['stream']
            self.assertEqual(stream['destination'], 'svmf.local.theama.co:19999:SSL')
            self.assertEqual(stream['ssl skip certificate verification'], 'no')
            self.assertEqual(stream['api key'], self.peer['key'])
            self.assertEqual('httpcheck.conf' in result, name == self.pilot)
            self.assertEqual('unbound.conf' in result, name in ('pihole0', 'pihole00'))
            if 'unbound.conf' in result:
                job, = yaml.safe_load(result['unbound.conf'])['jobs']
                self.assertEqual(job['address'], '/run/netdata-unbound.sock')
                self.assertEqual(job['conf_path'], '')
                self.assertIs(job['cumulative_stats'], True)
            if name == self.pilot:
                job = yaml.safe_load(result['httpcheck.conf'])['jobs'][0]
                self.assertEqual(job['url'], 'https://nautobot.local.theama.co/health/')

    def test_pilot_payload_selection(self):
        prefix = '/user.slice/user-1234.slice/user@1234.service/app.slice/'
        paths = {role: prefix + f'nautobot-{role}.service/libpod-payload-{i:064x}'
                 for i, role in enumerate(render.WORKLOADS, 1)}
        access = dict(self.access, pilot_cgroups={'uid': 1234, 'paths': paths})
        files = render.render(self.pilot, access)
        base = render.render(self.pilot, self.access)
        config = files.pop('netdata.conf')
        self.assertTrue(config.startswith(base.pop('netdata.conf')))
        self.assertEqual(files, base)
        pattern = parse(config)['plugin:cgroups']['enable by default cgroups matching']
        self.assertTrue(pattern.endswith(' ' + render.CGROUP_DEFAULTS))

        def selected(path):
            rule = next(r for r in pattern.split() if fnmatchcase(path, r.removeprefix('!')))
            return not rule.startswith('!')

        replaced = dict(paths)
        for index, (role, path) in enumerate(paths.items(), 10):
            self.assertTrue(selected(path))
            self.assertFalse(selected(path + '/sub'))
            self.assertFalse(selected(path[:-64]))
            self.assertFalse(selected(path.replace('1234', '1235')))
            self.assertFalse(selected(path.replace(f'nautobot-{role}.', 'nautobot-other.')))
            self.assertFalse(selected(path.replace('libpod-payload-', 'libpod-conmon-')))
            if role in ('web', 'worker', 'scheduler'):
                replaced[role] = path[:-64] + f'{index:064x}'
                self.assertTrue(selected(replaced[role]))
        self.assertEqual(pattern, render.pilot_cgroups({'uid': 1234, 'paths': replaced}))
        for host in ('svmf', 'j2-svpi3bmf'):
            with self.assertRaisesRegex(ValueError, 'pilot-only'):
                render.render(host, dict(access, peers={} if host == 'svmf' else {host: self.peer}))
        for bad in [dict(paths, redis=paths['redis'] + '/sub'),
                    dict(paths, redis=paths['redis'][:-64] + '*'),
                    dict(paths, redis=paths['redis'].replace('1234', '1235')),
                    dict(paths, redis=paths['postgresql']),
                    dict(paths, redis=paths['redis'][:-64] + paths['web'][-64:]),
                    dict(paths, other=paths['web']), {k: v for k, v in paths.items() if k != 'worker'}]:
            with self.assertRaises(ValueError):
                render.pilot_cgroups({'uid': 1234, 'paths': bad})

    def test_rejects_wildcards_reused_credentials_and_foreign_peers(self):
        for value in ('*', '192.0.2.1', '10.1.1.1\n[web]'):
            with self.assertRaises(ValueError):
                render.render('svmf', dict(self.access, admins=[value]))
        self.access['peers']['pihole0'] = dict(self.peer, sources=['10.1.0.53'])
        with self.assertRaises(ValueError):
            render.render('svmf', self.access)
        self.access['peers']['pihole0']['key'] = str(uuid4())
        with self.assertRaises(ValueError):
            render.render(self.pilot, self.access)

    def test_pilot_pair_preserves_proxy_access(self):
        review = render.read(render.ROOT.parent / 'changes/2026-12-14-netdata/parent-review.yaml')
        baseline = review['access']
        before = render.render('svmf', baseline)
        paired = dict(baseline, peers=self.access['peers'])
        parent = render.render('svmf', paired)
        child = render.render(self.pilot, {'peers': paired['peers']})
        expected = parse(before['netdata.conf'])
        expected['web']['allow connections from'] = ' '.join(baseline['admins'] + self.peer['sources'])
        expected['web']['allow streaming from'] = ' '.join(self.peer['sources'])
        self.assertEqual(dict(expected), dict(parse(parent['netdata.conf'])))
        sender = parse(child['stream.conf'])['stream']
        self.assertEqual(sender['cafile'], '/etc/netdata/ssl/parent-ca.pem')
        receiver = parse(parent['stream.conf'])
        self.assertEqual(receiver.sections(), ['stream', sender['api key']])
        self.assertEqual(receiver[sender['api key']]['allow from'].split(), self.peer['sources'])
        self.assertEqual(receiver[sender['api key']]['enable replication'], 'yes')
        self.assertEqual(receiver[sender['api key']]['replication period'], '1h')
        self.assertEqual(parse(child['netdata.conf'])['plugins']['systemd-journal'], 'yes')
        self.assertEqual(parse(child['netdata.conf'])['plugins']['cgroups'], 'yes')
        with self.assertRaisesRegex(ValueError, 'dashboard'):
            render.render('svmf', dict(paired, admins=baseline['admins'] + self.peer['sources'][:1]))

    def test_private_cli_no_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            access = Path(root) / 'access'
            output = Path(root) / 'output'
            access.write_text(json.dumps(self.access))
            for mode, expected in [(0o644, 1), (0o600, 0), (0o600, 1)]:
                access.chmod(mode)
                result = subprocess.run([sys.executable, '-B', render.__file__, 'svmf', access, output],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, expected)
                self.assertNotIn(self.peer['key'], result.stdout + result.stderr)
            self.assertEqual((output / 'inventory-key').read_text().strip(), 'svmf')
            self.assertEqual((output / 'stream.conf').stat().st_mode & 0o777, 0o600)
