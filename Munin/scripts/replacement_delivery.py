"""One-use .50 delivery check for an accepted W-047 publication."""
import base64
from email import policy
from email.utils import formatdate
import hashlib
import json
import os
from pathlib import Path
import pwd
import smtplib
import socket
import stat
import subprocess
import sys
import time


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True)+'\n').encode()


def save(path, data):
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    sync(path.parent)


def sync(path):
    fd = os.open(path, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def message(helper, label, epoch, release):
    state, fields = {'problem': ('CRITICAL', 'synced'), 'recovery': ('OK', '')}[label]
    msg = helper['message'](f'{state}|j2-svntp|ntp_health||{fields}|'.encode())
    expected = 'notify.failure@mailrise.xyz' if label == 'problem' else 'notify@mailrise.xyz'
    if (msg['To'] != expected or msg['From'] != 'munin@local.theama.co'
            or msg['Subject'] != f'Munin {state}: j2-svntp/ntp_health'):
        raise ValueError('unexpected route')
    msg.replace_header('Subject', '[DELIVERY TEST] '+str(msg['Subject']))
    msg.set_content('W-039 TEST ONLY. No production fault was induced.\n'+msg.get_content())
    msg['Date'] = formatdate(epoch, usegmt=True)
    msg['Message-ID'] = f'<w039-{release[:24]}-{label}@local.theama.co>'
    return msg.as_bytes(policy=policy.SMTP), expected


def unpack(raw, digest):
    if sha(raw) != digest:
        raise ValueError('archive mismatch')
    spec = json.loads(raw)
    data = base64.b64decode(spec['message'], validate=True)
    if sha(data) != spec['message_sha256']:
        raise ValueError('message mismatch')
    return spec, data


def confirmation(ack, problem, receipt):
    expected = dict(archive_sha256=sha(problem), message_sha256=json.loads(problem)['message_sha256'],
                    execution_receipt_sha256=sha(receipt), source='operator', delivered=True)
    if (not expected.items() <= ack.items() or not ack['acknowledgement'].strip()
            or json.loads(receipt)['sha256'] != sha(problem)):
        raise ValueError('confirmed problem receipt required')


def deliver(raw, digest, ack):
    os.umask(0o077)
    spec, data = unpack(raw, digest)
    release = spec['release']
    label = spec['label']
    if (os.geteuid() or socket.gethostname() != 'J1-SVMF'
            or Path('/proc/sys/kernel/random/boot_id').read_text().strip() != spec['boot']
            or not 0 <= time.time()-spec['epoch'] < 3600):
        raise ValueError('target or window')
    for unit in ('apprise-api', 'mailrise', 'munin-contact-check.timer'):
        subprocess.run(['/usr/bin/systemctl', 'is-active', '--quiet', unit], timeout=4, check=True)
    gate = {'__name__':'delivery_gate'}
    code = Path('/usr/local/libexec/munin-ntp-contact-gate.py').read_bytes()
    if sha(code) != spec['marker']['gate_sha256']:
        raise ValueError('gate drift')
    exec(compile(code, 'gate.py', 'exec'), gate)
    fd = gate['lock'](exclusive=True)
    try:
        token = gate['enabled']()
        if token != spec['marker'] or token['operation_id'] != 'w047-'+release[:24]:
            raise ValueError('unmatched activation')
        intent = gate['secure'](gate['CONTROL']/('w047-'+release)/'intent', 0o600)[0]
        if sha(intent) != spec['intent']:
            raise ValueError('intent drift')
        code = gate['secure'](gate['HELPER'], 0o755)[0]
        if sha(code) != token['helper_sha256']:
            raise ValueError('helper drift')
        helper = {'__name__': 'delivery_helper'}
        exec(compile(code, 'helper.py', 'exec'), helper)
        expected, recipient = message(helper, label, spec['epoch'], release)
        if expected != data:
            raise ValueError('exact message changed')
        base = Path('/var/lib/munin-ntp-contact-sends')
        for parent in (base, *base.parents):
            st = parent.lstat()
            if not stat.S_ISDIR(st.st_mode) or st.st_uid or st.st_mode & 0o022:
                raise ValueError('unsafe receipt path')
        prefix = 'w039-'+release[:24]+'-'
        if label == 'recovery':
            previous = json.loads(gate['secure'](base/(prefix+'problem')/'receipt.json', 0o600)[0])
            if (ack['archive_sha256'] != spec['problem'] or previous['archive_sha256'] != spec['problem']
                    or previous['message_sha256'] != ack['message_sha256'] or ack['source'] != 'operator'
                    or not ack['acknowledgement'].strip() or ack['delivered'] is not True):
                raise ValueError('unconfirmed problem')
        user = pwd.getpwnam('munin')
        receipt = base/(prefix+label)
        receipt.mkdir(mode=0o700)
        sync(base)
        save(receipt/'receipt.json', encode(dict(archive_sha256=digest,
             message_sha256=sha(data), attempt_epoch=time.time())))
        os.setgroups([])
        os.setgid(user.pw_gid)
        os.setuid(user.pw_uid)
        ok = False
        try:
            with smtplib.SMTP('127.0.0.1', 8025, timeout=10) as smtp:
                if smtp.sendmail('munin@local.theama.co', [recipient], data):
                    raise RuntimeError('refused')
            ok = True
        finally:
            helper['save_status'](ok)
        print('SMTP accepted and status recorded', label, flush=True)
    finally:
        os.close(fd)


def main():
    os.umask(0o077)
    action, directory, label, digest = sys.argv[1:]
    root = Path(directory)
    source = Path(__file__).read_bytes()
    problem = root/'problem.json'
    if action == 'seal':
        reviewed = root.parent/'w047'
        marker, intent = (root.parent/'readback47.log').read_bytes().splitlines()[:2]
        if (sha((reviewed/'review.json').read_bytes()) != digest or intent.split()[0].decode() != digest
                or any((root.parent/(k+'.exit')).read_text().strip() != '0'
                       for k in ['activation47','readback47','firstcycle47','secondcycle47','retire47'])):
            raise ValueError('unaccepted release')
        token = json.loads(marker)
        code = (reviewed/'after-helper').read_bytes()
        if sha(code) != token['helper_sha256']:
            raise ValueError('helper mismatch')
        helper = {'__name__':'delivery_helper'}
        exec(compile(code, 'helper.py', 'exec'), helper)
        epoch = int(time.time())
        for kind in ('problem', 'recovery'):
            data, _ = message(helper, kind, epoch, digest)
            raw = encode(dict(label=kind, epoch=epoch, release=digest, intent=sha(intent),
                              marker=token, boot=(root/'boot').read_text().strip(), worker=sha(source),
                              message=base64.b64encode(data).decode(), message_sha256=sha(data),
                              problem=sha(problem.read_bytes()) if kind == 'recovery' else None))
            save(root/(kind+'.json'),raw)
            save(root/(kind+'.eml'),data)
            print(kind,sha(raw))
        return
    raw = (root/(label+'.json')).read_bytes()
    spec, data = unpack(raw,digest)
    if (spec['worker'] != sha(source) or spec['label'] != label or
            data != (root/(label+'.eml')).read_bytes() or label not in ('problem','recovery')):
        raise ValueError('frozen input drift')
    receipt = root/(label+'-execution.json')
    if action == 'confirm-delivery':
        words = sys.stdin.read().strip()
        consumed = receipt.read_bytes()
        if not words or json.loads(consumed)['sha256'] != digest:
            raise ValueError('explicit acknowledgement required')
        save(root/(label+'-confirmation.json'), encode(dict(archive_sha256=digest, message_sha256=sha(data),
             execution_receipt_sha256=sha(consumed), source='operator', delivered=True,
             acknowledgement=words, confirmed_epoch=time.time())))
        print('recorded',label)
        return
    if action not in ('send','check'):
        raise ValueError('action')
    ack = {}
    if label == 'recovery':
        ack = json.loads((root/'problem-confirmation.json').read_bytes())
        confirmation(ack, problem.read_bytes(), (root/'problem-execution.json').read_bytes())
        if spec['problem'] != sha(problem.read_bytes()):
            raise ValueError('wrong problem')
    if action == 'check':
        return
    payload = source+b'\ndeliver('+repr(raw).encode()+b','+repr(digest).encode()+b','+repr(ack).encode()+b')\n'
    save(receipt,encode(dict(sha256=digest, epoch=time.time(), context_sha256=sha(encode(ack)))))
    subprocess.run(['ssh','-i',str(Path.home()/'.ssh/ed25519'),'-o','IdentitiesOnly=yes',
                    '-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=5',
                    'pi@10.1.3.83','sudo -n /usr/bin/python3 -IB -'],
                   input=payload,timeout=55,check=True)


if __name__ == '__main__' and __file__ != '<stdin>':
    main()
