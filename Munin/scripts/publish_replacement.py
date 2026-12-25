"""Publish one reviewed .50 include under the existing contact lock. No SMTP."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CONTROL = Path('/var/lib/munin-ntp-contact-control')
LIB = Path('/usr/local/libexec')
INCLUDES = Path('/etc/munin/munin-conf.d')
CONFIG = Path('/etc/munin/munin.conf')
PI3 = INCLUDES/'j2-svpi3bmf.conf'
MARKER = CONTROL/'enabled.json'
BINDING = Path('/etc/munin-contact-check/binding')
TARGETS = {
    'helper': (LIB/'munin-ntp-mailrise.py', 0o755),
    'checker': (LIB/'munin-contact-check.py', 0o755),
    'gate': (LIB/'munin-ntp-contact-gate.py', 0o755),
    'binding': (BINDING, 0o600),
    'include': (INCLUDES/'ntpviz-j2-svntp', 0o644),
}
KEYS = ('config_sha256', 'gate_sha256', 'helper_sha256')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def binding(token):
    return ''.join(k.upper()+'='+token[k]+'\n' for k in KEYS).encode()


def verify(token):
    user = ['/usr/sbin/runuser', '-u', 'munin', '--', '/usr/bin/python3', '-IB']
    subprocess.run(user + ['-c', "import runpy; runpy.run_path('/usr/local/libexec/munin-ntp-contact-gate.py')['enabled']()"],
                   check=True, timeout=4)
    subprocess.run(user + [str(TARGETS['checker'][0]), *(token[k] for k in KEYS)],
                   check=True, timeout=4)


def transition(action, bundle, records, manifest, boot):
    """The caller verifies the sealed directory before launching this worker."""
    if action not in ('check', 'apply', 'restore') or os.geteuid():
        raise ValueError('root and explicit action required')
    raw = (bundle/'review.json').read_bytes()
    if sha(raw) != manifest:
        raise ValueError('review identity')
    spec = json.loads(raw)
    for name, digest in spec['files'].items():
        if sha((bundle/name).read_bytes()) != digest:
            raise ValueError('bundle mismatch '+name)
    if (os.uname().nodename != 'J1-SVMF' or Path('/proc/sys/kernel/random/boot_id').read_text().strip() != boot):
        raise ValueError('host or boot')
    atomic = runpy.run_path(str(bundle/'install_ntp_node.py'))['atomic']
    gate = runpy.run_path(str(bundle/'before-gate'))
    secure = gate['secure']
    proof = Path(spec['proof'])
    before = {key: (bundle/('before-'+key)).read_bytes() for key in TARGETS}
    after = {key: (bundle/('after-'+key)).read_bytes() for key in TARGETS}
    prior = (bundle/'before-marker').read_bytes()
    old = json.loads(prior)
    token = dict(old, operation_id='w047-'+manifest[:24], worker_sha256=spec['files']['publish_replacement.py'],
                 gate_sha256=sha(after['gate']), helper_sha256=sha(after['helper']))
    new = (json.dumps(token, sort_keys=True)+'\n').encode()
    if binding(token) != after['binding'] or binding(old) != before['binding']:
        raise ValueError('observer pins')

    def unchanged():
        if Path('/proc/sys/kernel/random/boot_id').read_text().strip() != boot:
            raise ValueError('boot drift')
        raw, info = secure(CONFIG, 0o644, config_identity=old['config_identity'])
        if (sha(raw) != old['config_sha256'] or not os.path.samestat(info, proof.lstat())
                or sha(secure(proof.parent/'ready', 0o600)[0]) != spec['ready']
                or sha(secure(PI3, 0o644)[0]) != spec['pi3']
                or set(os.listdir(INCLUDES)) != {PI3.name, TARGETS['include'][0].name}):
            raise ValueError('master proof or include drift')

    def read(key):
        path, mode = TARGETS[key]
        return secure(path, mode)[0]

    def match(expected):
        unchanged()
        for key in TARGETS:
            if read(key) != expected[key]:
                raise ValueError('changed '+key)

    def withdraw(expected):
        if secure(MARKER, 0o644)[0] != expected:
            raise ValueError('foreign marker')
        MARKER.unlink()
        fd = os.open(CONTROL, os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def write(key, data):
        path, mode = TARGETS[key]
        atomic(path, data, mode)

    def rollback():
        if secure(records/'intent', 0o600)[0] != (manifest+' '+boot).encode():
            raise ValueError('unowned recovery')
        unchanged()
        for key in TARGETS:
            if read(key) not in (before[key], after[key]):
                raise ValueError('foreign target '+key)
        if os.path.lexists(MARKER):
            current = secure(MARKER, 0o644)[0]
            if current == prior:
                match(before)
                return
            withdraw(new)
        for key in reversed(TARGETS):
            if read(key) == after[key]:
                write(key, before[key])
        match(before)
        if os.path.lexists(MARKER):
            raise ValueError('unexpected recovery marker')
        atomic(MARKER, prior, 0o644)
        gate_check()

    def gate_check():
        subprocess.run(['/usr/sbin/runuser', '-u', 'munin', '--', '/usr/bin/python3', '-IBc',
                        "import runpy; runpy.run_path('/usr/local/libexec/munin-ntp-contact-gate.py')['enabled']()"],
                       check=True, timeout=4)

    fd = gate['lock'](exclusive=True)
    try:
        if action == 'restore':
            rollback()
        else:
            match(before)
            if secure(MARKER, 0o644)[0] != prior:
                raise ValueError('admission marker')
            gate_check()
            if action == 'apply':
                records.mkdir(mode=0o700)
                atomic(records/'intent', (manifest+' '+boot).encode())
                try:
                    withdraw(prior)
                    for key in TARGETS:
                        if read(key) != before[key]:
                            raise ValueError('concurrent change')
                        write(key, after[key])
                    match(after)
                    if os.path.lexists(MARKER):
                        raise ValueError('unexpected marker')
                    atomic(MARKER, new, 0o644)
                    gate_check()
                except BaseException:
                    rollback()
                    raise
    finally:
        os.close(fd)
    try:
        verify(token if action == 'apply' else old)
    except BaseException:
        if action == 'apply':
            transition('restore', bundle, records, manifest, boot)
        raise


if __name__ == '__main__':
    action, digest, boot = sys.argv[1:]
    transition(action, HERE, CONTROL/('w047-'+digest), digest, boot)
