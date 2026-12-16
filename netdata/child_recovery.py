"""Check a pilot package state or proposed removal offline. Never execute APT."""
import argparse
import json
import sys
from pathlib import Path

from bind_parent import checked, package_state, verify_state
from native_compare import pilot_actions
from review_delta import compare
from verify_cache import selection


def check(review, before, current, removal=None):
    if (review['inventory_key'], review['release'], review['architecture']) != (
            'j2-svpi4mf', 'trixie', 'arm64'):
        raise ValueError('wrong pilot')
    archives = review['archives_sha256']
    actions = review['netdata_reviewed_delta']
    pilot_actions('\n'.join(actions))
    if len(actions) != 46 or selection(actions) != sorted(archives):
        raise ValueError('archive set differs from the native transaction')
    expected = {}
    for name in archives:
        package, version, arch = name.removesuffix('.deb').split('_')
        expected[package] = (version, arch)
    verify_state(expected, before, current, removal is not None)
    if removal is not None:
        installed = package_state(current)
        if any(installed[(pkg, arch)][1] != 'ii ' for pkg, (_, arch) in expected.items()):
            raise ValueError('held addition requires separate review')
        return compare(removal, archives, reverse=True)
    return []


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review', type=Path)
    parser.add_argument('review_sha256')
    parser.add_argument('baseline', type=Path)
    parser.add_argument('current', type=Path, nargs='?')
    parser.add_argument('--removal', type=Path)
    args = parser.parse_args()
    review = json.loads(checked(args.review, args.review_sha256))
    before = checked(args.baseline, review['baseline_sha256']).decode()
    current = args.current.read_text() if args.current else sys.stdin.read()
    result = check(review, before, current,
                   args.removal.read_text() if args.removal else None)
    print(json.dumps({'reviewed_removals': result}))
