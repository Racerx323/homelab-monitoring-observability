import grp
import os
from pathlib import Path
import pwd
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_parent_access import inspect, membership


class ParentAccess(unittest.TestCase):
    def test_identity(self):
        user = pwd.struct_passwd(('netdata', 'x', 901, 902, '', '/', '/bin/false'))
        group = grp.struct_group(('netdata', 'x', 902, []))
        membership(user, group, [user], [group])
        other = pwd.struct_passwd(('other', 'x', 903, 902, '', '/', '/bin/false'))
        with self.assertRaises(ValueError):
            membership(user, group, [user, other], [group])
        extra = grp.struct_group(('netdata', 'x', 902, ['other']))
        with self.assertRaises(ValueError):
            membership(user, extra, [user], [extra])

    def test_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / 'etc/netdata/ssl'
            directory.mkdir(parents=True)
            directory.chmod(0o755)

            def check(phase):
                inspect(root, phase, os.getuid(), os.getgid())

            check('initial')
            directory.chmod(0o750)
            check('ready')
            key = directory / 'parent.key'
            for name in (key, directory / 'parent.pem'):
                name.touch(mode=0o640)
                name.chmod(0o640)
            check('installed')
            with self.assertRaises(ValueError):
                check('ready')
            key.chmod(0o644)
            with self.assertRaises(ValueError):
                check('installed')
            key.chmod(0o640)
            os.link(key, root / 'alias')
            with self.assertRaises(ValueError):
                check('installed')
            (root / 'alias').unlink()
            entries = [(1, 6, -1), (2, 4, 65534), (4, 4, -1), (16, 4, -1), (32, 0, -1)]
            acl = struct.pack('<I', 2) + b''.join(struct.pack('<HHi', *x) for x in entries)
            os.setxattr(key, 'system.posix_acl_access', acl)
            with self.assertRaisesRegex(ValueError, 'ACL'):
                check('installed')
            key.unlink()
            key.symlink_to('parent.pem')
            with self.assertRaises(ValueError):
                check('installed')
            directory.rename(root / 'other')
            directory.symlink_to(root / 'other')
            with self.assertRaises(ValueError):
                check('ready')
