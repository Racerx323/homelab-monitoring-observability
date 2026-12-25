"""W-047. Run only with the proposed files in a network-disabled Munin image."""
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import runpy
import tempfile
import time


def main():
    if not Path('/run/.containerenv').is_file() or set(os.listdir('/sys/class/net')) != {'lo'}:
        raise RuntimeError('network-disabled container required')
    source = Path(__file__).resolve().parents[1]
    native = runpy.run_path(str(source/'tests/test_limits_native.py'))
    pins = json.loads((source/'node/profiles/ntp/timing-health.candidate-manifest.json').read_text())
    for path, expected in pins['native_module_hashes'].items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
            raise RuntimeError(path)
    account = pwd.getpwnam('munin')
    os.setgroups([])
    os.setgid(account.pw_gid)
    os.setuid(account.pw_uid)
    os.umask(0o077)
    root = Path(tempfile.mkdtemp(dir='/tmp'))
    for name in ('db', 'run', 'log', 'contacts', 'includes'):
        (root/name).mkdir()
    config = (source/'master/configs/munin.conf').read_text()
    for key, name in [('dbdir','db'), ('rundir','run'), ('logdir','log'), ('includedir','includes')]:
        config, count = re.subn('^'+key+r'\s+[^\n]+', f'{key} {root/name}', config, flags=re.M)
        assert count == 1
    (root/'includes/j2-svpi3bmf.conf').write_bytes(
        (source/'master/configs/munin-conf.d/j2-svpi3bmf.conf').read_bytes())
    (root/'includes/ntpviz-j2-svntp').write_bytes(
        (source/'master/configs/ntpviz-j2-svntp.conf.example').read_bytes())
    (root/'capture.py').write_text(native['SINK'])
    gate = '/usr/bin/python3 -I -B /usr/local/libexec/munin-ntp-contact-gate.py'
    assert config.count(gate) == sum('.command ' in line for line in config.splitlines()
                                     if not line.lstrip().startswith('#')) == 1
    config = config.replace(gate, f'/usr/bin/python3 -I -B {root}/capture.py {root}/contacts')
    helper = native['load'](source/'scripts/ntp_mailrise.py')
    nodes = {'j2-svntp', 'j2-svntp1'}
    master = {'ntp_transport_j2', 'ntp_transport_j2_svntp', 'ntpviz_health', 'ntpviz_health_j2_svntp'}
    expected = {(h, g) for h in nodes for g in helper.GRAPHS} | {('J1-SVMF', g) for g in master}
    assert len(expected) == 20
    for host, graph in [('j2-svntp', 'df'), ('j2-svntp', 'ntpviz_health'), ('J1-SVMF', 'ntp_health'),
                        ('j2-svntp2', 'ntp_health')]:
        try:
            helper.message(f'CRITICAL|{host}|{graph}||reading|'.encode())
        except ValueError:
            continue
        raise AssertionError((host, graph))
    for host in sorted(nodes | {'J1-SVMF'}):
        graphs = {g for h, g in expected if h == host} | {'df'}
        lines = [config]
        for graph in sorted(graphs):
            prefix = f'.{host};{host}:{graph}'
            lines.extend([f'{prefix}.graph_title Routing', f'{prefix}.reading.label Reading',
                          f'{prefix}.reading.type GAUGE', f'{prefix}.reading.critical 1:1'])
        (root/'munin.conf').write_text('\n'.join(lines)+'\n')
        for value, state in [(0, 'CRITICAL'), (1, 'OK')]:
            fields = [dict(graph=g, field='reading', value=value, epoch=int(time.time())) for g in graphs]
            before = set((root/'contacts').iterdir())
            native['run'](['/usr/bin/perl','-e',native['SEED']],
                          json.dumps(dict(root=str(root), host=host, fields=fields)).encode())
            native['run'](['/usr/share/munin/munin-limits','--config',str(root/'munin.conf')])
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                paths = set((root/'contacts').iterdir()) - before
                if len(paths) >= len(graphs)-1 and all(p.stat().st_size for p in paths):
                    break
                time.sleep(.02)

            messages = [helper.message(p.read_bytes()) for p in set((root/'contacts').iterdir())-before]
            actual = sorted(str(m['Subject']) for m in messages)
            print(host, state, len(messages), flush=True)
            assert actual == sorted(f'Munin {state}: {h}/{g}' for h, g in expected if h == host), actual
            assert all(m['To'] == ('notify@mailrise.xyz' if value else 'notify.failure@mailrise.xyz')
                       for m in messages)


if __name__ == '__main__':
    main()
