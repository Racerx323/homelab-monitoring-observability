#!/usr/bin/python3
"""Offline exact contact candidate; no installation, contact execution or SMTP."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def prepare(config, installed_helper, gate, marker, candidate_helper, operation, worker_sha256):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,95}', operation):
        raise ValueError('invalid operation identifier')
    if not re.fullmatch('[0-9a-f]{64}', worker_sha256):
        raise ValueError('exact reviewed worker digest required')
    if set(marker) != {'operation_id', 'worker_sha256', 'config_sha256', 'helper_sha256', 'gate_sha256'}:
        raise ValueError('unexpected enable marker')
    for raw, key in ((config, 'config_sha256'), (installed_helper, 'helper_sha256'), (gate, 'gate_sha256')):
        if sha(raw) != marker[key]:
            raise ValueError('existing contact integrity mismatch: ' + key)
    # Preserve all existing bytes except the explicit additions in this section.
    text = config.decode('utf-8')
    if 'ntpviz_health.' in text:
        raise ValueError('ntpviz contact selection already present; reconcile instead of replay')
    match = list(re.finditer(r'(?m)^\[J1-SVMF\][ \t]*\r?$', text))
    if len(match) != 1:
        raise ValueError('one native master section required')
    offset = text.find('\n', match[0].end())
    if offset < 0:
        raise ValueError('unterminated master section')
    ending = '\r\n' if '\r\n' in text else '\n'
    candidate = (text[:offset+1] + '    ntpviz_health.contacts ntp_mailrise' + ending +
                 '    ntpviz_health.unknown_limit 0' + ending + text[offset+1:]).encode()
    compile(candidate_helper, 'ntp_mailrise.py', 'exec')
    updated = dict(operation_id=operation, worker_sha256=worker_sha256,
                   config_sha256=sha(candidate), helper_sha256=sha(candidate_helper), gate_sha256=sha(gate))
    return candidate, updated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('config', 'installed-helper', 'gate', 'marker', 'candidate-helper', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--operation', required=True)
    parser.add_argument('--worker-sha256', required=True)
    args = parser.parse_args()
    candidate, marker = prepare(args.config.read_bytes(), args.installed_helper.read_bytes(),
                                args.gate.read_bytes(), json.loads(args.marker.read_bytes()),
                                args.candidate_helper.read_bytes(), args.operation, args.worker_sha256)
    args.output.mkdir(mode=0o700)  # Never overwrite another preparation.
    (args.output / 'munin.conf').write_bytes(candidate)
    (args.output / 'enabled.json').write_text(json.dumps(marker, indent=2) + '\n')


if __name__ == '__main__':
    main()
