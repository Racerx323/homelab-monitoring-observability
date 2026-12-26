"""Controller for one attended Parent rotation. No service secrets in receipts."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

from fleet_release import HOSTS
from verify_parent_tls import verify

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / 'homelab-server-configs/Webmin/scripts'))
from webmin_renew import staged_material, require


def remote(host, program, data, directory, name):
    command = ['ssh', '-F', '/dev/null', '-oBatchMode=yes', '-oStrictHostKeyChecking=yes',
               '-oConnectTimeout=7', '-oUpdateHostKeys=no', '-i', str(Path.home()/'.ssh/ed25519'),
               HOSTS[host][0], 'cd / && ' + program]
    result = subprocess.run(command, input=data, capture_output=True, timeout=410)
    for ext, content in [('out', result.stdout), ('err', result.stderr), ('rc', str(result.returncode).encode())]:
        with (directory / (name + '.' + ext)).open('xb') as stream:
            stream.write(content)
    require(result.returncode == 0, 'inspect private receipt: ' + name)
    return result.stdout


def check_children(directory, identity, pair=None):
    for host in HOSTS:
        if host == 'j1-svmf':
            continue
        source = 'host,expected=' + repr((host, identity)) + '\n' + """
import hashlib,socket,subprocess,ssl,json,base64
from pathlib import Path
assert socket.gethostname().lower()==host
def cmd(*args):
    return subprocess.check_output(args,timeout=8,text=True).strip()
assert cmd('systemctl','is-active','netdata')=='active'
sock=cmd('ss','-Hnt','state','established','dport','=',':19999')
assert len(sock.splitlines())==1 and sock.endswith('[fd36:5aa8:6971:1::83]:19999')
ca=Path('/etc/netdata/ssl/parent-ca.pem')
context=ssl.create_default_context(cafile=str(ca))
with socket.create_connection(('fd36:5aa8:6971:1::83',19999),5) as raw, context.wrap_socket(raw,server_hostname='svmf.local.theama.co') as tls:
    assert hashlib.sha256(tls.getpeercert(True)).hexdigest()==expected
print(json.dumps(dict(boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
    invocation=cmd('systemctl','show','netdata','-p','InvocationID','--value'), socket=sock,
    ca=base64.b64encode(ca.read_bytes()).decode())))
"""
        result = remote(host, 'sudo -n /usr/bin/python3 -IB -', source.encode(), directory, host)
        state = json.loads(result)
        if pair:
            with tempfile.TemporaryDirectory(dir='/dev/shm') as tmp:
                for name, data in dict(pair, **{'parent-ca.pem': state['ca']}).items():
                    (Path(tmp)/name).write_bytes(base64.b64decode(data, validate=True))
                verify(Path(tmp), pair_identity(pair))
        if host.startswith('j1-svpihole'):
            source = (ROOT/'probe_parent.py').read_bytes()
            ip = HOSTS[host][0].split('@')[1]
            remote(host, '/usr/bin/python3 -IB - ' + ip + ' ' + identity, source, directory, host+'-proxy')
        print(host, 'stream TLS and applicable proxy probes passed', flush=True)


def pair_identity(pair):
    import ssl
    leaf = base64.b64decode(pair['parent.pem']).decode().split('-----END CERTIFICATE-----')[0]
    return hashlib.sha256(ssl.PEM_cert_to_DER_cert(leaf + '-----END CERTIFICATE-----')).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review', type=Path)
    parser.add_argument('directory', type=Path)
    parser.add_argument('phase', choices=['preview', 'activate', 'verify'])
    args = parser.parse_args()
    os.umask(0o077)
    d = args.directory
    d.mkdir(mode=0o700)
    r = json.loads(args.review.read_bytes())
    packet = {k:r[k] for k in ('identity', 'previous')}
    if args.phase == 'verify':
        check_children(d, r['identity'])
        return
    values = staged_material(['svmf.local.theama.co'], r['identity'], previous=r['previous'])
    decoded = {k:base64.b64decode(v, validate=True) for k,v in values.items()}
    require({k:hashlib.sha256(v).hexdigest() for k,v in decoded.items()} == r['candidate'], 'candidate drift')
    pair = {'parent.pem':base64.b64encode(decoded['leaf']+decoded['issuers']).decode(), 'parent.key':values['key']}
    require(pair_identity(pair) == r['identity'], 'leaf mismatch')
    check_children(d, r['previous'], pair)
    if args.phase == 'activate':
        packet.update(pair=pair, config=r['config'])
    source = (ROOT/'rotate_parent.py').read_text() + """
import types
access=types.ModuleType('access')
exec(compile(%r, 'check_parent_access.py', 'exec'), vars(access))
rotate(json.loads(sys.stdin.buffer.readline()), access)
""" % (ROOT/'check_parent_access.py').read_text()
    compile(source, 'rotate_parent.py', 'exec')
    loader = shlex.quote('import sys,json; exec(compile(json.loads(sys.stdin.buffer.readline()),"rotate_parent.py","exec"))')
    body = (json.dumps(source)+'\n'+json.dumps(packet)+'\n').encode()
    result = remote('j1-svmf', 'sudo -n /usr/bin/python3 -IB -c ' + loader, body, d, 'parent')
    print('Parent', args.phase, 'passed', flush=True)
    if args.phase == 'preview':
        packet.update(candidate=r['candidate'], config=json.loads(result)['state']['config'])
        (d/'review.json').write_text(json.dumps(packet))


if __name__ == '__main__':
    main()
