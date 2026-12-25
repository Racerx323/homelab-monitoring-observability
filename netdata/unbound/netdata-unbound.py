"""Only the fixed go.d non-resetting request can trigger a local read."""
import subprocess
import sys


def serve(reader, writer):
    if reader.readline(32) != b"UBCT1 stats_noreset\n":
        return
    result = subprocess.run(
        ["/usr/sbin/unbound-control", "-s", "/run/unbound.ctl", "stats_noreset"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, timeout=2, check=True,
    )
    writer.write(result.stdout)


if __name__ == "__main__":
    serve(sys.stdin.buffer, sys.stdout.buffer)
