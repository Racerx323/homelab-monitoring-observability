"""Exercise the comparison locally with retained, authenticated W-042 inputs."""
import contextlib
import hashlib
import json
import os
import re
import shutil
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import native_compare as native
import verify_cache


def qualify(closure, review):
    snapshot = (closure.parent / 'w042-readonly-1836' / 'resume.out').read_text()
    native.pilot_sources({path: sha for sha, path in re.findall(
        r'^([a-f0-9]{64})  (/etc/apt/sources.list.*)$', snapshot, re.M)})
    header = (review / 'manifest.json').read_bytes()
    native.require(hashlib.sha256(header).hexdigest() == native.PILOT_HEADER, 'pilot manifest')
    manifest = json.loads(header)
    expected = json.loads((closure / 'expected.json').read_text())
    lines = json.loads((closure / 'transaction.json').read_text())
    try:
        native.pilot_actions('\n'.join(reversed(lines)))
    except ValueError as exc:
        if str(exc) != 'pilot ordered actions differ':
            raise
    else:
        raise AssertionError('reordered transaction accepted')
    verify_cache.verify(closure / 'archives', expected, lines)
    with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
        root = Path(tmp)
        native.LISTS = root / 'lists'
        native.PARTS = root / 'parts'
        native.LISTS.mkdir()
        native.PARTS.mkdir()
        for f in (closure / 'lists').glob('deb.debian.org_*'):
            shutil.copyfile(f, native.LISTS / f.name)
        sources = (closure / 'source.list').read_text().splitlines()
        (native.PARTS / 'debian.list').write_text(
            ''.join(s + '\n' for s in sources if 'https://deb.debian.org/' in s))
        config = (closure / 'apt.conf').read_text()
        config += f'Dir::Etc::sourcelist "/dev/null";\nDir::State::status "{closure}/enriched";\n'
        (root / 'apt.conf').write_text(config)
        os.environ.update(APT_CONFIG=str(root / 'apt.conf'), LC_ALL='C')
        paths = [closure / 'key.gpg', review / 'netdata.sources',
                 *sorted((closure / 'lists').glob('repository.netdata*')),
                 *sorted((closure / 'archives').glob('*.deb'))]
        native.require([p.name for p in paths] == [row[0] for row in manifest], 'payload order')
        stream = stack.enter_context(tempfile.TemporaryFile())
        for path in paths:
            with path.open('rb') as source:
                shutil.copyfileobj(source, stream)
        stream.seek(0)
        stage = root / 'stage'
        stage.mkdir(mode=0o700)
        native.compare(stage, stream, manifest, (native.BOOT.read_text().strip(), {}), pilot=True)
        native.require(not stream.read(1), 'unexpected trailing bytes')
        verify_cache.verify(stage / 'archives', expected, lines)
    native.require(not root.exists(), 'local cleanup')


if __name__ == '__main__':
    qualify(*[Path(arg).resolve() for arg in sys.argv[1:]])
