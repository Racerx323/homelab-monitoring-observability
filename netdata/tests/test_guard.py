"""Exercise the real Ansible stat predicates without touching system paths."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import yaml

COMPONENT = Path(__file__).resolve().parents[1]
SERVER = COMPONENT.parents[1] / 'homelab-server-configs'


class Guard(unittest.TestCase):
    def test_policy_and_masks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            policy = root / 'policy'
            marker = root / 'marker'
            shutil.copyfile(SERVER / 'foundation/templates/deny-package-starts', policy)
            policy.chmod(0o755)
            tasks = yaml.safe_load((COMPONENT / 'ansible/start-guard.yaml').read_text())
            policy_check, marker_check, masks, systemctl = tasks
            self.assertIn('ansible.builtin.command', systemctl)
            policy_check['ansible.builtin.stat']['path'] = str(policy)
            policy_check['failed_when'] = (policy_check['failed_when']
                                          .replace('uid != 0', f'uid != {os.getuid()}')
                                          .replace('gid != 0', f'gid != {os.getgid()}'))
            marker_check['ansible.builtin.stat']['path'] = str(marker)
            masks['ansible.builtin.stat']['path'] = directory + '/{{ item }}'
            for name in masks['loop']:
                (root / name).symlink_to('/dev/null')
            play = root / 'play.yaml'
            play.write_text(yaml.safe_dump([{
                'hosts': 'localhost', 'connection': 'local', 'gather_facts': False,
                'vars': {'fleet_server_root': str(SERVER)},
                'tasks': [policy_check, marker_check, masks]}]))

            def check(failed=None):
                result = subprocess.run([
                    '/bin/bash', str(SERVER / 'tests/repository/run-with-ansible-local-temp.sh'),
                    'ansible-playbook', '-i', 'localhost,', str(play)],
                    capture_output=True, text=True, timeout=40)
                self.assertEqual(result.returncode, 2 if failed else 0, result.stdout + result.stderr)
                if failed:
                    self.assertIn(failed['name'], result.stdout)
                    self.assertIn('failed_when_result', result.stdout)

            check()
            marker.touch()
            check(marker_check)
            marker.unlink()
            (root / 'netdata-updater.timer').unlink()
            check(masks)
            policy.write_text('#!/bin/sh\nexit 0\n')
            check(policy_check)
