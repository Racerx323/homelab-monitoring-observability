"""Prepare offline or conduct one explicitly authorized attended pilot window."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import errno
import hashlib
import io
import json
import os
from pathlib import Path
import re
import select
import socket
import subprocess
import sys
import tarfile
import time
from uuid import uuid4

from parent_inputs import private
from pilot_observe import KNOWN_HOSTS_SHA256, TARGETS, check
from pilot_sample import PILOT, PARENT
from pilot_window import compare, identity
from prepare_peer import ADMINS, SOURCES, check_child, parse, verify_pair
from render import ROOT, INVENTORY, render, pilot_cgroups

CONF = '/etc/netdata/netdata.conf'
MODULES = ('pilot_file', 'pilot_sample', 'probe_pilot', 'pilot_target')
CHANGE = ROOT.parent / 'changes/2026-12-14-netdata'


def require(value, reason):
    if not value:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pins():
    paths = [p for p in ROOT.glob('*.py')]
    paths += [p for d in ('configs', 'manifests') for p in (ROOT / d).rglob('*') if p.is_file()]
    paths += [INVENTORY / n for n in ('groups/netdata.yaml', 'hosts.yaml', 'hosts/svmf.yaml',
                                      'hosts/j2-svpi4mf.yaml')]
    paths += [CHANGE / 'PLAN.md', ROOT / 'docs/OPERATIONS.md']
    return {str(p): sha(p.read_bytes()) for p in sorted(paths)}


def prepare(base, folder):
    private(base, True)
    private(folder, True)
    require(not any(folder.iterdir()) and folder.parent == base, 'fresh private directory required')
    install = base / 'w045-proposal.IATw7V6e'
    archive = base / 'w045-refresh.alxlTzTI'
    peer = base / 'w041-peer.bzO1fmq0'
    records = base / 'w041-child.Bp361qdo'
    controls = json.loads((install / 'attempt/controls.json').read_bytes())['hashes']
    key = parse((install / PILOT / 'stream.conf').read_text())['stream']['api key']
    peers = {PILOT: dict(key=key, sources=SOURCES)}
    child = render(PILOT, {'peers': peers})
    parent = render('svmf', dict(admins=ADMINS, peers=peers))
    verify_pair(render('svmf', dict(admins=ADMINS, peers={})), parent, child)
    files = {PILOT: {}, PARENT: {}}
    for host, names in [(PARENT, ['netdata.conf', 'stream.conf']),
                        (PILOT, ['netdata.conf', 'stream.conf', 'go.d/httpcheck.conf', 'ssl/parent-ca.pem'])]:
        retained = (records / ('pre.parent' if host == PARENT else 'pre.child')).read_text()
        for name in names:
            path = '/etc/netdata/' + name
            leaf = Path(name).name
            src = (peer / 'receiver' if host == PARENT else install / PILOT) / leaf
            private(src)
            content = src.read_bytes()
            require(sha(content) + '  ' + path in retained.splitlines(), 'baseline mismatch')
            if host == PILOT:
                require(controls[leaf] == sha(content), 'installation mismatch')
            if leaf != 'parent-ca.pem':
                require(content == (parent if host == PARENT else child)[leaf].encode(), 'render drift')
            files[host][path] = sha(content)
    deb = 'netdata_2.13.0_arm64.deb'
    package = archive / 'archives' / deb
    require(sha(package.read_bytes()) == json.loads((archive / 'expected.json').read_bytes())[deb],
            'archive drift')
    with tarfile.open(fileobj=io.BytesIO(subprocess.check_output(['dpkg-deb', '--fsys-tarfile', package]))) as tar:
        files[PILOT]['/usr/sbin/netdata'] = sha(tar.extractfile('./usr/sbin/netdata').read())
    claim = re.search(r'^Claimed Id: (\S+)$', (records / 'pre.parent').read_text(), re.M)[1]
    keys = (archive / 'comparison/known_hosts').read_bytes()
    require(sha(keys) == KNOWN_HOSTS_SHA256, 'SSH key drift')
    (folder / 'known_hosts').write_bytes(keys)
    (folder / 'sender').write_text(child['stream.conf'])
    leaf = json.loads((base / 'handoff-public-check.json').read_bytes())['netdata_leaf_sha256']
    require(re.fullmatch('[a-f0-9]{64}', leaf), 'leaf')
    record = dict(id=str(uuid4()), folder=str(folder), sources=pins(), files=files,
                  claim=sha(claim.encode()), leaf=leaf, created=int(time.time()))
    raw = json.dumps(record, sort_keys=True).encode()
    (folder / 'review.json').write_bytes(raw)
    return sha(raw)


def verify(folder, pin):
    private(folder, True)
    for name in ('review.json', 'sender', 'known_hosts'):
        private(folder / name)
    raw = (folder / 'review.json').read_bytes()
    require(sha(raw) == pin, 'wrong reviewed operation')
    doc = json.loads(raw)
    require(doc['folder'] == str(folder) and doc['sources'] == pins(), 'reviewed inputs drifted')
    require(sha((folder / 'known_hosts').read_bytes()) == KNOWN_HOSTS_SHA256 and
            sha((folder / 'sender').read_bytes()) == doc['files'][PILOT]['/etc/netdata/stream.conf'],
            'private inputs drifted')
    return doc


def program(req, sources):
    parts = ['import types,sys,json']
    for name in MODULES:
        path = ROOT / (name + '.py')
        source = path.read_bytes()
        require(sha(source) == sources[str(path)], 'target source drift')
        parts.append(f"m=types.ModuleType({name!r});sys.modules[m.__name__]=m;exec({source!r},m.__dict__)")
    parts.append(f'print(json.dumps(m.run({req!r})))')
    return '\n'.join(parts).encode()


def lan_denied():
    for address in SOURCES:
        for port in (19998, 19999):
            with socket.socket(socket.AF_INET6 if ':' in address else socket.AF_INET) as sock:
                sock.settimeout(3)
                require(sock.connect_ex((address, port)) == errno.ECONNREFUSED, 'LAN denial inconclusive')


def reserve(folder, pin, approved):
    doc = verify(folder, pin)
    require(doc['created'] <= approved <= time.time() < approved + 600, 'approval window')
    with (folder / 'attempt').open('x') as f:
        print(pin, approved, time.time(), file=f, flush=True)
        os.fsync(f.fileno())
    return doc


class Window:
    def __init__(self, folder, doc):
        self.folder, self.doc = folder, doc
        self.boots = dict.fromkeys(TARGETS, 'initial')
        self.rows = []
        self.extra = {}
        self.overlay = False
        self.begin = time.monotonic()
        self.deadline = self.begin + 900
        self.parent = None
        self.lost = False
        self.admission = None

    def remaining(self):
        left = self.deadline - time.monotonic()
        require(left > 1, 'phase deadline')
        return left

    def note(self, kind, value):
        with (self.folder / 'events').open('a') as f:
            print(json.dumps([time.time(), kind, value]), file=f, flush=True)
        print(kind, flush=True)

    def remote(self, action, host=PILOT, active=False):
        files = self.doc['files'][host].copy()
        if host == PILOT and self.overlay:
            files[CONF] = self.extra['candidate_sha']
        keys = self.folder / 'known_hosts'
        require(sha(keys.read_bytes()) == KNOWN_HOSTS_SHA256, 'host key drift')
        req = dict(host=host, boot=self.boots[host], action=action, files=files, active=active,
                   claim=self.doc['claim'], leaf=self.doc['leaf'], id=self.doc['id'],
                   until=time.time() + self.remaining(), **(self.extra if host == PILOT else {}))
        cmd = ['ssh', '-F', '/dev/null', '-T', '-oBatchMode=yes', '-oConnectTimeout=7',
               '-oStrictHostKeyChecking=yes', '-oUpdateHostKeys=no', '-oGlobalKnownHostsFile=/dev/null',
               '-oUserKnownHostsFile=' + str(keys), TARGETS[host], 'sudo -n timeout 45 python3 -IB -']
        body = program(req, self.doc['sources'])
        try:
            proc = subprocess.run(cmd, input=body, capture_output=True, timeout=min(55, self.remaining()))
        except BaseException:
            self.lost = True
            raise
        if proc.returncode in (124, 137, 255):
            self.lost = True
        self.note(host + ' ' + action, dict(status=proc.returncode, diagnostics=proc.stderr[-800:].decode(errors='replace')))
        require(proc.returncode == 0 and not proc.stderr, 'SSH or target failure')
        result = json.loads(proc.stdout)
        self.note(action + ' observation', result)
        self.remaining()
        return result

    def pair(self, active=False, final=False):
        action = 'admit' if self.boots[PILOT] == 'initial' else 'sample'
        scheduled = time.time()
        self.next = time.monotonic() + 60
        with ThreadPoolExecutor(2) as pool:
            jobs = {h: pool.submit(self.remote, action, h, active) for h in TARGETS}
            child, parent = jobs[PILOT].result(), jobs[PARENT].result()
        for host, row in [(PILOT, child), (PARENT, parent)]:
            load = 'loaded' if active or host == PARENT else 'masked'
            require(not check(row, host, self.boots[host], scheduled, agent_load=load), 'paused')
            self.boots[host] = row['boot']
        require(parent['memory_kib']['MemAvailable'] >= 2 * 1024**2 and
                min(parent['free_bytes'].values()) >= 120000000000 and
                parent['units']['uptime-kuma-backup.service']['ActiveState'] == 'inactive', 'Parent limits')
        require(parent['units']['netdata.service']['InvocationID'], 'missing Parent invocation')
        if self.parent:
            require(parent['vm'] == self.parent['vm'] and parent['units']['netdata.service']['InvocationID']
                    == self.parent['units']['netdata.service']['InvocationID'], 'Parent drift')
        self.parent = parent
        u = child['unit']
        check_child(PILOT, self.boots[PILOT], child['boot'], active, (u['ActiveState'], u['UnitFileState']),
                    tuple(child['masks']),
                    int(u['MainPID']), child['tcp'], child['udp'])
        if self.admission is None:
            self.admission = child
        require(identity(child) == identity(self.admission), 'workload selection changed')
        for name, baseline in self.admission['workloads'].items():
            current = child['workloads'][name]
            require((baseline['pid'], baseline['restarts'], baseline['events']['oom_kill']) ==
                    (current['pid'], current['restarts'], current['events']['oom_kill']), 'workload changed')
        require(child['vm'] == self.admission['vm'] and child['temperature_mC'] < 75000
                and min(child['free_bytes'].values()) >= 12 * 1024**3
                and child['memory_kib']['MemAvailable'] >= 3 * 1024**2
                and child['units']['nautobot-protection.service']['ActiveState'] == 'inactive'
                and all(0 < x[1] <= 1 for x in child['health'].values()), 'pilot resource drift')
        self.rows.append(child)
        if len(self.rows) >= 2:
            self.note('native comparisons', compare(self.rows, self.boots[PILOT], complete=final))
        require(len(child['connections']) == len(parent['connections']) == int(active), 'peer count')
        if active:
            local, peer = child['connections'][0].split()[2:4]
            require(parent['connections'][0].split()[2:4] == [peer, local]
                    and (local.rsplit(':', 1)[0].strip('[]'), peer) in
                    ((SOURCES[0], '10.1.3.83:19999'), (SOURCES[1], '[fd36:5aa8:6971:1::83]:19999'))
                    and 'netdata' in child['connections'][0] and 'netdata' in parent['connections'][0], 'peer pair')
            print('Verify inbound endpoints', local, peer, flush=True)

    def bind(self):
        row = self.rows[-1]
        selection = identity(row)
        key = parse((self.folder / 'sender').read_text())['stream']['api key']
        access = {'peers': {PILOT: {'key': key, 'sources': SOURCES}}}
        before = render(PILOT, access)
        after = render(PILOT, dict(access, pilot_cgroups=selection))
        candidate = after['netdata.conf']
        expected = before['netdata.conf'] + '\n[plugin:cgroups]\n    enable by default cgroups matching = '
        require(candidate == expected + pilot_cgroups(selection) + '\n' and
                after == dict(before, **{'netdata.conf': candidate})
                and sha(before['netdata.conf'].encode()) == self.doc['files'][PILOT][CONF], 'overlay mismatch')
        workloads = {n: {k: v[k] for k in ('pid', 'container', 'path', 'restarts')}
                     for n, v in row['workloads'].items()}
        self.extra = dict(workloads=workloads, vm=row['vm'], candidate=candidate, candidate_sha=sha(candidate.encode()),
                          original_sha=self.doc['files'][PILOT][CONF])
        self.note('bound selection', self.extra)
        require(sha(before['stream.conf'].encode()) == self.doc['files'][PILOT]['/etc/netdata/stream.conf']
                and sha(before['httpcheck.conf'].encode()) == self.doc['files'][PILOT]['/etc/netdata/go.d/httpcheck.conf'],
                'sender or HTTP drift')
        require(self.doc['sources'] == pins(), 'source drift')

    def tick(self, active=False, final=False):
        delay = max(0, min(self.remaining(), self.next - time.monotonic()))
        if delay and sys.stdin.isatty():
            require(not select.select([sys.stdin], [], [], delay)[0], 'operator interruption')
        else:
            time.sleep(delay)
        self.remaining()
        self.pair(active, final)

    def confirm(self, label, active):
        print(label, 'Type PASS to confirm, anything else stops.', flush=True)
        while True:
            wait = min(self.remaining(), max(0, self.next - time.monotonic()))
            if select.select([sys.stdin], [], [], wait)[0]:
                require(sys.stdin.readline().strip() == 'PASS', 'operator hold')
                self.remaining()
                self.note('attested', label)
                return
            self.remaining()
            self.pair(active)

    def execute(self):
        backed = changed = attempted = passed = False
        try:
            self.pair()
            print('Check both protection timers against the full window in the private events.', flush=True)
            self.remote('probe')
            self.confirm('Both dashboards, authenticated Parent function, no backup conflict and console ready?', False)
            self.tick()
            self.bind()
            path = self.remote('backup')
            backed = True
            print('Console recovery directory', path, flush=True)
            self.note('admitted boots', self.boots)
            require(self.remaining() > 100, 'insufficient admission time')
            changed = True
            self.remote('apply')
            self.overlay = True
            self.remaining()
            require(time.monotonic() < self.next, 'missed monitoring boundary')
            attempted = True
            start = time.monotonic()
            self.deadline = min(self.begin + 900, start + 300)
            self.remote('start')
            self.deadline = min(self.begin + 1800, start + 300)
            self.tick(True)
            lan_denied()
            self.confirm('One live encrypted inbound peer matching both endpoints and both dashboard sessions?', True)
            self.deadline = self.begin + 1800
            while len(self.rows) < 3 or any(r['units']['netdata.service']['LoadState'] != 'loaded'
                                            for r in self.rows[-3:]):
                self.tick(True)
            print('Compare the private native comparisons in events with both chart intervals.', flush=True)
            self.confirm('All five chart pairs match, HTTP cycles, disk, network, health and ML checked?', True)
            self.confirm('Authorized journal matches, restricted and signed-out denial confirmed?', True)
            self.remaining()
            passed = True
        finally:
            self.deadline = self.begin + 2700
            try:
                require(not self.lost, 'transport uncertain, console takeover')
                if attempted:
                    self.remote('stop')
                if changed:
                    self.remote('restore')
                    self.overlay = False
                if backed:
                    if passed:
                        self.tick(final=True)
                    else:
                        self.pair_recovery()
                    self.remaining()
                    self.remote('cleanup')
                    self.note('recovery verified', True)
            except BaseException:
                print('Console takeover now. Do not repeat the start. Check mask and recovery files.', flush=True)
                raise
        if passed:
            self.confirm_recovery()
        self.note('attended checks complete', passed)

    def confirm_recovery(self):
        print('Confirm Parent dashboards intact on both families and no online Child. Type PASS.', flush=True)
        require(select.select([sys.stdin], [], [], self.remaining())[0]
                and sys.stdin.readline().strip() == 'PASS', 'browser recovery unconfirmed')
        self.remaining()
        self.note('browser recovery', True)

    def pair_recovery(self):
        # Do not wait for a steady interval after a failure.
        previous = self.rows
        self.rows = []
        try:
            self.pair()
        finally:
            self.rows = previous


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['prepare', 'verify', 'attended'])
    parser.add_argument('folder', type=Path)
    parser.add_argument('--review')
    parser.add_argument('--approved-utc', type=int)
    args = parser.parse_args()
    folder = args.folder.absolute()
    os.umask(0o077)
    if args.mode == 'prepare':
        print(prepare(folder.parent, folder))
        return
    verify(folder, args.review)
    if args.mode == 'verify':
        return
    require(args.approved_utc and sys.stdin.isatty() and sys.stdout.isatty(), 'attendance')
    require(input('After explicit approval and independent console handoff type ATTENDING: ') == 'ATTENDING',
            'attendance declined')
    doc = reserve(folder, args.review, args.approved_utc)
    Window(folder, doc).execute()


if __name__ == '__main__':
    main()
