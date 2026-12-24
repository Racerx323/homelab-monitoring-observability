#!/usr/bin/python3
"""Disposable network-disabled Munin master only."""
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import runpy
import subprocess

if not Path('/run/.containerenv').exists() or Path('/proc/net/route').read_text().count('\n') > 1:
    raise SystemExit('requires isolated rootless container')

root = Path('/source')
control = Path('/var/lib/munin-ntp-contact-control')
control.mkdir(mode=0o755)
(control/'lock').touch(mode=0o644)
config = Path('/etc/munin/munin.conf')
gate = Path('/usr/local/libexec/munin-ntp-contact-gate.py')
helper = Path('/usr/local/libexec/munin-ntp-mailrise.py')
gate.parent.mkdir(exist_ok=True)
for name, dest in [('master/configs/munin.conf',config),('scripts/ntp_contact_gate.py',gate),
                   ('scripts/ntp_mailrise.py',helper)]:
    shutil.copyfile(root/name,dest)
    dest.chmod(0o644 if dest == config else 0o755)
# Rebuild the ten-origin source before testing the later bound publication.
accepted = config.read_bytes()
addition = b'    ntpviz_health.contacts ntp_mailrise\n    ntpviz_health.unknown_limit 0\n'
assert accepted.count(addition) == 1
registration = b'    ntp_transport_j2_svntp.contacts none\n'
assert accepted.count(registration) == 1
nine = accepted.replace(addition, b'').replace(registration, b'')
assert nine.count(b'.contacts ntp_mailrise') == 9
sha = lambda data: hashlib.sha256(data).hexdigest()
prior = dict(operation_id='nine', worker_sha256='b'*64, config_sha256=sha(nine),
             gate_sha256=sha(gate.read_bytes()), helper_sha256=sha(helper.read_bytes()))
prepare = runpy.run_path('/source/scripts/prepare_ntpviz_contacts.py')['prepare']
rebuilt, metadata = prepare(nine, helper.read_bytes(), gate.read_bytes(), prior,
                            helper.read_bytes(), 'ten', 'a'*64)
assert metadata['config_sha256'] == sha(rebuilt)
# The disabled transport registration followed ntpviz publication.
rebuilt = rebuilt.replace(b'[J1-SVMF]\n', b'[J1-SVMF]\n' + registration)
assert rebuilt == accepted
assert b'contacts none' in rebuilt
config.write_bytes(rebuilt)
link = control/'published'
link.hardlink_to(config)
pins = [hashlib.sha256(f.read_bytes()).hexdigest() for f in (config,gate,helper)]
token = dict(operation_id='fixture', worker_sha256='a'*64, config_sha256=pins[0],
             gate_sha256=pins[1], helper_sha256=pins[2],
             config_identity=[config.stat().st_dev,config.stat().st_ino])
marker = control/'enabled.json'


def observe(code):
    command = ['/usr/sbin/runuser','-u','munin','--','/usr/bin/python3','-IB',
               '/source/scripts/check_contact.py',*pins]
    result = subprocess.run(command,timeout=5)
    assert result.returncode == code, result.returncode
    if code == 0:
        subprocess.run(['/usr/sbin/runuser', '-u', 'munin', '--', '/usr/bin/python3', '-IBc',
                        "import runpy; runpy.run_path('/usr/local/libexec/munin-ntp-contact-gate.py')['enabled']()"],
                       check=True, timeout=5)


observe(2)
marker.write_text(json.dumps(token))
marker.chmod(0o644)
observe(0)
with (control/'lock').open() as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    observe(3)
marker.write_text(json.dumps(dict(token,helper_sha256='0'*64)))
observe(2)
marker.write_text(json.dumps(token))
link.unlink()
config.rename(control/'previous')
shutil.copyfile(control/'previous',config)
config.chmod(0o644)
link.hardlink_to(config)
observe(2)
link.unlink()
(control/'previous').replace(config)
link.hardlink_to(config)
observe(0)

# Exercise the reporting boundary without contacting a real monitor.
import os
import tempfile
from unittest.mock import patch

report = runpy.run_path('/source/scripts/check_contact.py')['report']
with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, CREDENTIALS_DIRECTORY=directory):
    Path(directory, 'push-token').write_text('isolated-check')
    with patch('http.client.HTTPSConnection') as connect:
        client = connect.return_value
        response = client.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"ok":true}'
        report(3)
        connect.assert_not_called()
        for code, state in ((2,'down'),(0,'up')):
            report(code)
            connect.assert_called_with('uptime.local.theama.co', timeout=10)
            client.request.assert_called_with('GET', '/api/push/isolated-check?status='+state+'&msg=Munin-contact-'+state)
        for status, body in ((302,b'{"ok":true}'),(200,b'{"ok":false}')):
            response.status = status
            response.read.return_value = body
            try:
                report(0)
            except ValueError:
                continue
            raise AssertionError('invalid receipt accepted')
