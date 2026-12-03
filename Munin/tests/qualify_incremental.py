"""Exercise the owner CLI in a disposable, offline Podman container with retained inputs."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    case, role = sys.argv[1:]
    if not Path('/run/.containerenv').is_file() or Path('/proc/net/route').read_text().splitlines()[1:]:
        raise RuntimeError('requires isolated Podman container without network routes')
    incoming = Path('/inputs')
    manifest = incoming / 'publication.json'
    digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
    spec = json.loads(manifest.read_bytes())
    rows = [f for f in spec['files'] if f['role'] == role]
    links = [x for x in spec['links'] if x['role'] == role]
    for f in rows:
        dest = Path(f['destination'])
        dest.parent.mkdir(parents=True, exist_ok=True)
        if f['baseline'] != 'absent':
            shutil.copyfile(incoming / f['baseline']['file'], dest)
            dest.chmod(0o644)
        else:
            assert not dest.exists() and not dest.is_symlink()
    for x in links:
        assert not Path(x['path']).is_symlink()

    def invoke(action, error=None):
        cmd = [sys.executable, '-B', '/owner/publish_incremental.py', action, role,
               str(manifest), digest]
        result = subprocess.run(cmd, text=True, capture_output=True, timeout=20)
        if error is None:
            assert result.returncode == 0, result.stderr
        else:
            assert result.returncode != 0 and error in result.stderr, result
        print(action, result.returncode, error or 'ok', flush=True)

    invoke('prepare')
    if case == 'partial':
        # A later absent destination changes between prepare and publish.
        conflict = Path(rows[1]['destination'])
        conflict.write_bytes(b'unrelated change')
        invoke('publish', 'changed or already attempted')
        assert Path(rows[0]['destination']).read_bytes() == (incoming / rows[0]['sha256']).read_bytes()
        invoke('recover')
        assert conflict.read_bytes() == b'unrelated change'
    else:
        invoke('publish')
        if role == 'master':
            invoke('register')
        for f in rows:
            assert Path(f['destination']).read_bytes() == (incoming / f['sha256']).read_bytes()
        for x in links:
            assert str(Path(x['path']).readlink()) == x['target']
        if case == 'foreign':
            dest = Path(rows[-1]['destination'])
            foreign = dest.with_suffix('.foreign')
            foreign.write_bytes(b'unrelated master change\n')
            foreign.replace(dest)
            invoke('recover', 'foreign destination')
            assert dest.read_bytes() == b'unrelated master change\n'
            assert all(Path(x['path']).is_symlink() for x in links)
            return
        invoke('recover')
        invoke('recover')
    for f in rows:
        dest = Path(f['destination'])
        if case == 'partial' and dest == conflict:
            continue
        if f['baseline'] == 'absent':
            assert not dest.exists() and not dest.is_symlink()
        else:
            assert dest.read_bytes() == (incoming / f['baseline']['file']).read_bytes()
            assert dest.stat().st_mode & 0o7777 == 0o644
            assert dest.stat().st_uid == dest.stat().st_gid == 0
    assert all(not Path(x['path']).is_symlink() for x in links)


if __name__ == '__main__':
    main()
