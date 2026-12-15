"""Validate the staged Parent chain and private key entirely in memory."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import ssl
import stat


def verify(directory, fingerprint):
    expected = fingerprint.replace(':', '').lower()
    if not re.fullmatch('[0-9a-f]{64}', expected):
        raise ValueError('expected approved SHA-256 leaf fingerprint')
    for path in (directory, directory / 'parent.key', directory / 'parent.pem',
                 directory / 'parent-ca.pem'):
        info = path.lstat()
        kind = stat.S_ISDIR if path == directory else stat.S_ISREG
        if not kind(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError('unsafe staging owner, type or permissions')
    for name in ('parent.pem', 'parent-ca.pem'):
        bundle = (directory / name).read_bytes()
        if not re.fullmatch(rb'(?:\s*-----BEGIN CERTIFICATE-----[A-Za-z0-9+/=\s]+-----END CERTIFICATE-----\s*)+', bundle):
            raise ValueError('only public certificates are allowed in bundles')
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.load_cert_chain(directory / 'parent.pem', directory / 'parent.key', password=b'')
    client = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    client.hostname_checks_common_name = False
    client.load_verify_locations(cafile=str(directory / 'parent-ca.pem'))
    # Exchange handshake bytes locally. Only the staged server file supplies intermediates.
    incoming, outgoing = ssl.MemoryBIO(), ssl.MemoryBIO()
    receiver, sender = ssl.MemoryBIO(), ssl.MemoryBIO()
    endpoints = [
        (client.wrap_bio(incoming, outgoing, server_hostname='svmf.local.theama.co'),
         outgoing, receiver),
        (server.wrap_bio(receiver, sender, server_side=True), sender, incoming),
    ]
    while True:
        complete = True
        for endpoint, source, target in endpoints:
            try:
                endpoint.do_handshake()
            except ssl.SSLWantReadError:
                complete = False
            if source.pending:
                target.write(source.read())
            elif not complete and not incoming.pending and not receiver.pending:
                raise ValueError('TLS handshake stalled')
        if complete:
            break
    if ('DNS', '*.local.theama.co') not in endpoints[0][0].getpeercert()['subjectAltName']:
        raise ValueError('expected the approved wildcard SAN')
    if hashlib.sha256(endpoints[0][0].getpeercert(binary_form=True)).hexdigest() != expected:
        raise ValueError('unexpected leaf certificate')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('fingerprint', help='approved public leaf SHA-256')
    args = parser.parse_args()
    try:
        verify(args.directory, args.fingerprint)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Parent TLS rejected: {exc}\n')
    print('Parent TLS passed for svmf.local.theama.co')
