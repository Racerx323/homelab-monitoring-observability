"""Compare private native APT simulation output with an externally bound review."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import yaml

from verify_cache import selection


def compare(text, archives, reverse=False):
    lines = [line for line in text.splitlines()
             if line.startswith(('Inst ', 'Remv ', 'Conf ', 'Purg '))]
    if not lines or any(line.startswith(('E:', 'W:')) for line in text.splitlines()):
        raise ValueError('missing selection or APT diagnostics requiring review')
    if reverse:
        removed = set()
        approved = {name.split('_')[0]: name.split('_')[1] for name in archives}
        for line in lines:
            match = re.fullmatch(r'Remv ([a-z0-9.+-]+)(?::arm64)? \[([^]]+)\](?: \[.*\])?', line)
            if not match or approved.get(match[1]) != match[2] or match[1] in removed:
                raise ValueError('unexpected reverse action, package or version')
            removed.add(match[1])
        if removed != set(approved):
            raise ValueError('partial removal requires separate reconciliation')
        summary = f'0 upgraded, 0 newly installed, {len(archives)} to remove and '
    else:
        if selection(lines) != sorted(archives):
            raise ValueError('unexpected installation delta')
        configured = [line.replace('Conf ', 'Inst ', 1) for line in lines if line.startswith('Conf ')]
        if selection(configured) != sorted(archives):
            raise ValueError('unexpected configuration delta')
        summary = f'0 upgraded, {len(archives)} newly installed, 0 to remove and '
    if len(re.findall('^' + re.escape(summary) + r'[0-9]+ not upgraded\.$', text, re.M)) != 1:
        raise ValueError('missing or conflicting transaction summary')
    return lines


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('approved_sha256')
    parser.add_argument('transcript', type=Path)
    parser.add_argument('--reverse', action='store_true')
    args = parser.parse_args()
    data = args.manifest.read_bytes()
    if hashlib.sha256(data).hexdigest() != args.approved_sha256:
        parser.error('review digest mismatch')
    try:
        actions = compare(args.transcript.read_text(), yaml.safe_load(data)['archives_sha256'], args.reverse)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps({'reverse_review' if args.reverse else 'netdata_reviewed_delta': actions}))
