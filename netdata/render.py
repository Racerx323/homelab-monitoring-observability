"""Render a single host's private candidate. No network access or deployment."""
import argparse
import ipaddress
import json
import os
from pathlib import Path
import stat
from uuid import UUID

from jinja2 import Environment, FileSystemLoader, StrictUndefined
import yaml

ROOT = Path(__file__).resolve().parent
INVENTORY = ROOT.parents[1] / 'homelab-server-configs/inventory/prod'
CONFIG = ROOT / 'configs'
LAN = [ipaddress.ip_network(n) for n in ('10.1.0.0/22', 'fd36:5aa8:6971:1::/64')]


def read(path):
    return yaml.safe_load(path.read_text())


def addresses(values):
    if not isinstance(values, list) or not values:
        raise ValueError('expected explicit LAN addresses')
    for value in values:
        ip = ipaddress.ip_address(value)
        if str(ip) != value or '%' in value or not any(ip in network for network in LAN):
            raise ValueError('invalid source')
    return values


def render(host, access, inventory=INVENTORY):
    fleet = read(ROOT / 'manifests/fleet.yaml')
    parent = read(inventory / 'groups/netdata.yaml')['parent']
    groups = read(inventory / 'hosts.yaml')['all']['children']
    members = {key: data['management_fqdn'] for group in groups.values()
               for key, data in group['hosts'].items() if 'management_fqdn' in data}

    def record(name):
        if name not in members:
            raise ValueError('unknown inventory key')
        item = read(inventory / 'hosts' / (name + '.yaml'))
        profile = item['netdata']['profile']
        if (item['netdata']['runtime'] != 'native' or item['hardware']['architecture'] != 'arm64'
                or item['os']['release'] not in ('bookworm', 'trixie')
                or profile not in ('parent', 'child', 'constrained-child')
                or (name == parent) != (profile == 'parent')):
            raise ValueError('unsupported selection')
        return item

    item = record(host)
    profile = item['netdata']['profile']
    ula = ipaddress.ip_interface(record(parent)['management']['permanent_ipv6_ula']).ip
    env = Environment(loader=FileSystemLoader(CONFIG), undefined=StrictUndefined,
                      keep_trailing_newline=True)
    peers = access['peers']
    keys, sources = set(), []
    for name, peer in peers.items():
        record(name)
        key = UUID(peer['key'])
        if name == parent or key.version != 4 or str(key) != peer['key'] or key in keys:
            raise ValueError('invalid or repeated enrollment')
        keys.add(key)
        sources.extend(addresses(peer['sources']))
    if len(set(sources)) != len(sources):
        raise ValueError('overlapping Child sources')
    result = {
        'inventory-key': host + '\n',
        'netdata.sources': env.get_template('netdata.sources.j2').render(release=item['os']['release']),
    }
    if host == parent:
        admins = addresses(access['admins'])
        if set(admins).intersection(sources):
            raise ValueError('Child sources cannot be dashboard administrators')
        result['netdata.conf'] = env.get_template('parent/netdata.conf.j2').render(
            listeners=[fleet['parent_ipv4'], f'[{ula}]'], fleet=fleet, admins=admins, sources=sources)
        result['stream.conf'] = env.get_template('parent/stream.conf.j2').render(peers=peers)
    else:
        if set(peers) != {host}:
            raise ValueError('supply only the selected Child credential')
        result['netdata.conf'] = env.get_template(profile + '/netdata.conf.j2').render()
        result['stream.conf'] = env.get_template('child/stream.conf.j2').render(
            fqdn=members[parent], fleet=fleet, peer=peers[host])
        if host == fleet['pilot']:
            result['httpcheck.conf'] = (CONFIG / 'collectors/httpcheck.conf').read_text()
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host')
    parser.add_argument('access', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    try:
        info = args.access.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError('unsafe access file')
        files = render(args.host, json.loads(args.access.read_text()))
        args.output.mkdir(mode=0o700)
        for name, content in files.items():
            (args.output / name).write_text(content)
    except (OSError, LookupError, TypeError, ValueError, AttributeError) as error:
        parser.exit(1, f'Candidate rejected ({type(error).__name__}). Check private inputs and output path.\n')
