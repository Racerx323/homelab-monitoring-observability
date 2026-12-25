"""Kuma-only webhook. Run inside the private Kuma network namespace."""
import base64
from contextlib import closing
from http.client import HTTPSConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import stat


def private_credential(st, directory):
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        return False
    mode = stat.S_IMODE(st.st_mode)
    if mode == 0o400 and st.st_uid == os.geteuid():
        return True
    # systemd grants the dynamic user a read ACL on a root-owned copy.
    return (directory == Path('/run/credentials/kuma-alerts.service')
            and mode == 0o440 and st.st_uid == st.st_gid == 0)


def authorization():
    directory = Path(os.environ['CREDENTIALS_DIRECTORY'])
    if not directory.is_absolute():
        raise PermissionError('invalid credential directory')
    with os.fdopen(os.open(directory/'kuma-alerts', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
        st = os.fstat(f.fileno())
        if not private_credential(st, directory):
            raise PermissionError('unsafe credential')
        password = f.read(74).removesuffix(b'\n')
    if not re.fullmatch(rb'[!-~]{24,72}', password):
        raise ValueError('invalid credential')
    return 'Basic ' + base64.b64encode(b'kuma-alerts:' + password).decode('ascii')


def deliver(data):
    obj = json.loads(data)
    if (not isinstance(obj, dict) or set(obj) != {'body', 'type', 'format'}
            or obj['format'] != 'text' or obj['type'] not in ('failure', 'success')
            or not isinstance(obj['body'], str) or not obj['body'].strip()):
        raise ValueError('unexpected webhook')
    # Keep the existing dashboard contract and never copy arbitrary message
    # text (possibly multiline or sensitive) into a provider subject.
    obj['title'] = 'Uptime Kuma DOWN' if obj['type'] == 'failure' else 'Uptime Kuma UP'
    headers = {'Authorization': authorization(), 'Content-Type': 'application/json'}
    with closing(HTTPSConnection('apprise.local.theama.co', timeout=12)) as conn:
        conn.request('POST', '/notify/apprise', json.dumps(obj).encode(), headers)
        status = conn.getresponse().status
        return status if status in (200, 424) else 502


class Webhook(BaseHTTPRequestHandler):
    timeout = 5

    def log_message(self, *args):
        pass

    def do_POST(self):
        status = 400
        try:
            if (self.path == '/alert' and self.headers.get_all('Host') == ['127.0.0.1:9487']
                    and 'Transfer-Encoding' not in self.headers and 'Authorization' not in self.headers
                    and self.headers.get_content_type() == 'application/json'
                    and len(self.headers.get_all('Content-Length', [])) == 1):
                size = int(self.headers['Content-Length'])
                if 0 < size <= 16384:
                    data = self.rfile.read(size)
                    if len(data) == size:
                        status = deliver(data)
        except (ValueError, RecursionError):
            status = 400
        except Exception:
            status = 502
        self.send_response(status)
        self.end_headers()
        print('Kuma webhook result', status, flush=True)


if __name__ == '__main__':
    authorization()
    with HTTPServer(('127.0.0.1', 9487), Webhook) as server:
        server.serve_forever()
