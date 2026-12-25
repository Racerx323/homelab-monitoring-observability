"""Render a single host's private candidate. No network access or deployment."""
import argparse
import ipaddress
import json
import os
import re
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


# Netdata v2.13.0 and v2.13.1 sys_fs_cgroup.c, enabled_cgroup_paths. A configured
# value replaces the entire list. Recompare on every package upgrade.
CGROUP_DEFAULTS = (
    '!*/init.scope !/system.slice/run-*.scope *user.slice/docker-* !*user.slice* *.scope '
    '!/machine.slice/*/.control !/machine.slice/*/payload* !/machine.slice/*/supervisor '
    '/machine.slice/*.service */kubepods/pod*/* */kubepods/*/pod*/* */*-kubepods-pod*/* '
    '*/*-kubepods-*-pod*/* !*kubepods* !*kubelet* !*/vcpu* !*/emulator !*.mount '
    '!*.partition !*.service !*.service/udev !*.socket !*.slice !*.swap !*.user !/ '
    '!/docker !*/libvirt !/lxc !/lxc/*/* !/lxc.monitor* !/lxc.pivot !/lxc.payload '
    '!*lxcfs.service/.control !/machine !/qemu !/system !/systemd !/user *'
)
WORKLOADS = ('web', 'worker', 'scheduler', 'postgresql', 'redis')


def pilot_cgroups(observation):
    if (not isinstance(observation, dict) or set(observation) != {'uid', 'paths'}
            or type(observation['uid']) is not int or not 0 < observation['uid'] < 2**32 - 1):
        raise ValueError('expected the current rootless Nautobot UID')
    uid = observation['uid']
    paths = observation['paths']
    if not isinstance(paths, dict) or set(paths) != set(WORKLOADS):
        raise ValueError('expected all five Nautobot workloads')
    prefix = f'/user.slice/user-{uid}.slice/user@{uid}.service/app.slice/'
    ids = set()
    rules = [f'!{prefix}nautobot-*.service/libpod-payload-']
    for name in WORKLOADS:
        base = prefix + f'nautobot-{name}.service/libpod-payload-'
        path = paths[name]
        if not isinstance(path, str) or not re.fullmatch(re.escape(base) + '[0-9a-f]{64}', path):
            raise ValueError('unexpected Nautobot payload path')
        ids.add(path[len(base):])
        # First match wins. Netdata's * also spans slashes. Keep only
        # direct payload children when Podman replaces a container.
        rules.extend((f'!{base}*/*', f'{base}*'))
    if len(ids) != len(WORKLOADS):
        raise ValueError('repeated payload identity')
    return ' '.join(rules) + ' ' + CGROUP_DEFAULTS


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
    if 'pilot_cgroups' in access and (host != 'j2-svpi4mf' or host != fleet['pilot'] or profile != 'child'):
        raise ValueError('cgroup override is pilot-only')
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
            if 'pilot_cgroups' in access:
                if read(ROOT / 'manifests/packages.yaml')['version'] not in ('2.13.0', '2.13.1'):
                    raise ValueError('review cgroup defaults for this Netdata version')
                patterns = pilot_cgroups(access['pilot_cgroups'])
                result['netdata.conf'] += (
                    '\n[plugin:cgroups]\n    enable by default cgroups matching = ' + patterns + '\n')
            result['httpcheck.conf'] = (CONFIG / 'collectors/httpcheck.conf').read_text()
    if host in groups['dns']['hosts'] and 'unbound' in read(inventory / 'groups/dns.yaml')['components']:
        result['unbound.conf'] = (CONFIG / 'collectors/unbound.conf').read_text()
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
