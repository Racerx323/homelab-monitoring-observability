#!/usr/bin/python3
import importlib.machinery
import importlib.util
from pathlib import Path
import unittest
import tempfile
import contextlib
import io
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / 'node/plugins/ntpviz/ntpviz_health'
loader = importlib.machinery.SourceFileLoader('ntpviz_health', str(path))
spec = importlib.util.spec_from_loader(loader.name, loader)
plugin = importlib.util.module_from_spec(spec)
loader.exec_module(plugin)


class Health(unittest.TestCase):
    def sample(self):
        return dict(schema=1, started_epoch=900, finished_epoch=920, success=True,
                    cleanup_ok=True, last_success_epoch=920, latest_input_epoch=890)

    def test_graph_identity_selects_status_and_both_units(self):
        for name, suffix, expected in [('ntpviz_health', '', 1),
                                       ('ntpviz_health_j2_svntp', '-j2-svntp', 0)]:
            def properties(unit):
                active = 'inactive' if unit == 'ntpviz-render-j2-svntp.timer' else 'active'
                return dict(ActiveState=active, UnitFileState='enabled', Result='success')

            with patch.object(plugin.sys, 'argv', [name]), patch.dict(plugin.os.environ, {}, clear=True), \
                    patch.object(plugin, 'document', return_value=self.sample()) as read, \
                    patch.object(plugin, 'properties', side_effect=properties) as lookup, \
                    patch.object(plugin.time, 'time', return_value=1000), \
                    contextlib.redirect_stdout(io.StringIO()) as output:
                plugin.main()
            self.assertEqual(read.call_args_list[0].args, (Path('/var/lib/ntpviz-status' + suffix + '/status.json'),))
            self.assertEqual([call.args[0] for call in lookup.call_args_list],
                             ['ntpviz-render' + suffix + '.timer', 'ntpviz-render' + suffix + '.service'])
            self.assertIn(f'scheduler.value {expected}', output.getvalue().splitlines())

    def test_success_failure_disabled_and_overlap(self):
        value = self.sample()
        def run(**kw):
            return plugin.evaluate(value, 1000, kw.get('enabled', 'enabled'), 'active',
                                   'inactive', kw.get('result', 'success'), kw.get('overlap'))
        self.assertEqual(run()['healthy'], 1)
        self.assertEqual(run(enabled='disabled')['scheduler'], 0)
        self.assertEqual(run(result='timeout')['healthy'], 0)
        self.assertEqual(run(overlap={'epoch': 930})['healthy'], 0)
        value['cleanup_ok'] = False
        self.assertEqual(run()['healthy'], 0)

    def test_missing_and_nonfinite_timestamps_rejected(self):
        for bad in (None, float('nan'), float('inf'), True):
            value = self.sample()
            value['last_success_epoch'] = bad
            with self.assertRaises(ValueError):
                plugin.evaluate(value, 1000, 'enabled', 'active', 'inactive', 'success')

    def test_contact_candidate_preserves_scope_and_requires_existing_integrity(self):
        source = Path(__file__).resolve().parents[1] / 'scripts/prepare_ntpviz_contacts.py'
        spec = importlib.util.spec_from_file_location('prepare_ntpviz', source)
        prepare = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(prepare)
        config = b'contacts none\n[J1-SVMF]\n    ntp_transport_j2.contacts ntp_mailrise\n[other]\ncontacts none\n'
        helper, gate = b'pass\n', b'pass # gate\n'
        marker = dict(operation_id='old-stage', worker_sha256='0'*64,
                      config_sha256=prepare.sha(config), helper_sha256=prepare.sha(helper),
                      gate_sha256=prepare.sha(gate))
        candidate, updated = prepare.prepare(config, helper, gate, marker, helper, 'new-stage', '1'*64)
        self.assertEqual(candidate.replace(b'    ntpviz_health.contacts ntp_mailrise\n    ntpviz_health.unknown_limit 0\n', b''), config)
        self.assertEqual(updated['gate_sha256'], marker['gate_sha256'])
        with self.assertRaises(ValueError):
            prepare.prepare(config+b'#drift', helper, gate, marker, helper, 'new-stage', '1'*64)
        with self.assertRaises(ValueError):
            prepare.prepare(candidate, helper, gate, updated, helper, 'new-stage', '1'*64)

    def test_ntpviz_uses_existing_message_route_without_sending(self):
        helper = Path(__file__).resolve().parents[1] / 'scripts/ntp_mailrise.py'
        spec = importlib.util.spec_from_file_location('ntpviz_mail_test', helper)
        mail = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mail)
        message = mail.message(b'CRITICAL|J1-SVMF|ntpviz_health||healthy|')
        self.assertEqual(message['To'], 'notify.failure@mailrise.xyz')
        self.assertEqual(message['From'], 'munin@local.theama.co')
        self.assertIn('ntpviz_health', message['Subject'])
        self.assertFalse(list(message.iter_attachments()))
        with self.assertRaises(ValueError):
            mail.message(b'CRITICAL|j2-svntp1|ntpviz_health||healthy|')
        with self.assertRaises(ValueError):
            mail.message(b'CRITICAL|J1-SVMF|unselected||healthy|')

    def test_contact_set_restores_after_partial_publication(self):
        scripts = Path(__file__).resolve().parents[1] / 'scripts'
        def load(path, name):
            spec = importlib.util.spec_from_file_location(name, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
        coordinator = load(scripts/'publish_ntpviz_contacts.py', 'contact_publication')
        publication = load(scripts.parents[2]/'homelab-ntp/ntpsec/ntpviz/publication.py', 'file_publication')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            expected = {}
            inputs = {}
            for name, target, mode in coordinator.FILES:
                path = root/target.lstrip('/')
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'before')
                path.chmod(mode)
                expected[name] = publication.digest(b'before')
                inputs[name] = b'candidate'
            def reject():
                raise ValueError('post-publication rejection')
            with self.assertRaisesRegex(ValueError, 'post-publication rejection'):
                coordinator.publish_set(publication, root, root/'failed', inputs, expected, reject)
            for _, target, _ in coordinator.FILES:
                self.assertEqual((root/target.lstrip('/')).read_bytes(), b'before')
            coordinator.publish_set(publication, root, root/'accepted', inputs, expected, lambda: None)
            coordinator.restore_set(publication, root, root/'accepted')
            coordinator.restore_set(publication, root, root/'accepted')
            for _, target, _ in coordinator.FILES:
                self.assertEqual((root/target.lstrip('/')).read_bytes(), b'before')

    def test_inflight_then_deadline(self):
        value = self.sample()
        del value['finished_epoch']
        value.update(success=False, cleanup_ok=False, previous_healthy=True, previous_cleanup_ok=True)
        self.assertEqual(plugin.evaluate(value, 1000, 'enabled', 'active', 'activating', 'success')['healthy'], 1)
        self.assertEqual(plugin.evaluate(value, 1301, 'enabled', 'active', 'activating', 'success')['healthy'], 0)


if __name__ == '__main__':
    unittest.main()
