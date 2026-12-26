import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rotate_parent import PEERS, complete, exchange


class Rotation(unittest.TestCase):
    def test_exchange(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            live = root / 'ssl'
            protected = root / 'private'
            protected.mkdir(mode=0o700)
            staged = protected / 'pair'
            for directory, value in [(live, 'previous'), (staged, 'replacement')]:
                directory.mkdir(mode=0o750)
                for name in ('parent.pem', 'parent.key'):
                    (directory / name).write_text(value)
            with self.assertRaises(OSError):
                exchange(live, protected / 'absent')
            self.assertEqual([f.read_text() for f in live.iterdir()], ['previous'] * 2)
            exchange(live, staged)
            self.assertEqual([f.read_text() for f in live.iterdir()], ['replacement'] * 2)
            self.assertEqual([f.read_text() for f in staged.iterdir()], ['previous'] * 2)
            self.assertEqual(protected.stat().st_mode & 0o777, 0o700)

    def test_four_distinct_streams(self):
        peers = sorted(PEERS)
        self.assertTrue(complete(peers))
        self.assertFalse(complete(peers[:-1]))
        self.assertFalse(complete(peers[:-1] + peers[:1]))
        self.assertFalse(complete(peers + ['unexpected']))
