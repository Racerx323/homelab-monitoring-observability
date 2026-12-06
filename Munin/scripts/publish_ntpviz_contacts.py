#!/usr/bin/python3
"""Publish the reviewed contact set under the existing gate lock; never send."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FILES = (('munin.conf', '/etc/munin/munin.conf', 0o644),
         ('helper.py', '/usr/local/libexec/munin-ntp-mailrise.py', 0o755),
         ('enabled.json', '/var/lib/munin-ntp-contact-control/enabled.json', 0o644))


def restore_set(publication, root, records):
    # Marker last: interrupted restoration remains fail-closed.
    for name, _, _ in FILES:
        record = records / name
        if (record / 'record.json').exists():
            publication.restore(root, record)


def publish_set(publication, root, records, inputs, expected, check):
    records.mkdir(mode=0o700)  # Exclusive claim; recovery is a separate action.
    try:
        for name, target, mode in FILES:
            publication.publish(root, target, inputs[name], expected[name], records/name, mode)
        check()
    except BaseException:
        restore_set(publication, root, records)
        raise


def validate_installed_gate():
    subprocess.run(['/usr/sbin/runuser', '-u', 'munin', '--', '/usr/bin/python3', '-IBc',
                    "import runpy; runpy.run_path('/usr/local/libexec/munin-ntp-contact-gate.py')['enabled']()"],
                   check=True, timeout=10)


def repair_gate(action, bundle, records, publication):
    gate = load(bundle/'ntp_contact_gate.py', 'candidate_gate')
    marker = gate.CONTROL/'enabled.json'
    old = json.loads((bundle/'before-enabled.json').read_bytes())
    candidate_raw = (bundle/'enabled.json').read_bytes()
    candidate = json.loads(candidate_raw)
    gate_raw = (bundle/'ntp_contact_gate.py').read_bytes()
    old_marker = (bundle/'before-enabled.json').read_bytes()
    expected = old | {'config_identity': candidate['config_identity'],
                      'config_sha256': candidate['config_sha256'],
                      'gate_sha256': publication.digest(gate_raw)}
    if candidate != expected:
        raise ValueError('unreviewed marker fields')
    pairs = ((gate.GATE, gate_raw, old['gate_sha256'], 0o755),
             (marker, candidate_raw, publication.digest(old_marker), 0o644))
    fd = gate.lock(exclusive=True)
    try:
        def rollback():
            for path, raw, before_hash, mode in pairs:
                record = records/path.name
                if (record/'record.json').exists():
                    state = json.loads(publication.snapshot(record/'record.json')[0])
                    if (state['target'] != str(path) or state['candidate_sha256'] != publication.digest(raw)
                            or state['before']['sha256'] != before_hash or state['mode'] != mode):
                        raise ValueError('unexpected repair record')
                    publication.restore(Path('/'), record, 'munin-contact')
                if publication.digest(gate.secure(path, mode)[0]) != before_hash:
                    raise ValueError('repair baseline not restored')

        if action == 'restore-gate':
            rollback()
            return
        # Verify the protected publisher proof under its existing native contract.
        digest = (bundle/'publication.digest').read_text().strip()
        ready = Path('/var/lib')/('munin-onboarding-master-' + digest)/'ready'
        check = subprocess.run(['/usr/bin/python3', '-EBs', str(bundle/'publish_incremental.py'),
                                'contact-binding', 'master', str(ready), digest],
                               check=True, capture_output=True, timeout=15,
                               env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        if json.loads(check.stdout) != {k: candidate[k] for k in ('config_identity', 'config_sha256')}:
            raise ValueError('live binding differs from reviewed configuration')
        if publication.digest(gate.secure(gate.HELPER, 0o755)[0]) != old['helper_sha256']:
            raise ValueError('helper drift')
        for path, _, before_hash, mode in pairs:
            if publication.digest(gate.secure(path, mode)[0]) != before_hash:
                raise ValueError('contact repair admission drift')
        records.mkdir(mode=0o700)
        try:
            for path, raw, before_hash, mode in pairs:
                publication.publish(Path('/'), str(path), raw, before_hash, records/path.name, mode, 'munin-contact')
            validate_installed_gate()
        except BaseException:
            rollback()
            raise
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('publish', 'restore', 'repair-gate', 'restore-gate'))
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--records', type=Path, required=True)
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit('root required')
    # The enclosing review binds all modules and inputs; verify its manifest first.
    publication = load(args.bundle/'publication.py', 'publication')
    if args.action in ('repair-gate', 'restore-gate'):
        repair_gate(args.action, args.bundle, args.records, publication)
        return
    gate_path = Path('/usr/local/libexec/munin-ntp-contact-gate.py')
    if publication.snapshot(gate_path)[0] != (args.bundle/'ntp_contact_gate.py').read_bytes():
        raise ValueError('installed gate differs from bound source')
    gate = load(gate_path, 'contact_gate')
    fd = gate.lock(exclusive=True)
    try:
        if args.action == 'restore':
            restore_set(publication, Path('/'), args.records)
            validate_installed_gate()
            return
        validate_installed_gate()
        expected = json.loads((args.bundle/'contact-before.json').read_bytes())
        for name, target, mode in FILES:
            raw, _ = gate.secure(target, mode)
            if publication.digest(raw) != expected[name]:
                raise ValueError('contact baseline drift: '+name)
        inputs = {name: (args.bundle/name).read_bytes() for name, _, _ in FILES}
        qualifier = load(args.bundle/'qualify_master.py', 'qualifier')
        result = subprocess.run(['/usr/sbin/runuser', '-u', 'munin', '--', '/usr/bin/perl', '-e', qualifier.PARSER],
                                input=json.dumps({'candidate':[inputs['munin.conf'].decode()]}),
                                text=True, capture_output=True, timeout=25)
        print(json.dumps({'phase':'native-parser','status':result.returncode,
                          'stdout':result.stdout,'stderr':result.stderr}), flush=True)
        if result.returncode or json.loads(result.stdout) != {'candidate':{'parsed':True,'errors':[]}}:
            raise ValueError('native contact parser rejected candidate')
        publish_set(publication, Path('/'), args.records, inputs, expected, validate_installed_gate)
    finally:
        os.close(fd)


if __name__ == '__main__':
    main()
