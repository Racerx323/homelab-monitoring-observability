# Netdata deployment plan

## Ownership and purpose

Netdata adds second-by-second host metrics, application checks, health
evaluation and anomaly detection alongside Munin and Uptime Kuma. Existing
service monitors, alert routes, DNS, HA and timekeeping retain their owners.
The [transition plan](../../changes/2026-12-14-netdata/PLAN.md) defines rollout
acceptance. Use [operations](OPERATIONS.md) for repeatable steps.

The [inventory](../../../homelab-server-configs/inventory/README.md#netdata-selection)
selects a native profile per supported foundation-managed Linux server.
The [fleet settings](../manifests/fleet.yaml) identify the pilot and listener ports.
Only the explicitly selected host enters an operation. No subnet discovery,
automatic enrollment, unmanaged appliances or Windows deployment is included.

## Topology and trust

| From | To | Contract |
| --- | --- | --- |
| Administrator | [Netdata dashboard](https://netdata.local.theama.co) | Caddy HTTPS on 443, client allowlist and Netdata Cloud sign-in |
| Both Caddy nodes | svmf.local.theama.co TCP 19998 | Verified upstream HTTPS, dashboard only |
| Enrolled Child | svmf.local.theama.co TCP 19999 | TLS streaming with a unique UUID and exact source addresses |
| Parent | Netdata Cloud TCP 443 | Outbound encrypted control and queries, one Space claim |
| Child browser listener | Local loopback only | No remote dashboard or direct Cloud claim |

The browser name uses the [Caddy proxy VIPs](../../../homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md)
10.1.0.56 and fd36:5aa8:6971:1::56. Preserve the proxy PTRs. Caddy terminates
browser TLS and verifies the Parent against svmf.local.theama.co.
Both names use the existing Sectigo `*.local.theama.co` wildcard.
The Parent uses the matching key and full chain on both ports through
the same protected handoff as Apache and Webmin. The operator renews the
wildcard manually and provides the approved files for svmf.
Caddy keeps its immutable TLS release process. Children receive public CA
trust only. Treat exposure of the Parent key as a shared wildcard incident
and coordinate key replacement across all consumers.
Restrict the backend to the actual source addresses of both proxy nodes.
Keep the browser origin stable across redirects and Cloud login. The proxy
pair provides ingress redundancy. Storage and collection still have one Parent.
Child streams bypass Caddy.

The Parent is inventory key svmf, hostname J1-SVMF. The intended Raspberry Pi 5
has 16 GiB RAM, PoE and a 2 TB NVMe drive. Its eth0 addresses on VLAN 1 are
10.1.3.83/22 and fd36:5aa8:6971:1::83/64. Verify the Bookworm ARM64 OS and
addresses before binding. The management and streaming sockets have distinct
[listener permissions](https://github.com/netdata/netdata/blob/master/src/web/server/README.md).
Use only approved individual IPv4 and ULA addresses within 10.1.0.0/22 and
fd36:5aa8:6971:1::/64. The network owner controls any firewall changes.

The [paid Homelab plan](https://www.netdata.cloud/homelab/) supplies fleet
access. The Parent stores metrics and registers connected Children through
[centralization](https://github.com/netdata/netdata/blob/master/docs/deployment-guides/deployment-with-centralization-points.md).
Check the Room explicitly. Cloud provides identity and unified access.
It is neither a second streaming receiver nor a database backup.
[Bearer protection](https://github.com/netdata/netdata/blob/master/docs/netdata-agent/securing-netdata-agents.md)
requires a claimed Parent. The [bootstrap procedure](OPERATIONS.md#activate-the-installed-parent)
uses a temporary IPv4 loopback listener with client access denied and
no streaming socket. Release the reviewed LAN bindings only after the
Cloud identity, removal of bootstrap credentials and isolation checks
pass. Reassess on listener, package or systemd changes. See the
[2.13.0 listener contract](https://github.com/netdata/netdata/blob/v2.13.0/src/web/server/README.md).
An unavailable Cloud identity service can interrupt browser access even when
local collection continues. Never fall back to anonymous LAN access.

## Profiles and storage

| Profile | Data at one-second collection | Evaluation |
| --- | --- | --- |
| Parent | NVMe dbengine | Local and streamed health and ML |
| Child | RAM, one hour requested | Parent |
| Constrained Child | RAM, five minutes requested | Parent |

The Parent's tier targets are 14 days at one second within 60 GB, 90 days
at one minute within 25 GB and one year at one hour within 15 GB. Measure
[effective retention](https://github.com/netdata/netdata/blob/master/docs/observability-centralization-points/best-practices.md)
and free space. Time or space can expire first. Leave headroom for database
overhead, co-resident services and their backups. Child RAM history is lost
on restart. A single Parent outage longer than retained Child history leaves
a gap. No HA or durable log archive is implied.

Use standard Children on j2-svpi4mf and the DNS pair. Start the NTP hosts
and the 1 GiB j2-svpi3bmf with constrained history. Measure actual resource
use before accepting any profile. Review new hardware, OS releases and
storage limits before selecting a future host. Record exclusions with evidence.

## Collection and privacy

Every Parent and Child requires a [node integration review](OPERATIONS.md#node-integration-review)
before installation, replacement or expansion. Identify every hardware and
software integration supported by the selected Agent build. Reconcile
existing nodes and repeat after device, workload or collector changes.
Account for automatic collection, explicit configuration, unsupported
components and approved exclusions. Preserve the restrictions below.

Every node running Unbound must provide per-instance resolver statistics
to Netdata. Require fresh query and cache counters locally and on the
Parent. DNS reachability, Pi-hole metrics and Munin alone cannot verify
Unbound coverage. Missing access or data leaves that requirement open.

The fleet does not ingest StatsD. Disable the [independent StatsD
collector](https://github.com/netdata/netdata/blob/v2.13.0/src/collectors/statsd.plugin/statsd.c#L2674)
in every profile to keep TCP and UDP 8125 closed. Web listener settings
alone cannot enforce this. Review any future StatsD consumer explicitly.

Collect CPU, memory, disks, network, process and supported thermal metrics.
Validate service and cgroup visibility against native observations.
Pilot acceptance covers Nautobot HTTPS availability, CPU and memory
for [five rootless Podman workloads](OPERATIONS.md#select-pilot-workloads)
and authorized journal access. PostgreSQL and Redis are included only
as workloads. Keep database connections and credentials private to
Nautobot. Native database collection is out of scope.
Follow the [Nautobot contract](../../../homelab-server-configs/Nautobot/docs/NAUTOBOT_DEPLOYMENT_PLAN.md#internal-metrics-runtime-requirement).
Preserve its existing logging and resource limits. Do not expose internal
metrics, database credentials or privileged runtime sockets.

The [journal plugin](https://github.com/netdata/netdata/blob/master/src/collectors/systemd-journal.plugin/README.md)
queries logs at their source through the Parent. A filter is not an access
boundary. Limit sensitive data to the operator and verify permission before
exposure. Keep journal retention local. Disable new outbound notifications
during qualification, including Cloud routes. Health computation remains on.

## Maintenance

Use stable signed native packages, controlled upgrades and per-host secrets.
The foundation phase owns package selection and installed-state checks.
Review repository signing, service startup, TLS, authentication, retention,
updater and collector behavior whenever the package build changes.
Publish no credentials, private host receipts or journal contents.
