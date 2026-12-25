"""Render an offline W-047 candidate from the accepted Munin inputs."""
import hashlib
import json
import tempfile
from publish_replacement import sha, binding
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
INCLUDE = 'master/configs/ntpviz-j2-svntp.conf.example'
PI3 = 'master/configs/munin-conf.d/j2-svpi3bmf.conf'


def prepare(dest):
    dest.mkdir(mode=0o700)
    for rel in (INCLUDE, PI3, 'master/configs/munin.conf', 'scripts/ntp_mailrise.py',
                'scripts/ntp_contact_gate.py', 'scripts/check_contact.py'):
        (dest/rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT/rel, dest/rel)
    subprocess.run(['patch', '--batch', '--forward', '--fuzz=0', '-p1',
                    '-i', str(ROOT/'master/replacement-contacts.patch')], cwd=dest, check=True)
    pins = {name: hashlib.sha256((dest/rel).read_bytes()).hexdigest()
            for name, rel in [('ntpviz-j2-svntp', INCLUDE), ('j2-svpi3bmf.conf', PI3)]}
    # Keep the two installed scripts standalone. Each uses its own protected reader.
    for name, anchor, reader, indent in (
            ('ntp_contact_gate.py', '    return token\n', 'secure', '    '),
            ('check_contact.py', '        marker = json.loads(raw)\n', 'read', '        ')):
        path = dest/'scripts'/name
        source = path.read_text()
        if source.count(anchor) != 1:
            raise ValueError('review the installed checker interface')
        block = (ROOT/'scripts/replacement_includes.py.in').read_text()
        source = source.replace(anchor, indent + f'check_includes({reader}, {pins!r})\n' + anchor)
        source = source.replace('def '+reader+'(', block+'\n\ndef '+reader+'(', 1)
        compile(source, str(path), 'exec')
        path.write_text(source)


def assemble(dest, marker, proof, ready, rendered=None):
    dest.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory() as scratch:
        candidate = rendered or Path(scratch)/'candidate'
        if rendered is None:
            prepare(candidate)
        for phase, root in [('before', ROOT), ('after', candidate)]:
            for key, rel in [('include', INCLUDE), ('helper', 'scripts/ntp_mailrise.py'),
                             ('gate', 'scripts/ntp_contact_gate.py'), ('checker', 'scripts/check_contact.py')]:
                shutil.copyfile(root/rel, dest/(phase+'-'+key))
            pins = {key+'_sha256': sha((dest/(phase+'-'+key)).read_bytes()) for key in ('gate', 'helper')}
            pins['config_sha256'] = sha((ROOT/'master/configs/munin.conf').read_bytes())
            if phase == 'before' and not pins.items() <= json.loads(marker).items():
                raise ValueError('accepted sources differ from publication')
            (dest/(phase+'-binding')).write_bytes(binding(pins))
    (dest/'before-marker').write_bytes(marker)
    for worker in ('publish_replacement.py', 'install_ntp_node.py'):
        shutil.copyfile(ROOT/'scripts'/worker, dest/worker)
    spec = dict(proof=str(proof), ready=ready, pi3=sha((ROOT/PI3).read_bytes()),
                files={f.name: sha(f.read_bytes()) for f in dest.iterdir()})
    raw = (json.dumps(spec, sort_keys=True)+'\n').encode()
    (dest/'review.json').write_bytes(raw)
    return sha(raw)


if __name__ == '__main__':
    destination, prior, proof, ready = sys.argv[1:]
    print(assemble(Path(destination), Path(prior).read_bytes(), Path(proof), ready))
