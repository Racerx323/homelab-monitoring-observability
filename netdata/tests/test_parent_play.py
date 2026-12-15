"""Run the controller handoff and the real bound import up to its package boundary."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from parent_inputs import SOURCES


class ParentPlay(unittest.TestCase):
    def test_handoff(self):
        with tempfile.TemporaryDirectory() as directory:
            stage = Path(directory)
            play, = yaml.safe_load((ROOT / 'ansible/svmf.yaml').read_text())
            variables = play['vars']
            variables.update(netdata_component=str(ROOT), ansible_hostname='J1-SVMF',
                             ansible_connection='local', ansible_host='localhost')
            play['become'] = False
            del variables['ansible_ssh_args']
            tasks = play['tasks']
            op = stage / 'op.json'
            op.write_text(json.dumps(dict(output=directory, receipts=directory, public={},
                                          sources={k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest()
                                                   for k in SOURCES})))
            variables.update(operation_path=str(op), operation_sha256=hashlib.sha256(op.read_bytes()).hexdigest(),
                             observed={'stdout': json.dumps(dict(boot='new', inventory='dpkg\tarm64\t1\tii \n',
                                                                 start=int(time.time())))})
            tasks[0]['ansible.builtin.assert']['that'] = [
                x for x in tasks[0]['ansible.builtin.assert']['that'] if 'ansible_' not in x]
            bound = yaml.safe_load((ROOT / 'ansible/bound-parent.yaml').read_text())
            self.assertEqual(bound.pop()['ansible.builtin.import_tasks'], 'parent-packages.yaml')
            bound[1] = {'ansible.builtin.set_fact': {'netdata_current': {'stdout': 'dpkg\tarm64\t1\tii '}}}
            # The actual controller checker requires private production receipts.
            # Use a local assertion on its arguments and the copied baseline.
            check = tasks[9]['ansible.builtin.command']['argv']
            bound[3]['block'][2] = {'ansible.builtin.set_fact': {'netdata_bound': {
                'stdout': json.dumps({'netdata_reviewed_delta': ['synthetic']})}}}
            variables.update(scratch={'path': directory}, reviewed=yaml.safe_load(
                (ROOT.parent / 'changes/2026-12-14-netdata/parent-review.yaml').read_text()))
            state_tasks = tasks[-1]['block'][4:7]
            self.assertEqual(state_tasks[-1]['register'], 'staged')
            play['tasks'] = tasks[:2] + tasks[7:9] + state_tasks + [
                {'ansible.builtin.assert': {'that': [
                    'netdata_admitted_boot == "new"',
                    'lookup("file", netdata_before, rstrip=false) | hash("sha256") == netdata_before_sha256',
                    'lookup("file", operation.output + "/baseline.json", rstrip=false) | hash("sha256") == '
                    + check[-1][3:-3]]}}] + bound
            payload = yaml.safe_dump([play])
            for forbidden in ('script:', 'import_tasks', 'apt-get', 'systemctl', 'become: true', '10.1.3.83',
                              'ansible.builtin.command:'):
                self.assertNotIn(forbidden, payload)
            path = stage / 'local.yaml'
            path.write_text(payload)
            result = subprocess.run(['/bin/bash', str(ROOT.parents[1] / 'homelab-server-configs/tests/repository/run-with-ansible-local-temp.sh'),
                                     'ansible-playbook', '-i', 'svmf,', '-c', 'local', str(path)],
                                    capture_output=True, text=True, timeout=50)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('Confirm effective comparison', result.stdout)
            self.assertFalse(list(stage.glob('current-*')))
