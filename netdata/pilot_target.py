"""Bounded SSH actions for the attended pilot. Loaded only from reviewed source."""
from contextlib import redirect_stdout
import grp
import hashlib
import io
import json
import os
from pathlib import Path
import socket
import stat
import time
from uuid import UUID

from pilot_file import read_config, replace_bytes
from pilot_sample import BOOT, PILOT, PARENT, read, sample
import probe_pilot

CONFIG = Path('/etc/netdata/netdata.conf')
ROOT_UID = 0
RECOVERY = Path('/root')
MASK = Path('/etc/systemd/system/netdata.service')
UNIT = 'netdata.service'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def continuity(req):
    boot = BOOT.read_text().strip()
    require(os.geteuid() == 0 and socket.gethostname().lower() == req['host']
            and req['host'] in (PILOT, PARENT) and UUID(boot).int
            and (boot == req['boot'] or (req['action'] == 'admit' and req['boot'] == 'initial')),
            'host or boot drift')
    require(time.time() < req['until'], 'target deadline')
    return boot


def unit(name=UNIT):
    fields = 'LoadState,ActiveState,UnitFileState,MainPID,DropInPaths,NRestarts'
    return dict(line.split('=', 1) for line in
                read('systemctl', 'show', name, '--property=' + fields).splitlines())


def masked():
    state = unit()
    require(MASK.is_symlink() and os.readlink(MASK) == '/dev/null'
            and MASK.lstat().st_uid == 0 and state['ActiveState'] == 'inactive'
            and state['LoadState'] == state['UnitFileState'] == 'masked'
            and state['MainPID'] == '0', 'mask incomplete')
    for comm in Path('/proc').glob('[0-9]*/comm'):
        try:
            require(comm.read_text().strip() != 'netdata', 'residual Agent')
        except FileNotFoundError:
            continue
    return True


def files(req):
    for name, expected in req['files'].items():
        path = Path(name)
        if name.startswith('/etc/netdata/') and req['host'] == PILOT:
            data = read_config(path, (0, grp.getgrnam('netdata').gr_gid))[-1]
        else:
            require(stat.S_ISREG(path.lstat().st_mode), 'file type')
            data = path.read_bytes()
        require(digest(data) == expected, 'file drift ' + name)
    require(Path('/etc/netdata/.opt-out-from-anonymous-statistics').read_bytes() == b'', 'telemetry')
    for updater in ('netdata-updater.timer', 'netdata-updater.service'):
        props = unit(updater)
        require(props['UnitFileState'] == 'masked' and props['ActiveState'] == 'inactive', 'updater')
    if req['host'] == PILOT:
        require(not any(Path(p).exists() for p in ('/etc/netdata/claim.conf',
                    '/var/lib/netdata/cloud.d/claimed_id')), 'claim present')
        require(not list(Path('/etc').glob('cron*/*netdata*')), 'cron')
    else:
        status = dict(line.split(': ', 1) for line in read('netdatacli', 'aclk-state').splitlines()
                      if line.startswith(('Claimed Id: ', 'Claimed: ', 'Online: ')))
        require(status['Online'] == status['Claimed'] == 'Yes'
                and digest(status['Claimed Id'].encode()) == req['claim'], 'Parent claim')


def workload_guard(req):
    continuity(req)
    if req['action'] in ('update', 'revert'):
        state = unit()
        require(state['UnitFileState'] == 'enabled' and state['LoadState'] == 'loaded'
                and not state['DropInPaths'] and (req['action'] == 'revert'
                or state['ActiveState'] == 'active'), 'unexpected enrolled unit')
    else:
        masked()
    files(req)
    row = sample(PILOT, req['boot'], attended=True)
    for name, expected in req['workloads'].items():
        current = row['workloads'][name]
        require(all(current[k] == v for k, v in expected.items()), 'workload drift')
    failed_agent = req['action'] == 'revert' and row['units'][UNIT]['ActiveState'] == 'failed'
    require(row['vm'] == req['vm'] and len(req['workloads']) == 5
            and row['failed_count'] == int(failed_agent)
            and row['units']['nautobot-protection.service']['ActiveState'] == 'inactive'
            and all(v[0] == 200 and v[2] == 0 and 0 < v[1] <= 1 for v in row['health'].values())
            and row['memory_kib']['MemAvailable'] >= 3 * 1024**2
            and min(row['free_bytes'].values()) >= 12 * 1024**3
            and row['temperature_mC'] < 75000 and row['throttling'] == 'throttled=0x0',
            'admission changed')
    continuity(req)
    return True


def receipt(folder, name, value=None):
    path = folder / name
    if value is not None:
        with path.open('xb') as out:
            out.write(value)
            out.flush()
            os.fsync(out.fileno())
    st = path.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_uid == ROOT_UID
            and stat.S_IMODE(st.st_mode) == 0o600, 'receipt metadata')
    data = path.read_bytes()
    require(value is None or data == value, 'receipt readback')
    return data


def enrolled_update(req):
    """Change only the selector of an already enabled Child."""
    restore = req['action'] == 'revert'
    owner = (0, grp.getgrnam('netdata').gr_gid)
    folder = RECOVERY / ('netdata-selector-' + UUID(req['id']).hex)
    workload_guard(req)
    if not restore:
        original = read_config(CONFIG, owner)[-1]
        require(digest(original) == req['original_sha'], 'enrollment drift')
        folder.mkdir(mode=0o700)
        receipt(folder, 'original', original)
        receipt(folder, 'boot', req['boot'].encode())
    st = folder.lstat()
    require(stat.S_ISDIR(st.st_mode) and st.st_uid == ROOT_UID and stat.S_IMODE(st.st_mode) == 0o700,
            'recovery directory')
    require(receipt(folder, 'boot') == req['boot'].encode(), 'backup boot')
    original = receipt(folder, 'original')
    candidate = req['candidate'].encode()
    marker = b'\n[plugin:cgroups]\n    enable by default cgroups matching = '
    require(digest(original) == req['original_sha'] and digest(candidate) == req['candidate_sha']
            and original.count(marker) == candidate.count(marker) == 1
            and original.partition(marker)[0] == candidate.partition(marker)[0]
            and candidate.partition(marker)[2].splitlines() == [candidate.partition(marker)[2].rstrip(b'\n')],
            'selector pair drift')
    receipt(folder, req['action'], digest(candidate).encode())
    replace_bytes(CONFIG, original, candidate, owner, restore=restore, guard=lambda: workload_guard(req))
    continuity(req)
    require(read_config(CONFIG, owner)[-1] == (original if restore else candidate), 'readback')
    read('systemctl', 'restart', UNIT)
    return 'restored' if restore else 'updated'


def change(req):
    action = req['action']
    folder = RECOVERY / ('netdata-pilot-' + UUID(req['id']).hex)
    owner = (0, grp.getgrnam('netdata').gr_gid)
    if action == 'backup':
        workload_guard(req)
        original = read_config(CONFIG, owner)[-1]
        candidate = req['candidate'].encode()
        require(digest(original) == req['original_sha'] and digest(candidate) == req['candidate_sha']
                and candidate.startswith(original + b'\n[plugin:cgroups]\n'), 'backup inputs')
        continuity(req)
        folder.mkdir(mode=0o700)
        receipt(folder, 'original', original)
        receipt(folder, 'candidate', candidate)
        receipt(folder, 'boot', req['boot'].encode())
        return str(folder)
    st = folder.lstat()
    require(stat.S_ISDIR(st.st_mode) and st.st_uid == ROOT_UID and stat.S_IMODE(st.st_mode) == 0o700,
            'recovery directory')
    require(receipt(folder, 'boot') == req['boot'].encode(), 'backup boot')
    original = receipt(folder, 'original')
    candidate = receipt(folder, 'candidate')
    require(digest(original) == req['original_sha'] and digest(candidate) == req['candidate_sha'],
            'backup drift')
    if action == 'start':
        require(read_config(CONFIG, owner)[-1] == candidate, 'installed candidate mismatch')
        workload_guard(req)
        receipt(folder, 'entered', b'once')
        continuity(req)
        read('systemctl', 'unmask', UNIT)
        continuity(req)
        state = unit()
        require(state['ActiveState'] == 'inactive' and state['UnitFileState'] == 'disabled'
                and not state['DropInPaths'] and state['LoadState'] == 'loaded', 'unexpected unit')
        files(req)
        continuity(req)
        read('systemctl', 'start', UNIT)
        return 'started'
    if action == 'cleanup':
        masked()
        files(req)
        require(read_config(CONFIG, owner)[-1] == original, 'restoration')
        names = {p.name for p in folder.iterdir()}
        require(names in ({'original', 'candidate', 'boot'}, {'original', 'candidate', 'boot', 'entered'}),
                'unexpected staging')
        if 'entered' in names:
            require(receipt(folder, 'entered') == b'once', 'marker')
        continuity(req)
        for name in names:
            (folder / name).unlink()
        folder.rmdir()
        return 'removed'
    require(action in ('apply', 'restore'), 'action')
    restore = action == 'restore'

    def guard():
        if not restore:
            return workload_guard(req)
        continuity(req)
        return masked()

    replace_bytes(CONFIG, original, candidate, owner, restore=restore, guard=guard)
    masked()
    return 'restored' if restore else 'applied'


def run(req):
    os.umask(0o077)
    boot = continuity(req)
    action = req['action']
    if action in ('admit', 'sample'):
        files(req)
        pilot = req['host'] == PILOT
        row = sample(req['host'], boot, attended=True)
        row['connections'] = [line for line in read('ss', '-Hntp', 'state', 'established').splitlines()
                              if ':19999 ' in line]
        if pilot:
            row['unit'] = unit()
            row['masks'] = [unit('netdata-updater.' + x)['LoadState'] for x in ('service', 'timer')]
            row['tcp'] = read('ss', '-Hlntp')
            row['udp'] = read('ss', '-Hlnup')
            if not req['active']:
                masked()
        result = row
    else:
        require(req['host'] == PILOT, 'read-only Parent')
        if action in ('update', 'revert'):
            result = enrolled_update(req)
        elif action == 'probe':
            masked()
            with redirect_stdout(io.StringIO()) as output:
                probe_pilot.main(req['leaf'])
            result = output.getvalue()
        elif action == 'stop':
            try:
                read('systemctl', 'stop', UNIT)
            finally:
                continuity(req)
                read('systemctl', 'mask', UNIT)
            result = masked()
        else:
            result = change(req)
    require(continuity(req) == boot, 'boot changed')
    return result
