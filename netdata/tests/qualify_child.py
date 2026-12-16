"""Offline W-045 check against a verified closure and complete dpkg capture. Local Ansible transport only."""
from email.parser import Parser
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
from uuid import uuid4

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import native_compare as native
from bind_parent import checked, package_state
from child_recovery import check
import child_inputs
import parent_host
from review_delta import compare
from verify_cache import verify

HOST = 'j2-svpi4mf'


def inventory(path):
    lines = []
    for block in path.read_text().strip().split('\n\n'):
        pkg = Parser().parsestr(block)
        status = {'install ok installed': 'ii ', 'deinstall ok config-files': 'rc ',
                  'hold ok installed': 'hi '}[pkg['Status']]
        lines.append('\t'.join([pkg['Package'], pkg['Architecture'], pkg['Version'], status]))
    return '\n'.join(lines) + '\n'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def qualify(closure, stage, pin):
    archives = json.loads((closure / 'expected.json').read_text())
    actions = compare((closure / 'sim.log').read_text(), archives)
    verify(closure / 'archives', archives, actions)
    original = checked(closure / 'baseline.tsv', pin).decode()
    if package_state(original) != package_state(inventory(closure / 'status')):
        raise ValueError('APT status differs from captured dpkg inventory')
    projected = inventory(closure / 'projected')
    reverse = (closure / 'reverse.log').read_text()
    baseline = stage / 'baseline'
    baseline.write_text(original)
    # Run the real inventory guard without calling systemd, dpkg or SSH.
    with patch.object(native.socket, 'gethostname', return_value=HOST), \
            patch.object(native, 'originals', return_value={}), \
            patch.object(native, 'pilot_sources'), \
            patch.object(native, 'run', side_effect=['active', '999', 'active\n' * 5, original] * 2):
        native.state(True, pin)
        try:
            native.state(True, '0' * 64)
        except ValueError as exc:
            if 'inventory drift' not in str(exc):
                raise
        else:
            raise AssertionError('accepted wrong inventory digest')
    ca_pin = json.loads((closure.parent / 'handoff-public-check.json').read_text())['public_sha256']['parent-ca.pem']
    operation = child_inputs.draft(stage, closure, pin, ca_pin)
    op, review = child_inputs.validate(operation, digest(operation))
    candidate = Path(op['candidate'])
    review_file = Path(op['review'])
    version = yaml.safe_load((ROOT / 'manifests/packages.yaml').read_text())['version']
    if review['netdata_reviewed_delta'] != actions:
        raise AssertionError('simulation and review differ')
    # No approval is set in the draft. Check reservation semantics only in memory.
    output = Path(op['output'])
    for window in [op, op | dict(start_utc=1, console_confirmed=True)]:
        try:
            child_inputs.reserve(output, window, 'test', 301)
        except ValueError:
            continue
        raise AssertionError('unconfirmed or expired reservation')
    window = op | dict(start_utc=1, console_confirmed=True)
    child_inputs.reserve(output, window, digest(operation), 2)
    try:
        child_inputs.reserve(output, window, 'test', 3)
    except FileExistsError:
        pass
    else:
        raise AssertionError('reused an attempt')
    parent_host.verify_added(original, projected, archives, False, count=23)
    with patch.dict(os.environ, APT_CONFIG=str(closure / 'apt.conf'), LC_ALL='C'):
        parent_host.signed_hashes({'archives': archives}, [])
    subprocess.run(['/usr/bin/python3', '-B', ROOT / 'child_recovery.py',
                    review_file, digest(review_file), baseline], input=original,
                   text=True, check=True)
    if len(check(review, original, projected, reverse)) != 23:
        raise AssertionError('incomplete reversal')
    residual = next(line for line in original.splitlines(True) if line.endswith('\trc \n'))
    for state, removal, reason in [
        (projected.replace(residual, '', 1), reverse, 'unreviewed package'),
        (original, reverse, 'partial installation'),
        (projected.replace('netdata\tarm64\t2.13.0\tii ', 'netdata\tarm64\t2.13.0\tiU '),
         reverse, 'unsettled'),
        (projected.replace('netdata\tarm64\t2.13.0\tii ', 'netdata\tarm64\t2.13.0\thi '),
         reverse, 'held addition'),
        (projected + 'other\tall\t1\tii \n', reverse, 'unreviewed package'),
        (projected, reverse.replace('Remv ', 'Purg ', 1), 'unexpected reverse')]:
        try:
            check(review, original, state, removal)
        except ValueError as exc:
            if reason not in str(exc):
                raise
        else:
            raise AssertionError('accepted ' + reason)
    variables = dict(ansible_connection='local', ansible_python_interpreter='/usr/bin/python3',
                     ansible_hostname=HOST, ansible_distribution_release='trixie',
                     ansible_architecture='aarch64', netdata_component=str(ROOT),
                     fleet_server_root=str(ROOT.parents[1] / 'homelab-server-configs'),
                     foundation=dict(inventory_key=HOST, host_components=['netdata']),
                     netdata_review_path=str(review_file), netdata_review_sha256=digest(review_file),
                     netdata_admitted_boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
                     netdata_version=version, netdata_candidate=str(candidate),
                     netdata_archives=str(closure / 'archives') + '/')
    play = stage / 'local.yaml'
    # Exercise controller handoff and state serialization only. No host controls.
    pilot, = yaml.safe_load((ROOT / 'ansible/pilot.yaml').read_text())
    outer = pilot['tasks'][-1]['block']
    handoff = outer[4:7] + outer[10:13]
    command, = [t['ansible.builtin.command']['argv'] for t in handoff if 'ansible.builtin.command' in t]
    if command[2] != '{{ netdata_component }}/child_inputs.py' or command[5] != 'baseline':
        raise AssertionError('unsafe handoff')
    if any(set(t) & {'block', 'ansible.builtin.script', 'ansible.builtin.import_tasks'} for t in handoff):
        raise AssertionError('unexpected nested operation')
    local = dict(operation=op, operation_path=str(operation), operation_sha256=digest(operation),
                 observed={'stdout': json.dumps(dict(inventory=original, boot=variables['netdata_admitted_boot'],
                                                      start=2, owned={}, stopped=[]))},
                 scratch={'path': str(stage)}, reviewed=review)
    play.write_text(yaml.safe_dump([dict(hosts='localhost', connection='local', become=False,
                                        gather_facts=False, vars=variables | local, tasks=handoff)]))
    run = subprocess.run(['ansible-playbook', '-i', 'localhost,', '-c', 'local', play],
                         capture_output=True, text=True, timeout=60)
    if run.returncode:
        raise AssertionError(run.stdout[-800:] + run.stderr[-300:])
    state = json.loads((stage / 'state.json').read_text())
    if state['inventory'] != original or state['actions'] != actions or state['archives'] != archives:
        raise AssertionError('staged state mismatch')
    print('single-use and recovery handoff passed')
    task = {'ansible.builtin.import_tasks': str(ROOT / 'ansible/child-review.yaml')}
    install = yaml.safe_load((ROOT / 'ansible/install.yaml').read_text())
    decision = install[-6:-1]
    simulate = decision[2]['ansible.builtin.command']['argv']
    apply = install[-1]['ansible.builtin.command']['argv']
    if (simulate != "{{ ['apt-get', '--simulate'] + netdata_request }}"
            or apply != simulate.replace('--simulate', '--yes')
            or '--yes' in str(decision)):
        raise AssertionError('unreviewed package command boundary')
    config = stage / 'apt.conf'
    config.write_text((closure / 'apt.conf').read_text()
                      + f'\nDir::State::status "{closure}/enriched";\n')
    for change, expected in [({}, None), ({}, 'Stop on package drift'), ({'ansible_hostname': 'wrong'}, 'Check pilot identity'),
                             ({'netdata_admitted_boot': str(uuid4())}, 'Check current boot'),
                             ({'netdata_review_sha256': '0' * 64}, 'Require the independent'),
                             ({}, 'Check all reviewed Child files')]:
        if expected == 'Check all reviewed Child files':
            (candidate / 'netdata.conf').write_text('changed')
        tasks = [task]
        if expected == 'Stop on package drift':
            tasks.append({'ansible.builtin.set_fact': {'netdata_reviewed_delta': actions[::-1]}})
        tasks.extend(decision)
        play.write_text(yaml.safe_dump([dict(hosts=HOST, connection='local', become=False,
                                            gather_facts=False, vars=variables | change, tasks=tasks,
                                            environment={'APT_CONFIG': str(config)})]))
        run = subprocess.run(['ansible-playbook', '-i', HOST + ',', '-c', 'local', play],
                             capture_output=True, text=True, timeout=60)
        if (expected is None and run.returncode != 0) or (expected and (
                run.returncode != 2 or expected not in run.stdout.split('TASK [')[-1])):
            raise AssertionError(run.stdout[-1000:] + run.stderr[-400:])
        print(expected or 'local preparation passed')


if __name__ == '__main__':
    os.umask(0o077)
    with tempfile.TemporaryDirectory() as temp:
        qualify(Path(sys.argv[1]).resolve(), Path(temp), sys.argv[2])
