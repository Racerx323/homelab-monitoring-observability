"""Derive and check the svmf reconnect configuration. Never change live files."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

INSTALLED = 'f80424558a307d92aacf1737211f8bb3515c9a34439a768c24583a3b50fe0f3e'
STREAM = 'f7849818270347a6033fe66ae6631ea90cae6985e3214664ffb4dff4f55e4d09'
LOOPBACK = '127.0.0.1:19998'
LAN = {f'{addr}:{port}' for addr in ('10.1.3.83', '[fd36:5aa8:6971:1::83]')
       for port in (19998, 19999)}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def lan(original):
    if digest(original) != INSTALLED:
        raise ValueError('installed configuration drift')
    return original + b'\n[plugins]\n    statsd = no\n'


def bootstrap(original):
    replacements = {'bind to': LOOPBACK + '=dashboard^SSL=force',
                    'allow connections from': '!localhost !*',
                    'allow dashboard from': '!localhost !*'}
    lines = lan(original).decode('ascii').splitlines(keepends=True)
    for i, line in enumerate(lines):
        name = line.partition(' = ')[0].strip()
        if name in replacements:
            lines[i] = f'    {name} = {replacements.pop(name)}\n'
    if replacements:
        raise ValueError('incomplete bootstrap configuration')
    return ''.join(lines).encode('ascii')


def listeners(text, pid, phase):
    if pid <= 1:
        raise ValueError('no active MainPID')
    expected = {LOOPBACK} if phase == 'bootstrap' else LAN
    seen = set()
    for row in text.splitlines():
        fields = row.split(None, 5)
        if len(fields) < 5 or fields[0] != 'LISTEN':
            raise ValueError('unexpected ss output')
        address = fields[3]
        owners = set(re.findall(r'\bpid=(\d+),', row))
        if address.rsplit(':', 1)[-1] not in ('8125', '19998', '19999') and str(pid) not in owners:
            continue
        if address not in expected or owners != {str(pid)} or address in seen:
            raise ValueError(f'unexpected listener or owner at {address}')
        seen.add(address)
    if expected != seen:
        raise ValueError(f'missing listeners {sorted(expected - seen)}')


def check_udp(text, pid):
    for row in text.splitlines():
        fields = row.split(None, 5)
        if len(fields) < 5 or fields[0] != 'UNCONN':
            raise ValueError('unexpected UDP ss output')
        if fields[3].endswith(':8125') or str(pid) in re.findall(r'\bpid=(\d+),', row):
            raise ValueError(f'unexpected UDP listener at {fields[3]}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['render', 'render-lan', 'bootstrap', 'lan'])
    parser.add_argument('original', type=Path, help='verified original netdata.conf')
    args = parser.parse_args()
    original = args.original.read_bytes()
    isolated = bootstrap(original)
    if args.phase in ('render', 'render-lan'):
        sys.stdout.buffer.write(isolated if args.phase == 'render' else lan(original))
        return
    if os.geteuid() != 0:
        raise ValueError('root required for process attribution')
    expected = isolated if args.phase == 'bootstrap' else lan(original)
    if (Path('/etc/netdata/netdata.conf').read_bytes() != expected or
            digest(Path('/etc/netdata/stream.conf').read_bytes()) != STREAM):
        raise ValueError('effective input drift')

    def observe(*cmd):
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        if result.returncode or result.stderr:
            raise ValueError(f'{cmd[0]} status={result.returncode} diagnostics={bool(result.stderr)}')
        return result.stdout

    def main_pid():
        return int(observe('systemctl', 'show', 'netdata.service', '-p', 'MainPID', '--value'))

    pid = main_pid()
    listeners(observe('ss', '-Hlnpt'), pid, args.phase)
    check_udp(observe('ss', '-Hlnpu'), pid)
    if pid != main_pid():
        raise ValueError('service changed during inspection')
    print(f'{args.phase} config={digest(expected)} pid={pid} listener check passed')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        sys.exit(f'isolation held: {exc}')
