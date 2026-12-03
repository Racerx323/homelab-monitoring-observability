"""Selection tests; native package/service behavior remains target qualification."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('fleet', ROOT/'scripts/render_fleet_node.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
prepare_spec = importlib.util.spec_from_file_location('prepare', ROOT/'scripts/prepare_fleet_install.py')
prepare = importlib.util.module_from_spec(prepare_spec)
prepare_spec.loader.exec_module(prepare)


class Selection(unittest.TestCase):
    def test_manifest_paths_normalize_without_changing_reviewed_metadata(self):
        root = Path('/var/cache/reviewed')
        expected = {'package': 'munin-node', 'version': '1', 'architecture': 'all',
                    'filename': 'munin-node.deb', 'sha256': 'a' * 64}
        for filename in ('munin-node.deb', str(root / 'munin-node.deb')):
            row = dict(expected, filename=filename)
            self.assertEqual(prepare.canonical_packages([row], root), [expected])
            self.assertEqual(row['filename'], filename)

    def test_manifest_paths_cannot_escape_or_alias_the_archive_directory(self):
        root = Path('/var/cache/reviewed')
        for filename in ('/other/munin-node.deb', '../munin-node.deb',
                         '/var/cache/reviewed/../munin-node.deb', 'sub/munin-node.deb',
                         './munin-node.deb', '/var/cache/reviewed//munin-node.deb',
                         '', 'munin-node', None):
            with self.subTest(filename=filename), self.assertRaises(ValueError):
                prepare.canonical_packages([{'filename': filename}], root)

    def test_manifest_duplicate_basename_and_absolute_path_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            prepare.canonical_packages([{'filename': 'node.deb'},
                                        {'filename': '/var/cache/reviewed/node.deb'}],
                                       Path('/var/cache/reviewed'))

    def render(self, profile, stage):
        return m.render(profile, stage, 'second.example.test', ['192.0.2.50', '2001:db8::50'], ['192.0.2.83'])

    def test_foundation_then_integration_preserves_all_generic_selection(self):
        profile = json.loads((ROOT/'node/profiles/ntp/profile.json').read_text())
        first = self.render(profile, 'foundation')
        later = self.render(profile, 'ntp')
        self.assertEqual(len(first['links']), 29)
        self.assertEqual(first['custom_sources'], [])
        self.assertNotIn('user root', first['settings'])
        self.assertEqual(first['links']['if_err_eth0'], '/usr/share/munin/plugins/if_err_')
        self.assertEqual(first['links']['if_wlan0'], '/usr/share/munin/plugins/if_')
        self.assertEqual({n: later['links'][n] for n in first['links']}, first['links'])
        self.assertEqual(len(later['links']), 33)
        self.assertEqual(later['configuration'], first['configuration'])
        self.assertEqual(later['settings'].count('user root'), 2)

    def test_ambiguous_or_traversing_selection_is_rejected(self):
        for names in (['cpu', 'cpu'], ['../cpu']):
            with self.assertRaises(ValueError):
                self.render({'package_plugins': names, 'custom_plugins': [], 'root_plugins': []}, 'foundation')
        with self.assertRaises(ValueError):
            self.render({'package_plugins': ['cpu'], 'custom_plugins': [], 'root_plugins': ['cpu']}, 'foundation')


if __name__ == '__main__':
    unittest.main()
