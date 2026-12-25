"""Only in the disposable, network-disabled master image."""
from pathlib import Path
import json
import os
import runpy
import subprocess
import sys
from unittest.mock import patch


def main():
    if not Path('/run/.containerenv').exists() or set(os.listdir('/sys/class/net')) != {'lo'}:
        raise SystemExit('isolated master required')
    sys.path.insert(0, '/source/scripts')
    import publish_replacement as worker
    from prepare_replacement import assemble, ROOT, PI3

    def install(path, raw, mode=0o644):
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(raw)
        path.chmod(mode)

    boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    master = worker.CONFIG
    # Avoid overlay copy-up identities on the packaged lower-layer file.
    master.unlink(missing_ok=True)
    install(master, (ROOT/'master/configs/munin.conf').read_bytes())
    proof = Path('/var/lib/w047-test/candidate-3')
    install(proof.parent/'ready', b'qualified', 0o600)
    proof.hardlink_to(master)
    install(worker.PI3, (ROOT/PI3).read_bytes())
    install(worker.CONTROL/'lock', b'')
    token = dict(operation_id='prior', worker_sha256='a'*64,
                 config_identity=[master.stat().st_dev, master.stat().st_ino],
                 config_sha256=worker.sha(master.read_bytes()),
                 gate_sha256=worker.sha((ROOT/'scripts/ntp_contact_gate.py').read_bytes()),
                 helper_sha256=worker.sha((ROOT/'scripts/ntp_mailrise.py').read_bytes()))
    marker = json.dumps(token).encode()
    install(worker.MARKER, marker)
    bundle = Path('/var/lib/w047-bundle')
    digest = assemble(bundle, marker, proof, worker.sha(b'qualified'), Path('/rendered'))
    for key, (path, mode) in worker.TARGETS.items():
        install(path, (bundle/('before-'+key)).read_bytes(), mode)
    records = worker.CONTROL/('w047-'+digest)
    command = ['/usr/bin/python3', '-IB', str(bundle/'publish_replacement.py')]

    def run(action, success=True):
        result = subprocess.run(command+[action, digest, boot], capture_output=True, timeout=18)
        if (result.returncode == 0) != success:
            raise AssertionError(result.stderr[-600:])

    def restored():
        assert master.samefile(proof) and master.stat().st_nlink == 2, (master.stat(), proof.stat())
        assert worker.MARKER.read_bytes() == marker
        for key, (path, mode) in worker.TARGETS.items():
            assert path.read_bytes() == (bundle/('before-'+key)).read_bytes()
        run('check')

    restored()
    run('apply')
    run('apply', False)
    active = json.loads(worker.MARKER.read_bytes())
    gate = str(worker.TARGETS['gate'][0])
    reader = ['/usr/sbin/runuser', '-u', 'munin', '--', '/usr/bin/python3', '-IB']
    for path in (worker.PI3, worker.TARGETS['include'][0], worker.INCLUDES/'extra.conf'):
        prior = path.read_bytes() if path.exists() else None
        install(path, b'# drift\n')
        for cmd in (['-c', f"import runpy;runpy.run_path({gate!r})['enabled']()"],
                    [str(worker.TARGETS['checker'][0]), *(active[k] for k in worker.KEYS)]):
            assert subprocess.run(reader+cmd, capture_output=True, timeout=5).returncode != 0
        run('restore', False)
        assert path.read_bytes() == b'# drift\n'
        path.unlink() if prior is None else install(path, prior)
        worker.verify(active)
    run('restore')
    restored()
    run('apply', False)
    # Separate isolated claim for an error after the gate has been changed.
    original = runpy.run_path
    def fail_once(name, *args, **kwargs):
        namespace = original(name, *args, **kwargs)
        if name.endswith('install_ntp_node.py'):
            atomic = namespace['atomic']
            def write(path, data, mode=0o600):
                if path == worker.BINDING and data == (bundle/'after-binding').read_bytes():
                    raise OSError('fixture interruption')
                atomic(path, data, mode)
            namespace['atomic'] = write
        return namespace
    with patch.object(runpy, 'run_path', fail_once):
        try:
            worker.transition('apply', bundle, worker.CONTROL/'partial', digest, boot)
        except OSError as failure:
            assert str(failure) == 'fixture interruption'
        else:
            raise AssertionError('expected interruption')
    restored()
    print('publication, include rejection, replay refusal, rollback and interruption passed')


if __name__ == '__main__':
    main()
