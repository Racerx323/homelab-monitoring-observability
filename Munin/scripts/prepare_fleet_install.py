#!/usr/bin/python3
"""Bind authenticated local packages and current host inputs for foundation install.

APT signature verification and closure review precede this command. It does not
download, install, configure or start a service.
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import tarfile


def canonical_packages(rows, package_root):
    """Normalize reviewed archive paths without accepting another directory."""
    result = []
    seen = set()
    for row in rows:
        filename = row['filename']
        if not isinstance(filename, str) or not filename:
            raise ValueError('package filename must be a nonempty string')
        path = Path(filename)
        if (str(path) != filename or '..' in path.parts
                or (path.is_absolute() and path.parent != package_root)
                or (not path.is_absolute() and path.name != filename)
                or path.suffix != '.deb'):
            raise ValueError('package filename must be a basename or direct archive-cache child')
        if path.name in seen:
            raise ValueError('duplicate package archive filename')
        seen.add(path.name)
        result.append(dict(row, filename=path.name))
    return result


def settings_hashes(archive):
    result = subprocess.run(['/usr/bin/dpkg-deb', '--fsys-tarfile', str(archive)],
                            capture_output=True, check=True, timeout=30)
    names = {'etc/munin/plugin-conf.d/munin-node': 'default_settings_sha256',
             'etc/munin/plugin-conf.d/README': 'settings_readme_sha256'}
    hashes = {}
    with tarfile.open(fileobj=io.BytesIO(result.stdout), mode='r:') as stream:
        for member in stream:
            name = member.name.removeprefix('./')
            if name not in names:
                continue
            if not member.isfile() or member.size > 1024 * 1024 or names[name] in hashes:
                raise ValueError('invalid package settings member')
            hashes[names[name]] = hashlib.sha256(stream.extractfile(member).read()).hexdigest()
    if set(hashes) != set(names.values()):
        raise ValueError('package settings missing')
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'packages', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--hostname', required=True)
    parser.add_argument('--listen', action='append', required=True)
    parser.add_argument('--allow', action='append', required=True)
    parser.add_argument('--fixture', action='store_true', help='isolated systemd container qualification only')
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--manifest-sha256', required=True)
    args = parser.parse_args()
    if os.geteuid() != 0 or socket.gethostname() != args.hostname:
        raise ValueError('root on the declared host required')
    if args.fixture and (not Path('/run/.containerenv').exists() or
                         Path('/proc/1/comm').read_text().strip() != 'systemd'):
        raise ValueError('fixture requires isolated systemd container')
    for path in (args.source, args.packages, args.output.parent):
        if not path.is_absolute() or path.resolve() != path:
            raise ValueError('direct absolute path required')
        for parent in (path, *path.parents):
            info = parent.stat()
            if info.st_uid != 0 or info.st_mode & 0o022:
                raise ValueError('root-owned non-writable ancestry required')
    loader = importlib.util.spec_from_file_location('installer', Path(__file__).with_name('install_ntp_node.py'))
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)
    manifest_raw = module.secure(args.manifest)[0]
    if module.sha(manifest_raw) != args.manifest_sha256:
        raise ValueError('authenticated closure manifest digest mismatch')
    admitted = canonical_packages(json.loads(manifest_raw)['packages'], args.packages)
    packages = []
    archives = sorted(args.packages.glob('*.deb'))
    if not 3 <= len(archives) <= 128:
        raise ValueError('bounded authenticated package closure required')
    for archive in archives:
        raw = subprocess.check_output(['/usr/bin/dpkg-deb', '-f', str(archive),
                                       'Package', 'Version', 'Architecture'], text=True, timeout=15)
        fields = dict(line.split(': ', 1) for line in raw.splitlines())
        packages.append({'package': fields['Package'], 'version': fields['Version'],
                         'architecture': fields['Architecture'], 'filename': archive.name,
                         'sha256': module.sha(module.secure(archive)[0])})
    if sorted(packages, key=lambda row: row['filename']) != sorted(admitted, key=lambda row: row['filename']):
        raise ValueError('package files differ from the authenticated reviewed closure')
    node = [row for row in packages if row['package'] == 'munin-node']
    if len(node) != 1:
        raise ValueError('one munin-node archive required')
    profile = 'node/profiles/ntp/profile.json'
    policy = module.POLICY
    spec = {'schema': 1, 'operation_id': args.output.name, 'profile': 'ntp-foundation',
            'hostname': args.hostname, 'boot_id': Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
            'architecture': subprocess.check_output(['/usr/bin/dpkg', '--print-architecture'], text=True).strip(),
            'source_root': str(args.source), 'package_root': str(args.packages), 'packages': packages,
            'policy_before_sha256': module.sha(module.secure(policy)[0]) if policy.exists() else None,
            'artifacts': {profile: module.sha(module.secure(args.source / profile)[0])},
            'listen_addresses': args.listen, 'allow_addresses': args.allow,
            'protected_files': {}}
    spec.update(settings_hashes(args.packages / node[0]['filename']))
    if args.fixture:
        spec['fixture'] = True
    inventory = subprocess.check_output(['/usr/bin/dpkg-query', '-W',
        '-f=${binary:Package}\t${Version}\t${Architecture}\t${db:Status-Abbrev}\n'])
    spec['package_inventory_sha256'] = module.sha(inventory)
    spec['service_identity'] = module.Installer(spec, 'preparing').identity()
    os.umask(0o077)
    args.output.mkdir(mode=0o700)
    raw = module.encoded(spec)
    (args.output / 'spec.json').write_bytes(raw)
    digest = module.sha(raw)
    module.Installer(spec, digest).preflight()
    print(json.dumps({'spec': str(args.output / 'spec.json'), 'sha256': digest, 'preflight': 'passed'}))


if __name__ == '__main__':
    main()
