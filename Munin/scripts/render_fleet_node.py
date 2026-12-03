#!/usr/bin/python3
"""Render a selected NTP profile in foundation or integrated form; never deploy."""
import argparse
import importlib.util
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('node_install', ROOT/'scripts/install_ntp_node.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


def render(profile, stage, hostname, listeners, masters):
    if stage not in ('foundation', 'ntp'):
        raise ValueError('explicit foundation or ntp stage required')
    generic = profile['package_plugins']
    custom = profile['custom_plugins'] if stage == 'ntp' else []
    selected = generic + custom
    if not generic or len(selected) != len(set(selected)) or any(
            not isinstance(name, str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,63}', name)
            for name in selected):
        raise ValueError('unique safe plugin selection required')
    if set(profile['root_plugins']) - set(profile['custom_plugins']):
        raise ValueError('root privilege only for explicitly selected custom readers')
    links = {}
    settings = []
    for name in selected:
        target = name
        if name in generic:
            if name.startswith('if_err_'):
                target = 'if_err_'
            elif name.startswith('if_'):
                target = 'if_'
            source = '/usr/share/munin/plugins/' + target
        else:
            source = '/usr/local/munin/lib/plugins/' + name
        links[name] = source
        user = 'root' if name in custom and name in profile['root_plugins'] else 'munin'
        settings.append(f'[{name}]\nuser {user}\ngroup {user}\n')
    return {'schema': 1, 'stage': stage, 'hostname': hostname,
            'configuration': base.node_config(hostname, listeners, masters).decode(),
            'links': links, 'settings': ''.join(settings),
            'custom_sources': custom + (['ntp_metrics.py'] if custom else []),
            'acceptance': 'not executed; requires native plugin and master protocol checks'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', type=Path, required=True)
    parser.add_argument('--stage', choices=('foundation', 'ntp'), required=True)
    parser.add_argument('--hostname', required=True)
    parser.add_argument('--listen', action='append', required=True)
    parser.add_argument('--master', action='append', required=True)
    args = parser.parse_args()
    print(json.dumps(render(json.loads(args.profile.read_text()), args.stage, args.hostname,
                            args.listen, args.master), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
