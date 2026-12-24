"""Unprivileged host-side check using Debian's authenticated local cache."""
import json
from pathlib import Path
import socket
import subprocess
import sys
import time

FAMILY = set(('netdata netdata-dashboard netdata-ip-intel-data netdata-user').split())
FAMILY.update('netdata-plugin-' + name for name in
              'apps chartsd debugfs dem go network-viewer nfacct otel perf pythond scripts slabinfo systemd-journal systemd-units'.split())


def probe(host, suite):
    import apt
    import apt_pkg
    if socket.gethostname().lower() != host or suite not in ('bookworm', 'trixie'):
        raise ValueError('identity')
    source = Path('/etc/apt/sources.list.d/netdata.sources').read_text()
    if source.strip() != f"""Types: deb
URIs: https://repository.netdata.cloud/repos/stable/debian/
Suites: {suite}/
Signed-By: /usr/share/keyrings/netdata-archive-keyring.gpg
Architectures: arm64""":
        raise ValueError('source')
    release = Path('/var/lib/apt/lists/repository.netdata.cloud_repos_stable_debian_' + suite + '_InRelease')
    if not 0 <= time.time() - release.stat().st_ctime < 8 * 86400:
        raise ValueError('index requires verification')
    cache = apt.Cache()
    holds = subprocess.check_output(['apt-mark', 'showhold'], text=True).splitlines()
    if {x for x in holds if x.startswith('netdata')} != FAMILY:
        raise ValueError('holds')
    versions = set()
    for name in FAMILY:
        package = cache[name]
        candidate = package.candidate
        if not package.is_installed or not candidate or not any(
                o.trusted and o.origin == 'Netdata' and o.site == 'repository.netdata.cloud'
                for o in candidate.origins):
            raise ValueError('missing stable candidate')
        if apt_pkg.version_compare(candidate.version, package.installed.version) < 0:
            raise ValueError('downgrade')
        versions.add((package.installed.version, candidate.version))
    if len(versions) != 1:
        raise ValueError('split version')
    return versions.pop()


if __name__ == '__main__':
    print(json.dumps(probe(*sys.argv[1:])))
