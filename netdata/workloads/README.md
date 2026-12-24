# Local workload monitoring

Check the [deployment record](../../changes/2026-12-14-netdata/RESULT.md#first-workload-deployment) for accepted host coverage. The owner reads native state
and publishes numeric data. Only the reader runs as netdata.

| Host | Service drop-in | Expected coverage |
| --- | --- | --- |
| J1-SVMF | rootful.conf | API, sidecar and relay |
| j2-svpi3bmf | rootful.conf | Kuma |
| j2-svpi4mf | rootless.conf | Five Nautobot containers under the verified service UID |
| j1-svpihole0 and j1-svpihole00 | proxy.conf | Each private Caddy admin socket |

For new hosts reconcile the store owner and expected names in collect.py.
Do not combine stores in the same output directory. Check for additional
stores and workloads at enrollment. A missing name and an unavailable
resource counter have different meanings. Zero health flags may mean no
health check. Inventory counts attached pods and images in use.
CPU is microseconds per second. Memory and task counts are current gauges.
Caddy counters aggregate handler observations and can count a request
more than once. Mean duration uses positive response deltas across an
unchanged reload time. It cannot establish tail latency.

## Host qualification and recovery

1. Verify the service account, runtime directory, unified cgroup access,
   plugin directory and netdata reader group. Require Python 3 and either
   local Podman or curl with the existing private Caddy socket. Never
   expose the admin API or grant the reader socket access.
2. Stage root-owned collect.py under /usr/local/lib/netdata-fleet,
   the service and timer in /etc/systemd/system and exactly one drop-in
   as fleet-snapshot.service.d/owner.conf. Use a tmpfiles.d entry
   `d /run/netdata-workload 2750 OWNER netdata -` with OWNER replaced by
   the selected User. Confirm new snapshots inherit group netdata and
   mode 0640. Verify the reader can read and cannot write. Install
   fleet.plugin root-owned mode 0755 in the verified plugins.d path.
3. Under host approval verify one sample before enabling the 30-second
   timer. Confirm advancing local charts and matching Parent samples.
   Check missing names, unexpected inventory, counter availability,
   reload state and upstream totals. Withhold acceptance on stale data,
   abnormal service load or divergence. After 75 seconds without a valid
   sample the reader reports fresh=0 and stops emitting workload values.
4. On failure stop only the new timer and reader, restore prior matching
   files and verify existing streams and services. Preserve evidence.
   Never restart the workload to obtain a sample. Follow the
   [stream recovery procedure](../docs/OPERATIONS.md) separately.

### Installer checks

Review [install.py](install.py) with the collector, reader, units and
drop-ins. Bind node and boot at admission. Invoke with the lower-case
hostname, admitted boot ID and one action. The install action requires
absent targets and the approved Agent plugin directory. Verify checks
the exact files and runtime directory. After a unit change reload the
systemd manager under stage authority. On partial installation preserve
the observed files and reconcile them before any further action.

For removal first disable and stop the new timer, verify an idle service,
retire the reader under the approved recovery procedure and retain the
last snapshot outside its directory. The remove action requires verified
files and an empty runtime directory. Verify that the reader has exited
and unrelated Agent charts still advance. Never restart a Child to clear
a stale chart.

## Parent health

The Parent owns [fleet.conf](fleet.conf). Install it once in the Parent
health.d directory and reload health. [First install](parent_rules.py)
expects a clean directory and the original three healthy nodes. For a
replacement with other rules or more peers, reconcile the directory and
expected hosts before using it. Do not run it over an existing installation.
Verify missing and stale checks on every Podman host. After each proxy
joins verify upstream counts and reload success too. A stopped container
can still be present. A stopped reader may produce no fresh dimension.
Keep service and stream monitoring independent. These rules are silent.
