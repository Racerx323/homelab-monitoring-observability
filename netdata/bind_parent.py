"""Validate svmf native receipts and recovery boundaries without changing a host."""
import argparse
import hashlib
import json
from pathlib import Path

import yaml

from review_delta import compare


def checked(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'expected regular input: {path.name}')
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'digest drift: {path.name}')
    return data


def package_state(text):
    state = {}
    for line in text.splitlines():
        name, arch, version, status = line.split('\t')
        identity = (name, arch)
        if identity in state or status not in ('ii ', 'hi ', 'rc '):
            raise ValueError('duplicate or unsettled dpkg state')
        state[identity] = (version, status)
    if not state:
        raise ValueError('missing package inventory')
    return state


def verify_state(expected, before, current, reverse):
    original = package_state(before)
    if set(expected).intersection(name for name, _ in original):
        raise ValueError('reviewed addition already present or residual before installation')
    observed = package_state(current)
    if reverse:
        for name, (version, arch) in expected.items():
            if observed.pop((name, arch), None) not in ((version, 'ii '), (version, 'hi ')):
                raise ValueError('partial installation or package drift: contain and reconcile')
    if observed != original:
        raise ValueError('unreviewed package change')


def bind(binding, review_path, receipts):
    for name, sha in binding["control_sha256"].items():
        checked(Path(__file__).resolve().parents[1] / name, sha)
    review = yaml.safe_load(checked(review_path, binding['review_sha256']))
    if (review['inventory_key'], review['hostname'], review['release'], review['architecture']) != (
            'svmf', 'J1-SVMF', 'bookworm', 'arm64'):
        raise ValueError('wrong target')
    for repo, source in review['sources'].items():
        for name, sha in source['working_tree_sha256'].items():
            checked(Path(__file__).resolve().parents[2] / repo / name, sha)
    data = {name: checked(receipts / name, sha) for name, sha in binding['receipt_sha256'].items()}
    events = [json.loads(line) for line in data['stdout'].splitlines()]
    if (data['status'].split()[0] != b'0' or data['stderr'] or events[0]['host'] != 'J1-SVMF'
            or not events[-1]['cleanup'] or not events[-1]['baseline_equal']
            or events[-2]['status'] != 0 or events[-2]['simulation'].encode() != data['native.txt']):
        raise ValueError('native comparison incomplete')
    archives = review['archives_sha256']
    lines = compare(data['native.txt'].decode(), archives)
    if json.loads(data['delta.json']) != {'netdata_reviewed_delta': lines}:
        raise ValueError('ordered native delta differs')
    recovery = json.loads(checked(receipts.parent / binding['comparison'], binding['comparison_sha256']))
    expected = {}
    for filename in archives:
        name, version, arch = filename[:-4].split('_')
        expected[name] = [version, arch]
    if (len(expected) != len(archives) or recovery['review_sha256'] != binding['review_sha256']
            or recovery['expected_new'] != expected or recovery['full_reverse_names'] != sorted(expected)):
        raise ValueError('reverse set inconsistent with approved package closure')
    return lines, expected, archives


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('binding', 'review', 'receipts'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('binding_sha256')
    parser.add_argument('--before', type=Path)
    parser.add_argument('--current', type=Path)
    parser.add_argument('--reverse', type=Path)
    args = parser.parse_args()
    try:
        spec = yaml.safe_load(checked(args.binding, args.binding_sha256))
        actions, packages, cache = bind(spec, args.review, args.receipts)
        if args.before or args.current or args.reverse:
            if not args.before or not args.current:
                parser.error('both package inventories required')
            verify_state(packages, args.before.read_text(), args.current.read_text(), bool(args.reverse))
            if args.reverse:
                print(json.dumps({'reverse_review': compare(args.reverse.read_text(), cache, True)}))
            else:
                print(json.dumps({'netdata_reviewed_delta': actions}))
        else:
            print(f'Validated {len(actions)} native actions and {len(packages)} recovery inputs')
    except (ValueError, OSError, KeyError, IndexError) as exc:
        parser.error(str(exc))
