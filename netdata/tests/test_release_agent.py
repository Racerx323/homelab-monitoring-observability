import os
from pathlib import Path
import socket
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bind_release_agent import bind


class Agent(unittest.TestCase):
    def test_binding(self):
        with tempfile.TemporaryDirectory() as folder, socket.socket(socket.AF_UNIX) as agent:
            root = Path(folder)
            source = root/'agent'
            pin = root/'identity.pub'
            link = root/'netdata-release-agent'
            agent.bind(str(source))
            source.chmod(0o600)
            with patch.dict(os.environ, SSH_AUTH_SOCK=str(source)), patch(
                    'subprocess.check_output', return_value=b'ssh-ed25519 fake comment') as read:
                bind(pin, root, True)
                self.assertTrue(link.samefile(source))
                bind(pin, root)
                read.return_value = b'ssh-ed25519 other'
                with self.assertRaises(PermissionError):
                    bind(pin, root)
                self.assertEqual(pin.read_bytes(), b'ssh-ed25519 fake\n')
