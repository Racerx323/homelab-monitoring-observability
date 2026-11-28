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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('publish', 'restore'))
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--records', type=Path, required=True)
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit('root required')
    # The enclosing review binds all modules and inputs; verify its manifest first.
    publication = load(args.bundle/'publication.py', 'publication')
    gate_path = Path('/usr/local/libexec/munin-ntp-contact-gate.py')
    if publication.snapshot(gate_path)[0] != (args.bundle/'ntp_contact_gate.py').read_bytes():
        raise ValueError('installed gate differs from bound source')
    gate = load(gate_path, 'contact_gate')
    fd = gate.lock(exclusive=True)
    try:
        if args.action == 'restore':
            restore_set(publication, Path('/'), args.records)
            gate.enabled()
            return
        gate.enabled()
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
        publish_set(publication, Path('/'), args.records, inputs, expected, gate.enabled)
    finally:
        os.close(fd)


if __name__ == '__main__':
    main()
