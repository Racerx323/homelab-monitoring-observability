"""Single-node attended maintenance. Use only with the reviewed private stage."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import time

from parent_host import active, idle, digest, inventory, require, TIMERS, MASKS, POLICY, BOOT

PARENT = 'j1-svmf'
KUMA = 'j2-svpi3bmf'
PILOT = 'j2-svpi4mf'
PROXIES = ('j1-svpihole00', 'j1-svpihole0')
EXTRA = 'netdata-ip-intel-data'
UNIT = 'netdata.service'
CONF = Path('/etc/netdata')
STAGE = Path.cwd()


def call(*args):
    return subprocess.check_output(args, text=True)


def log(*args):
    print(int(time.time()), *args, flush=True)


def check_services(node):
    units = {PARENT: ['apache2', 'apprise-api', 'mailrise'], PILOT: [], KUMA: ['uptime-kuma']}
    for proxy in PROXIES:
        units[proxy] = ['caddy', 'unbound', 'keepalived', 'pihole-FTL', 'netdata-stream-source']
    for unit in units[node] + ['munin-node']:
        require(active(unit + '.service') == 'active', unit)
    if node == KUMA:
        require(call('curl', '-qfsS', '--max-time', '3', '-o', '/dev/null', '-w', '%{http_code}',
                     'http://127.0.0.1:3001/') in ('200', '302'), 'Kuma HTTP')
    else:
        require(active('fleet-snapshot.timer') == 'active', 'timer')
        sample = json.loads(Path('/run/netdata-workload/metrics.json').read_text())
        require(0 <= time.time()-sample['epoch'] < 75 and sample['host'] == node, 'snapshot')
        charts = sample['charts']
        if node in PROXIES:
            call('/usr/local/libexec/netdata-stream-source', 'check')
            require(charts['upstreams']['healthy'] and not charts['upstreams']['unhealthy']
                    and charts['reload']['successful'] == 1, 'Caddy')
            addresses = call('ip', '-o', 'addr', 'show', 'dev', 'eth0').split()
            for vip in ('10.1.0.55', '10.1.0.56', 'fd36:5aa8:6971:1::55', 'fd36:5aa8:6971:1::56'):
                require(any(a.split('/')[0] == vip for a in addresses) == (node == PROXIES[1]), 'HA drift')
        else:
            require(not charts['inventory']['missing'] and
                    all(v.get('running', 1) for v in charts.values()), 'workload')
    free = int(next(x for x in Path('/proc/meminfo').read_text().splitlines()
                    if x.startswith('MemAvailable:')).split()[1])
    log('available KiB', free)
    require(free > (256 if node == KUMA else 3072)*1024, 'memory')
    for mask in MASKS[1:]:
        require(os.readlink(mask) == '/dev/null' and active(mask.name) == 'inactive', 'updater')


def check_delta(text, family):
    lines = [s for s in text.splitlines() if s.startswith(('Inst ', 'Conf ', 'Remv ', 'Purg '))]
    require('17 upgraded, 1 newly installed, 0 to remove' in text and len(lines) == 36, 'delta')
    for verb in ('Inst ', 'Conf '):
        require({x.split()[1] for x in lines if x.startswith(verb)} == family, 'selection')
    for line in lines:
        require('(2.13.1 ' in line and '[arm64]' in line, 'version')
        if line.startswith('Inst ') and line.split()[1] != EXTRA:
            require('[2.13.0]' in line, 'prior version')
    return lines


def backup():
    log('cold backup')
    call('tar', '--acls', '--xattrs', '--sparse', '-cf', 'recovery.tar', '-C', '/',
         'etc/netdata', 'var/lib/netdata', 'var/cache/netdata')
    Path('readback').mkdir()
    call('tar', '--acls', '--xattrs', '-xf', 'recovery.tar', '-C', 'readback')
    call('tar', '--compare', '-f', 'recovery.tar', '-C', 'readback')
    for db in Path('readback/var/cache/netdata').glob('*.db'):
        with sqlite3.connect(db.absolute().as_uri()+'?mode=ro', uri=True) as con:
            require(con.execute('pragma quick_check').fetchall() == [('ok',)], 'database ' + db.name)
    shutil.rmtree('readback')
    log('restore verified')


def patch_delta(text, family, previous, target):
    require(all(re.fullmatch(r'[0-9]+[.][0-9]+[.][0-9]+', v) for v in (previous, target)), 'release')
    require(previous.rsplit('.', 1)[0] == target.rsplit('.', 1)[0]
            and int(previous.split('.')[-1]) < int(target.split('.')[-1]), 'patch order')
    lines = [s for s in text.splitlines() if s.startswith(('Inst ', 'Conf ', 'Remv ', 'Purg '))]
    require(len(lines) == 2*len(family), 'action count')
    for verb in ('Inst ', 'Conf '):
        require({s.split()[1] for s in lines if s.startswith(verb)} == family, 'selection')
    for line in lines:
        require('('+target+' ' in line and '[arm64]' in line, 'candidate')
        if line.startswith('Inst '):
            require('['+previous+']' in line, 'prior version')
    return lines


def main(node, boot, review_hash, mode):
    os.umask(0o077)
    os.environ.update(LC_ALL='C', DEBIAN_FRONTEND='noninteractive', NEEDRESTART_SUSPEND='1')
    require(node in (PARENT, PILOT, KUMA, *PROXIES) and socket.gethostname().lower() == node
            and BOOT.read_text().strip() == boot and mode in ('inspect', 'apply'), 'identity')
    require(STAGE.parent == Path('/var/tmp') and STAGE.name.startswith('nd-review.')
            and STAGE.stat().st_uid == os.getuid() == 0 and STAGE.stat().st_mode & 0o077 == 0, 'stage')
    require(digest(Path('review')) == review_hash, 'review')
    review = json.loads(Path('review').read_text())
    require(review['node'] == node and not Path('consumed').exists(), 'scope')
    for name, sha in review['files'].items():
        require(digest(Path(name)) == sha, name)
    for name, sha in review['config'].items():
        require(digest(CONF/name) == sha, name)
    family = set(review['packages'])
    patch = review.get('kind') == 'held-patch'
    require(node not in PROXIES or patch, 'proxy patch only')
    initial = node == KUMA and not patch
    target = review['target'] if patch else '2.13.1'
    old = sorted(family if patch else family-{EXTRA})
    if patch:
        from release_probe import FAMILY
        require(family == FAMILY and {'upgrade_wave.py', 'release_probe.py', 'parent_host.py', 'deny'}
                <= review['files'].keys() and {'netdata.conf', 'stream.conf'} <= review['config'].keys(), 'inputs')
        require(re.fullmatch(r'[0-9]+[.][0-9]+[.][0-9]+', target), 'target')
        require(active('fleet-snapshot.timer') == 'active', 'snapshot timer')
        require(not any(STAGE.glob('*.deb')), 'use cache only')
    require(len(old) == (18 if patch else 17) and EXTRA in family and all(k.startswith('netdata') for k in family), 'family')
    for name, sha in review['packages'].items():
        require(digest(Path('cache', name+'_'+target+'_arm64.deb')) == sha, name)
    idle()
    check_services(node)
    require(shutil.disk_usage(STAGE).free > 10*1024**3 and not os.path.lexists(POLICY), 'storage or policy')
    require(all(active(t) == 'active' for t in TIMERS), 'timers')
    require(active(UNIT) == ('inactive' if initial else 'active'), 'agent')
    if initial:
        require(os.readlink(MASKS[0]) == '/dev/null', 'mask')
    else:
        require(not os.path.lexists(MASKS[0]), 'unexpected mask')
    holds = set(call('apt-mark', 'showhold').splitlines())
    require({x for x in holds if x.startswith('netdata')} == set(old), 'holds')
    before = inventory()
    request = ['--no-download', '--no-remove', '-o', 'Dir::Cache::archives='+str(STAGE/'cache')+'/',
               'install'] + ['./'+str(p.relative_to(STAGE)) for p in sorted((STAGE/'cache').glob('*.deb') if patch else STAGE.glob('*.deb'))]
    require(len(request) == 23, 'archive count')
    sim = call('apt-get', '--simulate', *request)
    actions = patch_delta(sim, family, review['previous'], target) if patch else check_delta(sim, family)
    require(actions == review['delta'], 'action order')
    log('admitted', node)
    if mode == 'inspect':
        return
    Path('consumed').touch(exist_ok=False)
    Path('inventory').write_text(before)
    Path('holds').write_text(json.dumps(sorted(holds)))
    stopped = []
    entered = verified = masked = False
    policy = None
    try:
        for t in TIMERS:
            call('systemctl', 'stop', t)
            stopped.append(t)
        idle()
        if not initial:
            call('systemctl', 'stop', UNIT)
            MASKS[0].symlink_to('/dev/null')
            masked = True
            call('systemctl', 'daemon-reload')
        require(active(UNIT) == 'inactive' and os.readlink(MASKS[0]) == '/dev/null', 'containment')
        backup()
        with POLICY.open('xb') as f:
            policy = os.fstat(f.fileno()).st_ino
            f.write(Path('deny').read_bytes())
            os.fchmod(f.fileno(), 0o755)
        require(digest(POLICY) == review['files']['deny'], 'policy')
        check_services(node)
        require(inventory() == before and BOOT.read_text().strip() == boot, 'drift')
        log('package entry')
        entered = True
        call('apt-mark', 'unhold', *old)
        subprocess.run(['apt-get', '--yes', '-o', 'Dpkg::Options::=--force-confold', *request], check=True)
        idle()
        call('apt-mark', 'hold', *sorted(family))
        require(set(call('apt-mark', 'showhold').splitlines()) == holds|family, 'hold restoration')
        def other(text):
            return sorted(x for x in text.splitlines() if x.split()[0] not in family)
        after = inventory()
        require(other(before) == other(after), 'other package changes')
        require(all(f'{name}\tarm64\t{target}\thi ' in after.splitlines() for name in family), 'versions')
        require(active(UNIT) == 'inactive' and os.readlink(MASKS[0]) == '/dev/null', 'mask changed')
        verified = True
        log('18 holds verified')
        for name, sha in review['config'].items():
            require(digest(CONF/name) == sha, name)
        if node == PARENT and not patch:
            for name in ('stream.conf', 'netdata.conf'):
                target = CONF/name
                tmp = CONF/(name+'.wave')
                with tmp.open('xb') as f:
                    f.write(Path(name).read_bytes())
                    os.fchown(f.fileno(), 0, target.stat().st_gid)
                    os.fchmod(f.fileno(), 0o640)
                require(digest(tmp) == review['files'][name], 'receiver')
                tmp.replace(target)
    finally:
        if policy is not None:
            require(POLICY.lstat().st_ino == policy and digest(POLICY) == review['files']['deny'], 'policy changed')
            POLICY.unlink()
        if not entered or verified:
            for t in stopped:
                call('systemctl', 'start', t)
            if masked and not entered:
                call('systemctl', 'unmask', UNIT)
                call('systemctl', 'start', UNIT)
    require(BOOT.read_text().strip() == boot and all(active(t) == 'active' for t in TIMERS), 'continuity')
    check_services(node)
    if not initial:
        call('systemctl', 'unmask', UNIT)
        call('systemctl', 'start', UNIT)
        require(active(UNIT) == 'active', 'start')
    log('complete', node)


if __name__ == '__main__':
    main(*sys.argv[1:])
