"""Single-use native APT observation. Read a digest-bound data stream on fd 3."""
import datetime
import email.utils
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time

PREFIX = 'repository.netdata.cloud_repos_stable_debian_bookworm_'
BOOT = Path('/proc/sys/kernel/random/boot_id')
LISTS = Path('/var/lib/apt/lists')
PARTS = Path('/etc/apt/sources.list.d')
SERVICES = ['apache2', 'munin-node', 'apprise-api', 'mailrise']
LIMIT = 1024**3
PILOT_HEADER = '3c30200da03da49c86637ea7655f0a3345447693e7d911355c0f1803c80c7b8f'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def event(**data):
    print(json.dumps(dict(utc=int(time.time()), **data)), flush=True)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def run(*cmd):
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if result.stderr or result.returncode:
        event(tool=cmd[0], status=result.returncode, error=result.stderr[:500])
    require(result.returncode == 0, cmd[0] + ' failed')
    if cmd[0] in ('apt-get', 'apt-cache'):
        require(not result.stderr, 'APT diagnostics require review')
    return result.stdout


def originals():
    entries = [Path('/var/lib/dpkg/status'), Path('/var/lib/apt/extended_states'),
               Path('/usr/sbin/policy-rc.d')]
    entries.extend(sorted(Path('/etc/apt').rglob('*')))
    entries.extend(sorted(LISTS.iterdir()))
    return {str(p): digest(p) for p in entries if p.is_file() and p.name != 'lock'}


def pilot_sources(files):
    selected = {k: v for k, v in files.items() if k == '/etc/apt/sources.list'
                or (k.startswith('/etc/apt/sources.list.d/') and k.endswith(('.sources', '.list')))}
    actual = hashlib.sha256(json.dumps(selected, sort_keys=True).encode()).hexdigest()
    event(source_count=len(selected), sources_sha256=actual)
    require(actual == '8dcb64fe477ca8192b08038c16145ae716a38afd28929a52c15489ec4fbea092',
            'pilot APT sources drift')


def state(pilot=False, inventory_sha256=None):
    if pilot:
        require(socket.gethostname().lower() == 'j2-svpi4mf', 'pilot hostname')
        require(run('systemctl', 'is-active', 'munin-node').strip() == 'active', 'Munin health')
        uid = run('id', '-u', 'nautobot').strip()
        units = ['nautobot-' + name + '.service' for name in
                 ('web', 'worker', 'scheduler', 'postgresql', 'redis')]
        observed = run('runuser', '-u', 'nautobot', '--', 'env', 'XDG_RUNTIME_DIR=/run/user/' + uid,
                       'systemctl', '--user', 'is-active', *units)
        require(observed.splitlines() == ['active'] * len(units), 'pilot service baseline')
        inventory = run('dpkg-query', '-W',
                        r'-f=${Package}\t${Architecture}\t${Version}\t${db:Status-Abbrev}\n')
        actual = hashlib.sha256(inventory.encode()).hexdigest()
        event(inventory_sha256=actual)
        require(actual == inventory_sha256,
                'pilot inventory drift')
        files = originals()
        pilot_sources(files)
        return BOOT.read_text().strip(), files

    services = run('systemctl', 'is-active', *SERVICES).splitlines()
    require(services == ['active'] * len(SERVICES), 'service baseline')
    return BOOT.read_text().strip(), originals()


def receive(stream, destination, size, expected):
    with destination.open('xb') as output:
        while size:
            data = stream.read(min(size, 1024**2))
            require(data, 'truncated payload')
            output.write(data)
            size -= len(data)
    require(digest(destination) == expected, 'transfer digest mismatch')


def compare(stage, stream, manifest, baseline, pilot=False):
    prefix = PREFIX.replace('bookworm', 'trixie') if pilot else PREFIX
    count = 23 if pilot else 22
    if pilot:
        require(len(manifest) == 27 and len({row[0] for row in manifest}) == 27, 'pilot members')
    lists, parts, cache = [stage / name for name in ('lists', 'parts', 'archives')]
    for directory in (lists, parts, cache, lists / 'partial', cache / 'partial'):
        directory.mkdir(mode=0o700)
    copies = [(p, lists / p.name) for p in LISTS.iterdir() if p.is_file() and p.name != 'lock']
    copies += [(p, parts / p.name) for p in PARTS.iterdir() if p.name.endswith(('.list', '.sources'))]
    require(all(not p.is_symlink() and p.is_file() for p, _ in copies), 'nonregular APT input')
    total = sum(p.stat().st_size for p, _ in copies) + sum(x[1] for x in manifest)
    event(staging_input_bytes=total)
    require(total + (len(copies) + len(manifest) + 32)*65536 < LIMIT, 'staging limit')
    require(shutil.disk_usage(stage).free > 2*LIMIT, 'staging headroom')
    for src, dest in copies:
        require('netdata' not in src.name, 'existing Netdata origin')
        shutil.copyfile(src, dest)
    for name, size, sha in manifest:
        require(Path(name).name == name and size > 0, 'invalid member')
        if name.endswith('.deb'):
            directory = cache
        elif name in (prefix + 'InRelease', prefix + 'Packages'):
            directory = lists
        elif name in ('key.gpg', 'netdata.sources'):
            directory = stage
        else:
            raise ValueError('unexpected member')
        receive(stream, directory / name, size, sha)
    require(len(list(cache.glob('*.deb'))) == count, 'cache count')
    release = lists / (prefix + 'InRelease')
    index = lists / (prefix + 'Packages')
    release_hash = ('46e801802e8cdc2381bc77be507cd8ba985be50ed249023cd52bc8bf117a87e0'
                    if pilot else 'f2075531ddc5e3ef8ae4441e3092f78d6cfce8ea938d0ea4712b4c1546baf8fb')
    require(digest(release) == release_hash,
            'release differs from controller authenticated index')
    require(f'{digest(index)} {index.stat().st_size} Packages' in release.read_text(), 'package index')
    for file in lists.glob('*InRelease'):
        expiry = re.search(r'^Valid-Until: (.+)$', file.read_text(errors='replace'), re.M)
        if expiry:
            require(email.utils.parsedate_to_datetime(expiry[1]).timestamp() > time.time(), 'expired apt list')
    source = (stage / 'netdata.sources').read_text()
    (parts / 'netdata.sources').write_text(source.replace(
        '/usr/share/keyrings/netdata-archive-keyring.gpg', str(stage / 'key.gpg')))
    opts = ['-o', f'Dir::Etc::sourceparts={parts}/', '-o', f'Dir::State::lists={lists}/',
            '-o', f'Dir::Cache::archives={cache}/', '-o', 'Dir::Cache::pkgcache=',
            '-o', 'Dir::Cache::srcpkgcache=', '-o', 'Debug::NoLocking=true']
    roots = ['netdata:arm64', 'netdata-plugin-systemd-journal:arm64', 'netdata-plugin-go:arm64']
    policy = run('apt-cache', *opts, 'policy', *roots)
    event(policy=re.sub(r'https?://[^ ]+', '<origin>', policy)[:3500])
    require(re.findall(r'Candidate: (\S+)', policy) == ['2.13.0'] * 3, 'APT policy drift')
    require(BOOT.read_text().strip() == baseline[0], 'boot changed')
    result = run('apt-get', *opts, '--simulate', '--no-download', '--no-remove', 'install',
                 *(name + '=2.13.0' for name in roots))
    event(simulation=result, status=0)
    require(f'0 upgraded, {count} newly installed, 0 to remove' in result, 'package delta drift')
    if pilot:
        pilot_actions(result)


def pilot_actions(result):
    actions = [row for row in result.splitlines() if row.startswith(('Inst ', 'Conf ', 'Remv ', 'Purg '))]
    encoded = (json.dumps(actions, indent=2) + '\n').encode()
    actual = hashlib.sha256(encoded).hexdigest()
    event(actions_sha256=actual, actions=len(actions))
    require(actual == '5c142a57bccfc62fc0c5c9e923fdaec569d8032286bfcac615060329823ae75b', 'pilot ordered actions differ')


def stop(*_):
    raise TimeoutError('interrupted comparison')


def main():
    os.umask(0o077)
    os.environ['LC_ALL'] = 'C'
    pilot = len(sys.argv) == 4 and sys.argv[2] == '--pilot'
    inventory_sha256 = sys.argv[3] if pilot else None
    if pilot:
        require(re.fullmatch('[0-9a-f]{64}', inventory_sha256), 'missing reviewed inventory digest')
    require(pilot or len(sys.argv) == 2, 'invalid comparison profile')
    host, suite = ('j2-svpi4mf', 'trixie') if pilot else ('j1-svmf', 'bookworm')
    require(socket.gethostname().lower() == host and os.geteuid() == 0, 'host identity')
    if pilot:
        os.chdir('/')
        require(sys.argv[1] == PILOT_HEADER, 'unreviewed pilot manifest')
    require(run('dpkg', '--print-architecture').strip() == 'arm64' and
            f'VERSION_CODENAME={suite}' in Path('/etc/os-release').read_text().splitlines(), 'OS mismatch')
    signal.signal(signal.SIGALRM, stop)
    signal.signal(signal.SIGHUP, stop)
    signal.signal(signal.SIGTERM, stop)
    signal.alarm(540)
    admitted_boot = BOOT.read_text().strip()
    baseline = state(pilot, inventory_sha256)
    require(baseline[0] == admitted_boot, 'boot changed at admission')
    event(host=socket.gethostname(), boot=baseline[0], status_sha256=baseline[1]['/var/lib/dpkg/status'])
    require(not run('dpkg', '--audit').strip(), 'package audit')
    with os.fdopen(3, 'rb') as stream:
        header = stream.readline(16384)
        require(hashlib.sha256(header).hexdigest() == sys.argv[1], 'input manifest mismatch')
        manifest = json.loads(header)
        stage = Path(tempfile.mkdtemp(prefix='netdata-compare-', dir='/var/tmp'))
        try:
            event(stage=str(stage))
            compare(stage, stream, manifest, baseline, pilot)
        finally:
            signal.alarm(90)
            signal.signal(signal.SIGHUP, signal.SIG_IGN)
            shutil.rmtree(stage)
            event(stage_removed=not stage.exists())
            same = state(pilot, inventory_sha256) == baseline
            event(cleanup=not stage.exists(), baseline_equal=same)
            require(not stage.exists() and same, 'postflight drift')


if __name__ == '__main__':
    main()
