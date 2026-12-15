"""Bind the attended token-free reconnect to installed evidence. No SSH or claim execution."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import yaml

from bind_parent import checked
from bootstrap_parent import bootstrap, lan
from parent_inputs import private

ROOT = Path(__file__).resolve().parent
CHANGE = ROOT.parent / 'changes/2026-12-14-netdata'
HOSTS = {
    '10.1.3.83': ('svmf', 'J1-SVMF'),
    '10.1.0.53': ('pihole0', 'j1-svpihole0'),
    '10.1.0.54': ('pihole00', 'j1-svpihole00'),
}
FILES = ('bind_activation.py', 'bind_parent.py', 'review_delta.py', 'parent_inputs.py',
         'verify_parent_tls.py', 'parent_host.py', 'check_parent_access.py',
         'bootstrap_parent.py', 'probe_parent.py', 'check_ingress.py',
         'configs/parent/netdata.conf.j2', 'docs/OPERATIONS.md', 'docs/NETDATA_DEPLOYMENT_PLAN.md')


def sha(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('unsafe file: ' + path.name)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def trusted_keys():
    def key(host):
        lines = subprocess.check_output(['ssh-keygen', '-F', host, '-f', Path.home() / '.ssh/known_hosts'],
                                        text=True).splitlines()
        value, = [row.split()[2] for row in lines if row.split()[1:2] == ['ssh-ed25519']]
        return value
    records = []
    for address, (alias, _) in HOSTS.items():
        value = key(address)
        if value != key(alias + '.local.theama.co'):
            raise ValueError('host alias mismatch')
        records.append(f'{address} ssh-ed25519 {value}\n')
    return ''.join(records)


def inputs(base, start):
    private(base, True)
    old = base / 'w029-proposal'
    operation = json.loads(checked(old / 'operation.json',
                                   '12913dace469502ccc7c4c94f6568eed7c5827d28b65374fb801bd02acd5522a'))
    controls = json.loads((old / 'attempt/controls.json').read_bytes())
    prior = json.loads((old / 'attempt/baseline.json').read_bytes())
    if (not prior or any(controls[k] != v for k, v in prior.items()) or
            prior['inventory'] != (old / 'attempt/before').read_text() or
            (old / 'live/status').read_text().strip() != '0' or
            sha(old / 'live/log') != '4a0f1545d3b151e0ce988ca5e09010c8af64bf45a33bc2df7bf7d078628e5345'):
        raise ValueError('installation receipt mismatch')
    review = yaml.safe_load(checked(CHANGE / 'parent-review.yaml',
                                    '9891e1d1e98379f1d3dfb6af446afa2ddf41a18fb4e1000a3efe72820cd79954'))
    if (controls['archives'] != review['archives_sha256'] or
            controls['hashes'] != {**review['render_sha256'], **operation['public']} or
            sha(ROOT / 'parent_host.py') != controls['host_sha256'] or
            operation['leaf'] != json.loads((base / 'handoff-public-check.json').read_bytes())['netdata_leaf_sha256']):
        raise ValueError('installed inputs changed')
    original = base / 'w033-isolation/installed.conf'
    isolated = base / 'w035-review/render.conf'
    steady = base / 'w035-review/render-lan.conf'
    if (bootstrap(original.read_bytes()) != isolated.read_bytes() or
            lan(original.read_bytes()) != steady.read_bytes() or
            sha(isolated) != '863447d0c6e6c5adbce0fd56ce7465d23f8e602fd78fe6bbd072fa364df21396' or
            sha(steady) != '8d8c0b696bb7a5206056202d0beccf91789299cb1fbee6208d6ebca8656342e4'):
        raise ValueError('reconnect or recovery drift')
    receipts = []
    for window, checksum, phases in (
        ('w034-1612', '02b050f60fecdf800ca1271e5da279b576d10a689349b3e1396e14742a90f723',
         ('contain', 'retire', 'recovered')),
        ('w036-1630', '2e466c5346026c6af1433ece81fa394fc94e01fc0c21ae6eb9f708d16899ac23',
         ('recover', 'readback')),
    ):
        attempt = base / window / 'attempt'
        receipt = attempt / 'receipt.sha256'
        for line in checked(receipt, checksum).decode().splitlines():
            expected, name = line.split()
            checked(attempt / name, expected)
        if any((attempt / f'{phase}.status').read_text().strip() != '0' for phase in phases):
            raise ValueError('previous recovery incomplete')
        receipts.append(receipt)
    ref = base / 'w031-handoff-location.json'
    private(ref)
    if os.path.lexists(json.loads(ref.read_text())['location']):
        raise ValueError('bootstrap token staging still present')
    paths = [ROOT / name for name in FILES]
    paths.extend(CHANGE / name for name in ('PLAN.md', 'parent-review.yaml', 'parent-binding.yaml'))
    paths.extend(old / name for name in ('operation.json', 'attempt/controls.json', 'attempt/baseline.json',
                                         'attempt/before', 'live/status', 'live/log', 'approved-PLAN.md'))
    paths.extend([*receipts, ref, original, isolated, steady, base / 'handoff-public-check.json'])
    for alias, hostname in HOSTS.values():
        path = ROOT.parents[1] / f'homelab-server-configs/inventory/prod/hosts/{alias}.yaml'
        if yaml.safe_load(path.read_bytes())['hostname'].lower() != hostname.lower():
            raise ValueError('inventory identity drift')
        paths.append(path)
    return dict(start_utc=start, latest_exclusive=start + 300, duration_seconds=2700,
                start_agent_by=600, reconnect_timeout=300, allow_claim=False, forward_stop=1800, sample_interval=60,
                hosts=HOSTS, ssh_user='pi', leaf=operation['leaf'], evidence=str(base),
                keys_sha256=hashlib.sha256(trusted_keys().encode()).hexdigest(),
                sha256={str(p): sha(p) for p in paths})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'review', 'reserve'])
    parser.add_argument('directory', type=Path)
    parser.add_argument('value', help='ISO start with offset for prepare, otherwise approved SHA-256')
    args = parser.parse_args()
    os.umask(0o077)
    directory = args.directory
    manifest = directory / 'activation.json'
    keys = directory / 'known_hosts'
    if args.action == 'prepare':
        start = datetime.datetime.fromisoformat(args.value)
        if start.tzinfo is None or start.timestamp() <= time.time():
            parser.error('future start with explicit offset required')
        record = inputs(directory.parent, int(start.timestamp()))
        directory.mkdir(mode=0o700)
        keys.write_text(trusted_keys())
        manifest.write_text(json.dumps(record, sort_keys=True, indent=2) + '\n')
        print(sha(manifest))
        return
    private(directory, True)
    private(manifest)
    private(keys)
    record = json.loads(checked(manifest, args.value))
    if (record != json.loads(json.dumps(inputs(directory.parent, record['start_utc']))) or
            sha(keys) != record['keys_sha256']):
        parser.error('activation inputs changed')
    attempt = directory / 'attempt'
    now = int(time.time())
    if os.path.lexists(attempt) or now >= record['latest_exclusive']:
        parser.error('attempt consumed or window expired')
    if args.action == 'reserve':
        if now < record['start_utc']:
            parser.error('window not open')
        attempt.mkdir(mode=0o700)
        (attempt / 'start').write_text(f'{args.value} {now}\n')
    print(args.action + ' passed')


if __name__ == '__main__':
    main()
