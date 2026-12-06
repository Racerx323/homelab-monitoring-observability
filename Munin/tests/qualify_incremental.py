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
        return result.stdout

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
            if case == 'contact':
                sys.path.insert(0, '/owner')
                import ntp_contact_gate as gate
                gate.CONTROL.mkdir(exist_ok=True)
                (gate.CONTROL/'lock').touch(mode=0o644)
                (gate.CONTROL/'lock').chmod(0o644)
                marker = gate.CONTROL / 'enabled.json'
                marker.write_text('{}')
                invoke('register', 'withdraw the active contact marker')
                marker.unlink()
                lock = gate.lock(exclusive=True)
                try:
                    invoke('register', 'temporarily unavailable')
                finally:
                    gate.os.close(lock)
            invoke('register')
            if case == 'contact':
                binding = json.loads(invoke('contact-binding'))
                for path in (gate.GATE, gate.HELPER):
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(path.name.encode())
                    path.chmod(0o755)
                token = dict(binding, operation_id='qualification', worker_sha256=digest,
                             gate_sha256=hashlib.sha256(gate.GATE.read_bytes()).hexdigest(),
                             helper_sha256=hashlib.sha256(gate.HELPER.read_bytes()).hexdigest())
                for change, error in (({}, None), ({'config_sha256': '0'*64}, 'drift'),
                                      ({'config_identity': [0, 1]}, 'identity changed')):
                    marker.write_text(json.dumps(dict(token, **change)))
                    marker.chmod(0o644)
                    try:
                        gate.enabled()
                    except ValueError as exc:
                        assert error and error in str(exc), exc
                    else:
                        assert error is None
                invoke('recover', 'withdraw the active contact marker')
                marker.unlink()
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
