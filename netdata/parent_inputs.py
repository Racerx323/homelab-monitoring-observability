"""Check the private W-029 operation before SSH and again before staging."""
import hashlib
import json
import subprocess
import os
from pathlib import Path
import re
import stat
import sys
import time

import yaml

from bind_parent import bind, checked, verify_state
from verify_parent_tls import verify

ROOT = Path(__file__).resolve().parent
CHANGE = ROOT.parent / 'changes/2026-12-14-netdata'
BINDING = 'a3e7c0927088b71e8dbe604ee16a03d9df2497359910d1d2b6be51737c2e7a30'
SIGNER_SHA256 = '9cca67266d4aae9dc34662bf8a2e207e82ee4a59b76273bb67bab553c6da86b1'
SOURCES = ('ansible/svmf.yaml', 'ansible/svmf.ini', 'parent_host.py', 'parent_inputs.py',
           '../changes/2026-12-14-netdata/PLAN.md')


def private(path, directory=False):
    info = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    if (not kind(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077
            or path.resolve() != path):
        raise ValueError('unsafe private operation input')


def check(path, sha):
    private(path)
    op = json.loads(checked(path, sha))
    if set(op['sources']) != set(SOURCES):
        raise ValueError('operation source list')
    for name in SOURCES:
        checked(ROOT / name, op['sources'][name])
    receipts = Path(op['receipts'])
    candidate = Path(op['candidate'])
    output = Path(op['output'])
    private(output.parent, True)
    private(candidate, True)
    if candidate.name != 'svmf':
        raise ValueError('operator recovery or candidate')
    if not re.fullmatch(r'/[a-zA-Z0-9_./-]+', op['known_hosts']):
        raise ValueError('SSH input path')
    private(Path(op['known_hosts']))
    known = checked(Path(op['known_hosts']), op['known_hosts_sha256']).decode()
    if not re.fullmatch(r'10\.1\.3\.83 ssh-ed25519 [A-Za-z0-9+/=]+\n?', known):
        raise ValueError('require a single independently verified host key')
    spec = yaml.safe_load(checked(CHANGE / 'parent-binding.yaml', BINDING))
    review = CHANGE / 'parent-review.yaml'
    _, expected, archives = bind(spec, review, receipts)
    checked(receipts / 'key.gpg', SIGNER_SHA256)
    if set(op['public']) != {'parent.pem', 'netdata-archive-keyring.gpg'} or op['public']['netdata-archive-keyring.gpg'] != SIGNER_SHA256:
        raise ValueError('public inputs')
    checked(candidate / 'parent.pem', op['public']['parent.pem'])
    verify(candidate, op['leaf'])
    for name, digest in yaml.safe_load(review.read_bytes())['render_sha256'].items():
        checked(candidate / name, digest)
    for name, digest in archives.items():
        checked(Path(op['archives']) / name, digest)
    return op, output, expected


def draft(directory, receipts, candidate):
    """Create a non-runnable private proposal using only previously known public keys."""
    def hostkey(name):
        lines = subprocess.check_output(['ssh-keygen', '-F', name, '-f', Path.home() / '.ssh/known_hosts'],
                                        text=True).splitlines()
        key, = [row.split()[2] for row in lines if row.split()[1:2] == ['ssh-ed25519']]
        return key

    key = hostkey('10.1.3.83')
    if key != hostkey('svmf.local.theama.co'):
        raise ValueError('SSH identity disagreement')
    directory.mkdir(mode=0o700)
    known = directory / 'known_hosts'
    known.write_text(f'10.1.3.83 ssh-ed25519 {key}\n')
    handoff = json.loads((receipts.parent / 'handoff-public-check.json').read_text())
    op = dict(candidate=str(candidate), receipts=str(receipts), output=str(directory / 'attempt'),
              archives=str(receipts.parent / 'archives'), known_hosts=str(known),
              known_hosts_sha256=hashlib.sha256(known.read_bytes()).hexdigest(),
              leaf=handoff['netdata_leaf_sha256'], start_utc=None, console_confirmed=False,
              public={'parent.pem': handoff['public_sha256']['parent.pem'], 'netdata-archive-keyring.gpg': SIGNER_SHA256},
              sources={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in SOURCES})
    path = directory / 'proposal.json'
    path.write_text(json.dumps(op, indent=2) + '\n')
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    check(path, sha)
    print(sha)


def main():
    if sys.argv[1] == 'draft':
        draft(*(Path(arg).resolve() for arg in sys.argv[2:]))
        return
    path, sha, action, *args = sys.argv[1:]
    op, output, expected = check(Path(path), sha)
    now = int(time.time())
    if action == 'reserve':
        if not (op['console_confirmed'] is True and type(op['start_utc']) is int):
            raise ValueError('operator recovery or start interval unconfirmed')
        if not op['start_utc'] <= now < op['start_utc'] + 300:
            raise ValueError('outside authorized start interval')
        output.mkdir(mode=0o700)
        (output / 'attempt').write_text(f'{sha} {now}\n')
        print(now)
    elif action == 'baseline':
        private(output, True)
        before = checked(output / 'before', args[0]).decode()
        record = json.loads(checked(output / 'baseline.json', args[1]))
        if (record['inventory'] != before or (output / 'attempt').read_text() !=
                f"{sha} {record['start']}\n"):
            raise ValueError('recovery baseline drift')
        verify_state(expected, before, before, False)
    elif action != 'review':
        raise ValueError('unknown action')


if __name__ == '__main__':
    os.umask(0o077)
    main()
