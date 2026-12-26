# Netdata operations

Use the [design](NETDATA_DEPLOYMENT_PLAN.md) and [work ledger](../../changes/2026-12-14-netdata/WORK.md).
Run controller examples from homelab-monitoring-observability. A local render
does not authorize a connection. The Ansible files are importable phases
for a reviewed single-host operation. They do not grant approval or provide
autonomous rollback.

## Local preparation

Use adjacent server and monitoring checkouts with Python 3, PyYAML, Jinja2
and Ansible. Run the renderer tests and localhost checks before changing a host.

```bash
python3 -B -m unittest discover -s netdata/tests
wrapper=../homelab-server-configs/tests/repository/run-with-ansible-local-temp.sh
bash "$wrapper" ansible-playbook -i localhost, --syntax-check netdata/tests/syntax.yaml
bash "$wrapper" ansible-playbook -i localhost, netdata/tests/foundation.yaml
```

Select the host's explicit profile in server inventory. For a new server,
complete base commissioning first. For an existing server, inventory any
installed Agent, claim, updater, database, APT sources and user overrides.
Stop on unmanaged state until adoption or preservation is agreed.

For proxy work use [Keepalived preflight](../../../homelab-server-configs/Caddy/docs/OPERATIONS.md#keepalived-preflight)
before and after the change. Never invoke a live Keepalived parser.

### Node integration review

1. Before selecting packages, compare the server inventory and service
   manifests with a read-only inspection of the actual node. For a new
   build review declared components first and repeat on the commissioned
   OS. Include CPU, board, sensors, fans, power, storage controllers,
   drives, interfaces and accelerators. Inspect packages, running and
   scheduled services, listeners, containers under each owner, databases,
   embedded processes and planned workloads. Reconcile discrepancies.
2. For each item compare the [integration catalog](https://www.netdata.cloud/integrations/)
   with the exact Agent version, architecture, packaged plugins and
   discovery rules. Include kernel and device collectors. Account for
   multiple instances and overlapping exporters. A package or a listening
   port alone cannot prove coverage.
3. In the existing per-host change record capture the following fields
   for every item. Keep raw inventories and credentials private.

   | Item | Record |
   | --- | --- |
   | Host and component | Instance, observed or planned version, evidence date |
   | Integration | Collector, build support and matching documentation |
   | Disposition | Automatic, explicit job, approved exclusion, unsupported or unresolved |
   | Preparation | Package, endpoint, permissions, configuration owner, resource cost and recovery |
   | Proof | Expected chart and dimensions, native comparison, local and Parent sample times, result |
   | Gap | Owner, consequence, next check and trigger for reconsideration |

4. Resolve unknowns before approving the installation scope. Include
   explicit jobs and prerequisites in maintained profiles and replacement
   instructions. Respect exclusions such as Nautobot database credentials.
   Record an owner decision for exceptions. Keep missing required coverage
   open even when the Agent streams successfully.
5. After installation compare two advancing samples per instance against
   native counters over the same interval and verify matching node and
   instance labels on the Parent. Check collector errors, missing or
   duplicate jobs, resource cost and service health. Recheck after restart
   or replacement. Restore only changed collector settings and access on
   failure. Keep established service monitoring intact.

#### Unbound on any role

Check each resolver, including co-located DNS on proxy nodes. Inspect
effective control endpoints, daemon settings, socket ownership after
recreation, and access as the actual collector user. Compare the packaged
[Unbound collector](https://github.com/netdata/netdata/blob/master/src/go/plugin/go.d/collector/unbound/integrations/unbound.md)
with the installed build. Verify statistics semantics before enabling it.
Require non-resetting collection compatible with other readers. Compare
queries, cache hits and misses with local `unbound-control stats_noreset`.
An idle counter may stay constant while sample timestamps advance.

Control access can authorize administrative commands. Do not broaden
socket permissions, grant group membership or expose a network listener
to obtain metrics. Review a restricted statistics path with the DNS owner
if direct access is unsuitable. Qualify one standby first under separate
approval. Preserve DNS, HA and existing readers before proceeding.

#### Install and check the restricted Unbound job

1. On both DNS hosts verify the fixed local control socket, extended
   statistics, Python 3, systemd and unbound-control. As unbound, check
   stats_noreset. As netdata, confirm direct control access is denied.
   Stop for a different layout or an existing site job. For another
   role, add its reviewed profile before installation.
2. Include the [four files](../ansible/unbound.yaml) in the single-host
   review. The play installs them without activation. Keep the Agent
   masked during a new install. Verify ownership and hashes, reload
   systemd, verify both units and enable and start netdata-unbound.socket
   under the activation approval. The socket unit creates
   /run/netdata-unbound.sock as root:netdata 0660. The handler runs as
   unbound and only executes the fixed non-resetting read.
3. Verify access as netdata. Reject a resetting request at the adapter
   and match a permitted query to native statistics. Keep conf_path
   empty to prevent discovery overriding the reviewed address and
   cumulative_stats setting. Start the Child at normal enrollment or
   restart an enrolled Agent in its approved window.
4. Verify advancing queries and cache charts locally and on the Parent.
   Exclude the ten-second interval crossing each five-minute Munin reset from rate analysis. Recheck after reader changes. Check both
   DNS families, HA ownership, service continuity and existing streams.
   Repeat after the next socket recreation. Stop before the next host
   on drift, missing data or service impact.
5. For recovery disable and stop only the added socket, remove only
   matching added files, reload systemd and restore the previous Agent
   state under the approved recovery scope. Recheck all services.
   Preserve the resolver, its permissions and other collectors.

### Prepare access inputs

Create a private directory outside Git with mode 0700. Save access inputs as
owner-only JSON files with mode 0600. Never put tokens on a command line.
Use the following shape, replacing each placeholder with an approved value.

```json
{
  "admins": ["<Node A upstream source IP>", "<Node B upstream source IP>"],
  "peers": {
    "j2-svpi4mf": {
      "key": "<unique lowercase UUIDv4>",
      "sources": ["<observed Child IPv4>", "<observed Child ULA>"]
    }
  }
}
```

The renderer uses `admins` for the dashboard socket. Supply only the reviewed
source addresses that the two proxies use to reach svmf. Verify the route
from each node. Configure workstation access in Caddy. Never substitute the
frontend VIP or a workstation for a measured proxy address.

For initial Parent setup use an empty peers object. For later updates include
every existing authorized peer. Generate each UUID privately with uuidgen
in random mode. A Child receives only its own peers entry. Do not copy the
Parent access file to any Child. Set PRIVATE to the protected directory.
Each output directory must be new and named for its inventory key.

```bash
python3 -B netdata/render.py svmf "${PRIVATE:?}/parent.json" "$PRIVATE/svmf"
python3 -B netdata/render.py j2-svpi4mf "$PRIVATE/pilot.json" "$PRIVATE/j2-svpi4mf"
```

The operator renews the Sectigo wildcard manually and provides the approved
svmf files for Apache, Webmin and Netdata. Use that handoff for installation
and each renewal. Keep the key outside chat, Git, receipts and Child renders.
Do not extract it from an installed service or Caddy release. Bind reviewed inputs by digest in
private evidence. Check that only approved identities have netdata group
access after package setup. Check primary GIDs as well as explicit members,
effective ACLs and the destination path for symlinks or unexpected ownership.
Stop before transfer on any unexplained access. Install the pair as
root:netdata 0640 under /etc/netdata/ssl
with directory mode 0750. Supply only parent-ca.pem as Child TLS material.

### Verify the wildcard handoff

In a fresh owner-only svmf render, stage the operator-provided leaf followed by its
issuing intermediates in parent.pem. Keep the matching unencrypted service
key in parent.key. Supply independently trusted public roots in parent-ca.pem.
Leave intermediates out of the root bundle so a missing server chain fails.
Use mode 0700 for the directory and 0600 for these files. Reject symlinks.

Obtain the SHA-256 leaf fingerprint from the reviewed issuance record.
Set APPROVED_LEAF_SHA256 to that public digest, never to a value derived
solely from the candidate. Run from the monitoring repository.

```bash
python3 -B netdata/verify_parent_tls.py "${PRIVATE:?}/svmf" "${APPROVED_LEAF_SHA256:?}"
```

The [verifier](../verify_parent_tls.py) exercises the staged chain and key
in memory without opening a network listener. It checks wildcard coverage,
hostname, validity, issuer trust and the approved fingerprint. Stop on any
failure before transfer. Bind the exact checked files to the operation.
Pass the same public digest as netdata_leaf_sha256 to the configuration
phase, which repeats verification on the controller before Parent transfer.
Re-run for each renewal with the new approved fingerprint. Supply only the
verified public roots to Children. Never use the Parent staging directory
as a Child source.

Confirm the actual served chain and trust from both proxies and each Child
during authorized acceptance. Compare the served leaf to the approved digest
on both ports. Verify the browser path through Caddy separately.

### Attended rotation on the existing Parent

Use [the rotation controller](../parent_rotation.py) for the reviewed
four-Child topology. Keep the service active during `preview`. Verify
each Child CA, both proxy paths and the live receiver configuration.
Review the issuance, controller sources and preview record independently
before binding the operation. Use fresh private receipt directories.

Run `activate` once under the scoped Parent approval. The controller
stages a verified pair, stops only Netdata, exchanges complete directories
and starts the Parent. Keep the previous pair protected. Never restore
exposed material. On interruption or mismatch inspect the actual files,
boot, unit, Child connections and logs. Do not repeat activation.

The two-minute stream check can fail while Children are reconnecting.
Preserve the result and continue read-only observation. Once all four
return, use `verify` to check live identity from every Child and both
proxy paths. Compare boot IDs, service invocations, sockets and CA files
with admission. Verify Cloud samples, dashboard TLS, co-resident services
and expiry coverage independently. See [observed recovery](../../changes/2026-12-14-netdata/RESULT.md#december-25-parent-rotation).

## Admission and package review

1. Obtain scoped inspection authority. Verify known SSH keys, hostname, release,
   architecture, time, IPv4 and ULA source selection, ports and service state.
   Record the current boot ID at admission and stop on unexpected changes
   during the operation. Check disk, memory, swap, I/O and monitoring baselines.
2. Verify the [stable signing key](https://repository.netdata.cloud/netdatabot.gpg.key)
   against the [published DEB fingerprint](https://github.com/netdata/netdata/blob/master/packaging/installer/methods/packages.md)
   and [candidate manifest](../manifests/packages.yaml). Review any key change.
   Use a dearmored key at the path in netdata.sources and scoped Signed-By.
   Resolve the rendered source with isolated APT state first. Require successful
   authenticated index retrieval for the target release. Never disable checks.
3. Follow [foundation selection](../../../homelab-server-configs/foundation/README.md#netdata).
   Run prepare with the manifest version as a string. Simulate the exact roots
   with apt-get --simulate --no-download --no-remove install under LC_ALL=C
   using the target baseline and staged archive cache. Record ordered Inst,
   Conf and Remv lines as netdata_reviewed_delta. Review every dependency,
   size, version, removal, maintainer script, timer and required restart.
   Stop on removals or unrelated changes. Verify the complete archive closure
   against signed index hashes. Root hashes alone cannot verify dependencies.
4. Present the host, revisions, exact delta, resource thresholds, protected
   backups, observation window, stop conditions and recovery for approval.
   Keep raw data private. Record approval and consumption before mutation.

### Additional Child package selection

When stable advances past the reviewed manifest, check every Netdata
dependency against the selected Agent version. If APT mixes releases,
copy the existing preferences into a private preferences directory and
add the following stanza there, replacing VERSION with the reviewed
manifest version. Preserve all other effective preferences.

```text
Package: netdata netdata-*
Pin: version VERSION
Pin-Priority: 990
```

Use the same private Dir::Etc::preferencesparts for policy, simulation
and the reviewed installation. Never change the system default to
resolve a simulation. Compare the projected changes with the exact
offline run after verifying the full archive cache. An empty cache
cannot establish offline readiness. Stop on any difference. Check
for a newer required security release before using a retained version.
See the [December 24 host results](../../changes/2026-12-14-netdata/RESULT.md#remaining-child-package-review).

### Native comparison for the first Parent installation

Use a separately authorized inspection of svmf with temporary private
staging. The rehearsal on the workstation cannot supply the target receipt.
Keep the existing dpkg database, package preferences, enabled origins,
architectures and recommendation settings. Record the before-state and
verify the hostname, SSH key, boot continuity and filesystem space.

1. Use a new root-owned directory outside live APT configuration. Copy the
   active source parts and cached lists into private sourceparts and lists
   directories, retaining the main sources file and current preferences.
   Exclude locks and transient downloads. Add the reviewed Netdata source
   to the private parts, changing only Signed-By to the staged verified key.
   Populate its index from the authenticated controller lists for that URI
   and suite. Verify the InRelease signature and package index hashes again.
   Reject missing, stale or conflicting metadata. Do not refresh system
   lists or invoke update hooks during this comparison.
2. Stage the dedicated verified archive cache. Bind Dir::Etc::sourceparts,
   Dir::State::lists and Dir::Cache::archives to the private paths. Disable
   persistent pkgcache and srcpkgcache writes. Verify effective policy and
   all three candidates before running the simulation in the preceding
   section with the reviewed pinned roots. No installation, key transfer,
   mask, service action or persistent source edit belongs in this step.
3. Capture bounded stdout, stderr and exit status separately. Require zero
   status and review diagnostics before feeding the unfiltered C-locale
   stdout to the [comparison tool](../review_delta.py) on the controller.
   Set REVIEW_SHA256 from the reviewed change record and TRANSCRIPT to the
   private stdout file. Keep the ordered output private.

```bash
python3 -B netdata/review_delta.py changes/2026-12-14-netdata/parent-review.yaml \
  "${REVIEW_SHA256:?}" "${TRANSCRIPT:?}"
```

4. Bind the ordered result to the reviewed target baseline. A different
   origin, dependency, version, architecture or unexpected configuration
   action needs reconciliation. Verify staging cleanup and unchanged
   system state. At installation repeat the native simulation using the
   admitted sources and require the exact approved sequence.

### Parent key access

The [target check](../check_parent_access.py) runs before directory changes,
immediately before transfer and after installation. It checks local Linux
identity enumeration, the full destination ancestry, extended ACLs, links,
ownership and modes without reading key contents. The first installation
expects the empty 0755 root-owned ssl directory shipped by 2.13.0.
Reassess when packaging changes. Stop on a previous installation, incomplete
account enumeration, conflicting ACLs or any unapproved access. The check
does not authorize an upgrade or renewal over existing files.

### Bind the native receipt and recovery baseline

For svmf use the [binding record](../../changes/2026-12-14-netdata/parent-binding.yaml)
alongside the original Parent review. Obtain both digests from the approved
operation. Set netdata_binding and netdata_binding_sha256 to the controller
path and digest. Set netdata_native_receipts to the private W-027 directory
and keep the original comparison JSON in its parent. Verify the controller
code against both manifests before invoking it. Hold on any change.

After authorized admission capture an independent private inventory before
package changes. Preserve tabs and the trailing status space exactly.

```bash
/usr/bin/dpkg-query -W '-f=${Package}\t${Architecture}\t${Version}\t${db:Status-Abbrev}\n'
```

Capture successful stdout privately as netdata_before, bind its SHA-256
as netdata_before_sha256, and use a separate 0700 controller directory
for netdata_observation_dir. Verify recovery copies and explicit absences
for the files, permissions, holds, service masks and accounts in the
[recovery plan](../../changes/2026-12-14-netdata/PLAN.md#stop-and-recover).
The caller compares a fresh readback with this baseline and derives
netdata_reviewed_delta from the verified native transcript. Never override
it or use a historical boot ID. Preserve admission and cleanup evidence.
The package inventory cannot establish recovery of certificates or services.

## Install one host

Use svmf first, then j2-svpi4mf. Run from the reviewed Ansible caller with
gathered facts, the inventory key as inventory_hostname and privilege only
on the selected host. Use the repository's private Ansible temporary wrapper.
The network owner must keep inbound access closed until authentication works.

1. Back up source and keyring state, package versions, masks, holds, service
   configuration, Agent identity, database and credentials. Confirm recoverable
   copies and host-owner checks. Inspect netdata-updater.service before any
   package changes. The [selected build](../manifests/packages.yaml) sets
   RefuseManualStop=yes. If an update is active, hold the change until it
   completes and reconcile the package baseline. Stop the timer if present,
   recheck updater inactivity and persistently mask netdata-updater.timer
   and netdata-updater.service. Stop the Agent if running and persistently
   mask netdata.service. Check the packaged units again on version changes.
   Preserve pre-existing masks. Refuse an existing policy-rc.d or helper-owned
   Agent mask. Keep the policy path absent for the Parent caller. The
   [package window](../ansible/package-window.yaml) exclusively links the
   [foundation denial](../../../homelab-server-configs/foundation/templates/deny-package-starts)
   into place, checks persistent containment and sets NEEDRESTART_SUSPEND
   for APT only. Do not preinstall a second policy. Verify the package
   postinst and Debian helper whenever their versions change.
2. Install the reviewed keyring and source under /etc/apt/sources.list.d/netdata.sources
   within the approved change. Recheck signed indexes and archive hashes.
   Set netdata_component to this component's absolute controller directory,
   netdata_archives to the private target cache with a trailing slash and
   netdata_candidate to the matching private controller render. For the
   initial svmf installation import [bound-parent](../ansible/bound-parent.yaml)
   once with the admitted boot ID as netdata_admitted_boot, the absolute
   controller review path as netdata_review_path and the independently
   approved digest as netdata_review_sha256. Verify all listed working-tree
   files before import. Use a dedicated root-owned 0700 target archive
   directory with only the reviewed archives and optional APT lock and
   empty partial directory. Keep helper packages in separate evidence storage.
   Supply the approved native ordered simulation and TLS inputs. The caller
   handles installation and configuration while masked. Stop for a separate
   review on already-installed packages, version changes or another host.
   The Parent manifest covers only this new installation.
3. Compare the complete before and after package inventory. Verify the
   caller's package audit, installed versions and restored policy absence.
   Keep both updater units masked and hold only the reviewed Netdata package
   family with apt-mark hold. Check timers, cron and apt-mark showhold.
   Preserve OS security updates. Verify configuration ownership, modes and
   content before permitting a first start.
4. For svmf stop at the masked installation boundary. Use the separate
   [Parent activation procedure](#activate-the-installed-parent) after
   installation acceptance. Keep Children unclaimed.
5. For subsequent approved starts release only the owned Agent mask.
   Keep updater units masked and check service health and listeners.
6. Before starting a Child, add its UUID and sources on the Parent under the
   approved Parent change. Compare with the previous peer list, apply the
   complete stream.conf and verify prior streams after restart. Then start
   the Child. Confirm its identity appears once in the Parent and the intended
   Cloud Room. Assign indirect Children explicitly if needed.

## Onboard the dashboard before the pilot

### Prepare the route

Use [Caddy application onboarding](../../../homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md)
and the [proposed fragment](../proposals/20-netdata.caddy). Bind the owner
source `homelab-monitoring-observability/netdata/proposals/20-netdata.caddy`,
basename and reviewed digest in a new application operation. Verify both
selected releases, installed validator and receiver identities, previous
recovery revision, linked VIP ownership and unrelated routes. Check each
[frontend chain](../../../homelab-server-configs/Caddy/docs/OPERATIONS.md#certificates)
against the browser name. Keep the child release outside replication until
Node A passes. Never change the accepted manifest in advance.

Confirm both LAN CIDRs with the owner before release. Caddy checks the
connecting client and returns 403 outside those networks. Netdata owns
Cloud sign-in and role checks. Keep the browser Host and forwarded HTTPS
origin intact. Forward bearer credentials only to the verified Parent.
Never log session data. Recheck each proxy's IPv4 route and observed source
against the Parent ACL. Verify the system trust chain and SNI for
svmf.local.theama.co on 10.1.3.83 port 19998. Keep port 19999 out of Caddy.

The proposed active check uses the [signed-out contract](../probe_parent.py).
From each proxy confirm GET /api/v3/functions with the backend Host returns
412 and the expected denial text without credentials or redirect. Repeat
with the browser Host. Confirm Caddy reports healthy after provisioning
and reload. Check actual probe traffic, including startup bursts. Reassess
this dependency after Agent, authentication or Caddy changes. Unexpected
data access requires immediate containment even if health checks pass.

### Test before publishing DNS

Use the same name for URL, SNI and browser origin. For example, substitute
each node and proxy VIP in these workstation checks. Omit credentials.

```bash
name=netdata.local.theama.co
curl -4 --noproxy '*' --resolve "$name:443:10.1.0.53" -sS -o /dev/null -w '%{http_code}\n' "https://$name/api/v3/functions"
curl -6 --noproxy '*' --resolve "$name:443:[fd36:5aa8:6971:1::53]" -sS -o /dev/null -w '%{http_code}\n' "https://$name/api/v3/functions"
```

Test Node A (.53 and ::53), then replicate the identical child and parent
to Node B (.54 and ::54). Require the same revision and manifest. Test B
and both proxy VIPs (.56 and ::56). Verify certificate trust, denial body
and status on both protected paths. Reject an unapproved source and confirm
direct workstation connections to the Parent remain blocked. Check Pi-hole,
Kuma, Nautobot, default denial, health and VIP continuity at each transition.

Use isolated browser profiles with temporary name overrides for each
address. Verify signed-out metrics and journal denial, cancelled sign-in,
immediate permitted retry, return to the original HTTPS name, intended
Room and role, advancing charts, live updates and authorized journal
access. Test logout and fresh denial on fresh and idle connections.
Check a second client throughout. Compare Mailrise and Apprise API CPU
and memory samples with native counters over matching intervals. Record
only sanitized results. Remove overrides before normal-name tests.

### Publish and recover

After both proxies pass, follow the [DNS owner procedure](../../../homelab-dns/Unbound/docs/host-record-deployment.md).
The [two proposed lines](../proposals/netdata.local-data.conf) belong
inside the existing Unbound server clause. Confirm effective absence,
negative TTL and no conflicting aliases on both nodes. If already present,
reconcile before writing. Preserve both proxy PTRs. Start with the healthy
non-owner. Validate the full configuration, restart Unbound, verify it,
then fully restart Pi-hole DNS. Repeat on the peer only after checks pass.

Before, between, after and on recovery, query A and AAAA directly on each
Unbound loopback port 5335, both Pi-hole nodes and both DNS VIPs (.55 and
::55). Use both transport families where served. Expect each changed
resolver to return only the corresponding proxy VIP and untouched nodes
to retain baseline. Follow actual VIP ownership. Check proxy A/AAAA and
PTRs, uptime and an unrelated public control. Bind cache deadlines to
observed TTLs before execution. Stop on divergence beyond the deadline.
Repeat browser checks over ordinary DNS in both families.

Follow [partial release recovery](../../../homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md#recovery-and-partial-outcomes).
If A fails before replication, restore its prior release and leave B alone.
If B rejects, retain the last verified selection on each node and hold DNS.
After both activate, use reviewed immutable release recovery for route
failure. For DNS failure restore only changed nodes in reverse order from
verified node-local backups after checking for intervening writes. Repeat
validation, both full restarts and the baseline query matrix. For an access
leak contain the route immediately under approved recovery authority.
Cached answers can outlive DNS withdrawal. Verify denial on both VIPs.
Stop on uncertain state and reconcile before further writes.

## Prepare the first Child

Use the [pilot plan](../../changes/2026-12-14-netdata/PLAN.md#first-child-enrollment).
Keep evidence private. Separate the initial read-only snapshot from
longer observation, native staging and enrollment.

### Read-only snapshot

Verify pinned SSH identity and hostname on j2-svpi4mf and svmf.
Record current boot IDs at admission and compare at exit. Record UTC,
clock offset, architecture, OS, kernel, systemd failures, scheduled work,
service state and listeners. Check both hosts for occupied ports,
existing Agent packages, units, drop-ins, updater timers, APT sources,
holds and package database health. Save installed versions, manual marks
and APT policy without refreshing indexes or acquiring package locks.
Record configuration ownership and digests only. Never collect tokens,
key contents, process arguments or journal messages.

On the pilot compare the following with the inventory and DNS zone.
A route lookup predicts a source. Verify the actual peer during
commissioning. Pause if the source is temporary or differs.

```bash
ip -4 route get 10.1.3.83
ip -6 route get fd36:5aa8:6971:1::83
getent ahosts svmf.local.theama.co
for family in 4 6; do
    curl -q "-$family" --noproxy '*' --max-time 5 -sS -o /dev/null \
        -w '%{remote_ip} %{http_code} %{time_total}\n' https://nautobot.local.theama.co/health/
done
```

On both hosts take two timestamped counter samples 60 seconds apart.
Record boot continuity, CPU tick deltas from /proc/stat, MemAvailable,
swap free and total from /proc/meminfo, swap traffic from /proc/vmstat,
I/O pressure, backing-device counters from /proc/diskstats and free
bytes and inodes for root, logs and Agent storage. Avoid double counting
partitions. Check thermal and throttling indicators where available.
If /proc/pressure/io is absent, record PSI as unavailable. Report
whole-device busy time and CPU I/O wait separately. Run rootless
Podman queries from a directory the service owner can traverse.
See the [pilot observations](../../changes/2026-12-14-netdata/RESULT.md#pilot-read-only-baseline).
Use this minute to detect immediate pressure. For historical comparisons
and the enrolled evaluation, follow the [pilot baseline](#use-the-accepted-pilot-baseline).

Under the existing Nautobot service owner map running containers to
their cgroup v2 paths using PID and /proc/PID/cgroup. For web, worker,
Beat, PostgreSQL and Redis record service state, restarts, memory.current,
memory.events and cpu.stat. Compare CPU usage deltas over elapsed time
and memory samples at matching timestamps. Record backup timer status
and latest result, Munin freshness and notification service health
without invoking jobs or sending messages. On svmf also check Parent
identity, zero-peer configuration, Cloud connectivity, retention,
dashboard availability and co-resident service health.

### Compare the Trixie transaction

Use the [refreshed closure](../../changes/2026-12-14-netdata/RESULT.md#w-045-signed-refresh)
for one attended, conditional installation. Preserve W-044 as history.
Do not launch the standalone comparison reader. It discards its cache.
Bind the complete procedure, sources, signed indexes, inventory, recovery
inputs, time limits and stop conditions to one reviewed operation.

1. Verify the pinned host key, hostname, boot, health, resource limits,
   package inventory and effective APT origins. Check signed metadata,
   expiry and installed state against the review. Stop for fresh review
   on drift. Preserve marks, controls and prior files before any writes.
2. Stage the 23 verified archives once in a private directory on the pilot.
   Ensure the reviewed source, keyring and authenticated lists are in
   place under the approved controls. Exclude competing package activity.
   Keep the Agent and both updater units masked. Use the
   [Child package tasks](../ansible/child-packages.yaml) inside the caller.
3. The [guarded installation](../ansible/install.yaml) checks the cache
   and all three candidate versions, then runs native APT simulation.
   Require the exact 46 ordered actions, 23 additions, zero upgrades,
   zero removals, clean diagnostics and the same boot. On failure skip
   package application and follow [recovery](#recover-the-pilot).
4. On success continue immediately with the same pinned roots, offline
   options and cache under the same approval. Never refresh, restage or
   retry within the attempt. Verify configuration and containment, remove
   only owned temporary controls and staging, and confirm service health
   and boot continuity. Keep the Child inactive. Record the simulation,
   installation, readback and cleanup outcomes separately.

### Use the accepted pilot baseline

Use the [approved measurements](../../changes/2026-12-14-netdata/RESULT.md#pilot-installation-review).
Keep the 101 five-minute intervals separate from the earlier Munin day
and five-second workload windows. Compare available memory with available
memory and Munin free memory with free memory. Keep the backup peak and
both failed address-family probes. The old pilot_observe.py expects an
absent Agent and cannot measure the enrolled pilot.

Before installation record agreed CPU, memory, storage reserve, I/O and
service latency limits. Preserve [Nautobot requirements](../../../homelab-server-configs/Nautobot/docs/NAUTOBOT_DEPLOYMENT_PLAN.md#runtime-memory-and-exposure)
including at least 1.5 GiB available during representative workloads,
no OOM or throttling, no persistent swap growth and no sustained
temperature above 80 °C. These limits do not allocate remaining RAM to
the Child.

### Enroll the pilot Child

Use the [single enrollment decision](../../changes/2026-12-14-netdata/PLAN.md#pilot-enrollment-decision)
only after approval. Keep the diagnostic caller and its reservation
retired. Record each action, time, status and independent readback
privately. On unknown execution, reconcile before any further action.

1. Verify pinned SSH keys and hostnames, capture both current boot IDs
   and recheck them across phases. Verify installed 2.13.0 binaries,
   unit, configuration and protected inputs against the installation
   record. Require inactive, persistently masked Child, masked updater,
   unchanged telemetry and claim isolation, no Child socket or peer,
   healthy claimed Parent and no unexpected overrides. Check timers,
   Munin, both signed-in dashboard sessions and both Nautobot HTTPS
   families. Recheck routes and trusted Parent TLS. Retain existing
   access restrictions and disabled Cloud notifications.
2. Take a fresh minute of admission readings. Apply the
   [resource checks](../../changes/2026-12-14-netdata/PLAN.md#approved-masked-installation-limits)
   throughout setup with 12 GiB free on the Child and at least 2 GiB
   available RAM and 120 GB free on the Parent. Compare host and Agent
   readings during setup. Check headroom because the Agent shares
   the host with Nautobot. Treat limits as admission thresholds.
   Use the existing Uptime Kuma outage route to Aaron. Verify independent
   response for any material service risk before exposure. A gap in
   Netdata history alone can be investigated at review.
3. [Discover and render](#select-pilot-workloads) five current paths.
   Compare with the protected original and allow only the exact cgroup
   selection and preserved defaults. Retain root-only copies of original,
   candidate and admitted boot on the Child. Verify hashes against the
   independent private record. Require a single regular root:netdata
   0640 configuration with expected metadata. Recheck identities and
   original immediately before atomic same-directory replacement.
   Read back bytes and metadata. Unmask only netdata.service, verify
   inactive and disabled with the reviewed restart policy, then start
   once. Leave enablement links alone.
4. Verify active and disabled, stable invocation, zero restarts, unchanged
   masks, loopback listeners and LAN denial on both families. Match the
   single socket pair to the authenticated Parent InSSL row. Verify both
   sessions show one Parent and one Child advancing, five distinct CPU
   and memory pairs, two successful HTTP cycles and healthy services.
   Reuse prior trust rejection and journal checks only for unchanged
   binaries, access policy and configuration. Verify available history
   and the response handoff. After five stable minutes, recheck boot
   and unit identity. Record systemd and SysV links and invocation.
   Debian can synchronize the same service in runlevels 2 through 5.
   Compare both sets after enablement and retain the original state.
   Run `systemctl enable netdata.service` on the Child without starting
   it again. Verify enabled, active, the expected multi-user target
   link to the reviewed unit, no unrelated link changes, unchanged
   invocation, updater masks and stream. Record the
   [review interval](#evaluate-the-enrolled-day). Do not reboot to test.
5. On failure pause further changes. Read service status, exit result,
   restart count, relevant journal timestamps, resource trends and
   peer state. Keep logs private. Preserve the installed configuration
   and all measurements. Report the cause or unknowns and prepare a
   targeted correction. A failed start, missing chart or stream gap
   alone does not justify rollback. Reconcile partial enablement before
   further action. On lost control Aaron takes over without competing
   commands. Check identity and boot before acting.
6. For an immediate hazard under the [approved scope](../../changes/2026-12-14-netdata/PLAN.md#pilot-enrollment-decision),
   stop the Child and verify inactivity, closed listeners and no peer.
   Disable only enrollment-owned boot startup if needed to prevent
   recurrence. Verify the link change, Parent access and Nautobot
   health. Preserve the failure and escalate unresolved harm immediately.
   No routine remask, configuration restoration or second manual start.

### Evaluate the enrolled day

Follow the [enrollment decision](../../changes/2026-12-14-netdata/PLAN.md#native-history-and-enrolled-day).
Use the authenticated Parent dashboard. Uptime Kuma alerts Aaron to
Nautobot outages independently of the Child. Respond when an outage
occurs. Check service recovery even if the monitor later turns green.

1. Record both node identities at admission. At verified handoff record
   both Agent invocations and the start and end of the next 24 hours in UTC and
   Central time. Verify chart scope, units, resolution and retention.
   Check services and both HTTPS families. Record existing resource
   controls separately from measured thresholds.
2. At review, select that exact interval on each node. Inspect gaps,
   restarts and stream freshness first. Record Agent CPU as a percentage
   of one core and memory in MiB where supported. Separate process
   metrics from whole-service accounting. Never attribute the entire
   Parent cost to the Child.
3. Compare matching intervals with the accepted baseline. Report
   peaks and p95 at the available resolution, minimum available RAM,
   swap, OOM, CPU, disk growth, device activity, I/O wait, temperature
   and HTTPS latency by family where recorded. Flag missing metrics,
   resets and rollups that hide short peaks. Never treat gaps as zero.
4. For W-051, locate the actual protection interval using backup
   receipts and Uptime Kuma events. Compare web, worker, scheduler,
   PostgreSQL and Redis CPU and memory before the pause and after
   verified recovery. Match each role to its current payload. Look
   for new timestamps on replacement charts as well as old charts
   that ended. Check upload, integrity and freshness separately.
   Preserve failed probes. If a healthy workload lacks fresh data,
   retain the interval, affected role and last sample. Review a
   targeted correction without discarding the rest of the day.
   If protection did not run, leave W-051 open.
5. Repeat both hosts’ service checks and dual-stack HTTPS verification.
   Record AC-011 and AC-012 separately. Report unavailable evidence,
   investigate failures and hold acceptance until resolved. Follow the
   agreed end state. Do not extend a timed authorization.

### Qualify the masked Child installation

The [pilot play](../ansible/pilot.yaml) owns the one-host operation.
Use [pilot.ini](../ansible/pilot.ini) only. Never run the package import
alone or supply a Parent key. Follow the [window and recovery limits](../../changes/2026-12-14-netdata/PLAN.md#conditional-child-window).

1. Verify private closure receipts, signing keys, archived comparison
   inputs and the independent inventory capture. Under the server
   repository's private Ansible temporary directory wrapper run
   [qualify_child.py](../tests/qualify_child.py) with the absolute
   closure directory and the captured baseline.tsv SHA-256. Replay
   [qualify_limits.py](../tests/qualify_limits.py) with observation.jsonl.
   These checks use localhost. Recheck the public root against the
   accepted TLS handoff and requalify on issuer or receipt changes.
2. In a new owner-only directory outside Git run
   [child_inputs.py](../child_inputs.py) with `draft`, the absolute private
   directory, absolute closure directory, inventory digest and approved
   public root digest. Preserve the protected UUID for the later receiver
   review. The draft has no authorized time or console confirmation.
   Inspect the six files, sources, known host keys, exact roots, complete
   actions and recovery scope. Verify the private proposal independently.
3. Obtain one explicit decision covering the reviewed proposal and
   attendance. Preserve the draft and bind only the confirmed console
   state and agreed start epoch to the execution copy. Compare the two
   documents before use. Keep the reviewed execution digest independent
   of the launch. Run the validator with the operation path, approved
   digest and `review`. Pass only operation_path and operation_sha256
   to the pilot play. Use the private Ansible wrapper, no tags, no
   check mode and no restart from an intermediate task. Capture output
   and exit privately. The caller reserves the attempt before SSH.
4. Observe identity, service checks, the backup schedule and two samples
   one minute apart before archive transfer. Verify recovery readback,
   current route sources and control state. Monitor the approved limits,
   phase timing and service state through the [package decision](#compare-the-trixie-transaction).
   Do not proceed during scheduled protection. Keep the protected
   operation directory and the recovery copy available at the console.
5. Confirm the 17 holds, all 868 package records for this reviewed
   inventory, unchanged marks on existing packages, masked units, files,
   policy removal, timers, service readback and staging retirement.
   On interruption, reconcile the private attempt, scratch path,
   state.json, entered and holds-verified markers with actual host state.
   Follow [pilot recovery](#recover-the-pilot). Keep an unresolved
   working directory until recovery is verified. Never replay a reservation.

### Select pilot workloads

Scheduled protection at 03:20 America/Chicago pauses the writers and
can recreate web, worker and scheduler under unchanged unit names.
Expect a temporary interruption. Check protection receipts and chart
timestamps after recovery. HTTP recovery alone cannot prove monitoring
resumed. Leave the overlay in place through normal protection.

A masked base installation omits runtime identifiers. On j2-svpi4mf
prepare the workload overlay before activation. Under authorized inspection
obtain the current Nautobot UID and each running container PID and ID as
the workload owner. Read the unified path following `0::` in each
`/proc/<pid>/cgroup`. Recheck PID, ID and path after collection. Stop if
any payload differs from its container identity or two roles share a path.

In a private copy of the existing sender render input keep `peers`
unchanged. Add `pilot_cgroups` with integer `uid` and a `paths` mapping
from web, worker, scheduler, postgresql and redis to those exact paths.
Run [render.py](../render.py) with the pilot inventory key, private input
and a new private output directory. Reject stale IDs. Only netdata.conf
may change. The renderer validates five full IDs at admission. Netdata
uses first match. Reject empty suffixes and nested paths before allowing
direct `libpod-payload-*` children of the five exact services under the
observed UID. Keep the complete tagged defaults including the user slice
exclusion. The wildcard cannot validate hexadecimal IDs. Check the actual
mapping and reject ambiguous siblings before and after replacement.
Review the defaults and layout on Netdata or Podman changes.

For the short attended diagnostic only, use the [sampler](../pilot_sample.py) with
`attended=True` on the Child. The default invocation remains for ordinary
observations. Require identical full Podman identities before and after
the counter sweep. Use the [window checks](../pilot_window.py) with the
current admission boot and all samples since admission. Check the first
masked pair and each subsequent prefix with `complete=False`. Require
the complete sequence after remasking. Check the Parent independently.

Aim for one sample per minute. The local comparison accepts sweeps under
one second with 55–90 seconds between starts and less than one second
of clock disagreement per interval. These bounds keep comparisons at
the Agent's one-second resolution. Record collection skew. Do not use
an interval crossing a service change as a chart comparison. Missing
evidence cannot delay containment. Record immediate stop and mask
readback separately from the next scheduled resource sample.

The file helper requires verified original bytes, the admitted selection,
a trusted directory and the approved owner IDs. Bind its guard to host,
boot, configuration identity and inactive persistent mask. For application
also require fresh matching payloads. For recovery use the original
admitted selection even if a workload changed. Never make restoration
depend on a healthy application. Hold on unexpected file metadata,
extended attributes or concurrent writers. Verify the protected recovery
copy independently and retain console access.

At approved deployment compare installed bytes with the saved original,
preserve its metadata, and recheck all paths before replacement. Keep
the sender, receiver, CA and updater masks unchanged. Confirm each new
chart pair maps to the intended payload. Only the short diagnostic
requires stop, remask and conditional restoration at its end. For
[enrollment](#enroll-the-pilot-child), preserve the configuration and
diagnose any gap before proposing a correction.

Use kernel CPU and memory counters for all five payloads, including
PostgreSQL and Redis. Keep the Nautobot HTTPS check and authorized
journal checks separate. [Native database monitoring was cancelled](../../changes/2026-12-14-netdata/RESULT.md#w-049-cancellation).
Do not configure database jobs, provision observer credentials, publish
database ports or grant access to database or Podman sockets.

### Update an enrolled pilot selector

Use this path for W-051 on the enabled Child. The diagnostic and initial
enrollment procedures assume different service and file states.

1. Before a separately approved attended change verify the private candidate
   and source identities against the reviewed record. Check pinned SSH and
   hostname, current boots, package, five payloads, resource margins, both
   HTTPS families, masks, stream, Parent health and inactive protection.
   Keep console access and Kuma coverage. Stop for drift or insufficient
   recovery time before backup.
2. Compare the installed file with the enrolled overlay including its old
   IDs. Render with fresh identities and require the reviewed candidate
   bytes. Only the matching rule may differ. Save and verify a private
   recovery copy with ownership and mode. Preserve sender, CA and Parent.
3. Use [checked replacement](../pilot_file.py) with the reviewed pair.
   Recheck boot continuity, file identity, workload health and protection
   inactivity before writing. Read back and restart only the Child Agent.
   Within five minutes verify enablement, listeners, a single encrypted
   stream, Parent freshness, resource limits, both HTTPS routes and two
   advancing CPU and RAM samples per mapped role. Stop on failure. If the
   change broke service and rollback is safe and authorized, reverse the
   replacement against the unchanged candidate, restart the Child and
   verify prior health. Escalate drift or failed recovery. The old selector
   retains the original coverage defect.
4. Retain all five mappings and chart times before protection. Use
   existing native readbacks and historical charts when they cover the
   comparison. Review after 04:05 during waking hours before state rotates.
   Verify that pre-pause chart identities still match the baseline.
   If coverage is uncertain, preserve the gap and plan the missing check.
   Follow actual pause, recovery, upload and integrity receipts. Require
   continuous PostgreSQL and Redis data. After recovery compare fresh CPU
   and RAM samples against native counters for all current payloads,
   following new chart IDs. Verify two successful HTTP cycles, both HTTPS
   families, stream freshness, applicable alert recovery and the 04:05
   freshness result. Never trigger backup or suppress alerts for this
   check. Preserve failures and hold expansion on gaps. Full-day and
   reboot acceptance remain separate.

### Attend one pilot overlay trial

Use [pilot_call.py](../pilot_call.py) from the monitoring repository.
This is a diagnostic operation. It always ends with the original file
and a masked Child, including after successful chart checks.

1. Prepare a new private empty directory directly under the retained
   installation evidence root. With umask 077 run
   `python3 -B netdata/pilot_call.py prepare "$folder"` offline. Save
   the returned review digest privately, independently of the directory.
   Check the [window](../../changes/2026-12-14-netdata/PLAN.md#w-041-next-pilot-scope)
   and the manifest against the reviewed sources and installation records.
   The paths in prepare identify historical inputs only. A different
   installation or release requires a new review.
2. Before any live command check the manifest digest and each source
   against the independent review. Run
   `python3 -B netdata/pilot_call.py verify "$folder" --review "$pin"`.
   Use a trusted local Python environment and a clean import path.
   Do not edit a reserved operation. Never derive approval from current files.
3. Only after explicit authority, record the actual approval epoch in
   UTC seconds. Aaron verifies console access, has the recovery steps
   below, attends both browser sessions with the agreed role coverage
   and confirms notifications remain disabled. Codex stays at a foreground
   terminal. Start within ten minutes with
   `python3 -B netdata/pilot_call.py attended "$folder" --review "$pin" --approved-utc "$epoch"`.
   The exclusive attempt file consumes the operation before SSH.
4. Keep the private events file open separately. Read the admitted boots,
   both backup timers, probe outcomes and native samples. Require no
   protection overlap throughout the 45 minutes. Confirm each prompt
   only after checking all listed outcomes. Enter PASS at the prompt
   only. Interrupt on failure. Do not queue responses. A missed sample
   or an unavailable timer, chart, function or role leaves acceptance open.
   Keep raw events private. Monitor deadlines from first SSH contact,
   including the five-minute gate from the single start.
5. Verify console recovery and the private original and candidate digests
   in the bound selection before relying on the host copy. The caller
   uses a root-only directory named /root/netdata-pilot- followed by the
   review UUID without hyphens. Its boot file binds the recovery copies.
   On success verify containment, restored file, staging removal and both
   Parent dashboards. Preserve the private attempt and outcome records.

**Console takeover.** On connection or observer loss Aaron takes over
immediately. Prevent competing control and confirm j2-svpi4mf and the
admitted boot. On identity drift hold and reconcile. Otherwise stop
`netdata.service` and persistently mask it. Confirm inactive, MainPID
zero, no remaining Agent, mask to /dev/null, no listeners and no peer.
Do not restart. If a remote action was interrupted, ensure it has ended
before file recovery and recheck containment. Verify the private boot
and both backup hashes against the controller record. If the original
is already installed, leave it. Only for an exact candidate match and
expected regular single-link root:netdata 0640 file with no extra
attributes, stage the verified original in the same configuration
directory, preserve ownership and mode, compare again and rename atomically.
Read back the original hash and metadata. Leave unknown files and any
uncertain staging intact for reconciliation. Verify both workload and
Parent health and report any unverified result before minute 45.
No console authority extends to Parent changes or a second start.

### Stage and verify the pair

1. Recheck all three [package roots](../manifests/packages.yaml) against
   signed Trixie indexes. Review the complete dependency and recovery
   set against installed state. Use the [in-window comparison](#compare-the-trixie-transaction)
   on the same cache as installation. Review exact actions and digests
   on each package change.
   The [Trixie projection](../../changes/2026-12-14-netdata/RESULT.md#trixie-closure-and-workload-history)
   explains why matching a package count alone is insufficient.
   Preserve existing files, metadata, unit
   states, marks and explicit absences. Verify restore inputs. Keep
   the Agent inactive and masked through installation and readback.

   For the masked installation, check package locks, policy-rc.d,
   helper mask ownership, automatic updates, existing groups and socket
   permissions. Stop for unexpected access, including container control.
   Review the netdata account, supplementary groups, setuid plugins and
   capabilities against the package scripts. Require effective persistent
   masks on netdata.service, netdata-updater.service and netdata-updater.timer.
   Use the [guarded window](../ansible/package-window.yaml) only through
   a qualified Child caller. Stage the protected configuration and public
   CA before entry. Check installed versions, marks, boot continuity,
   absence of Agent listeners, inactive units and removal of the owned policy.
   Recheck all five Nautobot services and dual-stack HTTPS before handoff.
   On partial installation preserve masks and reconcile actual state
   before considering removal. Never apply the projected reversal blindly.
2. Generate a unique UUIDv4 only at initial provisioning or approved
   rotation. For this installed pilot reuse the W-045 sender credential.
   Run the [offline review](../prepare_peer.py) from the repository root
   with absolute owner-private paths, an empty output directory and the
   independently retained W-045 live receipt digest. Never derive the
   expected digest from the files under review.

   ```sh
   python3 -B netdata/prepare_peer.py "$evidence_root" "$receipt_pin" "$empty_private_dir"
   ```

   Inspect only review.diff for discussion. Keep both file pairs private.
   At separately approved admission verify SSH identities, current boot
   IDs, route sources, effective configuration, certificate and CA,
   Agent identities, history and service health. Compare both live Parent
   files byte for byte with baseline and save their metadata and contents.
   Stop on drift. Install only the two reviewed receiver files with
   approved ownership and modes, including root:netdata 0640 for stream.conf.
   Keep the Child masked. Preserve the Parent claim, storage and TLS files.
3. Revalidate Parent service and dashboard after the approved receiver
   restart. From the pilot check both address families with the Parent
   FQDN as SNI, chain and hostname verification on TCP 19999. Confirm
   the pilot cannot use TCP 19998 for dashboard data. Qualify plaintext,
   wrong UUID and untrusted CA rejection without sending a real secret
   in plaintext. Recheck the actual sender's TLS behavior and observed
   source. A successful TLS probe alone cannot prove Agent verification.
4. Apply the [workload selection procedure](#select-pilot-workloads) for this pilot.
   After separate activation approval compare installed sender files
   and CA with W-045 plus the reviewed pilot overlay. Check resources and all five workloads. Unmask
   and start the unclaimed Child without enabling it at boot. Require loopback
   dashboard sockets only, no StatsD listener, one streaming identity
   and one matching Room node. Confirm the pilot HTTP job runs every
   30 seconds with a five-second timeout and reports 200 over trusted
   HTTPS. Compare live cgroup charts with native deltas and check
   restricted journal access as described below. Do not grant Podman
   socket access or change Nautobot logging to obtain coverage.
5. After establishing actual retained history, interrupt only the
   pilot stream under approved controls for less than that history
   and the receiver replication window. Keep both Agents collecting.
   Record sample times on each side of the interruption. Verify
   reconnection, missing interval backfill, no duplicate identity,
   Parent health and ML training. A Child restart loses RAM history.

### Recover the pilot

For a masked installation failure leave the Parent alone. Freeze changes,
verify boot and package-manager state, and keep the Child and updater
masked. Never interrupt an active dpkg transaction. Inspect any remaining
temporary policy against its saved inode, owner, mode and content before
authorized cleanup. Restore only operation-owned changes. Escalate any
uncertain identity or interrupted transaction through the console.

Run [child_recovery.py](../child_recovery.py) privately with the bound
review, independently reviewed SHA-256, original package inventory and
fresh inventory. Without further arguments it requires the original
state. For a complete install add `--removal` and a fresh native
simulation transcript. Require precisely the reviewed additions and
no other changes. Check marks, files, account, permissions and backup
integrity separately. A pass permits review only. Partial installation,
held additions or unexpected actions require reconciliation. Never
infer successful restoration from simulation. Verify the original
inventory again after authorized recovery, including residual packages.

For the pilot, use the offline checks in [prepare_peer.py](../prepare_peer.py)
on complete private captures. Check command success before parsing.
Pass check_child the hostname, admission and current boot IDs, expected
active flag, Agent ActiveState and UnitFileState pair, updater service
and timer mask states, MainPID and root TCP and UDP listener listings.
Also verify updater inactivity and absence of residual Agent processes.
Use the inactive check before activation and after containment.
Pass recovery_state both current file contents keyed by basename and
the verified baseline and receiver pairs. A baseline match needs no file
write. A paired match permits only the approved recovery branch. On a
partial write or other mismatch hold the restart and reconcile each file
against the captured originals and operation journal at the console.

For a later failure after receiver enrollment, use the following steps.

Stop progression on service regression, resource limit breach, wrong
identity, exposure or data loss. Under approved recovery stop and
mask the Child first. Revoke its UUID and remove only its source
entries by restoring both verified Parent files if still unchanged
since deployment. If the Child is unreachable, contain the peer on
the Parent first. On unrelated drift preserve evidence and escalate.
Use the reviewed Parent restart and verify the previous listener ACLs,
zero streams, existing history, Cloud connection and dual-stack dashboard.
Never reset the Parent database or reclaim the node.

Restore the Child's original files, units, timers, marks and package
state only within the reviewed transaction. Avoid blanket purges or
autoremove. If restoration is uncertain retain containment and report
residual state. Verify Nautobot through both families, all five workloads,
backups, notifications and Munin against baseline. Preserve recovery
evidence and flag any residual Room entry for separate review.

## Qualify sender trust locally

Use the [isolated sender test](../tests/qualify_sender.py) for a changed
Agent or trust policy. Never change trust on a live Child for this test.
Verify the reviewed ARM64 Agent archive, emulator and dependency hashes
before extraction. Use an owner-private temporary directory. Mount only
the following inputs read-only inside a disposable rootless Podman container.

- Supply the extracted Agent as /arm/agent, static qemu-aarch64 as
  /arm/qemu, ARM64 loader under /arm/lib and verified Trixie libraries
  under /arm/usr/lib/aarch64-linux-gnu. Copy the unchanged
  [sender template](../configs/child/stream.conf.j2) to /arm/stream.template.
- Generate two unrelated disposable CAs as /keys/good.pem and
  /keys/other.pem. Sign /keys/server.pem for DNS name sender.test with
  the first CA. Supply its matching /keys/server.key. Keep CA signing
  keys outside the container. Never supply an operational key.
- Mount the test as /test.py. Use a local Python 3 image with TLS, no
  network, no capabilities, no new privileges and a read-only root.
  Map sender.test to 127.0.0.1. Provide fresh tmpfs at /etc/netdata,
  /var/lib/netdata, /var/cache/netdata, /var/log/netdata,
  /usr/lib/netdata/conf.d, /usr/libexec/netdata/plugins.d and
  /usr/share/netdata/web. Run python3 -IB -u /test.py with a 120-second
  outer limit and automatic container removal.

Require zero application bytes and an explicit sender certificate error
with unrelated trust. With valid trust require discovery, anonymous
function denial and a keyed STREAM request after the test endpoint
declines discovery. The endpoint accepts no stream. Require both Agents
to exit cleanly. Remove disposable keys and extraction directories.
Retain only bounded diagnostics and input identities privately.

## Browser and pilot acceptance

Open [the dashboard](https://netdata.local.theama.co) from an
authorized LAN workstation without a tunnel. Confirm the browser trusts the
chain, sign in through Netdata Cloud and select each node. Verify changing
metrics, health checks and trained ML models. Repeat over each address family.
Use curl -4 and curl -6 with the same hostname to distinguish transport failures
from browser failures. An HTTP success alone cannot establish login.

From a signed-out session verify protected metrics and journal contents are
unavailable. Test an unauthorized source, plaintext stream, incorrect UUID
and untrusted CA. Verify port 19999 serves no dashboard, port 19998 accepts
no streams and Child ports are unreachable over both LAN families.
Check Cloud outage behavior without weakening authentication.

On the pilot compare HTTP health against GET /health/ through the Nautobot
HTTPS name, expecting 200. Compare CPU and memory charts to running Podman
cgroups for web, worker, scheduler, PostgreSQL and Redis. Check unit states,
disk and network observations. Query a known recent application entry in
the journal UI and compare timestamp and unit privately with journalctl.
Confirm a user lacking sensitive-data access cannot read it. Do not retain
log text in Git. Stop if collection needs unreviewed privilege or exposure.

### Verify the authenticated stream

In the signed-in Parent dashboard select J1-SVMF and open the streaming
function from Functions. Verify the request is for the Parent's
`netdata-streaming` function. If necessary inspect the response in the
browser Network panel during that action. Keep browser authentication
in place. Never copy headers, cookies, tokens, full responses or HAR files.
An anonymous 412 only proves denial.

Require a successful function result with current data. Read column
indices from the response metadata. Select the unique inbound Child row
by the admitted machine identity. Verify InStatus indicates a live peer,
InSSL explicitly indicates encryption, InLocalIP and InLocalPort match
the Parent streaming listener and InRemoteIP and InRemotePort match
the current Child connection. Cross-check the exact socket pair and
connection time with both hosts. Repeat with advancing samples. Record
only sanitized results and negotiated details actually shown. InSSL
alone cannot establish a specific TLS version, cipher or certificate
validation. Never attribute the probe's TLS version to the Agent.
A missing function, denied request, stale row or ambiguous encryption
field leaves the check open. Do not relax authentication to obtain it.

### Compare pilot access and workload charts

For an attended pilot check, record one common UTC interval and these
outcomes privately before the forward-work deadline.

1. Aaron reloads the ordinary DNS IPv4 and IPv6 sessions. In each, confirm
   the intended Room, one online J1-SVMF and one online j2-svpi4mf.
   Check new CPU and memory points on both nodes and two successive
   successful 30-second HTTP cycles on the Child. Record the family,
   node, sample times and result. Keep one administrator session open.
2. On the Child select an existing application unit and a completed
   interval containing a recent journal event. Match its unit and UTC
   time privately in the authorized journal view. Repeat the same query
   in separate restricted and signed-out sessions. Require explicit
   denial or a sign-in challenge with no data. Verify restricted-role
   identity and ordinary chart access first. Empty results, unavailable
   functions and timeouts are inconclusive. Recheck the authorized view.
   Retain only outcome, role class, unit and timing.
3. Recheck [all five payload identities](#select-pilot-workloads).
   Record simultaneous cpu.stat usage_usec and memory.current in bytes
   for each at three boundaries spanning at least 60 seconds. Use a
   monotonic clock for elapsed time and UTC for matching chart points.
   For each interval compute 100 times the usage delta divided by elapsed
   microseconds for percent of one core. Sum the corresponding CPU
   dimensions and normalize chart units and core count. Compare completed
   intervals at like resolution. For memory use matching point samples,
   convert bytes to MiB and reconcile any excluded cache using the same
   cgroup's memory.stat. Do not equate working set and total usage.
4. Record role, chart IDs, dimensions, timing, native and chart values,
   conversions and discrepancies. Require two advancing comparisons per
   role and metric, with no duplicates or unexplained differences.
   A reset, identity change, missing series, access failure or unresolved
   discrepancy precludes acceptance. Apply mandatory restoration only
   during the short diagnostic. Preserve evidence at the deadline.

For persistent enrollment follow the [24-hour review](#evaluate-the-enrolled-day).
Keep the interruption and backfill test separate. It requires its own
authority, as does fleet expansion.

After acceptance enroll one DNS host at a time starting with the current
non-owner, checking HA and DNS after each. Check NTP, GPS and PPS on each
time server. Measure the 1 GiB Kuma host separately. Record actual profiles,
versions, retention and service checks before updating accepted inventory.

## Maintenance and recovery

For missing charts check the selected Room, Agent identity, collector logs,
clock, certificate chain, observed source and peer entry. Compare live
settings with the selected templates. Check free space and effective history
before changing retention. A new UUID requires a coordinated Parent and
Child update. Remove the old credential after proving the replacement.

At each manual renewal, obtain the replacement files and approved public
leaf fingerprint from the operator. Repeat the [handoff check](#verify-the-wildcard-handoff)
before replacing anything. Updating Apache or Webmin does not update Netdata.
Track
expiry on the Parent independently of Caddy. Preserve the prior working
pair, verify the replacement as above and update CA trust first if needed.
Replace both files under the approved Parent procedure and restart Netdata
within its window. Check the served fingerprint and chain on ports 19998
and 19999, both proxy connections and Child reconnections. On failure
restore the prior pair if still trusted and repeat checks. Handle Caddy
renewal through its [certificate procedure](../../../homelab-server-configs/Caddy/docs/OPERATIONS.md#certificates)
and verify browser access separately. If the key is compromised, isolate
access and coordinate revocation and replacement across wildcard consumers.

APT manages the native packages. The [December 24 deployment](../../changes/2026-12-14-netdata/RESULT.md#december-24-agent-upgrade)
holds all 18 Netdata packages between windows. Leave the vendor updater
masked. Routine OS updates continue separately. Review changes in
architecture and dependency count on every release. The 2.13.1 DEM
plugin requires netdata-ip-intel-data. Earlier 17-package hold lists
and first-install transactions require a fresh qualification before use.

For upgrades, review release compatibility, refresh signed hashes and test
the previous package and database recovery path. Release only owned holds
inside the approved window. Upgrade Parent, pilot and remaining hosts in
order and restore holds. Repeat acceptance after each.

For a complete first installation only, compare the actual installed
version and architecture of each proposed removal with the reviewed new
packages and the saved pre-state. Simulate explicit removal of those names
with apt-get --simulate remove and automatic removal disabled. Require
zero status and review stderr. Use the bound checker below with the independently retained pre-state,
fresh inventory and successful private reverse simulation. Recheck the
pre-state digest against the admission receipt before use.

```bash
python3 -B netdata/bind_parent.py "${BINDING:?}" "${REVIEW:?}" "${NATIVE_RECEIPTS:?}" \
  "${BINDING_SHA256:?}" --before "${BEFORE:?}" --current "${CURRENT:?}" \
  --reverse "${REVERSE_TRANSCRIPT:?}"
```

Its output is evidence only. A partial
installation or any extra action requires separate reconciliation. Keep
the Agent contained and do not purge, autoremove or replay installation.

The Parent caller restores policy absence only when the temporary file
still matches its original device, inode, mode, owner and digest. On drift,
lost transport, unexpected boot or interrupted cleanup, check the policy,
the matching /usr/sbin/.netdata-policy-* staging directory, package jobs,
masks and temporary controls before taking recovery action. Preserve foreign
files. Do not assume Ansible cleanup ran on an unreachable host. Reconcile
against the operation record and retire only confirmed owned residue.
Verify inactivity independently before any approved removal. The reviewed
[2.13.0 removal scripts](../../changes/2026-12-14-netdata/RESULT.md#bounded-parent-operation-input-review)
can leave masks and account residue. Purge deletes data and is excluded.
Review removal behavior again when packaging changes.
Keep the Agent masked while resolving partial package or configuration
changes. Follow the [Parent recovery plan](../../changes/2026-12-14-netdata/PLAN.md#stop-and-recover).

On failure stop expansion. Before mutation remove only owned staging.
After mutation isolate the affected listener, stop the affected Agent and
preserve failure evidence. Revoke a failed Child's key and verify unaffected
streams. Restore prior configuration, trust, package state, controls and
service state in reverse order where verified safe. Preserve databases,
identities and unrelated services. Never downgrade across an incompatible
database format or delete a Cloud identity automatically. Recheck ports,
package audit, owner services and monitoring. If restoration cannot be
proved, keep the change contained and record manual recovery in the ledger.

### Run the contained svmf installation

Use the [single-host play](../ansible/svmf.yaml) for the first masked
installation only. Its [limits](../../changes/2026-12-14-netdata/PLAN.md#contained-installation-window)
apply throughout. Do not run activation steps 4–6 in this window.

Prepare a new private proposal from the monitoring repository. Set PROPOSAL
to a new directory under the private evidence root. NATIVE_RECEIPTS is the
W-027 directory beside archives and handoff-public-check.json. CANDIDATE is
the protected svmf render. This local command makes no SSH connection.

```bash
umask 077
python3 -B netdata/parent_inputs.py draft "${PROPOSAL:?}" "${NATIVE_RECEIPTS:?}" "${CANDIDATE:?}"
```

Review proposal.json and the matching known_hosts entry. The
[input checker](../parent_inputs.py) compares the previously trusted IP
and DNS host keys. The proposal cannot reserve an attempt. Confirm console
recovery, operator attendance, the local SSH identity and probe endpoints.
Use the [notification checks](../../../homelab-notification/apprise-api/scripts/health-check.sh)
for local Apprise status and Mailrise TCP. Verify the site uses their
defaults and Munin TCP 4949 on loopback. No messages are sent.

Make an owner-only operation.json alongside the proposal with only
console_confirmed set to true and start_utc set to the proposed UTC epoch
second. Use its canonical absolute path for OPERATION and record its SHA-256 independently. Review using the command below
and obtain authorization covering this exact operation, time and recovery.
Record consumption before invoking Ansible. The start interval lasts five
minutes. The attempt directory must remain unique, including after failure.

```bash
python3 -B netdata/parent_inputs.py "${OPERATION:?}" "${SHA256:?}" review
```

Only after authorization run from the same verified checkout in a clean
controller environment with strict SSH checks. Capture output and status
privately. Supply only the two indicated extra variables. Never use tags,
start-at-task, debugging, diff mode, a different inventory or a retry.

```bash
bash ../homelab-server-configs/tests/repository/run-with-ansible-local-temp.sh \
  ansible-playbook -i netdata/ansible/svmf.ini netdata/ansible/svmf.yaml \
  -e "operation_path=${OPERATION:?}" -e "operation_sha256=${SHA256:?}"
```

The [host checks](../parent_host.py) require a new installation with
explicit absence of managed files. They record account and package state,
controls and boot continuity. The play stages only public package inputs
before the guarded import. The existing protected copy tasks own key
transfer. Watch the elapsed time, scratch usage and service probes during
the run. The scripted checks sample these values at phase boundaries.
Do not interrupt dpkg. Keep the operator present through final readback.

If transport fails, use console recovery. Inspect attempt/baseline.json,
before, scratch and controls.json if available. Check the recorded target
scratch path and state.json against the admitted boot and owned objects.
The entered marker means APT reached its pre-dpkg hook. A missing marker
alone cannot establish an unchanged host. If holds-verified is absent
after entry, treat stopped APT timers as outstanding recovery work.
Check package jobs, policy, masks, holds and the actual delta before
restoring safe prior timer state. Never delete scratch on uncertainty.
Follow [maintenance and recovery](#maintenance-and-recovery). Review this
procedure again on package, APT hook, service endpoint or controller changes.

### Activate the installed Parent

Start from the [recovered W-034 state](../../changes/2026-12-14-netdata/RESULT.md#w-034-activation-outcome).
The offline Parent already has an identity. Never rerun installation,
stage another token or add a node during reconnect. Obtain approval for
the [reconnect scope](../../changes/2026-12-14-netdata/PLAN.md#parent-activation-and-cloud-registration).
Confirm the same offline entry in the intended Room, operator permissions
and disabled delivery. Stop on a missing or duplicate identity.

The [2.13.0 StatsD implementation](https://github.com/netdata/netdata/blob/v2.13.0/src/collectors/statsd.plugin/statsd.c#L2573)
reads statsd under plugins. Keep it disabled on Parent and Child profiles.
Check Agent TCP and UDP ownership, including both loopback families on
8125. Reassess when changing package, plugin settings or application
requirements. The W-029 original is reserved for masked recovery.

#### Bind one attended activation

Use the [activation binder](../bind_activation.py) from the monitoring
checkout with a fresh absolute directory directly beneath the W-029
evidence root. Bind a start including its UTC offset. The private
manifest identifies the operator procedure, scripts, inventory, SSH keys,
installed evidence, W-034 and W-036 recovery receipts and both W-035 candidates.
The binder refuses the old bootstrap credential path if it reappears.
Run the review before seeking approval.

```bash
python3 -B netdata/bind_activation.py prepare "${WINDOW:?}" "${START_WITH_OFFSET:?}"
python3 -B netdata/bind_activation.py review "$WINDOW" "${DIGEST:?}"
```

Before live contact confirm the operator can watch the Room and provide
console recovery. Confirm the independent Parent certificate expiry check
and its owner. A Caddy timer alone cannot verify the Parent file.
Require the exact digest and scope in the approval. Record consumption
in WORK and invoke `python3 -B netdata/bind_activation.py reserve "$WINDOW" "$DIGEST"`
once during the five-minute start interval. Never remove an attempt
marker. Expiry or drift requires a new review. The binder performs no
deployment. The operator owns the attended sequence below.

Use pi on port 22 with the manifest IPs. Pin SSH to the window's
known_hosts with strict ED25519 checking, no global key fallback,
multiplexing or password prompts. Verify hostname and capture each fresh
boot ID before proceeding. Compare within this operation only. Record
bounded phase timestamps, exit codes, expected and observed public
values and cleanup in attempt. Do not log claim commands containing
credentials or raw service responses.

Use the installed receipt's inventory, 22 additions and prior holds
with [verify_added](../parent_host.py) in held mode. Repeat the service
probes from the masked baseline throughout. Once started, replace only
the prior closed-port predicate with the phase-specific listener check.
Retain an independent, verified copy of the original on the Parent with
its metadata. The controller's installed.conf is a second exact source.
Never reuse the installation play or substitute the original boot ID.

Keep script and arguments together when feeding the verified source over
SSH stdin. Require zero exit status and the specified observation. A missing
result, usage error or partial sequence does not pass. Stop on drift.
Never run the access helper against an unverified host.

| Where | Source and arguments after Python stdin | Required result |
| --- | --- | --- |
| Parent as root, admission and recovery | [check_parent_access.py](../check_parent_access.py) `installed` | Installed account and TLS metadata pass |
| Parent as root, staging | [bootstrap_parent.py](../bootstrap_parent.py) `render ORIGINAL` or `render-lan ORIGINAL` | Candidate matches the corresponding W-035 digest |
| Parent as root, running | [bootstrap_parent.py](../bootstrap_parent.py) `bootstrap ORIGINAL` or `lan ORIGINAL` | Correct config, stable MainPID and exact phase sockets |
| Both proxies, isolation | [check_ingress.py](../check_ingress.py) `bootstrap` | Four refused TCP connections per proxy |
| Both proxies, LAN | [probe_parent.py](../probe_parent.py) `SOURCE LEAF` | Two verified TLS handshakes and two verified denials per proxy |
| Workstation, LAN | [check_ingress.py](../check_ingress.py) `workstation` | Four refused connections or closures before TLS |

ORIGINAL is the protected backup on svmf. SOURCE and LEAF are the
expected IPv4 source and W-015 DER fingerprint. Inspect the command and
stdin file before launch. Never infer which helper ran from its phase name.

Run [check_ingress.py](../check_ingress.py) on each proxy via SSH stdin
with `python3 - bootstrap` during isolation. Check routes separately.
After release run `python3 -B netdata/check_ingress.py workstation`
locally. Require refusal or closure before TLS, plus successful control
handshakes on the allowed proxy paths. Never treat a certificate error
or timeout as proof of isolation. Capture the return status of each
measurement. Use the separate TLS probe below from both proxies.

#### Admit and reconnect

1. Verify the exact approved inputs, console availability, trusted SSH
   identity and current boot. Read the W-029 recovery receipts. Check
   host facts, addresses, resources, service probes and policy absence
   as for installation. Compare the installed package inventory and holds
   with the accepted delta. Require all three masks, inactive services,
   unused ports and no independent updater. Check unit overrides, prior
   enablement and automatic restart behavior. Record reversible changes.
2. Check configuration hashes against parent-review.yaml, the telemetry
   opt-out, zero peers and notification suppression. Repeat
   `python3 check_parent_access.py installed` with the reviewed helper
   as root on the Parent. Compare the installed public leaf with the
   W-015 DER digest and the public key derived in memory from parent.key.
   Check certificate validity, chain and hostname. Never export the key.
   Require claim.conf absent and no competing claim environment. Confirm
   nonempty retained machine and Cloud identities and private credentials.
   Compare identity references privately before and after each start.
   Never print key material. Hold on absent, altered or insecure state.
3. While masked, verify the W-029 hash, regular file ownership, ACLs
   and mode of /etc/netdata/netdata.conf and its parent. Preserve an
   exact root-only copy outside the configuration tree and verify its
   readback. Bind the [bootstrap helper](../bootstrap_parent.py) and
   [W-035 evidence](../../changes/2026-12-14-netdata/RESULT.md#w-035-statsd-correction)
   to this operation. Use `python3 bootstrap_parent.py render "$ORIGINAL"`
   against that verified copy in private staging. Check its output digest
   and publish atomically as root:netdata 0640 on the same filesystem.
   Read back before reconnect. Verify the effective unit has no
   extra arguments, includes or overrides that change the configuration
   path, listener or start behavior. Check the clock and outbound HTTPS.
   Hold on any mismatch. No firewall, proxy, route or DNS edits.
4. Prepare the LAN candidate separately with
   `python3 bootstrap_parent.py render-lan "$ORIGINAL"`. Compare with the
   approved LAN digest. Verify StatsD disabled in both candidates.
   Record TCP and UDP listeners before startup. Do not proceed if
   another service occupies a reviewed port.
5. Recheck the admitted boot. Unmask netdata.service only. Start it with
   `systemctl start netdata.service`. Defer enabling until acceptance.
   Check ActiveState, MainPID, NRestarts and logs immediately. On failed
   startup stop the unit promptly to cancel automatic retries. As root run
   `python3 bootstrap_parent.py bootstrap "$ORIGINAL"` immediately and
   again before releasing isolation. Require only the MainPID on IPv4
   loopback port 19998. No streaming socket or IPv6 listener is expected.
   From both proxies test both Parent LAN addresses on 19998 and 19999
   with bounded TCP connects and no payload. Confirm the routes and
   record source, elapsed time, status and refusal. Any connection,
   even one closed by the application, fails isolation. Missing route,
   timeout or uncertain result requires review. Record the admitted
   boot and MainPID across checks. Do not proceed on an unexpected restart.
6. Inspect `sudo netdatacli aclk-state` privately. Require claimed and
   online and confirm the matching identity once in the intended Space
   and Room. Record only the outcome and a protected identity reference.
   A Cloud entry alone cannot prove an online connection. Confirm that
   claim.conf remains absent and the retained identity is unchanged.

#### Verify access and durability

While still isolated use the authorized Cloud session to check advancing
CPU and memory data, database growth, health and ML state. Record a
five-minute pre-restart interval with sample values. In the intended
Room select the existing node and an absolute interval. Record time zone,
chart, dimension, aggregation and a completed CPU and memory bucket.
Capture the first online sample before starting the five-minute clock.
Record health and ML availability separately from later model training.
Use actual observations every minute and at transitions. Do not advance
on the basis of PID, file size or an online badge alone. Require the intended
identity, token absence and successful isolation checks before release.
Recheck the boot. Stop the Agent and verify inactivity and closed sockets.
Publish the verified W-035 LAN candidate atomically over only the
unchanged temporary configuration. Recheck hash, owner, group, mode and access.
Start once without the token. This stop, restore and start is the one
planned restart. Keep LAN access closed until verified reconnection.

Check `python3 bootstrap_parent.py lan "$ORIGINAL"` as root. Require the
four reviewed sockets, new PID, same machine and Cloud identity, one
online node and advancing samples with the earlier interval retained.
On each authorized proxy use the reviewed
[probe](../probe_parent.py) with the source selected by the local route
and the independently recorded W-015 leaf digest. Node A expects 10.1.0.53
and Node B expects 10.1.0.54. Run through a verified SSH session with
Python on stdin, without installing files or changing Caddy. For example
the remote command is `python3 - 10.1.0.53 "$LEAF_SHA256"` with the probe
as stdin. Bind the actual proxy SSH identities and command before execution.

Require each direct TLS handshake to 10.1.3.83 to verify the system CA
chain, svmf.local.theama.co SNI, certificate validity and approved DER
digest. Collect source, protocol, expiry, phase, status and time only.
The probe makes no stream or authenticated request. Signed-out metrics
and function queries on 19998 must each return HTTP 412 with the exact
[2.13.0 unsigned denial](https://github.com/netdata/netdata/blob/v2.13.0/src/web/server/web_client.c#L57-L70)
as plain text. The probe compares a bounded body in memory and records
only the verdict. Require denial_verified true for both requests, each
from its expected proxy. A generic 412, signed-in 403, ACL 451 or
missing response fails this check. Recheck the
[permission mapping](https://github.com/netdata/netdata/blob/v2.13.0/src/libnetdata/user-auth/http-access.h#L85)
on version changes. Hold on unexpected status,
redirects or ACL rejection. The [bearer guide](https://github.com/netdata/netdata/blob/v2.13.0/docs/netdata-agent/configuration/secure-your-netdata-agent-with-bearer-token.md)
identifies public endpoints. A public page or info response cannot prove
authorization. Confirm that an ordinary workstation cannot use either
backend over either address family. Record actual rejection separately
from routing failure. Do not add an ACL exception for a test.

After reconnect confirm exactly one matching online node in the Room.
Reload its charts in a fresh view. Reopen the original absolute interval
at the same resolution and compare the recorded completed buckets.
Then confirm new samples after restart. Record operator confirmation
and the private comparison separately. Hold on missing evidence. A gap
during the planned stop is distinct from loss of earlier data.
Repeat the LAN socket, TLS, denial and co-resident checks after five
minutes of stable online operation. Verify independent expiry monitoring with the owner.
Only after acceptance enable the service if approved and verify effective
enablement. Verify the Agent was disabled before this operation. Use
`systemctl enable netdata.service` without another start. Require
`systemctl is-enabled netdata.service` to return enabled, verify that the
multi-user.target.wants link resolves to the reviewed unit and record
its identity. Require active state, unchanged PID, no automatic restart,
the same Cloud identity, LAN socket checks and healthy co-resident
services after enabling. Keep both updater units masked and all holds
in place. Retain the original until final verification completes.

#### Recover a failed activation

Stop progression on drift, loss of visibility, exposure, failed claim,
unplanned restart, missing history or regression. On the same admitted
boot and verified host, stop the Agent. Compare the enablement links
with admission and remove only the confirmed new link if present.
Reload systemd after link changes. Confirm no residual enablement,
then restore its persistent mask and check inactivity, zero listeners, updater
masks, holds and prior services. Restore the W-029 original only while
masked and stopped over an exact W-035 bootstrap or LAN candidate. Preserve foreign state on drift. Verify
the restored digest and permissions before retiring owned staging.
After transport loss or boot change use
console reconciliation before mutation. Remove only identified bootstrap
copies. Preserve private logs, database, credentials and Cloud identity.
A remote node may remain registered and offline. Reconcile it with the
operator before retrying. Do not delete, reclaim, purge, alter other
wildcard consumers or weaken TLS. Escalate suspected exposure promptly.

### Constrained Kuma Child

Use [the Pi 3 inventory](../ansible/kuma.ini) and
[masked installation](../ansible/kuma.yaml) only for j2-svpi3bmf.
The pilot installer remains specific to the Pi 4. Check the
[admission record](../../changes/2026-12-14-netdata/RESULT.md#pi-3-masked-installation)
before reusing the 2.13.0 selection. Review the package set, privileges
and limits again after OS, workload or Agent changes.

1. Follow the package selection procedure above. Bind the 24 verified
   archives, 48 ordered actions, three roots, source files, rendered
   Child configuration and trusted public CA in a private review.
   Generate a unique stream credential. Keep the controller directory
   private and each rendered file mode 0600.
2. Verify hostname and host key. Capture the current boot. Use a new
   root-only directory under /var/tmp. Verify the transferred archive
   before unpacking. Check the staged helpers against the reviewed
   sources before invoking kuma_child.py prepare with the admitted boot
   and review digest. Keep the original package inventory off host.
3. Attend one approved play. Before package entry require 256 MiB
   available, 8 GiB free, temperature below 75°C, unchanged Kuma
   invocation, no new swap-out or OOM and a responsive local endpoint.
   The limits preserve room for Kuma and unpacking on this constrained
   host. They do not establish capacity with the Agent running.
   During package installation record swap-out growth separately.
   Aaron accepts a transient installation spike. Require no OOM or
   Kuma restart, unchanged capacity limits and no further swap-out
   across the five-minute post-installation observation. Report any
   threshold failure even when recovery succeeds.
4. On interruption check the boot, package logs, control identities
   and entry marker before recovery. Before entry restore only unchanged
   controls. After entry never interrupt dpkg. Keep the masks and pause
   updates until every family hold is verified. Preserve staging and
   involve the console operator on drift or uncertain recovery.
5. After restoration verify holds, masks, files, timers and Kuma again
   after five minutes. Retain the private state and remove only verified
   scratch. Review the complete Parent peer list separately before
   enabling any stream. Never replay an existing operation.

## Install masked proxy Children

Use the [proxy inventory](../ansible/proxy.ini) with the
[proxy play](../ansible/proxy.yaml) and an explicit single-host limit.
Start with pihole00 when it is standby. Advance to pihole0 only after
both peers and all four VIPs pass independent checks.

1. Verify the [source policy](../../../homelab-network/host-network/netdata/README.md)
   and assemble each [private review](../proxy_review.py). Check the
   signed Bookworm index, 23 archives, 46 ordered actions, unique
   credentials and CA. Preserve each reviewed digest separately.
2. Bind the host key, hostname and current boot. Extract the reviewed
   inputs as root with tar --no-same-owner in a new root-only directory
   under /var/tmp. Otherwise tar can restore workstation numeric owners.
   Check ownership and every file digest before invoking proxy_child.py
   prepare with the boot and review digest. Verify the exact simulation.
3. Apply the same interruption controls as for the Pi 3. Preserve masks,
   verify 18 holds, remove the temporary startup denial and verify APT
   timer restoration. Check at least 2 GiB available, 8 GiB free, below
   75°C, unchanged service invocations and no OOM at both ends of the
   five-minute observation. These proxy checks do not measure swap growth.
4. Retain state privately and retire only matching installer files.
   Keep the Agents masked until receiver enrollment. Check permanent
   IPv6 sources, existing streams and dashboard isolation before the
   [workload checks](../workloads/README.md) and dedicated HA handoff.

## Held Agent maintenance

On Aaron's workstation use `python3 -B netdata/fleet_upgrade.py` from
Monitoring for a read-only comparison. Keep all holds and updater masks
between releases. Update HOSTS and stream peer checks when enrolling hosts.
Require Python 3 with python3-apt on each host and working batch SSH from
the user service. After verifying host access, create the user-only
~/.local/state/netdata-release directory with mode 0700. With only the
reviewed SSH identity loaded, run
`python3 -IB netdata/bind_release_agent.py --enroll` once. This records
the public key without its comment. Source netdata/release-agent.bash at
the end of interactive Bash startup after loading the key. This refreshes
a private runtime socket link only for the pinned identity. After reboot
open an interactive WSL Bash session and unlock that identity. Check the
service journal after any missed run. Keep other user services unchanged.

Install the matching netdata-release.service and
netdata-release.timer under ~/.config/systemd/user and enable the timer.
The service runs reviewed checkout code. Protect the checkout and SSH keys.

Monday 09:15 America/Chicago starts the weekly check. The persistent timer
also checks eligibility each waking hour for catch-up. WSL must be running.
Read the user service journal if a host or J1-SVMF is unreachable.
A missing or older than eight-day local index timestamp needs investigation.
The timestamp measures local metadata change. A quiet upstream may have
an unchanged index. Verify signed metadata before assuming a missed release.
A failed fleet sample is reported once. The next successful weekly check
reports recovery. A pending.json under ~/.local/state/netdata-release
means delivery is uncertain. Reconcile the relay and recipients before
promoting the matching pending record to last.json. Never resend blindly.

### Attended patch upgrades

1. Qualify a signed same-series patch against each host using the existing
   package review. Stop on new dependencies, suite changes, mixed versions
   or extra actions. Review the entire 18-package set per host. Stage a
   new root-owned 0700 /var/tmp/nd-review.* directory per host. Include
   upgrade_wave.py, parent_host.py, release_probe.py, the reviewed start
   denial script named deny and the signed archives under cache only.
2. Supply review JSON with kind held-patch, node, previous, target,
   packages keyed by package name with SHA-256 values, files and config
   digest maps including both configuration files, and delta containing
   the exact simulated Inst and Conf lines. The private wave JSON contains
   target and hosts in Parent, Pi 4, Pi 3, standby pihole00 and primary pihole0 order. Each host has stage and
   review, the latter the exact UTF-8 text of the host review. Verify the
   candidate and command against the independent maintenance record.
3. Run `python3 -B netdata/fleet_upgrade.py WAVE REVIEWED_SHA256`
   interactively under the approved maintenance window. Review the preview.
   Enter cancels by default. APPLY consumes the wave before admission.
   Each Agent stops for a cold archive and extraction check. APT timers
   pause, startup is blocked and holds are restored after installation.
   Confirm advancing Parent charts and workload health before continuing.
4. On error stop, check the host, markers, timers, holds, policy and backup.
   A lost SSH session leaves the operation uncertain. Preserve containment
   after uncertain package entry. Follow the recovery review before any
   restart or restoration. Rebase W-006 after the final Parent restart.
   The patch path awaits its first real release qualification. Never reuse
   the enrollment wave.

### Proxy receiver enrollment

For the initial two-proxy expansion only, compare both current Parent
files byte for byte with the approved two-peer rendering. Back them up
privately. Render four peers with the two permanent ULA sources and
verify the existing keys and dashboard access remain unchanged.
[The receiver helper](../proxy_receiver.py) expects the admitted boot,
reviewed packet digest and a private JSON array on stdin containing the
before and after file maps with base64 values. Bind the helper separately.
It restarts Netdata and checks the two original streams. Never replay
it against a four-peer receiver. Verify alarm recovery before activating
each new Child and check HA via the Network procedure. Rebase W-006
after a Parent restart. Verify the signed system APT index separately
because offline installation uses temporary lists.
