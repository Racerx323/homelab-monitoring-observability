"""Run only the caller's read-only controller and cache checks against local evidence."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import yaml

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT.parents[1] / 'homelab-server-configs'
MANIFEST = ROOT.parent / 'changes/2026-12-14-netdata/parent-review.yaml'


def main(archives):
    review = yaml.safe_load(MANIFEST.read_text())
    for repo, record in review['sources'].items():
        for name, digest in record['working_tree_sha256'].items():
            path = ROOT.parents[1] / repo / name
            if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f'input drift: {name}')
    lines = (archives / 'simulation.txt').read_text().splitlines()
    caller = yaml.safe_load((ROOT / 'ansible/parent-packages.yaml').read_text())
    preflight = caller[:-2]
    allowed = {'ansible.builtin.' + name for name in ('set_fact', 'assert', 'command', 'stat', 'import_tasks')}
    for task in preflight:
        actions = set(task) & allowed
        if len(actions) != 1:
            raise ValueError('unexpected preflight task')
        if 'ansible.builtin.command' in actions:
            if task['ansible.builtin.command']['argv'] != ['/usr/bin/cat', '/proc/sys/kernel/random/boot_id']:
                raise ValueError('unexpected command')
        if 'ansible.builtin.import_tasks' in actions:
            if task['ansible.builtin.import_tasks'] != 'check-cache.yaml':
                raise ValueError('unexpected import')
            task['ansible.builtin.import_tasks'] = str(ROOT / 'ansible/check-cache.yaml')
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory)
        cache = base / 'cache'
        cache.mkdir(mode=0o700)
        for filename in review['archives_sha256']:
            if Path(filename).name != filename or not filename.endswith('.deb'):
                raise ValueError('invalid archive filename')
            shutil.copyfile(archives / filename, cache / filename)
        access = base / 'access.json'
        access.write_text(json.dumps(review['access']))
        access.chmod(0o600)
        subprocess.run([sys.executable, '-B', str(ROOT / 'render.py'), 'svmf',
                        str(access), str(base / 'svmf')], check=True)
        inputs = dict(netdata_component=str(ROOT), netdata_review_path=str(MANIFEST),
                      netdata_review_sha256=hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),
                      netdata_archives=str(cache) + '/', netdata_candidate=str(base / 'svmf'),
                      netdata_reviewed_delta=[l for l in lines if l.startswith(('Inst ', 'Conf ', 'Remv '))],
                      netdata_admitted_boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
                      ansible_architecture='aarch64', ansible_hostname='J1-SVMF',
                      ansible_distribution_release='bookworm', ansible_connection='local',
                      foundation={'inventory_key': 'svmf', 'host_components': ['netdata']})
        play = base / 'play.yaml'
        play.write_text(yaml.safe_dump([dict(hosts='svmf', connection='local', gather_facts=False,
                                              become=False, vars=inputs, tasks=preflight)]))
        subprocess.run(['/bin/bash', str(SERVER / 'tests/repository/run-with-ansible-local-temp.sh'),
                        'ansible-playbook', '-i', 'svmf,', str(play)], check=True, timeout=60)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
