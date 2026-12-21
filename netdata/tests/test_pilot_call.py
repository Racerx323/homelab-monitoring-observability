"""Local-only phase and recovery checks. No real SSH, service actions or host files."""
from contextlib import redirect_stdout
from io import StringIO
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from test_pilot import row
import test_pilot_window as fixtures
import pilot_call as call
import pilot_target as target


class Caller(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.clock = 1000
        self.actions = []
        self.boot = str(uuid4())
        self.window = call.Window(self.folder, {'id': str(uuid4())})
        self.window.begin = self.clock
        self.window.deadline = self.clock + 900

    def test_reservation(self):
        with patch.object(call, 'verify', return_value={'created': 900}), patch.object(call.time, 'time', return_value=1000):
            with self.assertRaises(ValueError):
                call.reserve(self.folder, 'review', 1)
            call.reserve(self.folder, 'review', 950)
            with self.assertRaises(FileExistsError):
                call.reserve(self.folder, 'review', 950)

    def test_identity(self):
        request = dict(host=call.PILOT, action='admit', boot='initial', until=101)
        with patch.object(target.os, 'geteuid', return_value=0), patch.object(target, 'BOOT') as boot, \
                patch.object(target.socket, 'gethostname', return_value=call.PILOT), \
                patch.object(target.time, 'time', return_value=100):
            boot.read_text.return_value = self.boot
            self.assertEqual(target.continuity(request), self.boot)
            for changed in [dict(host=call.PARENT), dict(until=100), dict(action='start'),
                            dict(action='restore', boot='2' * 36)]:
                with self.assertRaises(ValueError):
                    target.continuity(request | changed)

    def test_transport(self):
        sources = call.pins()
        body = call.program({'action': 'sample'}, sources)
        compile(body, '<target>', 'exec')
        with self.assertRaises(ValueError):
            call.program({}, dict.fromkeys(sources, 'bad'))

    def exercise(self, fail=None):
        fixture = fixtures.Window()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        w = self.window
        def remote(action, host=call.PILOT, active=False):
            if host == call.PILOT:
                self.actions.append(action)
            if action == fail:
                raise ValueError(action)
            if action not in ('admit', 'sample'):
                return True
            if host == call.PARENT:
                parent = row(host, self.clock)
                parent['units']['netdata.service']['InvocationID'] = 'parent'
                return parent | dict(connections=['0 0 10.1.3.83:19999 10.1.2.170:4000 netdata']
                    if active else [], free_bytes={'/': 200000000000})
            i = (self.clock - 1000) // 60
            sample = fixture.boundary(i)
            if fail and not active and i > 1:
                sample = fixture.boundary(0)
                sample['utc'] = self.clock
            unit = dict(ActiveState='active' if active else 'inactive',
                        UnitFileState='disabled' if active else 'masked', MainPID='99' if active else '0')
            return sample | dict(boot=self.boot, unit=unit, masks=['masked'] * 2, udp='',
                tcp='\n'.join(f'LISTEN 0 42 {ip}:19999 *:* users:(("netdata",pid=99,fd=4))'
                              for ip in ('127.0.0.1', '[::1]')) if active else '',
                connections=['0 0 10.1.2.170:4000 10.1.3.83:19999 netdata'] if active else [])
        def advance(seconds):
            self.clock += int(seconds)
        with patch.object(call.sys, 'stdin', StringIO()), patch.object(w, 'remote', remote), patch.object(w, 'bind'), patch.object(w, 'confirm_recovery'), patch.object(w, 'confirm'), \
                patch.object(call, 'lan_denied'), patch.object(call.time, 'sleep', advance), \
                patch.object(call.time, 'time', lambda: self.clock), \
                patch.object(call.time, 'monotonic', lambda: self.clock), redirect_stdout(StringIO()):
            w.execute()

    def test_complete(self):
        self.exercise()
        self.assertEqual(self.actions, ['admit', 'probe', 'sample', 'backup', 'apply', 'start',
                                       'sample', 'sample', 'sample', 'stop', 'restore', 'sample', 'cleanup'])

    def test_start_failure(self):
        with self.assertRaisesRegex(ValueError, 'start'):
            self.exercise('start')
        self.assertEqual(self.actions[-5:], ['start', 'stop', 'restore', 'sample', 'cleanup'])

    def test_apply_failure(self):
        with self.assertRaisesRegex(ValueError, 'apply'):
            self.exercise('apply')
        self.assertEqual(self.actions[-4:], ['apply', 'restore', 'sample', 'cleanup'])

    def test_recovery_failure(self):
        with self.assertRaisesRegex(ValueError, 'restore'):
            self.exercise('restore')
        self.assertEqual(self.actions[-2:], ['stop', 'restore'])

    def test_deadline_and_lost_transport(self):
        w = self.window
        with patch.object(call.time, 'monotonic', return_value=w.deadline):
            with self.assertRaisesRegex(ValueError, 'deadline'):
                w.remaining()
        actions = []

        def lose(action, *args):
            actions.append(action)
            if action == 'start':
                w.lost = True
                raise TimeoutError()

        with patch.object(w, 'pair'), patch.object(w, 'remote', lose), patch.object(w, 'bind'), \
                patch.object(w, 'tick'), patch.object(w, 'confirm'), redirect_stdout(StringIO()):
            w.next = call.time.monotonic() + 60
            w.begin = call.time.monotonic()
            w.deadline = w.begin + 900
            with self.assertRaisesRegex(ValueError, 'console'):
                w.execute()
        self.assertEqual(actions, ['probe', 'backup', 'apply', 'start'])

    def test_enrolled_guard(self):
        workloads = {name: {'pid': i} for i, name in enumerate(fixtures.NAMES, 1)}
        req = dict(boot=self.boot, action='update', vm={}, workloads=workloads)
        state = dict(UnitFileState='enabled', LoadState='loaded', DropInPaths='', ActiveState='active')
        protection = dict(ActiveState='inactive')
        observed = dict(workloads=workloads, vm={}, failed_count=0, health={'-4': [200, .2, 0], '-6': [200, .2, 0]},
                        units={target.UNIT: state, 'nautobot-protection.service': protection},
                        memory_kib={'MemAvailable': 5000000}, free_bytes={'/': 20 * 2**30},
                        temperature_mC=50000, throttling='throttled=0x0')
        with (patch.object(target, 'continuity'), patch.object(target, 'files'),
              patch.object(target, 'unit', return_value=state), patch.object(target, 'sample', return_value=observed)):
            self.assertTrue(target.workload_guard(req))
            protection['ActiveState'] = 'active'
            with self.assertRaises(ValueError):
                target.workload_guard(req)
            protection['ActiveState'] = 'inactive'
            state['ActiveState'] = 'failed'
            observed['failed_count'] = 1
            with self.assertRaises(ValueError):
                target.workload_guard(req)
            req['action'] = 'revert'
            self.assertTrue(target.workload_guard(req))
            observed['failed_count'] = 2
            with self.assertRaises(ValueError):
                target.workload_guard(req)

    def test_private_recovery(self):
        from types import SimpleNamespace
        from contextlib import ExitStack
        from pilot_file import read_config
        original = b'original'
        candidate = original + b'\n[plugin:cgroups]\nselector'
        config = self.folder / 'netdata.conf'
        config.write_bytes(original)
        config.chmod(0o640)
        req = dict(id=str(uuid4()), original_sha=call.sha(original), candidate_sha=call.sha(candidate),
                   candidate=candidate.decode(), boot=self.boot)
        owner = os.getuid(), os.getgid()
        uid = owner[0]
        def change(action):
            return target.change(req | dict(action=action))

        with ExitStack() as stack:
            for name, value in [('CONFIG', config), ('RECOVERY', self.folder),
                                ('continuity', lambda r: self.boot), ('masked', lambda: True),
                                ('files', lambda r: None), ('workload_guard', lambda r: True),
                                ('unit', lambda: dict(ActiveState='inactive', UnitFileState='disabled',
                                                      DropInPaths='', LoadState='loaded'))]:
                stack.enter_context(patch.object(target, name, value))
            stack.enter_context(patch.object(target.grp, 'getgrnam', return_value=SimpleNamespace(gr_gid=owner[1])))
            stack.enter_context(patch.object(target, 'read_config', lambda p, _: read_config(p, owner)))
            stack.enter_context(patch.object(target, 'replace_bytes',
                lambda p, o, c, _, **kw: fixtures.window.replace_bytes(p, o, c, owner, **kw)))
            # Map only the expected recovery-file UID to this unprivileged test user.
            stack.enter_context(patch.object(target, 'ROOT_UID', uid))
            commands = stack.enter_context(patch.object(target, 'read'))
            old = os.umask(0o077)
            try:
                folder = Path(change('backup'))
                self.assertEqual((folder / 'original').stat().st_mode & 0o777, 0o600)
                change('apply')
                self.assertEqual(config.read_bytes(), candidate)
                change('start')
                with self.assertRaises(FileExistsError):
                    change('start')
                self.assertEqual(commands.call_count, 2)
                (folder / 'original').write_bytes(b'drift')
                with self.assertRaisesRegex(ValueError, 'backup drift'):
                    change('restore')
                self.assertEqual(config.read_bytes(), candidate)
                (folder / 'original').write_bytes(original)
                change('restore')
                self.assertEqual(config.read_bytes(), original)
                change('cleanup')
                self.assertFalse(folder.exists())
                marker = b'\n[plugin:cgroups]\n    enable by default cgroups matching = '
                prior = original + marker + b'old\n'
                new = original + marker + b'new\n'
                config.write_bytes(prior)
                req.update(original_sha=call.sha(prior), candidate_sha=call.sha(new),
                           candidate=new.decode(), action='update')
                self.assertEqual(target.enrolled_update(req), 'updated')
                self.assertEqual(config.read_bytes(), new)
                with self.assertRaises(ValueError):
                    target.enrolled_update(req)
                req['action'] = 'revert'
                self.assertEqual(target.enrolled_update(req), 'restored')
                self.assertEqual(config.read_bytes(), prior)
                commands.assert_called_with('systemctl', 'restart', 'netdata.service')
            finally:
                os.umask(old)
