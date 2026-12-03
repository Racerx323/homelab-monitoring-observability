"""Require the frozen transport to contain the exact current owner modules."""
import ast
import base64
from pathlib import Path
import unittest


class StreamedProbe(unittest.TestCase):
    def test_embedded_owner_identity(self):
        root = Path(__file__).resolve().parents[1] / 'scripts'
        tree = ast.parse((root / 'probe_j2_foundation.py').read_text())
        loop = next(node for node in tree.body if isinstance(node, ast.For))
        modules = ast.literal_eval(loop.iter.func.value)
        self.assertEqual(set(modules), {'probe_generic.py', 'qualify_generic.py'})
        for name, raw in modules.items():
            self.assertEqual(base64.b64decode(raw), (root / name).read_bytes())


if __name__ == '__main__':
    unittest.main()
