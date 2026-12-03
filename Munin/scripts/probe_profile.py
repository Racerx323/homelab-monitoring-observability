#!/usr/bin/python3
"""Run the full Munin profile from a source-bound dual-stack client."""
import socket

from probe_generic import both


def main():
    """Run one native full-profile observation; emit both families even on failure."""
    import argparse
    import ipaddress
    import json
    from pathlib import Path
    from qualify_generic import fields

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('seed', 'warm'))
    parser.add_argument('--hostname', required=True)
    parser.add_argument('--profile', type=Path, required=True)
    parser.add_argument('--ipv4', type=ipaddress.IPv4Address, nargs=2,
                        metavar=('SOURCE', 'TARGET'), required=True)
    parser.add_argument('--ipv6', type=ipaddress.IPv6Address, nargs=2,
                        metavar=('SOURCE', 'TARGET'), required=True)
    args = parser.parse_args()
    profile = json.loads(args.profile.read_bytes())
    names = profile['package_plugins'] + profile['custom_plugins']
    if not names or len(names) != len(set(names)):
        parser.error('profile must contain unique reader names')
    endpoints = [(family, str(target), str(source)) for family, (source, target)
                 in ((socket.AF_INET, args.ipv4), (socket.AF_INET6, args.ipv6))]
    result = both(endpoints, names, fields, seed=args.phase == 'seed',
                  timing=True, hostname=args.hostname)
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0 if result['complete'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
