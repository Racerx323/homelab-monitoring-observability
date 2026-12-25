# Netdata fleet transition

On 2026-12-14 the monitoring repository had an empty Netdata directory.
Server inventory listed seven ARM64 hosts across Bookworm and Trixie.
The [ledger](WORK.md) records the read-only Parent baseline. Preserve Munin, Kuma, notification services,
Nautobot, DNS HA and time service. Use the [governing design](../../netdata/docs/NETDATA_DEPLOYMENT_PLAN.md)
and [operations procedure](../../netdata/docs/OPERATIONS.md).

Qualify the svmf Parent first. Include Netdata in the existing Sectigo
wildcard renewal. The operator renews manually and provides the approved
svmf files. Verify the same certificate and
matching key on both Parent TLS listeners and public CA trust on each Child.
Onboard the dashboard through the existing
Caddy pair, verify both nodes before DNS publication, then accept the browser
alias. Qualify j2-svpi4mf next and enroll remaining hosts one at a time.
Caddy, network and DNS changes follow their owners' separate procedures.
Repository implementation grants no target or Cloud access. Record each separately
authorized operation, revision, inputs, consumption and private evidence in [WORK](WORK.md).
Stop on drift, exposure, failed recovery or regression and use the guide's recovery procedure.

| ID | Acceptance evidence |
| --- | --- |
| AC-001 | Review both guides, ownership, model validation and links. |
| AC-002 | Verify exact package delta and install and acceptance on fresh and existing systems. |
| AC-003 | Read back active Parent, database writes and history after restart. |
| AC-004 | Verify both proxies and DNS resolvers, then open [the dashboard](https://netdata.local.theama.co) over IPv4 and IPv6 with trusted TLS. |
| AC-005 | Verify Cloud login, denial of unauthorized data requests and blocked workstation access to Parent port 19998. |
| AC-006 | Prove encrypted streaming and rejection of plaintext and wrong keys. |
| AC-007 | Confirm Child loopback bindings and failed LAN dashboard requests. |
| AC-008 | Match every enrolled node once in Parent and paid Cloud Room. |
| AC-009 | Compare pilot metrics and authorized journal results with native observations. |
| AC-010 | Observe health checks and trained models on Parent. |
| AC-011 | Compare 24 hours of pilot measurements against agreed baseline limits. |
| AC-012 | Repeat each host owner's service checks before and after change. |
| AC-013 | Observe bounded stream interruption, backfill and verified recovery. |
| AC-014 | Reconcile accepted hosts and evidence for any exclusions with inventory. |
| AC-015 | Account for every finding and criterion in the ledger and result. |
| AC-016 | Withdrawn by Aaron. [Native database collection cancelled](RESULT.md#w-049-cancellation). Excluded from pilot and fleet acceptance. |
| AC-017 | Compare named Podman workloads, resource counters, state, health and freshness locally and on the Parent for each store owner. |
| AC-018 | Verify per-proxy request rates, status, latency, upstream health, reload and runtime metrics on the Parent with private administration preserved. |
| AC-019 | Account for every hardware and software integration before installation. Verify required per-instance data locally and on the Parent, including Unbound on every resolver. |

## Parent installation review

Review only [the svmf candidate](parent-review.yaml). It records repository
base commits, working-tree input hashes, the unclaimed configuration render
and archive hashes. No agent is enrolled by this file. It contains no
private credentials, installation authority or executable deployment bundle.

The [transaction binding](parent-binding.yaml) links the unchanged review,
native receipt, package comparison and controller checks. Use the
[bound admission procedure](../../netdata/docs/OPERATIONS.md#bind-the-native-receipt-and-recovery-baseline).
The binding neither grants execution authority nor substitutes for a fresh
host snapshot and verified recovery copies.

### Proposed change and limits

- Select J1-SVMF alone on Bookworm ARM64. Use the previously verified SSH
  identity for 10.1.3.83 and a newly admitted boot ID. Check both configured
  eth0 addresses, resources, clock, listeners, package manager activity,
  recovery access and current Apache, Munin, Apprise, Mailrise and Webmin
  state. Include any other observed co-resident services in readback.
- Review the 22 listed archives against the [recorded projection](RESULT.md#w-012-dependency-comparison).
  Netdata 2.13.0 and its dependencies add 174,915,098 archive bytes and
  605,986 KiB installed. No removals or upgrades are expected. Allow for the
  proposed 100 GB history budget and database overhead separately.
  Review package-created users, group access, setuid helpers and capabilities.
  The host's observed Debian-only candidate cannot supply this version.
- Bind dashboard access to the two measured IPv4 proxy sources only. Keep
  external access closed through bootstrap. Port 19999 has no enrolled peers.
  No proxy, DNS, firewall, Child, notification delivery or publication
  changes are part of this review. Parent Cloud registration requires
  explicit inclusion in a subsequent operation. Without it keep the Agent
  contained and do not claim completion.

### Protected handoff and execution boundary

1. Follow the [manual handoff](../../netdata/docs/OPERATIONS.md#verify-the-wildcard-handoff).
   Receive the operator-approved chain, matching key, trusted public roots
   and independent fingerprint through protected staging. Check validity
   at admission. The observed leaf expires January 19, 2027 UTC. A renewed
   leaf requires fresh verification. Record only protected references in the
   eventual operation. Keep the Space token entirely separate from the
   certificate and render. Verify the intended Space, Room, operator role
   and disabled outbound notifications before any authorized claim.
2. Recheck every manifest input and the full signed archive closure.
   Compare the target's ordered APT simulation with the reviewed package
   impact. Do not use workstation simulation lines as target receipts.
   Stop before installation on drift, unreviewed restarts or existing
   unmanaged state. Verify rollback copies and their readability first.
3. The future caller must own the [installation sequence](../../netdata/docs/OPERATIONS.md#install-one-host),
   including masks, package-start denial, restart controls, pre-change
   package selections, APT sources, trust, holds and their restoration.
   Preserve existing automatic security maintenance. Check actual key access
   after package-created group changes and before configuration transfer.
   Record the exact caller, private inputs, recovery materials and authorization
   before invoking any change. Use one bounded operation for the approved host.
4. Check dpkg audit, package delta, effective Agent and updater state,
   listener restrictions, health, database writes and retained history.
   Confirm an approved claim survives restart without the bootstrap token.
   Verify the served certificate on both ports and unchanged co-resident
   services. Keep W-015 open until key permissions, expiry monitoring,
   renewal and recovery are proven. Browser and pilot criteria follow later.

### Stop and recover

- Before mutation retire only owned staging. After temporary controls are
  installed, reverse those changes using recorded original state even if
  APT never starts. Do not remove an existing administrator mask or policy.
- On a partial install, failed claim, wrong listener, TLS failure or service
  regression, stop expansion. Contain the Agent, preserve logs and inspect
  dpkg state and the actual delta. Restore temporary package policies and
  timers when safe. Keep updater containment until disposition is known.
- Restore prior trust, configuration, holds and source selections from the
  verified copies. Remove only operation-added packages if the approved
  reverse simulation proves no unrelated impact. Verify the Agent is inactive
  before removal. Exclude purge because the reviewed 2.13.0 postrm deletes
  the database and cache. Recheck these scripts when the package changes.
  See the [recovery findings](RESULT.md#bounded-parent-operation-input-review).
  Never use broad autoremove,
  delete databases or remove Cloud identities as implicit rollback.
- Recheck package integrity, boot continuity, listeners and prior service
  health. Record residual accounts, overrides, holds, archives, keys and Cloud
  registration privately. If safe reversal cannot be proven, retain containment,
  preserve evidence and require manual reconciliation before retrying.

### Contained installation window

Propose one attended attempt on pi@10.1.3.83, ending with the configured
Parent inactive and all three units persistently masked. Steps involving
activation in the broader plan belong to a later decision. Use the exact
[review](parent-review.yaml) and [binding](parent-binding.yaml) recorded
in [WORK](RESULT.md#w-028-and-w-029-transaction-binding). Bind the final
calling play, inventory, protected input references and this plan by digest
before approval. Record consumption before the first connection.

These proposed limits apply only to the masked install. They allow for the
reviewed package footprint and reserve time for cleanup. They do not certify
capacity for collection.

- Allow 45 minutes from admission, including 15 minutes reserved for
  verification and recovery. Start no package transaction after minute 20.
  At minute 30 stop forward work. Never interrupt active dpkg to meet a
  deadline. On overrun record the running job and hand off to the attending
  operator without retrying or assuming cleanup.
- Limit target scratch to 2 GiB including cache, lists and backups. Require
  at least 4 GiB free on each affected filesystem and 2 GiB available RAM
  before staging and again before APT. Check for swap activity, I/O errors
  and service degradation against a fresh one-minute baseline. Hold on
  pressure, failed probes or inadequate backup space.
- Verify known host key, target facts and current boot before changes.
  Confirm independent recovery access. Record effective unit states, timers,
  listeners, failed units and owner health probes for the services above.
  Use local checks without sending notifications. Stop on unexpected
  installations, package jobs, policy files, helper markers or key access.
- In private storage capture the independent package inventory, selections,
  automatic marks, holds, sources, keyring, account and group state, unit
  overrides, masks, timers and affected configuration. Record absence per
  path. Compare each copy and its metadata to the original and verify a
  private restore readback before changing persistent state. Keep the
  operator's wildcard key out of evidence and backups.
- Reconcile fresh isolated signed indexes with every archive. Quiesce only
  the approved idle APT timers, record ownership of every change and verify
  masks before publishing the scoped source and keyring. Require the same
  signed candidates under the actual install configuration and the exact
  offline simulation. Follow the [guarded import](../../netdata/docs/OPERATIONS.md#install-one-host)
  once. Recheck boot continuity before key placement and at closeout.
- Compare the entire inventory with the original plus exactly 22 additions.
  Hold only the 17 reviewed Netdata packages. Verify configured files,
  restricted key access, policy absence, clean package audit, inactive
  masked units and closed ports. Restore prior timer state when safe.
  Repeat the service checks immediately and after five minutes. Retire
  owned scratch after readback and retain protected recovery evidence.

On failure before APT, verify unchanged package state before restoring
owned files, masks and timers in reverse order. After APT starts or if
its outcome is unknown, follow [Stop and recover](#stop-and-recover).
Keep masks in place. Account for any transferred key and temporary copies.
On interrupted transfer verify ownership and identity before removing
any operation-created copy. Escalate suspected exposure to the wildcard
owner. Permit reverse simulation only for a verified complete install.
Actual removal, purge, reboot and retry are outside this proposal.

## Parent activation and Cloud registration

W-034 is consumed. For a separately approved reconnect use the retained
identity and [W-035 candidates](RESULT.md#w-035-statsd-correction). No new
claim, token or node creation. Use the [activation procedure](../../netdata/docs/OPERATIONS.md#activate-the-installed-parent).
Bind the W-029 installed state, approved operator and private Room reference,
source hashes, proxy host identities, recovery access, network isolation
evidence and window to a new operation. No prior authority carries forward.

- One attended 45-minute window. Allow one isolated reconnect on J1-SVMF, one planned
  Agent restart and conditional enablement. While masked install only
  the corrected loopback configuration.
  Check native socket ownership and refused TCP connections from both
  proxies during bootstrap. After verified reconnection use the
  planned stop/start to install the corrected LAN configuration while
  stopped. Reject extra TCP or UDP sockets, including 8125. Restore
  W-029 original bytes only during stopped, masked recovery. Include read-only TLS and
  signed-out checks from the two existing proxies and direct denial
  checks from the operator workstation. No Caddy, DNS, firewall, route,
  notification, account administration or Child changes.
- Repeat W-029 service and pressure checks over one minute. Verify the
  100 GB history budget plus 20 GB proposed reserve and at least 2 GiB
  available RAM. Stop on swap activity, kernel errors, pressure or service
  regression. Observe every minute and after each transition. Keep
  inbound access closed until reconnection and source isolation are proven.
- Start by minute 10. Require online identity within five minutes of start.
  Collect five minutes of samples before restart and observe five minutes
  after reconnect. Stop forward work by minute 30 and reserve the remaining
  15 minutes for recovery. No reboot, automatic re-claim or second attempt.
- AC-003, AC-005, AC-008 and AC-012 require durable local history, Cloud
  identity, denial of unauthorized data and preserved services. Verify
  W-015 served TLS on both ports from both proxies and expiry monitoring.
  No peer is enrolled. A denied streaming handshake leaves TLS unverified.
  Do not open streaming to qualify it. Browser, DNS, Child streaming,
  pilot collectors and model training remain separate acceptance work.
- On failure use [activation recovery](../../netdata/docs/OPERATIONS.md#recover-a-failed-activation).
  Restore the masked baseline without removing packages or Cloud identity.
  Record any remote registration, retained credentials and unresolved
  recovery privately. No activation acceptance on partial evidence.

## First Child enrollment

Scope the first enrollment to [j2-svpi4mf](../../../homelab-server-configs/inventory/prod/hosts/j2-svpi4mf.yaml)
and the matching receiver on svmf. Inventory describes a Trixie ARM64
Pi 4 with 8 GiB RAM and USB storage. The [DNS zone](../../../homelab-dns/Unbound/configs/pihole-local-zone.conf)
suggests 10.1.2.170 and fd36:5aa8:6971:1::170. Confirm both route sources
before rendering. Preserve the [Nautobot service limits](../../../homelab-server-configs/Nautobot/docs/NAUTOBOT_DEPLOYMENT_PLAN.md#runtime-memory-and-exposure).
Its five ceilings total 5504 MiB. The remaining nominal 2688 MiB includes
all other host needs and cannot establish an Agent budget.

1. Use the [accepted combined baseline](RESULT.md#pilot-installation-review).
   Recheck current health and available resources at admission. Agree
   limits before installation. No additional pre-installation day is due.
2. Review the Trixie transaction and first-start controls independently
   of the Bookworm Parent. Qualify a single-Child caller, protected
   inputs and rollback. Do not run the svmf installer or claim workflow.
3. Reuse the retained W-045 sender credential for the [single-peer review](RESULT.md#pilot-receiver-review).
   Under receiver authority compare both active svmf files with the accepted
   zero-peer inputs before any write. Preserve the claimed identity and
   verify authenticated dual-stack access after restart. Keep the Child
   masked until a separate activation decision covers runtime limits,
   observation and containment. Follow the [pair procedure](../../netdata/docs/OPERATIONS.md#stage-and-verify-the-pair).
4. Require AC-005 through AC-013, including the interrupted stream and
   24-hour comparison. Hold enrollment of other hosts on an unresolved
   access, workload, recovery or capacity result. Record observed
   package versions, retention and exceptions before AC-014.

Retain operator console access for both hosts. A live proposal must
identify affected services, exact inputs, available recovery time and
the approved interruption mechanism. Preparation grants no host access,
installation, restart, account action or outage.

### W-041 receiver decision

One attended attempt on J1-SVMF only. The [reviewed pair](RESULT.md#pilot-receiver-review)
adds one receiver for j2-svpi4mf. Follow the [pair procedure](../../netdata/docs/OPERATIONS.md#stage-and-verify-the-pair).
The sole Parent will briefly stop collecting, serving charts and reporting
to Cloud. Both proxies share that outage. Expect a sampling gap and
possible dashboard errors. No alternate Parent covers the gap.

**Window and coverage.** Start within ten minutes of Aaron's approval
and confirmation of attendance. Record the start and all deadlines before
first contact. Consume approval on first contact, even if admission fails.
Codex observes continuously. Aaron keeps an independent svmf console open,
a private copy of the recovery instructions and both browser sessions ready.
Verify console access and agree that Aaron takes over on loss of SSH or
the observer. No unattended interval or scheduled check-in. Defer if
coverage is missing. Record bounded, private observations at transitions
and every minute, including boot, PID, times, command status and failures.

| From first contact | Limit |
| --- | --- |
| By minute 10 | Finish admission and begin the planned stop or exit unchanged. |
| Within five minutes of stop | Restore service, original Cloud identity and both dashboard paths or begin recovery immediately. |
| By minute 30 | Complete checks after at least five stable minutes online. Any missing proof triggers recovery. |
| By minute 45 | Finish recovery and verification. Report residual failure to Aaron at the console and stop further changes. |

**Admission.** Verify pinned SSH keys and hostnames, current boot IDs,
svmf eth0 addresses and clock. Require continuity during this operation.
Use read-only checks on pihole0 and pihole00 for the proxy probes and
on j2-svpi4mf for both source routes, sender and CA digests, masks,
inactivity and zero Agent listeners. No pilot start or synthetic stream.
Check the private proposal manifest and W-045 handoff before use. Require
Netdata 2.13.0, unchanged package holds, unit and overrides, active and
enabled Parent, both updaters masked and inactive, telemetry opt-out,
approved TLS identity, no pending claim, no peers and no competing change.
Repeat the [Parent resource checks](#parent-activation-and-cloud-registration)
for a minute and compare Apache, Munin, Apprise, Mailrise, Webmin and
other active workloads throughout. Stop on pressure or regression.

**Before and after.** Record machine GUID, claimed node identity and one
online J1-SVMF in the intended Room. Aaron saves completed CPU and memory
points from the preceding five minutes with time, dimensions and resolution.
Use ordinary DNS and trusted HTTPS at [Netdata](https://netdata.local.theama.co)
in separate IPv4 and IPv6 sessions. Require both VIPs, authenticated charts
advancing and anonymous protected data denied. After reconnect reload,
match the saved points and confirm new samples on both paths. Repeat the
[proxy probes](../../netdata/probe_parent.py) from both expected sources
against both ports with the approved leaf, chain and hostname and exact
signed-out 412 responses on 19998. Require [workstation denial](../../netdata/check_ingress.py)
on both ports and families. Check all four Parent sockets against one
stable MainPID with the [LAN listener and UDP checks](../../netdata/bootstrap_parent.py).
Use the listener functions separately from the zero-peer CLI file check.
Reject StatsD, unexpected peers, restarts, new persistent errors or lost
history. Repeat after five stable minutes and after restoration.

**Change.** Compare both live files under /etc/netdata with the private
baseline, including regular file type and root:netdata 0640. Preserve
verified originals and metadata in root-only storage on svmf. Stage only
the two reviewed receiver files privately on the same filesystem. Verify
hashes, ownership and Agent readability. Recheck boot and originals.
Stop netdata.service once, verify inactivity and closed sockets, then
atomically replace each file while stopped. Journal each transition.
Verify the complete receiver pair before starting once. Require a new
PID, unchanged enablement and no automatic restart. Keep database,
claim, certificates, packages, DNS, Caddy, firewall and notifications
unchanged. No reboot, re-claim, extra correction or retry.

**Recovery.** Before the stop, abort on mismatch and remove verified
staging only. After the stop, any failure or lost coverage triggers
immediate recovery. On observer loss Aaron uses the console. Check boot
and job state before acting. Never race an outstanding job. Stop a failed
candidate if running. Use [recovery_state](../../netdata/prepare_peer.py)
and the operation journal. With the baseline intact skip writes. For the
exact receiver pair restore both saved originals. For a partial replacement
hold startup until console reconciliation proves each changed file matches
its journaled replacement and the other its original. Restore only proven
changes. On unknown drift or boot change freeze writes and escalate.
Verify the complete original pair and permissions before one recovery start.
Require the pre-change checks, zero streams and restored dashboard.
Keep failure and recovery outcomes separate. Remove verified temporary
copies after acceptance or verified restoration. Secure unresolved evidence.
The pilot stays masked even on success. Sender TLS and rejection tests,
runtime limits, activation and observation require a separate decision.

### Pilot collector requirements

For AC-009 use the [pilot selector](../../netdata/docs/OPERATIONS.md#select-pilot-workloads)
after masked installation and before starting the Child. Match each
workload independently to its payload. Verify two or more simultaneous
CPU and memory samples across a minute using the same timestamps,
units, cgroup level and memory accounting. Account for cache and CPU
normalization. Reject missing, duplicated or aggregated workloads.
Require a separate successful Nautobot HTTPS job and journal checks.

AC-009 retains CPU and memory checks for all five workloads, including
the PostgreSQL and Redis containers. These use kernel counters. Aaron
[cancelled native database monitoring](RESULT.md#w-049-cancellation)
for technical reasons. Do not provision database jobs, observer accounts,
socket access, relays or adapters. AC-016 no longer gates rollout.

### W-041 next pilot scope

**Proposed only.** One continuously attended diagnostic window. The
[earlier start](RESULT.md#child-activation) is consumed. A new decision
must cover discovery on j2-svpi4mf, read-only checks on svmf, conditional
replacement of the Child's netdata.conf, one start and mandatory recovery.
No use of the previous launcher or reservation. The
[local review](RESULT.md#w-041-bounded-pilot-review) is not a fresh render.

| Deadline from first SSH contact | Action and stop |
| --- | --- |
| Before contact | Aaron has an independent Child console, recovery instructions, both signed-in dashboard sessions and separate restricted and signed-out sessions. Confirm sensitive access and disabled notifications. Codex maintains observation. Defer if attendance or containment is unavailable. |
| By minute 15 | Complete admission and verify the candidate and recovery copy. On mismatch leave the original masked installation alone. |
| Within five minutes of the single start, by minute 30 at latest | Establish containment, one encrypted peer, authenticated inbound status and both dashboard views. Stop immediately on failure. |
| By minute 30 | Complete the comparisons below. Begin recovery even on success. Missing evidence stays open. |
| By minute 45 | Finish restoration and verify both hosts. Hand off immediately to Aaron if observation, SSH or safe recovery fails. No deadline extension. |

Use the [attended caller](../../netdata/docs/OPERATIONS.md#attend-one-pilot-overlay-trial)
and its fresh review identity. Aaron holds the independent console and
takes over immediately on observer loss. The controller relinquishes
automated recovery on uncertain SSH execution. Do not race remote
service actions. All other recovery remains within the original clock.

**Admission.** Verify pinned SSH identities and hostnames. Capture both
current boots and require continuity throughout. Compare the installed
2.13.0 binary and configuration with reviewed inputs. Verify inactive
persistent mask, no Agent process, listener or connected Child, updater
masks, claim isolation, telemetry settings, Parent identity and health.
Confirm that the authenticated Parent streaming function is accessible
before starting. Check both routes, TLS, containment and disposable
negative probes as in the [previous window](#w-041-attended-child-activation).
Reuse the [sender trust trial](RESULT.md#w-041-sender-trust-trial) only
for unchanged sender code and trust policy. Never alter live trust.

Use a fresh masked minute and paired samples about every minute thereafter.
Retain the [resource thresholds](#approved-masked-installation-limits)
with **12 GiB free throughout** on the Child. Keep at least 2 GiB available
and 120 GB free on svmf. Require no protection overlap, throttle, new swap
activity, OOM, workload transition, failed health probe or Munin regression.
Exclude a scheduled backup conflict over the full window. Check each
host against its admitted boot and the Child against its expected phase.
Do not evaluate a mixed masked and running pair as a steady interval.
Compare counters across transitions too. Record Agent CPU and memory
separately. Stop if readings are missing or limits fail.

Use the [locally qualified checks](RESULT.md#w-041-and-w-048-local-procedure-checks)
for each attended interval. Retain all phase boundaries and collect the
final masked sample without delaying an immediate stop. A missed interval
leaves evidence incomplete even when containment succeeds.

**Only permitted configuration difference.** Follow the
[selector procedure](../../netdata/docs/OPERATIONS.md#select-pilot-workloads).
Capture the rootless UID, full IDs, PIDs, restart counts and unified paths
for web, worker, scheduler, PostgreSQL and Redis. Match each ID to its
own payload suffix. Recheck before replacement, before start and through
sampling. Stop on any change. Do not refresh a candidate mid-window.

Render privately from the unchanged peer input. Require the reviewed
original plus exactly one cgroup selector with the five exact paths in
role order ahead of all unchanged defaults. Reject any other delta,
including sender, trust, HTTP job, Parent or package changes. Compare
the candidate against that independent construction before use. Record
identities privately. Require a regular, single-link,
root:netdata 0640 original with expected contents. Save and read back a
protected copy accessible from the console. Prepare a same-directory
temporary file with preserved metadata. Recheck destination identity
and content immediately before atomic replacement. Verify after replacement
while still masked. Unmask and start only netdata.service once, without
enabling it at boot. No retry, reboot, package or database work.

**Runtime.** Keep the original loopback-only bindings, both LAN denials,
StatsD closure, updater masks and no direct claim. Correlate the
[authenticated inbound row](../../netdata/docs/OPERATIONS.md#verify-the-authenticated-stream)
with the live socket pair. Aaron verifies both ordinary DNS sessions,
node counts and role-specific journal outcomes. Codex compares the
[workload and HTTP readings](../../netdata/docs/OPERATIONS.md#compare-pilot-access-and-workload-charts)
using three synchronized boundaries spanning at least a minute. Record
UTC and monotonic times, full payload identities and memory.stat alongside
native counters. Check disk, network, health and ML state. Keep raw
credentials, journal text and browser responses out of evidence.

**Mandatory restoration.** On failure, observer loss or completion,
stop and persistently remask the Child even if unmasking was the last
completed action. Aaron takes over at the console on connection loss.
Verify inactivity and no residual process before restoring files.
If the original is intact, leave it alone. If the file matches the
verified candidate and metadata, atomically restore the verified original
and check bytes and metadata again. On unknown drift, changed boot or
unverified backup, do not overwrite or retry. Maintain containment and
escalate immediately. Verify zero Child listeners and streams, updater
masks, unchanged peer and trust files, healthy workloads, Munin, both
HTTPS probes, Parent identity and dashboard continuity. Remove only
verified operation staging after readback. Record test and recovery
outcomes separately. RAM history can be lost and an offline Room entry
can remain. No Parent revocation, backfill interruption, unattended
observation or fleet enrollment.

### W-041 attended Child activation

One attended start of the installed 2.13.0 Agent on j2-svpi4mf.
Use the private W-045 sender and accepted W-041 receiver unchanged.
Only observe svmf. No new claim, package changes, privilege grants,
outbound notifications, boot enablement or Parent edits. Expect a new
streamed Room entry and retained metrics. A stopped Child loses RAM
history and its offline entry may remain. No deletion.

1. Allow 45 minutes from first SSH contact. Finish admission by minute
   15, end forward work by minute 30 and reserve 15 minutes for recovery.
   Codex remains present. Aaron monitors both browser sessions and takes
   over at the independent console if SSH or the observer fails. Check
   pinned keys, names, current boots, installed files, masks, routes,
   backup timing, service state and telemetry controls. Stop on any
   unexplained change. No retry after a start.
2. Apply the [installation margins](#approved-masked-installation-limits)
   to a fresh minute and each runtime interval, including 12 GiB free,
   all five Nautobot workloads, no protection overlap and both health
   requests. Sample both hosts about every minute. Require stable
   workload PIDs, no new swap or OOM events, working Munin and no
   Parent regression. Preserve 2 GiB available and 120 GB free on svmf.
   Record Agent cgroup memory and CPU separately. These are observation
   thresholds, with no changes to systemd quotas or Nautobot.
3. From the pilot verify both routes, approved leaf, SNI and CA. Use
   disposable identifiers only for rejection checks. Require plaintext,
   a wrong stream UUID and an unrelated trust root to fail. Require no
   dashboard data from either backend and no stream on 19998. Compare
   actual sender TLS evidence with the verified installed configuration
   and Parent peer. A client trust failure alone cannot prove Agent
   enforcement. Retain any unproven negative case explicitly.
4. Follow the [pair checks](../../netdata/docs/OPERATIONS.md#stage-and-verify-the-pair).
   Unmask and start only netdata.service once. Within five minutes
   require loopback-only sockets, no StatsD, inactive updater masks,
   no direct claim, one encrypted stream and one matching Child. Verify
   both LAN families deny Child access. Compare two HTTP job cycles,
   CPU and memory against native five-workload deltas, disk, network,
   health and ML state. Aaron checks both dashboards and compares a
   recent known journal event by unit and time with native evidence.
   Require signed-out and restricted-role denial. Keep log contents
   private. Distinguish unavailable data from denial.
5. Stop and persistently remask on failure, observer loss, resource
   breach or end of attended testing. Verify inactivity, no sockets or
   streams, unchanged files, healthy workloads and retained Parent
   access. Preserve the failure and escalate any incomplete containment
   to Aaron. Parent revocation requires separate scope. No unattended
   operation until supervision and the enrolled-day plan are qualified.
   Do not interrupt the stream for a backfill test in this window.

### Pre-installation limits

W-044 compared the native transaction without installing anything.
W-043 stopped during scheduled Nautobot protection. The operator
accepted the incomplete paired series alongside earlier measurements.
Preserve the [failure and recovery](RESULT.md#w-043-reassessment).
Neither operation may be replayed on its original approval.

W-045 uses one conditional approval for one attended masked installation
on j2-svpi4mf. Include preflight, one private staging area, native simulation,
conditional installation, readback, cleanup and bounded recovery in the
same proposal. The [native check](../../netdata/docs/OPERATIONS.md#compare-the-trixie-transaction)
runs inside the package window. Retire the separate comparison request.
Any mismatch ends the attempt before package application. Restore owned
temporary changes and account for residual state. Review the
[exact Trixie additions](RESULT.md#trixie-closure-and-workload-history)
and [operator checks](../../netdata/docs/OPERATIONS.md#stage-and-verify-the-pair).
Allow no upgrades, removals during installation, service starts, changes
to Nautobot, Parent edits or Cloud claim. Plan for 175,504,006 archive
bytes and 612,901 KiB installed plus staging, recovery and free-space
reserve. Stop on drift or uncertain containment. Require verified
recovery inputs and an attended window before any live change.

### Pilot enrollment decision

**[Executed December 16](RESULT.md#persistent-pilot-enrollment). No replay.** One attended enrollment of j2-svpi4mf
with read-only checks on svmf. Aaron provides the independent Child
console and authenticated dashboard checks. Codex conducts admission
and start. Aaron owns ongoing response and the next-day review. No
expected Nautobot outage. The Child adds load on both hosts. Three
writer charts may stop updating after protection.

| Phase | Scope and decision |
| --- | --- |
| Before contact | Start within ten minutes of explicit approval and attendance. Consume one attempt at first contact. Allow 45 minutes including diagnostics and safety action. Avoid both protection windows during setup. Use fresh private evidence and the [enrollment procedure](../../netdata/docs/OPERATIONS.md#enroll-the-pilot-child). |
| By minute 15 | Read current state on both hosts. Verify identities, resource margins, five workloads, original files, service health, available history, recovery access and coverage. Reject drift before application. |
| By minute 20 | Back up and conditionally replace only the Child netdata.conf. Unmask, verify inactive and disabled, then request one start. |
| Within five minutes of start | Require one authenticated encrypted peer, loopback-only Child access, advancing charts on both dashboard sessions and unchanged application health. |
| By minute 30 | After five stable minutes and verified safe operation, enable netdata.service at boot without another start. Verify enablement, unchanged invocation and handoff. A failed check pauses progression for diagnosis. |
| By minute 45 | Record both hosts’ state, any fault and any containment. Escalate uncertainty immediately to Aaron. No extension or second manual start. |

If setup misses a deadline or fails a check, halt forward changes.
Record configuration, mask, running state, invocation and enablement
separately. Retain safe partial state for diagnosis. No accepted
handoff means no enrolled-day clock. Aaron takes over unresolved
faults at the deadline. No automatic replay.

**Operating state.** Leave the enrolled Child running and enabled
after the review. Preserve the package restart policy. No planned
reboot. An unexpected boot change ends the affected observation
segment. Reconcile identities, service state, payloads and chart
freshness before proceeding. Enablement alone cannot prove boot success.

**Authority boundary.** Include read-only diagnosis, conditional
Child containment during setup and the first day, and read-only
verification at review. Aaron takes over at the console on loss of
control. Preserve configuration, logs and measurements on ordinary
failure. Diagnose and prepare the smallest forward fix. No automatic
disable, mask or file restoration. Stop the Child promptly for unsafe
exposure, a damaging restart loop, resource exhaustion or service harm
attributable to the Agent. Disable boot startup only if automatic return
would recreate the hazard. Verify containment and service health within
15 minutes of detection or escalate immediately if blocked. No package,
quota, updater, sender, receiver, trust, Cloud, DNS, Caddy, Nautobot or
backup changes. No new alert sends or scheduling. Preserve the accepted
baseline. Follow the [day criteria](#native-history-and-enrolled-day).

### Native history and enrolled day

Aaron approved using Netdata history for AC-011 and existing Uptime
Kuma alerts for Nautobot availability. Retain AC-012 service checks.
Retire the separate paired sampler, custom supervisor proposal and
W-050 dependency. Preserve the original diagnostic and its outcome.
The [single enrollment decision](#pilot-enrollment-decision) covers
startup, enablement, diagnosis, conditional containment and read-only
review together. It does not schedule a reminder.

1. Use the [tested overlay](../../netdata/docs/OPERATIONS.md#select-pilot-workloads)
   with five fresh payload paths at admission. Preserve the sender,
   receiver and unrelated exclusions. Reject ambiguous or stale paths
   before start. Leave scheduled protection unchanged.
2. Check the [attended margins](#w-041-next-pilot-scope) for safe
   admission on the shared host. Aaron confirmed Uptime Kuma alerts
   for Nautobot outages. A missing chart or lost stream alone is a
   data gap. No separate telemetry watchdog or quota change is proposed.
   Retain independent response coverage where service safety depends
   on timely intervention. Defer unsafe exposure if coverage is absent.
3. In an authorized attended start, verify host and boot identity,
   original configuration and recovery access. Check both hosts and
   services, one encrypted peer, private Child listeners, authenticated
   dual-stack access and all five advancing workload charts. Confirm
   history retention, resolution and Agent accounting on both nodes.
   Agree the review time and end state before handoff.
4. Start the review interval at verified handoff in UTC. Evaluate the following
   24 hours including scheduled work using the [operator procedure](../../netdata/docs/OPERATIONS.md#evaluate-the-enrolled-day).
   Aaron owns the review at the end of that interval unless explicitly
   reassigned. A reminder requires separate scheduling approval.
   No workstation sampler, fixed sample count or repeat baseline.
   Include [W-051](RESULT.md#w-051-evaluation-decision) in this review.
   A workload chart gap alone holds coverage acceptance and fleet
   expansion. Preserve the day and investigate without stopping the
   Agent solely for that gap. Do not silently update paths or restart.
5. Apply the [enrollment failure policy](#pilot-enrollment-decision).
   Preserve the original failure even after recovery. Hold affected
   acceptance for missing evidence or failed checks. Keep AC-010
   training, AC-013 interruption and fleet expansion separate.
   Never repeat the day automatically.

### Approved masked installation limits

Aaron approved these limits on December 15, 2026. They are admission and stop
criteria for j2-svpi4mf while the Agent stays masked. They do not
approve runtime overhead or replace the Nautobot owner's requirements.

| Check | Approved boundary | Basis |
| --- | --- | --- |
| Available memory | At least 3 GiB | Twice the 1.5 GiB workload floor, below the 5,868 MiB historical minimum available |
| Space | At least 12 GiB free before entry, preserve 10 GiB | Allow up to 2 GiB combined for archives, staging, recovery and installed growth on the same filesystem |
| Host CPU | Below 70% busy | Observed five-minute peak 55.83% |
| Device and CPU wait | Below 20% disk busy and 5% I/O wait | Observed pilot peaks below 2% and 0.3% respectively |
| Temperature | Below 75 °C, no throttling | Earlier peak 61.84 °C, margin before the owner's 80 °C sustained limit |
| Nautobot HTTPS | Both families HTTP 200 within one second each | Slowest successful paired pilot probe 294 ms |

Require no new swap traffic, OOM, unexpected workload restart or failed
unit. Exclude scheduled protection from the installation window. Leave
the job and timers alone. Allow for recovery before the next scheduled
job. Confirm actual mount layout and free space including staging paths.
Review these margins on any workload, hardware or transaction change.
Use the [installation procedure](../../netdata/docs/OPERATIONS.md#qualify-the-masked-child-installation).

### Conditional Child window

One proposed attended attempt covers only j2-svpi4mf. Use the
[pilot play](../../netdata/ansible/pilot.yaml) and [operator procedure](../../netdata/docs/OPERATIONS.md#qualify-the-masked-child-installation).
A reviewed private draft does not authorize execution. Aaron must be
present with console recovery. Keep continuous controller and console
coverage through final readback. Defer on absent coverage. No unattended
handoff or background retry.

Allow five minutes to enter the agreed start window. From reservation
allow 45 minutes total. Limit preflight and dpkg entry to the first
20 minutes, verify installation and holds by minute 30, and reserve the
remainder for timer restoration, five-minute observation and recovery.
Limit staging to 1 GiB within the approved combined disk budget. Use one
private archive cache and isolated APT lists. Refresh authenticated
metadata without updating host lists. Check every selected archive.
Stop for diagnostics, package drift or loss of observation.

Temporary effects include private files, stopping active APT timers and
installing the start denial. Persist the signed origin and key, exactly
23 additions, the package account, approved plugin permissions, 17 Netdata
holds, reviewed configuration, protected sender credential, public CA
and three inactive masks. Neither Nautobot nor the Parent is a deployment
target. No activation, sending, enrollment, purge or automatic removal.

Before dpkg entry restore only verified owned changes after checking
inventory and boot. After entry contain any partial transaction. Keep
updates paused until holds are proven. Never interrupt dpkg at a deadline.
If safe restoration cannot be verified, preserve staging and control
records and transfer diagnosis to Aaron at the console. No retry,
replacement package or broader repair falls within this operation.

## December 24 expansion decision

Aaron accepted the measured pilot with its recorded limits and provisionally
approved expansion. Review seven continuous days of Parent memory as a
follow-up. Keep AC-013, peer health, host capacity and per-host approvals.
Pause further additions if memory pressure or service degradation appears.

### December 24 enrollment timing

Aaron chose earlier enrollment. Preserve earlier samples and restart
the seven continuous days of memory observation after the final Parent
restart. Update W-006 and the owned reminder from the observed restart.
Keep the current review while no restart has occurred. This timing
decision leaves host admission, package and HA controls in force.
