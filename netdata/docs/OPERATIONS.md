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
See the [pilot observations](../../changes/2026-12-14-netdata/WORK.md#pilot-read-only-baseline).
This minute detects immediate pressure only. For comparison use matched
24-hour windows with the same cadence and scheduled jobs, including
backups. Report missing intervals, peak and p95 CPU, minimum available
memory, swap activity, disk growth, I/O pressure and service latency.
Agree numeric limits and a free-space reserve from actual observations
with the operator. Hold on missing coverage or unexplained pressure.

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

Run this before the measured day to avoid counting temporary staging
as ordinary disk traffic. Recheck the private receipt and all four
members against the [reviewed comparison](../../changes/2026-12-14-netdata/WORK.md#pilot-comparison-and-observation-review).
Compare the staged reader with repository source. Recheck the signed
closure, expiry and current origin metadata. If an index or package
changed, stop and requalify the affected inputs. Keep the consumed
Parent operation separate.

After explicit authorization use the reviewed host keys and
ama@10.1.2.170 with strict noninteractive SSH. Pass the reviewed
native_compare.py source to isolated Python as root with the SHA-256
of manifest.json followed by --pilot. Connect the entire pilot.inputs
stream to descriptor 3 on the privileged Python process. Duplicate
stdin **after** sudo closes extra descriptors. The stream starts with
the exact newline-terminated manifest and carries the listed bytes
in order. Never run a package installer or refresh host indexes here.

Record start, exit, stderr and JSON events privately. Restrict staging
to one fresh /var/tmp/netdata-compare- directory. Allow 1 GiB and
15 minutes including cleanup. Require current service, inventory, APT
source, package audit and boot checks. Check all candidates and every
ordered action against the retained receipt. Require SSH status zero,
empty stderr, stage removal and unchanged baseline. Missing receipts
or loss of SSH leave cleanup unknown. Stop and reconcile the exact
path and host state before any further operation. Never delete by glob.

### Collect the paired pre-installation baseline

Keep an awake workstation with continuous LAN access. Use the private
review directory containing the two [controller](../pilot_observe.py)
and [sample](../pilot_sample.py) files and known_hosts. Verify source
against the repository. The following prints the input digest offline.

```bash
python3 -IB "$REVIEW/pilot_observe.py" "$REVIEW"
```

Only after approval for that digest, append --observe and the approved
digest. Capture private stdout, stderr and exit status. The foreground
process reserves observation.jsonl exclusively. Allow up to five minutes
to align, 24 hours of sampling and one minute for final readback.
No remote timer, file installation, workload injection or replay.
Stop with Ctrl-C if necessary. A stopped or incomplete file cannot
establish a continuous day. Preserve it for review.

Require the admission row and 289 consecutive paired records spanning
288 five-minute intervals. Check stable host boots, both HTTPS paths,
unit and workload continuity, backup triggers, results and completion
timestamps. A successful old result alone cannot confirm a new backup.
Correlate any writer interruption with the [Nautobot owner procedure](../../../homelab-server-configs/Nautobot/docs/OPERATIONS.md#production-pilot-observation).
A single sampled protection pause requires recovery at the next slot.
Retain failed probes and sensor gaps. Investigate missing jobs, changed
PIDs, OOM events, counter resets, latency regressions or lost coverage.

Use monotonic counter deltas within each unchanged service invocation.
Compare five-minute CPU busy excluding idle and I/O wait, available
memory minima, free bytes by filesystem, swap traffic, device busy
time, temperatures, process memory and per-family health latency.
Report workload peaks and p95 separately. Do not treat five-minute
samples as proof of shorter peak behavior or Nautobot owner acceptance.
Agree resource limits before installation. This pre-installation reader
expects the pilot Agent to be absent. Requalify its service checks for
the enrolled state before the later AC-011 comparison.

### Stage and verify the pair

1. Recheck all three [package roots](../manifests/packages.yaml) against
   signed Trixie indexes. Review the complete dependency and recovery
   set against installed state. The [comparison helper](../native_compare.py)
   defaults to svmf and 22 additions. Select the digest-bound pilot
   profile above for full native dpkg state and effective cached origins. Review exact actions and digests on each package change.
   The [Trixie projection](../../changes/2026-12-14-netdata/WORK.md#trixie-closure-and-workload-history)
   explains why matching a package count alone is insufficient.
   Preserve existing files, metadata, unit
   states, marks and explicit absences. Verify restore inputs. Keep
   the Agent inactive and masked through installation and readback.
2. Follow the private render procedure above. Use a fresh UUIDv4 for
   this pair only. Deliver only public CA roots to the Child. Keep
   stream.conf root:netdata 0640. Compare the zero-peer Parent render
   with live bytes. Permit only the new global source entries, stream
   allowlist and one receiver stanza. Leave dashboard sources, bearer
   protection, StatsD, storage and Cloud identity unchanged.
3. Revalidate Parent service and dashboard after the approved receiver
   restart. From the pilot check both address families with the Parent
   FQDN as SNI, chain and hostname verification on TCP 19999. Confirm
   the pilot cannot use TCP 19998 for dashboard data. Qualify plaintext,
   wrong UUID and untrusted CA rejection without sending a real secret
   in plaintext. Recheck the actual sender's TLS behavior and observed
   source. A successful TLS probe alone cannot prove Agent verification.
4. Start the unclaimed Child only after those checks. Require loopback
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

Observe both systems for 24 hours including scheduled work. Record agreed
limits and measured CPU, available RAM, swap, disk growth, I/O, gaps and
service health. During an approved short interruption keep the Child running
and verify history backfills after reconnect. Stop for resource exhaustion,
regression or exposure. Verify Munin, notifications and Nautobot independently.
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
[2.13.0 removal scripts](../../changes/2026-12-14-netdata/WORK.md#bounded-parent-operation-input-review)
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

Start from the [recovered W-034 state](../../changes/2026-12-14-netdata/WORK.md#w-034-activation-outcome).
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
   [W-035 digests](../../changes/2026-12-14-netdata/WORK.md#w-035-statsd-correction)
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
