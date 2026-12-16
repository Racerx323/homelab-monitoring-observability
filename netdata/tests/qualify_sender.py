"""Disposable loopback TLS endpoint for the isolated ARM64 Agent test."""
import json
import os
from pathlib import Path
import socket
import ssl
import subprocess
import time
import urllib.error
import urllib.request
import uuid


def check(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def status():
    base = 'http://127.0.0.1:19999/api/v1/'
    with urllib.request.urlopen(base + 'functions', timeout=4) as response:
        doc = json.load(response)
        functions = doc.get('functions', doc)
    registered = 'netdata-streaming' in functions
    print('streaming function registered', registered, flush=True)
    check(registered, 'missing streaming function')
    try:
        with urllib.request.urlopen(base + 'function?function=netdata-streaming', timeout=4):
            raise RuntimeError('anonymous access')
    except urllib.error.HTTPError as exc:
        print('anonymous function response', exc.code, flush=True)
        check(exc.code == 412, 'unexpected function status')


def trial(case, key, listener, ctx):
    limit = time.monotonic() + 40
    config = Path('/arm/stream.template').read_text()
    for marker, value in [('fqdn', 'sender.test'), ('fleet.stream_port', str(listener.getsockname()[1])),
                          ('peer.key', key)]:
        config = config.replace('{{ ' + marker + ' }}', value)
    Path('/etc/netdata/stream.conf').write_text(config)
    ca = 'good' if case == 'trusted' else 'other'
    Path('/etc/netdata/ssl/parent-ca.pem').write_bytes(Path('/keys/' + ca + '.pem').read_bytes())
    print(case, 'starting', flush=True)
    with open('/tmp/agent.log', 'wb') as log:
        proc = subprocess.Popen(['/arm/qemu', '-L', '/arm', '-E',
                                 'LD_LIBRARY_PATH=/arm/usr/lib/aarch64-linux-gnu', '/arm/agent',
                                 '-D', '-c', '/etc/netdata/netdata.conf'], stdout=log, stderr=log)
        try:
            discovery = False
            while time.monotonic() < limit:
                check(proc.poll() is None, 'agent exited')
                try:
                    client, _ = listener.accept()
                except socket.timeout:
                    continue
                with client:
                    client.settimeout(6)
                    try:
                        stream = ctx.wrap_socket(client, server_side=True)
                    except ssl.SSLError as exc:
                        print(case, exc.reason, flush=True)
                        check(case == 'untrusted' and exc.reason == 'TLSV1_ALERT_UNKNOWN_CA', 'TLS error')
                        return
                    with stream:
                        data = b''
                        while b'\r\n\r\n' not in data and len(data) < 8192:
                            part = stream.recv(8192 - len(data))
                            if not part:
                                break
                            data += part
                        info = data.startswith(b'GET /api/v3/stream_info?machine_guid=')
                        request = data.startswith(b'STREAM key=' + key.encode() + b'&')
                        print(case, stream.version(), len(data), 'info', info, 'stream', request, flush=True)
                        if case == 'untrusted':
                            check(not data, 'application bytes before rejection')
                            return
                        check(case == 'trusted' and b'\r\n\r\n' in data, 'unexpected TLS completion')
                        if info and not discovery:
                            discovery = True
                            status()
                            stream.sendall(b'HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
                            continue
                        check(discovery and request, 'expected discovery then keyed STREAM')
                        return
            raise RuntimeError('connection deadline')
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
            logs = Path('/tmp/agent.log').read_text(errors='replace')
            print('exit', proc.returncode, flush=True)
            rejected = 'invalid certificate' in logs and 'invalid SSL certification' in logs
            print(case, 'sender reported invalid chain', rejected, flush=True)
            check(rejected == (case == 'untrusted'), 'unexpected sender trust result')
            check(proc.returncode == 0, 'sender shutdown')


if __name__ == '__main__':
    check(os.path.exists('/run/.containerenv') and set(os.listdir('/sys/class/net')) == {'lo'}, 'isolation')
    check(not any(Path('/etc/netdata').iterdir()), 'require empty test configuration')
    check(not any(Path('/var/lib/netdata').iterdir()), 'require disposable Agent state')
    Path('/etc/netdata/ssl').mkdir()
    Path('/etc/netdata/netdata.conf').write_text('''[global]
    run as user = root
[db]
    db = ram
    retention = 60
[ml]
    enabled = no
[health]
    enabled = no
[web]
    bind to = 127.0.0.1:19999=dashboard
[plugins]
    statsd = no
    cgroups = no
    enable running new plugins = no
[logs]
    daemon = stderr
    collector = stderr
    error = stderr
''')
    key = str(uuid.uuid4())
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain('/keys/server.pem', '/keys/server.key')
    with socket.socket() as listener:
        listener.bind(('127.0.0.1', 0))
        listener.listen()
        listener.settimeout(1)
        for name in ('untrusted', 'trusted'):
            trial(name, key, listener, ctx)
