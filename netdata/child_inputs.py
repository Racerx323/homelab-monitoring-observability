"""Validate an externally approved pilot review before SSH and again before controls."""
from contextlib import redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import re
import ssl
import sys
import time
from uuid import uuid4

from bind_parent import checked
from child_recovery import check
from parent_inputs import SIGNER_SHA256, private
from pilot_observe import KNOWN_HOSTS_SHA256
from render import render
from verify_cache import verify

ROOT = Path(__file__).resolve().parent
PILOT = 'j2-svpi4mf'
HELPERS = ('child_host.py', 'parent_host.py', 'pilot_observe.py', 'pilot_sample.py',
           'child_limits.py', 'verify_cache.py')
SOURCES = (*HELPERS, 'child_inputs.py', 'child_recovery.py', 'bind_parent.py', 'native_compare.py',
           'render.py', 'verify_parent_tls.py', 'parent_inputs.py', 'review_delta.py',
           'manifests/packages.yaml', 'manifests/fleet.yaml', 'configs/child/netdata.conf.j2',
           'configs/child/stream.conf.j2', 'configs/netdata.sources.j2', 'configs/collectors/httpcheck.conf',
           'ansible/pilot.ini', '../changes/2026-12-14-netdata/PLAN.md',
           *('ansible/' + name + '.yaml' for name in ('pilot', 'child-review', 'child-masks',
              'child-packages', 'package-window', 'start-guard', 'install', 'configure', 'check-cache')),
           *('../../homelab-server-configs/' + name for name in (
               'foundation/ansible/netdata.yaml', 'foundation/scripts/package-roots.py',
               'foundation/templates/deny-package-starts', 'inventory/prod/hosts.yaml',
               'inventory/prod/groups/netdata.yaml', 'inventory/prod/hosts/svmf.yaml',
               'inventory/prod/hosts/j2-svpi4mf.yaml')))


def validate(path, pin):
    private(path)
    private(path.parent, True)
    op = json.loads(checked(path, pin))
    if op['operation_path'] != str(path) or op['output'] != str(path.parent / 'attempt'):
        raise ValueError('attempt path drift')
    if set(op['sources']) != set(SOURCES) or tuple(op['helpers']) != HELPERS:
        raise ValueError('source list')
    for name in SOURCES:
        checked(ROOT / name, op['sources'][name])
    if not re.fullmatch(r'/[a-zA-Z0-9_./-]+', op['known_hosts']):
        raise ValueError('unsafe SSH input')
    private(Path(op['known_hosts']))
    checked(Path(op['known_hosts']), KNOWN_HOSTS_SHA256)
    if op['key_sha256'] != SIGNER_SHA256:
        raise ValueError('signer drift')
    checked(Path(op['key']), SIGNER_SHA256)
    review = json.loads(checked(Path(op['review']), op['review_sha256']))
    if review['scope'] != 'masked Child installation' or review['roots'] != [
            n + ':arm64=2.13.0' for n in ('netdata', 'netdata-plugin-systemd-journal', 'netdata-plugin-go')]:
        raise ValueError('scope')
    original = checked(Path(op['baseline']), review['baseline_sha256']).decode()
    with redirect_stdout(io.StringIO()):
        check(review, original, original)
    verify(Path(op['archives']), review['archives_sha256'], review['netdata_reviewed_delta'])
    candidate = Path(op['candidate'])
    private(candidate, True)
    files = review['render_sha256']
    if candidate.name != PILOT or set(files) != {p.name for p in candidate.iterdir()}:
        raise ValueError('unexpected render')
    for name in files:
        private(candidate / name)
        checked(candidate / name, files[name])
    stream = (candidate / 'stream.conf').read_text()
    key, = re.findall(r'^\s*api key = (\S+)$', stream, re.M)
    expected = render(PILOT, {'peers': {PILOT: {'key': key, 'sources': [
        '10.1.2.170', 'fd36:5aa8:6971:1::170']}}})
    if set(files) != set(expected) | {'parent-ca.pem'} or any(
            (candidate / n).read_bytes() != v.encode() for n, v in expected.items()):
        raise ValueError('Child configuration drift')
    ca = checked(candidate / 'parent-ca.pem', op['ca_sha256']).decode()
    if 'PRIVATE KEY' in ca or not ssl.create_default_context(cadata=ca).get_ca_certs():
        raise ValueError('public CA required')
    return op, review


def draft(directory, closure, baseline_pin, ca_pin):
    # All hashes here describe a proposal. No attempt can start from a draft.
    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    private(directory, True)
    checked(closure / 'baseline.tsv', baseline_pin)
    ca = Path('/etc/ssl/certs/USERTrust_RSA_Certification_Authority.pem').resolve()
    files = render(PILOT, {'peers': {PILOT: {'key': str(uuid4()), 'sources': [
        '10.1.2.170', 'fd36:5aa8:6971:1::170']}}})
    files['parent-ca.pem'] = checked(ca, ca_pin).decode()
    candidate = directory / PILOT
    candidate.mkdir(mode=0o700)
    for name, text in files.items():
        with (candidate / name).open('x') as stream:
            stream.write(text)
    review = directory / 'review.json'
    review.write_text(json.dumps(dict(
        inventory_key=PILOT, scope='masked Child installation', release='trixie',
        architecture='arm64', baseline_sha256=baseline_pin,
        netdata_reviewed_delta=json.loads((closure / 'transaction.json').read_text()),
        archives_sha256=json.loads((closure / 'expected.json').read_text()),
        roots=[n + ':arm64=2.13.0' for n in ('netdata', 'netdata-plugin-systemd-journal', 'netdata-plugin-go')],
        render_sha256={name: sha(candidate / name) for name in files}), indent=2))
    path = directory / 'operation.json'
    path.write_text(json.dumps(dict(
        operation_path=str(path), output=str(directory / 'attempt'), candidate=str(candidate),
        baseline=str(closure / 'baseline.tsv'), archives=str(closure / 'archives'),
        key=str(closure / 'key.gpg'), key_sha256=SIGNER_SHA256, ca_sha256=ca_pin,
        known_hosts=str(closure / 'comparison/known_hosts'), review=str(review),
        review_sha256=sha(review), sources={name: sha(ROOT / name) for name in SOURCES},
        helpers=HELPERS, start_utc=None, console_confirmed=False), indent=2))
    return path


def reserve(output, op, pin, now):
    if (op['console_confirmed'] is not True or type(op['start_utc']) is not int
            or not op['start_utc'] <= now < op['start_utc'] + 300):
        raise ValueError('no attended start window')
    output.mkdir(mode=0o700)
    (output / 'attempt').write_text(f'{pin} {now}\n')


def main():
    if sys.argv[1] == 'draft':
        draft(Path(sys.argv[2]), Path(sys.argv[3]), *sys.argv[4:])
        return
    path, pin, action, *args = sys.argv[1:]
    op, review = validate(Path(path), pin)
    output = Path(path).parent / 'attempt'
    if action == 'reserve':
        now = int(time.time())
        reserve(output, op, pin, now)
        print(now)
    elif action == 'baseline':
        private(output, True)
        record = json.loads(checked(output / 'baseline.json', args[0]))
        inventory = checked(output / 'before', review['baseline_sha256']).decode()
        if (record['inventory'] != inventory or
                (output / 'attempt').read_text() != f"{pin} {record['start']}\n"):
            raise ValueError('recovery baseline drift')
    elif action != 'review':
        raise ValueError('invalid phase')


if __name__ == '__main__':
    os.umask(0o077)
    main()
