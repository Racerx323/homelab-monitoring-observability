"""Build a single masked proxy candidate from verified local archives."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import uuid

from parent_host import require, digest
from render import render, ROOT
from verify_cache import selection, verify


def assemble(key, inputs, projection, dest):
    suffix = {'pihole0': '53', 'pihole00': '54'}[key]
    status = subprocess.run(['gpgv', '--status-fd', '1', '--keyring', str(inputs/'key.gpg'),
                             str(inputs/'bookworm.InRelease')], capture_output=True, text=True)
    require('VALIDSIG 6E155DC153906B73765A74A99DD4A74CECFA8F4F ' in status.stdout and
            not any(t in status.stdout for t in ('BADSIG', 'REVKEYSIG', 'EXPKEYSIG', 'EXPSIG')),
            'stable signature')
    require(digest(inputs/'bookworm.Packages') + ' ' + str((inputs/'bookworm.Packages').stat().st_size) + ' Packages' in
            (inputs/'bookworm.InRelease').read_text(), 'stable index')
    packages = json.loads((inputs/'upgrade/j1-svmf.review').read_text())['packages']
    deps = json.loads((inputs/('j1-sv'+key+'.archives.json')).read_text())
    lines = [x for x in projection.read_text().splitlines() if x.startswith(('Inst ', 'Conf ', 'Remv ', 'Purg '))]
    require(len(lines) == 92 and lines[:46] == lines[46:], 'peer simulation mismatch')
    delta = [x.replace('local-deb', 'Netdata:repository.netdata.cloud') for x in lines[:46]]
    dest.mkdir(mode=0o700)
    (dest/key).mkdir()
    cache = dest/'archives'
    cache.mkdir()
    expected = {}
    for filename in selection(delta):
        name, version, arch = filename[:-4].split('_')
        if name in packages:
            require(version == '2.13.1', 'release')
            src = inputs/('upgrade/bookworm_'+name+'.deb')
            sha = packages[name]
            require(any(('SHA256: '+sha) in item and item.startswith('Package: '+name+'\n')
                        and ('Architecture: '+arch+'\n') in item
                        for item in (inputs/'bookworm.Packages').read_text().split('\n\n')), 'index')
        else:
            sha = deps[filename][1]
            src = inputs/(sha+'.deb')
        require(digest(src) == sha, 'archive')
        expected[filename] = sha
        shutil.copyfile(src, cache/filename)
    verify(cache, expected, delta)
    private = render(key, {'peers': {key: {'key': str(uuid.uuid4()), 'sources': ['fd36:5aa8:6971:1::'+suffix]}}})
    for file in ('netdata-unbound.py', 'netdata-unbound.socket', 'netdata-unbound@.service'):
        private[file] = (ROOT / 'unbound' / file).read_text()
    private['parent-ca.pem'] = Path('/etc/ssl/certs/USERTrust_RSA_Certification_Authority.pem').read_text()
    for name, text in private.items():
        (dest/key/name).write_text(text)
    for f in ('proxy_child.py', 'kuma_child.py', 'parent_host.py', 'verify_cache.py'):
        shutil.copyfile(ROOT/f, dest/f)
    for f in ('bookworm.Packages', 'bookworm.InRelease', 'key.gpg'):
        shutil.copyfile(inputs/f, dest/('netdata-archive-keyring.gpg' if f == 'key.gpg' else f))
    shutil.copyfile(dest/key/'netdata.sources', dest/'netdata.sources')
    files = {p.name: digest(p) for p in dest.iterdir() if p.is_file()}
    files.update({p.name: digest(p) for p in (dest/key).iterdir()})
    roots = [x+':arm64=2.13.1' for x in ('netdata', 'netdata-plugin-systemd-journal', 'netdata-plugin-go')]
    review = dict(inventory_key=key, files=files, roots=roots, archives_sha256=expected,
                  netdata_reviewed_delta=delta)
    (dest/'review.json').write_text(json.dumps(review, sort_keys=True))


if __name__ == '__main__':
    os.umask(0o077)
    assemble(sys.argv[1], *map(Path, sys.argv[2:]))
