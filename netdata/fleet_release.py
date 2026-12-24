"""Weekly read-only comparison. Only --notify submits through the existing relay."""
from datetime import datetime
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
HOSTS = {'j1-svmf': ('pi@10.1.3.83', 'bookworm'),
         'j2-svpi4mf': ('ama@10.1.2.170', 'trixie'),
         'j2-svpi3bmf': ('ama@10.1.3.75', 'trixie'),
         'j1-svpihole00': ('pi@10.1.0.54', 'bookworm'),
         'j1-svpihole0': ('pi@10.1.0.53', 'bookworm')}
ZONE = ZoneInfo('America/Chicago')


def remote(host, command, data='', timeout=60):
    options = []
    if os.environ.get('NETDATA_RELEASE_PIN') == '1':
        options = ['-oIdentitiesOnly=yes', '-i', str(Path.home()/'.local/state/netdata-release/identity.pub'),
                   '-oIdentityAgent=/run/user/' + str(os.getuid()) + '/netdata-release-agent']
    return subprocess.run(['ssh', *options, '-oBatchMode=yes', '-oStrictHostKeyChecking=yes',
                           '-oConnectTimeout=8', HOSTS[host][0], command],
                          input=data, capture_output=True, text=True, check=True, timeout=timeout).stdout


def inspect():
    report = {}
    for host, (_, suite) in HOSTS.items():
        try:
            row = json.loads(remote(host, f'/usr/bin/python3 -I - {host} {suite}',
                                    (ROOT/'release_probe.py').read_text()))
            if not isinstance(row, list) or len(row) != 2 or not all(
                    isinstance(v, str) and re.fullmatch(r'[0-9][0-9a-zA-Z.+:~-]{0,63}', v) for v in row):
                raise ValueError('invalid response')
            report[host] = row
        except (OSError, ValueError, subprocess.SubprocessError):
            report[host] = None
    return report


def summary(report):
    return '\n'.join(f'{host} ' + (f'{row[0]} -> {row[1]} (18 held)' if row else 'CHECK FAILED')
                     for host, row in report.items())


def send(body):
    payload = json.dumps(dict(title='Netdata fleet release check', body=body, type='info'))
    code = remote('j1-svmf', """test "$(hostname)" = J1-SVMF && curl -q --noproxy '*' -sS --max-time 20 -o /dev/null -w '%{http_code}' -H 'Content-Type: application/json' --data-binary @- http://127.0.0.1:8000/notify/apprise""", payload)
    if code != '200':
        raise RuntimeError('delivery uncertain, reconcile pending state')


def check(state, now):
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (state/'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        done, pending = state/'last.json', state/'pending.json'
        if pending.exists():
            raise RuntimeError('previous submission unresolved')
        previous = json.loads(done.read_text()) if done.exists() else {}
        week = now.strftime('%G-%V')
        if previous.get('week') == week or now.hour < 7 or (now.weekday() == 0 and (now.hour, now.minute) < (9, 15)):
            return 0
        report = inspect()
        failed = None in report.values()
        print(summary(report), flush=True)
        record = dict(week=week, report=report, failed=failed)
        alert = failed or previous.get('failed') or any(a != b for a, b in report.values())
        with pending.open('x') as stream:
            json.dump(record, stream)
            stream.flush()
            os.fsync(stream.fileno())
        if alert:
            send(('Checks recovered\n' if previous.get('failed') and not failed else '') + summary(report))
        pending.replace(done)
        return int(failed)


if __name__ == '__main__':
    os.umask(0o077)
    if sys.argv[1:] == ['--notify']:
        sys.exit(check(Path.home()/'.local/state/netdata-release', datetime.now(ZONE)))
    if sys.argv[1:]:
        sys.exit('use no arguments for preview or --notify for scheduled delivery')
    results = inspect()
    print(summary(results))
    sys.exit(int(None in results.values()))
