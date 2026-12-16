"""Build a private, offline pilot receiver review from accepted installation evidence."""
import argparse
import configparser
from difflib import unified_diff
import json
import os
from pathlib import Path
import re
import sys
from uuid import UUID

from bootstrap_parent import STREAM, digest, lan
from parent_inputs import private
from render import ROOT, read, render

CHILD = 'j2-svpi4mf'
SOURCES = ['10.1.2.170', 'fd36:5aa8:6971:1::170']
ADMINS = ['10.1.0.53', '10.1.0.54']
FILES = ('netdata.conf', 'stream.conf')


def require(condition):
    if not condition:
        raise ValueError('peer check failed')


def parse(text):
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read_string(text)
    require(not cfg.defaults())
    return cfg


def verify_pair(before, after, child):
    sender = parse(child['stream.conf'])
    require(sender.sections() == ['stream'])
    stream = sender['stream']
    key = stream['api key']
    require(stream['enabled'] == 'yes' and stream['destination'] == 'svmf.local.theama.co:19999:SSL'
            and stream['ssl skip certificate verification'] == 'no'
            and stream['cafile'] == '/etc/netdata/ssl/parent-ca.pem')
    allowed = dict(before)
    web = parse(before['netdata.conf'])['web']
    require(web['allow connections from'].split() == web['allow dashboard from'].split() == ADMINS)
    expected = before['netdata.conf']
    for name, old, new in [('connections', ' '.join(ADMINS), ' '.join(ADMINS + SOURCES)),
                           ('streaming', '!localhost !*', ' '.join(SOURCES))]:
        line = f'    allow {name} from = {old}\n'
        require(expected.count(line) == 1)
        expected = expected.replace(line, f'    allow {name} from = {new}\n')
    allowed['netdata.conf'] = expected
    receiver = parse(after['stream.conf'])
    require(receiver.sections() == ['stream', key] and after['stream.conf'].startswith(before['stream.conf']))
    require(dict(receiver['stream']) == {'enabled': 'no'})
    require(dict(receiver[key]) == {'enabled': 'yes', 'allow from': ' '.join(SOURCES), 'db': 'dbengine',
                                    'health enabled': 'yes', 'enable compression': 'yes',
                                    'enable replication': 'yes', 'replication period': '1h'})
    allowed['stream.conf'] = after['stream.conf']
    require(allowed == after)
    return key


def recovery_state(current, before, after):
    require(set(before) == set(after) == set(FILES) and before != after)
    if current == before:
        return 'baseline'
    if current == after:
        return 'paired'
    raise ValueError('mixed or unrelated Parent state')


def check_child(host, admitted_boot, boot, active, unit, masks, pid, tcp, udp):
    """Check captured systemd state and root ss -Hlntp / -Hlnup snapshots."""
    require(host.lower() == CHILD and UUID(admitted_boot).int and boot == admitted_boot)
    require(masks == ('masked', 'masked'))
    require(type(active) is bool and type(pid) is int)
    require((active and pid > 1 and unit == ('active', 'disabled')) or
            (not active and pid == 0 and unit == ('inactive', 'masked')))
    expected = {'127.0.0.1:19999', '[::1]:19999'} if active else set()
    for snapshot, state in ((tcp, 'LISTEN'), (udp, 'UNCONN')):
        for line in snapshot.splitlines():
            fields = line.split(None, 5)
            require(len(fields) >= 5 and fields[0] == state)
            local = fields[3]
            owners = re.findall(r'"([^"]+)",pid=(\d+),', line)
            if (local.split(':')[-1] in {'8125', '19998', '19999'} or
                    any(name == 'netdata' or owner == str(pid) for name, owner in owners)):
                require(state == 'LISTEN' and local in expected and owners == [('netdata', str(pid))])
                expected.remove(local)
    require(not expected)


def prepare(root, receipt_pin, output):
    private(root, True)
    proposal = root / 'w045-proposal.IATw7V6e'
    private(proposal, True)
    receipt = (proposal / 'live.receipts').read_bytes()
    require(digest(receipt) == receipt_pin)
    required = {'attempt/controls.json', 'run/status', 'review.json', 'operation.json', 'attempt/attempt'}
    for line in receipt.decode().splitlines():
        sha, name = line.split('  ', 1)
        path = proposal / name
        require(path.resolve().is_relative_to(proposal))
        private(path)
        require(digest(path.read_bytes()) == sha)
        required.discard(name)
    require(not required and (proposal / 'run/status').read_text().strip() == '0')
    op = (proposal / 'operation.json').read_bytes()
    require((proposal / 'attempt/attempt').read_text().split()[0] == digest(op))
    review = json.loads((proposal / 'review.json').read_bytes())
    require(review['inventory_key'] == CHILD)
    controls = json.loads((proposal / 'attempt/controls.json').read_bytes())
    directory = proposal / CHILD
    private(directory, True)
    child = {}
    for name in ('inventory-key', 'netdata.conf', 'stream.conf', 'netdata.sources', 'httpcheck.conf', 'parent-ca.pem'):
        path = directory / name
        private(path)
        data = path.read_bytes()
        require(digest(data) == controls['hashes'][name] == review['render_sha256'][name])
        child[name] = data.decode()
    require(digest(child.pop('parent-ca.pem').encode()) == json.loads(op)['ca_sha256'])
    key = parse(child['stream.conf'])['stream']['api key']
    peers = {CHILD: {'sources': SOURCES, 'key': key}}
    require(child == render(CHILD, {'peers': peers}))
    access = read(ROOT.parent / 'changes/2026-12-14-netdata/parent-review.yaml')['access']
    require(access == {'admins': ADMINS, 'peers': {}})
    original = render('svmf', access)
    require(original['netdata.conf'].encode() == lan((root / 'w033-isolation/installed.conf').read_bytes())
            == (root / 'w035-review/render-lan.conf').read_bytes())
    require(digest(original['stream.conf'].encode()) == STREAM)
    paired = render('svmf', dict(access, peers=peers))
    verify_pair(original, paired, child)
    private(output, True)
    require(not any(output.iterdir()))
    diff = []
    for role, files in [('baseline', original), ('receiver', paired)]:
        dest = output / role
        dest.mkdir(mode=0o700)
        for name in FILES:
            with (dest / name).open('x') as f:
                f.write(files[name])
    for name in FILES:
        diff.extend(unified_diff(original[name].splitlines(True), paired[name].splitlines(True),
                                 'baseline/' + name, 'receiver/' + name))
    redacted = ''.join(diff).replace(key, 'REDACTED')
    require(key not in redacted and not re.search(r'[a-f0-9]{8}-[a-f0-9-]{27,}', redacted))
    (output / 'review.diff').write_text(redacted)
    for role, files in [('baseline', original), ('receiver', paired)]:
        staged = {name: (output / role / name).read_text() for name in FILES}
        require(staged == {name: files[name] for name in FILES})


if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('receipt_pin')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        prepare(args.root, args.receipt_pin, args.output)
    except Exception as error:
        sys.exit('Private peer review held (' + type(error).__name__ + ')')
