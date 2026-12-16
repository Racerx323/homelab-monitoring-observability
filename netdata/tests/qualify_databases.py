"""Local W-049 fixture. Two isolated rootless services, private Unix sockets only."""
import argparse
from contextlib import ExitStack
import json
import os
import re
from pathlib import Path
import secrets
import socket
import stat
import subprocess as sp
import tempfile
import time


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def exercise(args, work, stack):
    out = args.evidence.resolve()
    plugin = args.plugin.resolve()
    emulator = args.emulator.resolve()
    log = stack.enter_context((out / 'fixture.log').open('xb'))
    pg, rd = 'pg', 'rd'
    containers = {}
    admin, initial, rotated = (secrets.token_hex(24) for _ in range(3))
    for name in (pg, rd):
        (work / name).mkdir()
    (work / pg / 'password').write_text(admin)
    (work / rd / 'acl').write_text(
        f'user default on >{admin} ~* &* +@all\n'
        f'user observer on >{initial} -@all +info +ping\n')

    def run(*cmd, data='', success=True):
        p = sp.run(cmd, input=data.encode(), stdout=sp.PIPE, stderr=log, timeout=45)
        if success:
            require(p.returncode == 0, 'command failed: ' + cmd[0] + ' ' + cmd[1])
        return p.stdout.decode().strip()

    sockets = {pg: work / pg / '.s.PGSQL.5432', rd: work / rd / 'redis.sock'}
    if args.identity:
        require(os.getuid() != 0 and run('podman', 'info', '--format', '{{.Host.Security.Rootless}}') == 'true',
                'rootless fixture required')
        for name, uid in ((pg, '999'), (rd, '998')):
            directory = str(work / name)
            stack.callback(run, 'podman', 'unshare', 'chown', '-R', '0:0', directory)
            run('podman', 'unshare', 'chown', '-R', uid + ':0', directory)
            run('podman', 'unshare', 'chmod', '2710', directory)

    def check_sockets():
        owners = {os.getuid()}
        for name, path in sockets.items():
            directory, node = path.parent.lstat(), path.lstat()
            print(name, 'directory', oct(stat.S_IMODE(directory.st_mode)), 'socket',
                  oct(stat.S_IMODE(node.st_mode)), 'distinct', node.st_uid not in owners, flush=True)
            require(stat.S_ISSOCK(node.st_mode) and node.st_uid == directory.st_uid
                    and node.st_uid not in owners and node.st_gid == directory.st_gid == os.getgid()
                    and stat.S_IMODE(directory.st_mode) == 0o2710
                    and stat.S_IMODE(node.st_mode) == 0o770, 'socket ownership or mode')
            owners.add(node.st_uid)
            secret = path.parent / ('password' if name == pg else 'acl')
            require(os.access(path, os.W_OK) and not os.access(secret, os.R_OK)
                    and not os.access(path.parent, os.W_OK), 'unexpected agent access')
            try:
                (path.parent / 'denied').touch(exist_ok=False)
            except PermissionError:
                continue
            raise RuntimeError('directory writable')

    def remove(cid):
        sp.run(['podman', 'logs', '--tail', '20', cid], stdout=log, stderr=log, timeout=10)
        run('podman', 'rm', '-f', '-v', cid)
        require(sp.run(['podman', 'container', 'exists', cid]).returncode == 1, 'container remains')
        print('disposed', flush=True)

    def launch(name, image, *params):
        mapping = ['--userns=keep-id:uid=999,gid=999']
        if args.identity:
            mapping = [] if name == pg else [
                '--uidmap=0:0:998', '--uidmap=998:999:1', '--uidmap=999:998:1', '--uidmap=1000:1000:64536']
        cid = run('podman', 'run', '--pull=never', '--network=none', '--timeout=600',
                  *mapping, '--user=999:999', '--cap-drop=all',
                  '--security-opt=no-new-privileges', '--memory=512m', '--pids-limit=128',
                  '-d', '-v', str(work / name) + ':/fixture:rw', *params[:params.index('--')],
                  image, *params[params.index('--') + 1:])
        containers[name] = cid
        stack.callback(remove, cid)
        print(name, 'started', flush=True)

    launch(pg, args.postgres, '-e', 'POSTGRES_PASSWORD_FILE=/fixture/password',
           '-e', 'POSTGRES_INITDB_ARGS=--auth=scram-sha-256',
           '-e', 'PGDATA=/tmp/pgdata', '--', 'postgres', '-c', 'listen_addresses=',
           '-c', 'unix_socket_directories=/var/run/postgresql,/fixture', '-c', 'unix_socket_permissions=0770', '-c', 'log_connections=on')
    launch(rd, args.redis, '--', 'redis-server', '--port', '0', '--unixsocket', '/fixture/redis.sock',
           '--unixsocketperm', '770', '--aclfile', '/fixture/acl', '--save', '', '--appendonly', 'no')
    for _ in range(45):
        require(all(run('podman', 'inspect', '--format', '{{.State.Running}}', cid) == 'true'
                    for cid in containers.values()), 'database exited')
        if ((work / pg / '.s.PGSQL.5432').exists() and (work / rd / 'redis.sock').exists()
                and run('podman', 'exec', containers[pg], 'cat', '/proc/1/comm') == 'postgres'):
            break
        time.sleep(1)
    else:
        for cid in containers.values():
            sp.run(['podman', 'logs', '--tail', '15', cid], stdout=log, stderr=log, timeout=10)
        raise RuntimeError('socket readiness')

    if args.identity:
        check_sockets()

    def sql(query, pw=admin, db='nautobot', success=True):
        return run('podman', 'exec', '-i', containers[pg], 'sh', '-c',
                   'read -r PGPASSWORD; export PGPASSWORD; exec psql -XqAtw -v ON_ERROR_STOP=1 '
                   '-h /var/run/postgresql -U "$1" -d "$2"', 'sh', 'postgres' if pw == admin else 'observer', db,
                   data=pw + '\n' + query + '\n', success=success)

    def redis(query, pw=admin):
        return run('podman', 'exec', '-i', containers[rd], 'redis-cli', '--raw', '-s', '/fixture/redis.sock',
                   data=f"AUTH {'default' if pw == admin else 'observer'} {pw}\n{query}\n")

    require(sql('SHOW server_version_num;', db='postgres') == '170011', 'PostgreSQL version')
    require(sql("SELECT bool_and(auth_method='scram-sha-256') FROM pg_hba_file_rules WHERE type='local';",
                db='postgres') == 't', 'local authentication')
    require('redis_version:7.4.11' in redis('INFO server'), 'Redis version')
    sql('CREATE DATABASE nautobot;', db='postgres')
    sql(f"""CREATE ROLE observer LOGIN PASSWORD '{initial}';
        REVOKE CONNECT, TEMPORARY ON DATABASE nautobot FROM PUBLIC;
        REVOKE CONNECT ON DATABASE postgres, template1 FROM PUBLIC;
        GRANT CONNECT ON DATABASE nautobot TO observer;
        ALTER ROLE observer SET log_statement='all';
        CREATE TABLE sample(id int PRIMARY KEY);
        INSERT INTO sample VALUES (1); ANALYZE sample;""")
    require(redis('SET private value').endswith('OK'), 'Redis setup')
    print('versions and grants ready', flush=True)
    config = work / 'config'
    config.mkdir()
    cfg = config / 'go.d'
    cfg.mkdir()
    (config / 'go.d.conf').write_text('default_run: no\nmodules:\n  postgres: yes\n  redis: yes\n')

    def compare_memory():
        def latest(chart, dim):
            data = (work / 'metrics').read_text()
            blocks = re.findall(r"BEGIN 'redis_pilot\." + chart + r"'[^\n]*\n(.*?)END", data, re.S)
            return [int(re.search("SET '" + dim + "' = ([0-9]+)", b)[1]) for b in blocks]

        def settled(count):
            start = len(latest('clients', 'connected'))
            for _ in range(30):
                time.sleep(.3)
                rows = latest('clients', 'connected')
                memory = latest('memory', 'used')
                if len(rows) >= start + 2 and rows[-2:] == [count, count] and len(memory) == len(rows):
                    return memory[-1]
            raise RuntimeError('Redis client count did not settle')

        before = settled(1)
        with socket.socket(socket.AF_UNIX) as client:
            client.settimeout(4)
            client.connect(str(sockets[rd]))
            with client.makefile('rb') as stream:
                client.sendall(f'AUTH observer {initial}\r\n'.encode())
                require(stream.readline() == b'+OK\r\n', 'reference login')
                held = settled(2)
                client.sendall(b'INFO all\r\n')
                size = int(stream.readline()[1:])
                require(0 < size < 1024 * 1024, 'INFO size')
                fields = dict(line.split(':', 1) for line in stream.read(size).decode().splitlines()
                              if ':' in line and not line.startswith('#'))
                native = int(fields['used_memory'])
                require(fields['connected_clients'] == '2', 'reference connection count')
                require(stream.read(2) == b'\r\n', 'INFO terminator')
                for request in (b'INFO clients memory stats', b'INFO all', b'INFO clients memory stats', b'INFO all'):
                    client.sendall(request + b'\r\n')
                    length = int(stream.readline()[1:])
                    require(0 < length < 1024 * 1024, 'INFO size')
                    info = dict(line.split(':', 1) for line in stream.read(length).decode().splitlines()
                                if ':' in line and not line.startswith('#'))
                    require(stream.read(2) == b'\r\n' and info['connected_clients'] == '2', 'reference clients')
                    print(request.decode(), info['used_memory'], info['used_memory_dataset'],
                          info['used_memory_overhead'], info['mem_clients_normal'], flush=True)
                held_after = settled(2)
        after = settled(1)
        print('Redis bytes before, held, native, held again, after', before, held, native, held_after, after,
              'client memory', fields.get('mem_clients_normal'), flush=True)
        require(min(held, held_after, native) > max(before, after), 'memory change not reproduced')

    def trial(name, password, duration):
        canary = 'w049_private_statement'
        client = None
        (config / 'passfile').write_text(f'*:*:nautobot:observer:{password}\n')
        for module, option in (
            ('postgres', f'dsn: "host={work}/pg dbname=nautobot user=observer passfile={config}/passfile sslmode=disable"'),
            ('redis', f'address: "unix://observer:{password}@{work}/rd/redis.sock"')):
            (cfg / (module + '.conf')).write_text(
                f'jobs:\n  - name: pilot\n    update_every: 2\n    {option}\n'
                '    functions:\n      top_queries:\n        disabled: true\n')
        with (work / 'metrics').open('wb') as metrics, (work / 'errors').open('wb') as errors:
            cmd = [emulator, plugin, '-d', '-c', config]
            if args.identity:
                run('podman', 'unshare', 'chown', '-R', '1001:0', str(config))
                stack.callback(run, 'podman', 'unshare', 'chown', '-R', '0:0', str(config))
                cmd = ['podman', 'run', '--rm', '-i', '--pull=never', '--network=none', '--timeout=120',
                       '--read-only', '--cap-drop=all', '--security-opt=no-new-privileges',
                       '--user=1001:0', '--entrypoint=/bin/sh', '--pids-limit=128', '--memory=512m',
                       '-v', f'{emulator}:/qemu:ro', '-v', f'{plugin}:/go.d.plugin:ro']
                for path in (config, work / pg, work / rd):
                    cmd.extend(['-v', f'{path}:{path}:ro'])
                cmd.extend([args.redis, '-ec',
                            'test "$(id -u)" = 1001; test ! -S /run/podman/podman.sock; '
                            'test ! -w "$1/pg"; test ! -w "$1/rd"; '
                            'test ! -r "$1/pg/password"; test ! -r "$1/rd/acl"; '
                            'exec /qemu /go.d.plugin -d -c "$1/config"', 'sh', str(work)])
            proc = sp.Popen(cmd,
                            cwd=work, stdin=sp.PIPE, stdout=metrics, stderr=errors)
            try:
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    output = (work / 'metrics').read_bytes()
                    if all(f'go.d:collector:{m}:pilot create'.encode() in output for m in ('redis', 'postgres')):
                        break
                    time.sleep(.25)
                else:
                    raise RuntimeError('jobs not registered')
                for module in ('postgres', 'redis'):
                    proc.stdin.write(f'FUNCTION {module} 10 "config go.d:collector:{module}:pilot enable" 0x0000 "local"\n'.encode())
                proc.stdin.flush()
                started = time.monotonic()
                i = -1
                while time.monotonic() - started < duration:
                    i += 1
                    time.sleep(1)
                    if proc.poll() is not None:
                        break
                    if i == 12 and args.identity and name == 'first':
                        compare_memory()
                    if i == 2:
                        client = sp.Popen(['podman', 'exec', '-i', containers[pg], 'sh', '-c',
                                           'read -r PGPASSWORD; export PGPASSWORD; exec psql -XqAtw '
                                           '-h /var/run/postgresql -U postgres -d nautobot'],
                                          stdin=sp.PIPE, stdout=sp.DEVNULL, stderr=log)
                        client.stdin.write((admin + "\nSELECT pg_sleep(8) /* " + canary + " */;\n").encode())
                        client.stdin.close()
                    if i == 4:
                        require(sql("SELECT count(*) FROM pg_stat_activity WHERE pid <> pg_backend_pid() "
                                    "AND state='active' AND query LIKE '%w049_private_statement%';") == '1',
                                'missing active canary')
                        for key, func in [('rq', 'postgres:running-queries'), ('pq', 'postgres:top-queries'),
                                          ('rs', 'redis:top-queries')]:
                            proc.stdin.write(f'FUNCTION {key} 10 "{func} job:pilot" 0x0013 "fixture"\n'.encode())
                        proc.stdin.flush()
                    if i in (5, 10, 15, 100, 200):
                        sql('BEGIN; SELECT 1; COMMIT; BEGIN; SELECT 1; ROLLBACK;')
                        redis('PING')
                        before = (work / 'metrics').stat().st_size
                        ref = sql("SELECT numbackends,xact_commit,xact_rollback FROM pg_stat_database WHERE datname='nautobot';")
                        info = redis('INFO clients memory stats')
                        print('reference', i, before, (work / 'metrics').stat().st_size, ref, [line for line in info.splitlines() if line.startswith(
                            ('connected_clients:', 'used_memory:', 'total_commands_processed:'))], flush=True)
            finally:
                if proc.poll() is None:
                    for module in ('postgres', 'redis'):
                        proc.stdin.write(f'FUNCTION stop{module} 10 "config go.d:collector:{module}:pilot disable" 0x0000 "local"\n'.encode())
                    proc.stdin.flush()
                    time.sleep(2)
                    proc.terminate()
                    try:
                        proc.wait(timeout=8)
                    except sp.TimeoutExpired:
                        proc.kill()
                        proc.wait()
                if client:
                    require(client.wait(timeout=15) == 0, 'canary client failed')
                print(name, 'exit', proc.returncode, flush=True)
                require(proc.returncode == 0, 'unclean plugin exit')
        if args.identity:
            run('podman', 'unshare', 'chown', '-R', '0:0', str(config))
        for file in ('metrics', 'errors'):
            data = (work / file).read_bytes()
            for secret in (admin, initial, rotated):
                require(secret.encode() not in data, 'credential exposed in plugin output')
            require(canary.encode() not in data, 'foreign SQL visible')
            (out / (name + '.' + file)).write_bytes(data)
        metrics = (work / 'metrics').read_text()
        for c, dim in [('redis_pilot.memory', 'used'), ('redis_pilot.clients', 'connected'),
                       ('redis_pilot.commands', 'processed'), ('postgres_pilot.db_nautobot_connections', 'connections'),
                       ('postgres_pilot.db_nautobot_transactions_rate', 'committed'),
                       ('postgres_pilot.db_nautobot_transactions_rate', 'rollback')]:
            blocks = re.findall(r"BEGIN '" + re.escape(c) + r"'[^\n]*\n(.*?)END", metrics, re.S)
            readings = [int(v) for b in blocks for v in re.findall("SET '" + dim + "' = ([0-9]+)", b)]
            print(name, dim, len(readings), min(readings, default=None), max(readings, default=None), flush=True)
            require(len(readings) >= 3, 'missing ' + dim)
            if dim in ('processed', 'committed', 'rollback'):
                require(readings[-1] > readings[0], 'counter did not advance ' + dim)
        for token, status in [('pq', 503), ('rs', 503), ('rq', 200), ('stopredis', 200), ('stoppostgres', 200)]:
            match = re.search(rf'FUNCTION_RESULT_BEGIN {token} {status} [^\n]+\n(.*?)\nFUNCTION_RESULT_END',
                              metrics, re.S)
            require(match, 'function status: ' + token)
            if token in ('pq', 'rs'):
                require('disabled in configuration' in json.loads(match[1])['errorMessage'], 'function not disabled')
        print('function restrictions and shutdown verified', flush=True)
        return metrics

    def verify_access(pw):
        require(sql("SELECT has_table_privilege('sample','SELECT') OR has_table_privilege('sample','INSERT') "
                    "OR pg_has_role(current_user,'pg_monitor','MEMBER') OR has_schema_privilege('public','CREATE') "
                    "OR has_database_privilege('nautobot','TEMP');", pw) == 'f', 'PostgreSQL excess grants')
        require(sql('SELECT 1;', pw) == '1', 'PostgreSQL login')
        require(sql("SELECT count(*) FROM pg_stat_activity WHERE usename='postgres' AND query <> '<insufficient privilege>';", pw) == '0',
                'unexpected SQL visibility')
        for command in ('GET private', 'SET private altered', 'SLOWLOG GET 1', 'CONFIG GET maxmemory', 'PUBLISH channel data'):
            require('NOPERM' in redis(command, pw), 'Redis excess permission')
        require(redis('PING', pw).endswith('PONG'), 'Redis ping')
        print('access restrictions passed', flush=True)

    verify_access(initial)
    first = trial('first', initial, 40 if args.identity else 318)
    for prefix in ('postgres_', 'redis_'):
        require(prefix in first, 'missing charts ' + prefix)
    logs = sp.run(['podman', 'logs', containers[pg]], capture_output=True, timeout=15, check=True)
    for term in (b'pg_stat_replication', b'pg_stat_user_indexes', b'pg_stats', b'tbloat', b'pg_stat_database'):
        count = logs.stderr.count(term) + logs.stdout.count(term)
        print('observed SQL', term.decode(), count, flush=True)
        require(count >= (2 if term == b'tbloat' and not args.identity else 1), 'query not exercised')
    if args.identity:
        require(redis('SAVE').endswith('OK'), 'Redis fixture persistence')
        run('podman', 'stop', '--time', '10', *containers.values())
        require(all(not os.path.lexists(p) for p in sockets.values()), 'stale socket after stop')
        run('podman', 'start', *containers.values())
        for _ in range(20):
            if all(p.exists() for p in sockets.values()):
                break
            time.sleep(.5)
        check_sockets()
        verify_access(initial)
        require(redis('GET private').endswith('value'), 'restart state')
        print('service restart and socket recreation passed', flush=True)
    sql(f"ALTER ROLE observer PASSWORD '{rotated}';")
    require(redis(f'ACL SETUSER observer resetpass >{rotated}').endswith('OK'), 'Redis rotation')
    require(not sql('SELECT 1;', initial, success=False) and 'WRONGPASS' in redis('PING', initial), 'old login')
    verify_access(rotated)
    second = trial('rotated', rotated, 19)
    require('postgres_' in second and 'redis_' in second, 'rotated delivery')
    sql("REVOKE CONNECT ON DATABASE nautobot FROM observer; DROP ROLE observer;")
    require(redis('ACL DELUSER observer').endswith('1'), 'Redis revoke')
    require(not sql('SELECT 1;', rotated, success=False) and 'WRONGPASS' in redis('PING', rotated), 'revocation')
    require(sql('SELECT count(*) FROM sample;') == '1' and redis('GET private').endswith('value'), 'application')
    print('rotation, revocation and application readback passed', flush=True)


if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('evidence', 'plugin', 'emulator'):
        parser.add_argument('--' + key, type=Path, required=True)
    for key in ('postgres', 'redis'):
        parser.add_argument('--' + key, required=True)
    parser.add_argument('--identity', action='store_true', help='test cross-UID sockets and Redis memory')
    args = parser.parse_args()
    args.evidence.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(prefix='w049-', dir='/tmp') as scratch, ExitStack() as stack:
        exercise(args, Path(scratch), stack)
