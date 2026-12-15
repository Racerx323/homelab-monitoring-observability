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
- Review the 22 listed archives against the [recorded projection](WORK.md#w-012-dependency-comparison).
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
  See the [recovery findings](WORK.md#bounded-parent-operation-input-review).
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
in [WORK](WORK.md#w-028-and-w-029-transaction-binding). Bind the final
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
identity and [W-035 candidates](WORK.md#w-035-statsd-correction). No new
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

1. Obtain a read-only admission snapshot on both hosts. Use the
   [pilot procedure](../../netdata/docs/OPERATIONS.md#prepare-the-first-child).
   Review comparable history and agree limits before commissioning.
   If representative observations are missing, arrange a bounded
   pre-change observation covering the missing workload.
2. Review the Trixie transaction and first-start controls independently
   of the Bookworm Parent. Qualify a single-Child caller, protected
   inputs and rollback. Do not run the svmf installer or claim workflow.
3. Under separate live authority, stage the contained Child first.
   Review the Parent change against its active zero-peer files. Verify
   the existing dashboard and Cloud connection after the receiver change
   before starting the Child. Preserve the original host identities.
4. Require AC-005 through AC-013, including the interrupted stream and
   24-hour comparison. Hold enrollment of other hosts on an unresolved
   access, workload, recovery or capacity result. Record observed
   package versions, retention and exceptions before AC-014.

Retain operator console access for both hosts. A live proposal must
identify affected services, exact inputs, available recovery time and
the approved interruption mechanism. Preparation grants no host access,
installation, restart, account action or outage.

### Pre-installation limits

The [two prepared operations](WORK.md#pilot-comparison-and-observation-review)
are independent. Run the native comparison before collecting the day
so temporary archive traffic does not affect the baseline. No live
operation is covered by preparation approval.

- W-044 allows one comparison on j2-svpi4mf only after authorization.
  Limit private staging to 1 GiB and 15 minutes including cleanup.
  Use cached APT lists, verified archives and simulation only. Stop on
  drift, diagnostics, expired metadata, unexpected selection, reboot
  or uncertain cleanup. No service action, installation or rollback.
- W-043 proposes one foreground controller run with 289 paired samples
  five minutes apart. First sample at the next boundary. Finish within
  24 hours and six minutes including alignment and readback. Each slot
  permits one SSH call per host with a 30-second remote timeout and a
  42-second controller timeout. Limit HTTP requests to one ordinary
  GET per address family per sample for each host's designated endpoint.
  No persistent host changes, Cloud operations or backup triggers.
  Stop on an identity change, missed slot, failed critical checks or
  loss of control. Preserve partial evidence. Require actual coverage
  of scheduled work and operator review of agreed limits before install.
