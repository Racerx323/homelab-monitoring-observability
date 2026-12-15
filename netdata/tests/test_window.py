"""Test the real cache check and policy lifecycle without touching APT or services."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT.parents[1] / 'homelab-server-configs'
sys.path.insert(0, str(ROOT))
from verify_cache import verify


class Window(unittest.TestCase):
    def test_cache_failures(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory)
            name = 'libsnappy1v5_1.1.9-3_arm64.deb'
            expected = {name: hashlib.sha256(b'reviewed').hexdigest()}
            lines = ['Inst libsnappy1v5 (1.1.9-3 Debian [arm64])']
            archive = cache / name
            archive.write_bytes(b'reviewed')
            self.assertEqual(verify(cache, expected, lines), 1)
            with self.assertRaisesRegex(ValueError, 'selection differs'):
                verify(cache, expected, [lines[0].replace('1.1.9-3', '1.1.9-4')])
            (cache / 'helpers.deb').touch()
            with self.assertRaisesRegex(ValueError, 'unexpected=1'):
                verify(cache, expected, lines)
            (cache / 'helpers.deb').unlink()
            archive.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'observed'):
                verify(cache, expected, lines)
            archive.unlink()
            with self.assertRaisesRegex(ValueError, 'missing=1'):
                verify(cache, expected, lines)
            archive.symlink_to('/dev/null')
            with self.assertRaisesRegex(ValueError, 'unsafe'):
                verify(cache, expected, lines)

    def test_native_readback(self):
        tasks = yaml.safe_load((ROOT / 'ansible/package-window.yaml').read_text())
        query, = [item for item in tasks[-1]['block'] if item.get('register') == 'netdata_readback']
        self.assertIn('/usr/bin/dpkg-query', query['ansible.builtin.command']['argv'])
        filename = subprocess.check_output(['/usr/bin/dpkg-query', '-W',
                                            '-f=${Package}_${Version}_${Architecture}.deb', 'dpkg'], text=True)
        with tempfile.TemporaryDirectory() as directory:
            play = Path(directory) / 'play.yaml'
            for name, code in [(filename, 0), ('dpkg_0_arm64.deb', 2)]:
                play.write_text(yaml.safe_dump([{
                    'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                    'vars': {'netdata_review': {'archives_sha256': {name: 'unused'}}},
                    'tasks': [query]}]))
                result = subprocess.run(['/bin/bash', str(SERVER / 'tests/repository/run-with-ansible-local-temp.sh'),
                                         'ansible-playbook', '-i', 'localhost,', str(play)],
                                        capture_output=True, text=True, timeout=40)
                self.assertEqual(result.returncode, code, result.stdout + result.stderr)
                if code:
                    self.assertIn('failed_when_result', result.stdout)

    def test_policy_lifecycle(self):
        source = (ROOT / 'ansible/package-window.yaml').read_text()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            policy = root / 'policy-rc.d'
            tasks = yaml.safe_load(source.replace('/usr/sbin', directory))
            precheck, stage, window = tasks
            copy, identity, publish = window['block'][:3]
            copy['ansible.builtin.copy'].update(owner=str(os.getuid()), group=str(os.getgid()))
            self.assertEqual(publish['ansible.builtin.command']['argv'][-1], str(policy))
            probe = {'name': 'Run temporary denial', 'ansible.builtin.command':
                     {'argv': ['/bin/sh', str(policy)]}, 'register': 'denied',
                     'failed_when': 'denied.rc != 101', 'changed_when': False}
            play = root / 'play.yaml'

            def attempt(extra, status, marker):
                window['block'] = [copy, identity, publish, probe] + extra
                payload = yaml.safe_dump([{
                    'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                    'vars': {'fleet_server_root': str(SERVER)}, 'tasks': tasks}])
                for forbidden in ('/usr/sbin', 'import_tasks', 'apt-get', 'systemctl', 'become:'):
                    self.assertNotIn(forbidden, payload)
                play.write_text(payload)
                result = subprocess.run(['/bin/bash', str(SERVER / 'tests/repository/run-with-ansible-local-temp.sh'),
                                         'ansible-playbook', '-i', 'localhost,', str(play)],
                                        text=True, capture_output=True, timeout=60)
                self.assertEqual(result.returncode, status, result.stdout + result.stderr)
                self.assertIn(marker, result.stdout)

            attempt([], 0, 'Confirm temporary policy removal')
            self.assertFalse(policy.exists())
            failure = {'ansible.builtin.fail': {'msg': 'simulated package failure'}}
            attempt([failure], 2, 'simulated package failure')
            self.assertFalse(policy.exists())
            self.assertFalse(list(root.glob('.netdata-policy-*')))
            policy.write_text('existing')
            attempt([], 2, precheck['name'])
            self.assertEqual(policy.read_text(), 'existing')
            policy.unlink()
            attempt([{'ansible.builtin.copy': {'dest': str(policy), 'content': 'replacement'}}],
                    2, 'Hold cleanup on unexpected policy')
            self.assertEqual(policy.read_text(), 'replacement')
