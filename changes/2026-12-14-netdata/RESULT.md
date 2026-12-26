# Change result for the Netdata fleet

## Outcome

**Verdict pending.** December 14–15, 2026 CST. J1-SVMF was installed,
claimed, restarted and enabled. Caddy and DNS served the authenticated
dashboard over IPv4 and IPv6. The [first pilot](#child-activation) missed workload charts. The [attended diagnostic](#w-041-attended-outcome) passed and restored the original masked installation. No fleet
capacity or recovery conclusion follows from the Parent result.

[Execution decisions](WORK.md#execution-record) identify consumed
operations. The December 14 implementation is recorded at 4535aec.
Subsequent tests used the December 15 working tree based on 506a66d.
These revisions identify source history. The private attempt manifests
identify the bytes executed on hosts.

## Work products and evidence

| Task or attempt ID | Deliverable or observation | Source, revision, scope and date | Artifact or evidence reference |
| --- | --- | --- | --- |
| W-001–011 | Inventory, roles, installation tasks and operator guides | December 14, monitoring and server checkouts | [Foundation](#foundation) |
| W-012–016, W-020–030 | Signed closure, handoff and contained install | December 14, svmf | [Parent installation](#parent-installation) |
| W-031–040 | Three attended activation attempts and read-only diagnostics | December 14, svmf | [Parent acceptance](#parent-acceptance) |
| W-017–019 | One proxy deployment, two DNS attempts and operator browser checks | December 14, both proxies and LAN | [Browser](#browser) |
| W-041–044 | Peer design, native comparison and interrupted observation | December 14–15, pilot and Parent | [Pilot](#pilot-installation-review) |
| W-045 | Revised inventory, signed refresh and conditional package checks | December 15, pilot snapshot and workstation | [Combined Child](#combined-child) |
| W-046 | Template reconciliation | December 15, monitoring checkout | [Migration](#record-migration) |

### Record migration

The private Netdata evidence root is netdata-svmf-20261214.HP4SEf8t.
Its w045-record.QQHu5jZY directory preserves the pre-migration 2,422-line
ledger and plan with checksums. This includes original approval references,
private receipt locations, attempt timing and superseded decisions. The
December 14 ledger is also available at 4535aec. Historical line references
below use the private copy. No approved bundle was edited.
Both template heading sets, 46 work IDs, 15 acceptance IDs and local
links passed verification. Markdown, YAML, Ansible syntax, Git whitespace
and scoped secret checks passed. Workspace vexp could not identify a
Git checkout. The checks above used the monitoring repository directly.

### Foundation

The [component](../../netdata/README.md), [inventory](../../../homelab-server-configs/inventory/prod/groups/netdata.yaml)
and [foundation phase](../../../homelab-server-configs/foundation/ansible/netdata.yaml)
select three roots for eligible ARM64 systems. Initial foundation and
renderer tests passed. Shared NTP and Nautobot acceptance remain separate.
The initial 18 server scan alerts were generated index entries. W-024 and
W-030 identified digest matches. No blanket scanner exemption was added.
See historical lines 27–74, 322–386 and 475–480.

### W-012 dependency comparison

The distro origin offered a different Agent. Scoped signed APT
selected upstream 2.13.0. W-027 verified all 22 additions against the
native Bookworm state. See [review](parent-review.yaml) and historical
lines 115–186 and 427–515.

### Bounded Parent operation input review

Maintainer scripts can modify service state and leave residual files
on removal. The inspected removal path cannot guarantee an exact inverse.
Partial package changes require containment and state reconciliation.
See historical lines 387–426 and [recovery](../../netdata/docs/OPERATIONS.md#recover-the-pilot).

### W-028 and W-029 transaction binding

The [binding](parent-binding.yaml) linked the original inventory,
controls and package identities. Recovery inputs covered 910 prior
records. Original approval applied to this first installation only.

### Parent installation

Before installation svmf ran Bookworm ARM64 with 894 installed packages
and 16 residual records. Netdata was absent. Apache, Munin, Mailrise
and Apprise were active. Historical lines 75–114 cover admission.

W-029 installed the Agent and 21 dependencies, held 17 Netdata packages
and left the Agent and both updater units masked. The temporary denial
and staging were removed and both APT timers restored. Co-resident
checks passed. No removal was exercised. See historical lines 660–729.

### Parent TLS

Aaron supplies the manually renewed Sectigo wildcard and monitors expiry
independently of Caddy. Apache and Webmin paths were checked. Protected
transfer, access checks and TLS 1.3 on 19998 and 19999 passed. The tested
leaf expires on January 19, 2027. Rotation was not exercised.
See historical lines 279–321, 719–729 and 1172–1178.

### W-034 activation outcome

First activation registered the intended identity but exposed unexpected
StatsD listeners. Recovery returned to inactive masks. Aaron confirmed
the offline Room entry. See historical lines 871–915.

### W-035 StatsD correction

Both profiles disable StatsD explicitly. The W-035 candidate identities
and original control digests are preserved in historical lines 916–978.
No new claim was required.

### Parent acceptance

W-036 verified StatsD containment and reconnect. The LAN check stopped
on the expected unauthenticated 412 response. Recovery restored inactive
masks and retained identity and data. A separate access readback corrected
the wrong helper used during cleanup. W-038 revised the check sequence.

W-039 passed both TLS rounds, denial checks, a planned restart and 306
seconds of stable observation. Aaron matched two saved chart points
and confirmed one online node with new samples. The Agent was enabled
at 17:02 CST. No package or identity drift was observed. Private
w039-1650 and w037-040-readonly cover acceptance and diagnostics.

Shutdown warnings were confined to the previous process. Six TLS errors
coincided with probes without proving their cause. The two Podman
workloads mapped to distinct outer cgroups. Registered charts and
running ML workers alone do not establish advancing service data or
completed training.

### Browser

Caddy deployment passed on both peers. The first DNS preflight rejected
an executable under the configuration file size limit before publication.
Bounded streaming verification permitted the corrected attempt. A and
AAAA publication passed with service and HA checks. The IPv6 logout
discrepancy cleared on isolated repeat. Both ordinary DNS browser sessions
returned through Cloud sign-in and showed advancing CPU and memory.
Default-credential requests returned 412. Authorized journal queries
and cancelled sign-in retry were not demonstrated. See historical
lines 1430–1502 and 1625–1776.

### Pilot installation review

The Child design separates sender sources from proxy addresses. The
preview used a disposable UUID. No Child credential was provisioned.
Aaron accepted the combined pre-installation evidence on December 15
without waiving the enrolled 24-hour evaluation.

### Pilot read-only baseline

The pilot was a Trixie ARM64 Pi with five Nautobot workloads. Both
route sources matched inventory. Munin supplied 288 shared aggregates,
but only 21 complete intervals followed the Parent restart. Three earlier
Nautobot windows supplied 1,047 five-second observations. The minimum
available memory across those windows was 5,868 MiB. See historical
lines 1816–1874 and 1934–2006.

### Trixie closure and workload history

W-044 matched the original 46 ordered actions and 23 additions, with
no upgrades or removals. Native staging was removed and state matched
at exit. The December 15 inventory supersedes this comparison.
Historical lines 1875–1933 and 2067–2094 preserve the original evidence.

### W-043 reassessment

At 03:25 CST on December 15 both Nautobot HTTPS probes returned 503
during scheduled protection. A running web process preceded proxy
readiness. The controller stopped both series. Backup and subsequent
service recovery were verified separately. The archive retains 102
of 289 pairs over 8 h 25 min. Pilot CPU peaked at 55.83%, available
memory stayed above 6,033 MiB and no OOM, swap or throttle activity
was observed. No continuous day or incremental Child cost was established.
The foreground handoff lacked independent failure supervision. See
historical lines 2095–2217.

### Pilot admission inspection

On December 15 two samples 59.86 seconds apart passed the approved
limits. Both HTTPS paths returned 200 twice within 216 ms. All five
workloads were stable. Three NetworkManager packages changed from
1.52.1-1+rpt4 to 1.52.1-1+rpt5. Four residual kernel records were
unchanged. No proposed addition was installed. Private w045-readonly.Huo5xkwR
holds the capture.

### W-045 signed refresh

Private w045-refresh.alxlTzTI records the isolated refresh. The first
download timed out. Reusing the identical authenticated Debian main
index allowed completion. Five indexes verified, with all four Debian
release identities matching the capture. Netdata retained its November
19 release without Valid-Until. The pinned signature passed. No additional
key was trusted.

Both projections matched 23 archives and 46 actions. Exact control
metadata covered 730 of 841 installed packages. The 845-row baseline
and 868-row projection retain all four residual records. Simulated
removal selected exactly the additions. This excludes host-specific
Raspberry Pi and Webmin policy and cannot establish native recovery.

### Combined Child

Private w045-combined.H49NfVzG records the localhost simulation using
the refreshed closure. Matching actions reached the application boundary.
Reordered actions, changed boot, wrong host, bad digest and render drift
were rejected. The mutating command was excluded. Three package-window
tests passed. Replay of W-043 held the last two intervals for protection
and failed HTTPS. No additional observation was started.

The [single-host play](../../netdata/ansible/pilot.yaml) now calls the
[controller validator](../../netdata/child_inputs.py) and
[pilot host checks](../../netdata/child_host.py). Private proposal
w045-proposal.IATw7V6e binds 38 source inputs, 23 archives, six private
render files and the full inventory. The public root matched the
Parent handoff. No start or attendance value is set. No credentials
were sent to a host.

Private w045-combined.taoGzoj0 records the December 15 repeat with the
integrated controller handoff. The real draft validator rejected expired,
unconfirmed and repeated reservation cases locally. The local Ansible
handoff preserved the captured inventory and state. Signed archive
lookup, simulation and drift rejection passed. The test skipped SSH,
root changes and package application. A replay exercised both absent
and masked sample checks using recorded health data. Seventeen focused
tests covered controls, recovery, inventory, rendering and observation.
The local recovery tests used disposable files and substituted services.
They do not demonstrate target cleanup or successful package reversal.

### Pilot installation attempt

December 15, 2026. Aaron confirmed console coverage. The controller
verified w045-proposal.IATw7V6e and reserved the approved execution at
20:17:38 CST. Ansible emitted implicit fact deprecation warnings. The
live evidence is private under the proposal's run and attempt directories.

The reserved play finished at 20:33:54 CST after 16 minutes 16 seconds.
The inventory matched every one of the 845 baseline records. Both
Nautobot HTTPS paths returned 200 and the five workloads were stable.
The signed indexes, archive checks and native simulation matched all
46 actions. Netdata 2.13.0 and 22 dependencies were added with no
upgrades or removals. All 868 package records and 17 Netdata holds
passed verification. The configuration, public CA, sender file and
HTTP collector matched the approved digests.

The Agent and both updater units remained inactive and masked.
No listener was detected on 8125, 19998 or 19999. The temporary
start denial was removed and both APT timers returned to active.
Immediate and five-minute service and resource checks passed. The
controller verified boot continuity and scratch removal. Exit status
was zero with no failed, unreachable, rescued or ignored tasks.
Private live.receipts verified against the attempt files. No recovery,
activation, receiver edit or Cloud action occurred. W-047 records
controller deprecation warnings. No continuous observation is inferred
from the two final checks.

### Pilot receiver review

December 15, W-041. The private W-045 receipt, successful installation
record, sender files and CA matched the retained review. The current
zero-peer render matched the accepted Parent LAN configuration and
stream digest. An independent rerender reproduced the private file pairs
and redacted diff in w041-peer.bzO1fmq0. The private manifest verified.

Only 10.1.2.170 and fd36:5aa8:6971:1::170 join the global connection
list. Streaming admits those sources for one installed key. The dashboard
remains restricted to 10.1.0.53 and 10.1.0.54 with bearer protection.
No change to claim, storage, TLS paths or StatsD. The previous instruction
to generate another key would break pairing. The [runbook](../../netdata/docs/OPERATIONS.md#stage-and-verify-the-pair)
now distinguishes first provisioning from this handoff.

Eleven local peer, renderer, bootstrap and ingress tests passed. The
sandbox blocked socket creation, so ingress ran on workstation loopback
outside it. Synthetic checks rejected dashboard drift, wrong key or source,
mixed recovery files, wrong host, mid-operation boot change, exposed
listeners and incomplete containment. A fresh admission can follow a reboot.
Workspace vexp verification had no Git root and provided no coverage.

No host contact or Cloud operation. File comparison cannot prove current
state, actual sender TLS enforcement, restart behavior or service recovery.
AC-005 through AC-010 retain their live evidence requirements.

### Receiver proposal checks

The [receiver decision](PLAN.md#w-041-receiver-decision) uses the
W-039 service and browser evidence and the private W-041 pair.
Private review w041-receiver.gwPIqvHP binds the plan, operator procedure,
checks and prior pair manifest. All five manifest entries verified.
Both saved states classified correctly and both mixed pairs stopped.
Five peer, bootstrap and loopback TLS tests passed. The bootstrap CLI
pins the original files, so only its socket functions apply to the
paired state. The receiver files have their own byte comparison.

No target observation, restart, outage measurement or live restoration
occurred. The proposed five-minute return limit and 15-minute recovery
reserve are operating limits. Actual timing, console readiness and
browser continuity require attended verification. Child acceptance remains open.

### Receiver attempt

December 15, CST. Private evidence in w041-receiver.gwPIqvHP/attempt.
Aaron confirmed independent console coverage, recovery instructions and
two authenticated sessions with saved chart points. Admission began at
20:48:59. The SSH identity check returned zero in its receipt despite a
nonzero local wrapper exit. Parent boot and PID matched subsequent reads.
The pilot had both expected routes, matching files and CA, inactive masks
and no Agent listeners. No pilot changes.

An optional pressure file read stopped early. As in W-040, PSI was
unavailable. The required minute of native counters completed with no
swap activity, OOM or kernel errors. Both original file digests, service
unit, holds and identity matched. A path-based permission check stopped
at the private staging directory. Both files passed permission checks as
netdata by file descriptor with staging still root-only, then by installed
path before start. No permission relaxation or candidate edit.

The stop began at 20:54:50. The two reviewed files replaced the original
pair while inactive. Netdata was active at 20:54:52 and reported Cloud
connection at 20:54:54. Signed-out denial, proxy TLS, direct ingress,
both VIPs, original identities and co-resident checks passed initially.
Aaron confirmed both authenticated sessions, new samples and matching
saved points before the return deadline. Seven stability samples showed
the same PID, one online identity, unchanged files, healthy services and
no swap activity, OOM or reported kernel or Agent errors. After five
stable minutes both proxies, both VIPs, denial tests, history, listeners,
holds and service checks passed again. Aaron confirmed both sessions
after reload. The verified staging directory was removed at 21:01:31.
Final readback showed the same active PID and zero automatic restarts.

Receiver accepted. No recovery exercised. No Child connection or
negative stream test was attempted. Retain the private receipt and
receiver pair for the separate activation review. For subsequent work
use the paired configuration as the expected Parent baseline.

### Child activation

December 15, CST. Private w041-child.Bp361qdo retains the
[scope](PLAN.md#w-041-attended-child-activation), original probe, revised
admission inputs, native samples and containment evidence. The resource
checker now accepts explicit masked and loaded states while preserving
the pre-installation default. Historical replay covered 101 intervals,
seven limits and state drift. Seven peer and pilot unit tests passed.

Both hosts passed admission. The first probe treated a raw STREAM
denial as malformed HTTP. No Agent had started. After comparing the
captured response with the [tagged protocol](https://github.com/netdata/netdata/blob/v2.13.0/src/streaming/stream-handshake.h),
the revised probe rejected swapped, empty and altered replies. Both
families verified TLS 1.3 and the approved leaf. Dashboard data returned
451, the dashboard port rejected streaming, the stream port rejected a
disposable UUID and plaintext returned 400. Empty trust failed certificate
verification. Only the test client exercised empty trust.

At 21:11:01 the disabled-at-boot Agent started once. It remained unclaimed
with two loopback listeners, no StatsD and both updater masks. All four
LAN connection attempts were refused. The verified sender configuration
required TLS and CA validation. The Parent reported one live Child over
the observed IPv6 connection. The unregistered streaming function returned
404 and the registered function returned 412 without authorization.
Direct negotiated session details and Agent rejection of an invalid
chain remain unverified. Neither requires relaxing dashboard protection.

The HTTP job reported five consecutive successes at 30-second spacing.
Disk and eth0 charts existed. The 1,501-chart snapshot included 93 charts
from cgroups.plugin, with system services visible. No CPU and memory
pairs matched the five native Nautobot payloads. Each observed rootless
Podman path was under user.slice. The [2.13.0 default](https://github.com/netdata/netdata/blob/v2.13.0/src/collectors/cgroups.plugin/sys_fs_cgroup.c#L331-L338)
excludes those paths. This explains the selection gap without establishing
that a changed selector alone will restore coverage. W-048 owns that test.

A 54.8-second pair was too short for interval evaluation. Retained
overlapping intervals met the 55-second minimum and passed. From the
first running sample to the last full sample, CPU time averaged 12.2%
of one core across 195.7 seconds. Service memory reached about 122 MiB.
These observations do not establish day-long cost or ML readiness.

Containment began at 21:14:53. At 21:14:56 the Agent was inactive and
masked. Readback verified unchanged files, no listeners, updater masks,
no live Child connection, a healthy claimed Parent and both dashboard
VIPs with anonymous denial. The offline Child entry remains. All five
workload PIDs and restart counters held, with no swap or OOM changes.
Both Nautobot probes returned 200 after containment. No Parent edit,
credential rotation, backfill interruption or 24-hour run occurred.
Aaron saw the Nautobot synthetic HTTPS graph and no Redis or database
statistics. The final local chart names and contexts likewise contained
httpcheck and no Redis or PostgreSQL entries. The [pilot design](../../netdata/docs/NETDATA_DEPLOYMENT_PLAN.md#collection-and-privacy)
covers HTTP health and workload CPU and memory. W-048 addresses those
resource charts. The pilot supplied no direct database collector jobs.
Both-session node counts, advancing Child charts and restricted journal
access remain unconfirmed.

### W-048 workload qualification

December 15, offline only. The [renderer](../../netdata/render.py)
accepted the five captured paths from the W-041 inspection. Private
w048.1AirTdz9 retains the candidate and original. Only netdata.conf
changed. The sender key, destination, CA and paired receiver were
checked against retained evidence. Original bytes matched the W-045
recovery input. The candidate is historical and needs fresh path checks.

The five exact matches precede all 40 default tokens in their original
order. The tagged [matcher](https://github.com/netdata/netdata/blob/v2.13.0/src/libnetdata/simple_pattern/simple_pattern.c#L286-L302)
returns on first match. The 1,342-byte value fits the tagged configuration
reader. The earlier user.slice exclusion still applies to unrelated
paths. Six renderer and two peer tests passed, including isolation,
partial sets, role swaps, wildcard, UID and duplicate ID checks. No
running Agent has loaded this candidate. Workspace vexp verification
found no Git root. Direct repository tests, criterion and ledger ID
checks, Markdown, whitespace and scoped secret scans passed.

Native cgroup counters from W-041, 21:11:08–21:14:24 CST, cover 195.7
seconds. CPU is the change in usage_usec divided by elapsed microseconds
as a percentage of one core. Memory is the last memory.current in MiB.

| Payload | CPU | Memory |
| --- | ---: | ---: |
| Web | 6.839% | 547.91 |
| Worker | 0.284% | 368.62 |
| Scheduler | 0.045% | 218.17 |
| PostgreSQL | 3.431% | 187.37 |
| Redis | 1.229% | 21.59 |

These are kernel measurements. The old Agent had no corresponding
chart pairs. The successful HTTP job supplies no database measurements.

### W-041 remaining evidence

The [attended diagnostic](#w-041-attended-outcome) resolved the
authenticated stream, dashboard, workload and journal evidence gaps.
Parent model training, the enrolled day and backfill remain separate.
Require fresh workload identities for any future start. No pilot overlay
is installed.

### W-041 sender trust trial

December 15, 22:49:02–22:49:49 CST. The [test](../../netdata/tests/qualify_sender.py)
used the verified W-045 ARM64 Agent 2.13.0 under static QEMU in a
loopback-only rootless container. Trixie dependencies matched retained
signed indexes. A temporary Agent configuration disabled external
collectors and used the unchanged Child stream template, disposable DNS
name and key, and one server certificate. Only the configured CA changed
between the paired cases. This did not test the installed identity,
production CA, hostname mismatch, actual Parent authorization or capacity.

The unrelated CA allowed a TLS 1.3 handshake. The sender then logged
certificate rejection and the listener received zero application bytes.
With the correct CA the sender requested stream_info. The test server
returned 404 to exercise fallback. The sender then sent a keyed STREAM
request on TLS 1.3. The listener checked the disposable key in memory
and accepted no stream. The local function list included netdata-streaming
and anonymous invocation returned 412. Both Agents and the container
exited zero. No authenticated response was available in isolation.

Earlier runs exposed missing package directories, discovery before
STREAM and rejection after handshake. The [reassessment](WORK.md#w-041-sender-qualification)
records the corrections. An intermediate wrapper reported exit 1 despite
a saved container status of zero. The final test asserted discovery,
function denial and both sender outcomes explicitly. Outer and saved
statuses agreed. Private w041-tls.hHEeTmnF retains run.ieD3XLf4 and
input hashes. Disposable keys, binaries and downloads were removed
and their absence checked. No host contact, Cloud action or activation.
Workspace vexp lacked a Git root. Six renderer tests, local links,
Markdown, whitespace and scoped secret scans passed.

### W-041 bounded pilot review

December 15, local only. Rechecked both retained W-048 file digests
and compared the 289-byte original with the W-045 recovery input.
The current selector reproduced the 1,691-byte historical candidate
exactly from the original, five captured payloads and all 40 unchanged
default tokens. Six renderer, two peer and five pilot tests passed.
This proves the historical configuration difference and recovery source.
No current target identity, atomic replacement or restoration was tested.

The default [sampler](../../netdata/pilot_sample.py) checks the running PID
and path and reads usage and memory. Its saved rows omit full container
IDs, path, monotonic timing and cache breakdown. The original
[interval checker](../../netdata/child_limits.py) expected the same
Agent phase at both ends. The [proposed review](PLAN.md#w-041-next-pilot-scope)
therefore requires additional live identity and timing evidence and
explicit transition checks. The earlier start remains consumed. No
host discovery, fresh candidate, configuration change or start occurred.
Workspace vexp lacked a Git root. Direct Markdown, local link, whitespace
and scoped secret checks covered the change record.

### W-041 and W-048 local procedure checks

December 15. The [local tests](../../netdata/tests/test_pilot_window.py)
exercised the [attended sampler](../../netdata/pilot_sample.py),
[interval checks](../../netdata/child_limits.py) and
[window and file helpers](../../netdata/pilot_window.py).

- Controlled process and cgroup files covered five roles. The sweep
  rejected mismatched paths and a restart during collection. Subsequent
  PID and container changes failed comparison.
- Two masked samples, three active samples and a final masked sample
  produced two active comparisons per workload. The controlled rates
  were 50% of one core and 1 MiB per workload. Clock and sweep drift,
  wrong host, changed boot, swap at startup, repeated Agent invocation
  identity changes and incomplete remasking prevented acceptance.
- The retained W-048 file digests matched. The W-045 original also
  matched. In a private temporary directory the helper produced the
  exact historical 1,691-byte candidate and restored the 289-byte
  original at mode 0640. Temporary staging was absent after cleanup.
  The tests preserved unexpected content and rejected a failed guard,
  metadata drift, hard links and symlinks. An intact original needed no
  rewrite.

All 16 window, pilot, renderer and peer tests passed. Workspace vexp
had no Git root. Direct checks covered the edited sources and records.
The controlled identities, timestamps and workstation owner do not prove
target Podman output, root ownership, permissions, timing, chart matches
or service recovery. These helpers provide no launcher or authority.
A future caller must supply the live guard, independently verified inputs,
phase and deadline enforcement, and a protected recovery copy. No SSH,
service transition, previous operation replay or deployment occurred.

### W-041 attended caller review

December 15, offline. The fresh private review w048-review.wOHgCMzD
binds 41 source and configuration inputs, pinned SSH keys, installed
Child file and binary identities, the paired Parent configuration, claim
reference and approved leaf. The independent private pin sits outside
the operation directory. Preparation and verification passed. No attempt
marker exists. No SSH, Cloud, Podman or service operation ran.

The [controller](../../netdata/pilot_call.py) reserves once before
contact. It admits the current boots, pairs observations and binds a
candidate only after the fresh masked interval. The
[remote actions](../../netdata/pilot_target.py) restrict the Parent to
observations. The Child saves protected copies, applies the exact
selector and reserves its sole start. The [file helper](../../netdata/pilot_file.py)
restores only from matching state. Recovery starts on failure or
completion. An uncertain transport hands control to Aaron at the console.
Review the [operator procedure](../../netdata/docs/OPERATIONS.md#attend-one-pilot-overlay-trial)
before attendance.

The first test data used an invalid UUID. Corrected data passed the
unchanged UUID guard. All 25 focused tests passed, including nine
[caller checks](../../netdata/tests/test_pilot_call.py). Controlled
responses covered admission, expiry, source drift, duplicate reservation,
partial application, failed start, transport loss, backup damage and
recovery failure. The offline binding reproduced the retained candidate
in temporary storage. All nine remote request types compiled. No old
operation was invoked. Local Markdown, link, whitespace and scoped
secret checks passed. Workspace vexp lacked a Git root.

The tests substituted host commands, workstation ownership, responses
and operator input. Current timer schedules, service timing, socket and
Podman output, real recovery, chart agreement and authenticated access
remain live checks. Aaron must verify the two timers, console readiness
and browser outcomes. The caller cannot provide independent supervision.
No unattended operation, retry or fleet acceptance follows.

### W-049 cancellation

On December 15 Aaron cancelled native PostgreSQL and Redis monitoring
as technically infeasible within the current pilot constraints. The
[pilot inspection](#w-049-pilot-identity-inspection) ruled out direct
socket access and the [interface review](#w-049-pinned-interface-review)
found no qualified alternative. No native jobs, observer credentials
or transport changes were deployed. No host rollback is required. Workspace vexp lacked a Git root.
Direct checks covered the change record and both operator guides.

AC-016 is withdrawn without a pass. Earlier W-049 findings below record
the investigation and its status at the time. They create no follow-up
obligation. [W-041](#w-041-remaining-evidence) and [W-048](#w-048-workload-qualification)
remain open, including workload CPU and memory for both containers.

### W-049 database access

Aaron approved native Redis and PostgreSQL measurements as required
pilot outcomes. The [workload design](../../../homelab-server-configs/Nautobot/docs/NAUTOBOT_DEPLOYMENT_PLAN.md)
keeps both ports unpublished. No approved path from the host Agent or
dedicated grants are evidenced. W-049 originally covered design and verification
of those prerequisites under the original AC-016.

The December 15 local review compared the [pinned services](../../../homelab-server-configs/Nautobot/manifests/desired-state.yaml)
and [Quadlet template](../../../homelab-server-configs/Nautobot/ansible/templates/runtime/container.j2)
with 14 collector sources verified against the retained Netdata 2.13.0
tree in private w049.z45ByOqn. PostgreSQL 17.11 and Redis 7.4.11 have
empty published endpoint lists. Only application credentials are declared
for these services. The host Agent has no declared database endpoint.
No live privilege or connectivity test occurred.

- [Redis collection](https://github.com/netdata/netdata/blob/v2.13.0/src/go/plugin/go.d/collector/redis/collect.go#L18-L46)
  reads INFO all and measures PING latency. Its [top queries function](https://github.com/netdata/netdata/blob/v2.13.0/src/go/plugin/go.d/collector/redis/redisfunc/top_queries.go#L211-L226)
  can request slow-log arguments. The [required fields](https://redis.io/docs/latest/commands/info/)
  need no key access. A dedicated [Redis ACL](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)
  still needs a review of metadata visible through INFO.
- [PostgreSQL collection](https://github.com/netdata/netdata/blob/v2.13.0/src/go/plugin/go.d/collector/postgres/collect.go#L101-L130)
  includes global, replication and relation queries. The
  [database query](https://github.com/netdata/netdata/blob/v2.13.0/src/go/plugin/go.d/collector/postgres/queries.go#L471-L494)
  includes every non-template database. The [function router](https://github.com/netdata/netdata/blob/v2.13.0/src/go/plugin/go.d/collector/postgres/func_router.go#L20-L28)
  registers running queries separately from top queries. Disabling top
  queries alone cannot demonstrate SQL privacy. The target counters are
  in [pg_stat_database](https://www.postgresql.org/docs/17/monitoring-stats.html#MONITORING-PG-STAT-DATABASE-VIEW).

Aaron clarified that the six checks are a minimum. The earlier proposal
for a custom reader incorrectly treated them as a ceiling. The revised plan called for full stock collector coverage. The source findings guide permission and
privacy tests. No production role or ACL was created. See the [local trial](#disposable-database-trial). W-041 and W-048 remain open.

### Disposable database trial

December 15, 2026. **Partial.** The [local test](../../netdata/tests/qualify_databases.py)
used the verified Trixie ARM64 go.d.plugin 2.13.0 under QEMU with
rootless amd64 PostgreSQL 17.11 and Redis 7.4.11. Containers had no
network. Per-service Unix socket directories were private to the
workstation user mapped into each container. No host database ports,
Podman socket delegation, production access or application credentials.
Private w049-test.zh7BzSlA retains the input and outcome receipts.

Rounds 1–2 failed PostgreSQL initialization. Round 3 registered only
PostgreSQL without enabling the job. See [reassessment](WORK.md#w-049-fixture-reassessment).
Round 4 collected both jobs but direct termination produced shutdown
errors. Rounds 4–5 recorded zero test status despite a nonzero wrapper
result. Round 5 verified explicit job disablement but the running-query
response had no known concurrent workload. Round 6 added a confirmed
active foreign SQL marker and checked both test and wrapper success.
Only an unrelated SNMP diagnostics directory warning remained.
All seven container pairs were removed. Scratch and extracted binaries
were retired. No capacity conclusion follows from emulation.

| Round 6 check | Evidence |
| --- | --- |
| PostgreSQL | 66 chart IDs including database, table and index charts. Dedicated SCRAM login with CONNECT to nautobot. No pg_monitor membership, application SELECT or INSERT, public schema CREATE or database TEMP. Replication, index, statistics and initial slow bloat queries ran. No replica was present. |
| Redis | 21 chart IDs with just INFO and PING allowed for the named ACL user. Key reads, writes, publish, CONFIG and SLOWLOG were denied. INFO still exposes server metadata. |
| Interactive functions | Top queries disabled for both jobs and rejected on invocation. PostgreSQL running queries remained callable. The response contained zero rows during the active foreign query. Neither the marker nor generated passwords appeared in captured plugin output. This does not establish Cloud role isolation. |
| Recovery | Both jobs disabled cleanly. Fresh logins with old passwords failed after rotation. Both jobs resumed with new credentials. Removing the disposable role and ACL denied subsequent authentication. Both application records were unchanged. Existing sessions under forced revocation were not tested. |

Round 6 recorded fourteen initial samples and seven after rotation included all six checks.
Across the three initial reference observations, PostgreSQL commits
advanced by 77 and 76, rollbacks by one each, and Redis commands by
22 and 28. The collector series encompassed all observed counts.
Reference connections added one client on each service. PostgreSQL
reported the additional test session. Redis used memory ranged from
1,106,440 to 1,109,512 bytes in the first collector series and 1,144,840
to 1,150,984 during reference probes. These asynchronous observations
establish delivery and direction. Round 7 ran for 318 seconds with 159 samples, two bloat
queries and nine additional samples after rotation. Five native reads
fell between the surrounding collector counts for commits, rollbacks
and commands. Subtracting the reference connection matched both client
gauges at every read. Redis memory readings during the extra connection
were 35,328 to 44,544 bytes above adjacent samples. Exact memory
attribution, actual host cost and production grants remain open. Preserve PostgreSQL PUBLIC
defaults on production until separately reviewed. The fixture restricted
PUBLIC on disposable databases only.

The [transport review](#w-049-ownership-review)
requires separate service and Agent identities, mapped socket permissions,
authentication and recovery through recreation. The fixture used a shared
mapped UID. No production socket path has been accepted. W-041 and W-048
remain open. Workspace vexp lacked a Git root. Direct repository checks
covered Markdown, whitespace and secret scanning.

### W-049 socket and memory qualification

December 15, local qualification only. The [identity test](../../netdata/tests/qualify_databases.py)
used the same verified plugin and images as the [earlier trial](#disposable-database-trial).
Private w049-test.zh7BzSlA retains identity.sha256 and rounds 8–10.

Round 8 separated the service UIDs but the workstation account still
owned the runtime. Round 9 failed before collection because the extracted
emulator was owner-only. Group execute access on that temporary binary
allowed the isolated version check. No socket or secret mode changed.

Round 10 passed with separate rootless service mappings and a third
mapped UID for the collector, no networking, no capabilities and
read-only collector mounts. PostgreSQL and Redis each retained UID 999
inside their service containers but mapped to different workstation
UIDs. The collector ran as UID 1001 inside its own namespace. Test
group 0 mapped to the workstation user's group. Directory mode 2710
allowed traversal and socket mode 0770 allowed connection. File creation
was denied in both directories. The collector checked it could neither
write the directories nor read either service's bootstrap secret.

The fixture disabled both jobs, stopped both services, confirmed both
sockets disappeared, restarted services and checked ownership and modes
again. Authentication restrictions still held. A fresh collector with
rotated credentials delivered all six required measurements. Revocation
and application record checks passed. All three database pairs were
removed and no test container was found at cleanup. This proves planned
reconnection only. It does not test surviving sessions or production
rootless mappings.

| Redis observation | Bytes |
| --- | ---: |
| Collector before reference login | 1,106,488 |
| Four collector samples with two clients | 1,130,360 / 1,108,864 / 1,130,360 / 1,111,936 |
| Native INFO all on the held connection | 1,130,360 |
| Native INFO clients memory stats on that connection | 1,129,528 |
| Collector after disconnect | 1,107,512 |

Two alternating request pairs reproduced the 832-byte difference with
the same connection count, reported overhead and normal client memory.
Two collector samples matched the native INFO all reading exactly.
Other samples varied while both clients were connected. The prior
short-lived CLI reads included a separate connection and different
request timing. The test does not assign every byte to a client buffer.
For comparisons use the same INFO form, record client counts and
bracket native readings with collector samples. Preserve actual values
rather than applying a constant adjustment. These are Redis server bytes,
distinct from payload memory.current and Agent process memory.

AC-016 was open at this stage. The [local trial](#disposable-database-trial)
documents rebuild and cleanup. No production contact, restart or access
change occurred. W-041 and W-048 retain their live checks.

### W-049 ownership review

December 15, local source review. The ownership map
identifies three differences that prevent direct reuse of the test setup.

- The [fixture](../../netdata/tests/qualify_databases.py) remapped Redis
  separately. The Nautobot Quadlet template declares no equivalent mapping.
  Redis reads a mode 0400 secret as container UID 999. A mapping change
  could break secret or persistent volume access. The target host IDs
  remain unknown.
- The test collector used read-only mounts and a workstation group.
  A native Child lacks that test boundary. Its installer rejects extra
  named groups for netdata and other users in the netdata group.
  Copying modes 2710 and 0770 alone cannot establish who can connect or
  replace sockets. The current Child play provisions the HTTP job only.
- The trial changed PostgreSQL PUBLIC privileges on disposable databases.
  Existing effective privileges remain unverified. Redis rotation and
  deletion ran in memory after the restart. The trial did not verify the
  ACL file on a subsequent start or recovery of an existing collector.

AC-016 was open at this stage. No host contact, access change or new trial occurred.
The [W-041 gaps](#w-041-remaining-evidence) and [W-048 comparison](#w-048-workload-qualification)
remain open.

### W-049 local design review

December 15, repository review only. The design
preserves volume ownership and the Child account guard. It remains
conditional on distinct existing host UIDs. The fixture's read-only mounts
did not test native per-socket ACL updates or replacement races.

- [Redis provisioning](../../../homelab-server-configs/Nautobot/ansible/scripts/provision-credentials.py)
  renders application authentication and the health client's password.
  The [runtime](../../../homelab-server-configs/Nautobot/ansible/templates/runtime/container.j2)
  reads a protected configuration secret. The fixture's separate ACL file
  and in-memory deletion do not establish durable withdrawal here.
  A local socket also needs a check for unintended observer login over
  the existing private TCP listener.
- [Database capture](../../../homelab-server-configs/Nautobot/ansible/scripts/workload_capture.py)
  invokes pg_dump locally with password prompts disabled. The [isolated restore](../../../homelab-server-configs/Nautobot/ansible/scripts/restore_node.py)
  and [runtime restore](../../../homelab-server-configs/Nautobot/ansible/scripts/restore_runtime.py)
  create a database and stop on restore errors. Check local authentication
  compatibility and whether a dump references an absent observer role.
  No restore failure was observed or inferred.
- The next useful evidence is the pilot's existing service mappings and
  authentication boundaries. A disposable remap cannot resolve either.
  No target inspection, fixture, configuration change or activation took
  place. AC-016, [W-041](#w-041-remaining-evidence) and the
  [W-048 live comparison](#w-048-workload-qualification) remain open.

Approved read-only scope for j2-svpi4mf only, completed below.
Check host identity, current boot continuity, Child mask and account
groups, running database UIDs and GIDs, namespace maps, volume and
secret ownership metadata, socket directories, ACL tooling and listeners.
Review only sanitized authentication rule types, effective privileges
and Redis authentication mode where available without retrieving secrets.
Exclude credential contents, environment dumps, application rows,
login trials, writes, restarts and collector execution. Stop on identity
drift or unsafe disclosure. Record unavailable facts as unknown.

Workspace vexp verification lacked a Git root. Direct checks cover the
three change documents only.

### W-049 pilot identity inspection

December 15, 22:16:57–58 CST. Aaron approved one read-only inspection.
The pinned SSH key and hostname matched j2-svpi4mf. Boot, both database
processes and the inactive, masked Child with no main PID remained stable.
Private w049-inspect.vrCCMwEe holds the timings and output. The outer
command reported exit 1 for an unknown reason. The saved SSH status and
printed status both show 0, stderr was empty and the final continuity
check covered both services. No replay.

**Stop the socket design.** Both database processes mapped to host UID
and GID 166534. Both data directories and the mode 0400 Redis configuration
had that same owner. Separate container paths do not satisfy the distinct
host identity requirement. Ownership alone does not prove cross-container
access. Netdata had only its own group. Neither getfacl nor setfacl was
on the inspection path. Filesystem ACL support remains unknown.

The PostgreSQL namespace had a mode 0777 socket. The inspected HBA file
started with local all/all trust. Sharing the socket could let a client
select an application or administrator role. The file check does not
prove the loaded rules. No login was attempted. Redis had no matching
redis.sock. Both database TCP ports appeared on IPv4 and IPv6 in their
respective namespaces. Neither appeared in the host listener check.
This does not establish network reachability or authentication.

Effective grants and Redis authentication remain unknown. The inspection
excluded database sessions, secret contents and environment dumps.
No changes, restarts or activation occurred. Reconsider transport locally
before further target work. Keep the Child masked.

### W-049 private transport review

December 15, local review only. The alternative assessment
favors keeping database clients inside the private network. No existing
delivery path has been qualified.

- The [Nautobot network contract](../../../homelab-server-configs/Nautobot/docs/NAUTOBOT_DEPLOYMENT_PLAN.md#nautobot-runtime)
  and [desired state](../../../homelab-server-configs/Nautobot/manifests/desired-state.yaml)
  keep both database ports private. The [network template](../../../homelab-server-configs/Nautobot/ansible/templates/runtime/network.j2)
  names the network. It provides no evidence of per-client isolation.
- The [renderer](../../../homelab-server-configs/Nautobot/ansible/scripts/render-runtime.py)
  rejects changes to its fixed service set. An additional collector
  needs explicit ownership in the Nautobot lifecycle. The [internal metrics cache](../../../homelab-server-configs/Nautobot/docs/NAUTOBOT_DEPLOYMENT_PLAN.md#internal-metrics-runtime-requirement)
  is private to application processes and cannot serve as the handoff.
- The [trial](#disposable-database-trial) exercised stock jobs with
  networking disabled. It did not test private TCP authentication,
  isolation of observer credentials, or delivery from a separate worker
  to the installed Child. No new fixture can settle the interface
  question until the supported input paths are understood.

AC-016 was blocked at this stage. [W-041](#w-041-remaining-evidence) and the
[W-048 live comparison](#w-048-workload-qualification) remain open.
No target contact, sibling edits, activation or new authority.

### W-049 pinned interface review

December 15, local inspection of the retained 2.13.0 ARM64 packages.
Both archives matched the reviewed W-045 refresh manifest. The current
[trial driver](../../netdata/tests/qualify_databases.py#L217-L302)
matched the round 10 source digest and the retained run exited successfully.
No executable was started from either package during this review.

| Evidence | Consequence for a separate worker |
| --- | --- |
| The packaged go.d binary contains netdataapi methods for charts, dimensions, labels and samples alongside configuration, host selection, function registration and results. The Agent binary contains pluginsd handlers for both charts and controls. | The native interface carries more authority than the proposed measurement input. Binary symbols establish available operations, not which ones a particular job emits. |
| The driver received job registrations, enabled both jobs over stdin and later disabled them there. It read sample blocks and framed function responses from the same stdout. The [trial](#disposable-database-trial) found PostgreSQL running queries callable even with top queries disabled. | Simply dropping the return channel loses the tested job lifecycle. Passing stdout through still admits control traffic. Filtering lines by prefix cannot establish frame boundaries or validate chart ownership. |
| The [Child stream](../../netdata/configs/child/stream.conf.j2) sends to the Parent. The [Child configuration](../../netdata/configs/child/netdata.conf.j2) disables StatsD. The retained source tree lists a Prometheus collector. | The outbound stream supplies no worker input. No reviewed exporter and importer pair reproduces stock chart identities, labels, algorithms, scaling, gaps and removal on the same Child. A second Agent or new listener would change scope. |

No supported, control-isolated path meeting all criteria was established
from these artifacts. This finding is limited to the reviewed build and
trial. It does not rule out an undocumented mode. The earlier chart
counts describe a disposable workload, not a fixed chart allowlist.
No new fixture, host contact or activation. AC-016 was blocked at this stage.
[W-041](#w-041-remaining-evidence) and [W-048](#w-048-workload-qualification)
remain open.

### W-041 attended outcome

December 15, 2026 CST. Aaron approved one attended diagnostic and
confirmed independent console and browser coverage. The controller
verified all 41 bound inputs and consumed w048-review.wOHgCMzD once at
23:18:25. Both timers fell outside the window. No Parent changes.

- The fresh selector matched all five running container identities.
  The host read back the protected originals and candidate. Application
  completed at 23:19:34 and the sole start returned at 23:19:40.
- Both families verified the approved leaf and TLS 1.3 in the probes.
  The wrong key and dashboard stream request received exact denials.
  Plaintext returned 400 and unrelated trust failed. The Child had
  loopback web listeners only. All four LAN connection attempts failed.
- Nine active paired samples showed one matching IPv6 socket pair.
  Aaron confirmed the authenticated Parent inbound encryption indicator
  and both endpoints, one online Parent and one online pilot with new
  data in each dashboard session. The stream cipher and TLS version
  were not inferred from the probes.
- Aaron confirmed both workload comparisons below, two successful
  HTTP cycles and the disk, network, health and ML checks. He matched
  an authorized journal event to the native unit and time, verified
  restricted-role denial with chart access, verified signed-out denial
  and rechecked authorized access. This does not prove ML training.

Native CPU is percent of one core. Memory is ending memory.current in
MiB including cache. The intervals began at 23:20:26 and ended at
23:21:26 and 23:22:26. Chart agreement is operator-confirmed.

| Payload | CPU 1 | MiB 1 | CPU 2 | MiB 2 |
| --- | ---: | ---: | ---: | ---: |
| Web | 7.529 | 548.61 | 6.768 | 548.62 |
| Worker | 0.290 | 368.62 | 0.269 | 368.86 |
| Scheduler | 0.051 | 218.17 | 0.042 | 218.17 |
| PostgreSQL | 3.497 | 187.30 | 3.377 | 187.30 |
| Redis | 1.278 | 21.34 | 1.167 | 21.59 |

All 12 paired boundaries retained boot continuity and workload identity.
No workload restarts or resource holds occurred. The Child Agent used
12.77% of one core between first and last active samples. Peak sampled
Agent memory was 129.7 MiB. Minimum available host memory was 5,852 MiB.
Both Nautobot probes returned 200 throughout, at most 260 ms. These
observations do not establish day-long overhead.

**Recovery passed.** Stop and persistent remask returned at 23:28:44.
The original configuration was restored at 23:28:45. Final checks
found an inactive masked Child, MainPID zero, no Agent listeners or peer,
intact updater masks, unchanged protected inputs and healthy workloads.
Host staging removal returned at 23:29:29. Aaron verified advancing
Parent charts on both families and an offline Child at 23:30:05.

**Execution status discrepancy.** The private events show 31 successful
remote actions, completed recovery and browser acceptance. The saved
controller status is zero. The terminal wrapper separately reported
exit 1. A local no-op exit check did not reproduce it. Preserve both
results and investigate wrapper reporting before future automation.
No retry or further authority remains.

### W-006 enrollment readiness

December 15, offline only. The original paired collection proposal
is on hold. No timer, notification, enrollment, backup or observation
was started.

- The [report](../../netdata/pilot_cost.py) recovered 101 paired intervals
  from the 102 W-043 boundaries. Of these, 97 have neither a sampled
  backup nor a reported failure at either end. The Parent backup touched
  slot 90 and Nautobot protection touched 100 and 101. The failed
  dual-stack probe at 101 remains visible. The 187 missing boundaries
  cannot be inferred. The Child had no Agent in this baseline.
- From slots 99 to 101 the web, worker and scheduler PIDs changed.
  PostgreSQL and Redis PIDs stayed stable. W-043 did not retain full
  IDs or cgroup paths. The current exact selector depends on those IDs.
  The strict attended sampler raises on missing payloads. Preserve it
  for the short diagnostic. A durable day collector must retain host
  counters independently when a writer is absent.
- The nine active diagnostic samples yield eight short intervals.
  Median Agent CPU was 12.79% of a core on the Child and 8.54% on the
  Parent. Peak sampled memory was 129.70 and 366.28 MiB respectively.
  These totals cannot establish incremental Parent cost or daily peaks.
- The [shared supervisor](../../supervision/README.md) is an offline
  candidate with NTP-specific recovery evidence. Eight observer tests
  and two local signed handoff tests passed. They establish no deployed
  timer, Netdata containment, delivery, staffing or acknowledgement.
  W-050 remains open. Three [cost tests](../../netdata/tests/test_pilot_cost.py)
  cover complete arithmetic, missing boundaries, reset and identity
  changes, failed HTTPS and separation of backup context. Synthetic
  slot counts establish no production coverage. Workspace vexp had no
  Git root. Direct checks covered the pilot suite, links, Markdown,
  whitespace and scoped secret scans.

### W-051 writer identity across protection

December 15, local review of retained records. The static overlay would
miss web, worker and scheduler after writer recovery. PostgreSQL and
Redis kept their payload paths. W-051 remains open for a design that
preserves role attribution through replacement.

- The [Nautobot protection procedure](../../../homelab-server-configs/Nautobot/ansible/scripts/recurring_node.py#L161-L162)
  stops and starts the writers and checks database service continuity.
  Image identity cannot establish container identity. The December 8
  backup trace retained full payload paths for the two data services
  only. All three writer service invocations changed.
- Both W-042 cgroup captures around 18:38 CST on December 14 match
  the first W-043 PIDs on the same boot. Across 102 boundaries the
  only writer PID and service invocation changes fell between slots
  100 and 101, 03:20 to 03:25 CST on December 15. Scheduled protection
  ran from 03:20 through 03:25:37. The failed HTTPS probes at slot 101
  remain part of the baseline.
- All 12 W-048 Child observations match the final W-043 boot, PIDs
  and service invocations. The W-041 Child inspection and W-048 records
  agree on all five full paths. Comparing the 64-character IDs with
  W-042 shows three replacements. W-043 itself did not sample full
  IDs, so the exact replacement times are unknown.
- Running the [selector](../../netdata/render.py#L35-L66) locally on
  the earlier paths matched only two later paths among its five exact
  entries. The remaining user slice exclusion covers the new writers.
  The short diagnostic verified the later charts with fresh paths.
  No Child Agent spanned this backup to demonstrate chart continuity.

No host contact, baseline repeat or diagnostic replay. The [later decision](#w-052-native-history-decision)
supersedes the proposed sampling requirements. Workspace vexp could
not identify a Git root and supplied no test list.

### W-052 native history decision

Aaron approved the [native 24-hour review](PLAN.md#native-history-and-enrolled-day)
and confirmed Uptime Kuma monitors Nautobot and will alert him if it
becomes unavailable. This is operator confirmation. No alert or
delivery test was performed. W-050 concerns the retired diagnostic
path. Its unexplained exit remains recorded without blocking enrollment.

The attended procedure measured resource use without changing systemd
quotas. Its thresholds do not establish automatic enforcement. Existing
host controls, Agent history coverage and response to telemetry loss
remain to be verified. The initial proposal deferred enrollment pending W-051. The original
baseline stands. No new observation, start or scheduled review.

### W-051 evaluation decision

December 16. Aaron accepted the risk of incomplete workload charts
during the pilot. The [retained identities](#w-051-writer-identity-across-protection)
show why three paths may expire. They do not establish the live chart
outcome. Check it during [AC-011](PLAN.md#native-history-and-enrolled-day).
Keep the earlier AC-009 diagnostic result separate. No enrollment,
scheduled protection or post-recovery chart check occurred in this review.

### Enrollment proposal review

December 16, local evidence only. All nine active W-048 observations
showed disabled boot startup and zero service restarts. Three inactive
observations showed a mask. The retained W-045 ARM64 2.13.0 package
unit specifies restart on failure after 30 seconds. This explains
why a single manual start does not preclude automatic retries. Verify
the effective unit on admission. No recovery test or new sample ran.

Aaron agreed to include persistent startup in the
[proposal](PLAN.md#pilot-enrollment-decision) and confirmed Uptime Kuma
coverage for Nautobot. The temporary diagnostic required restoration.
Enrollment preserves evidence and configuration for forward correction.
Containment is reserved for concrete hazards. Actual enablement,
startup after reboot and current host conditions remain unverified.
No live authority was consumed.

The December 16 decision review found diagnostic restoration language
in the shared workload and chart instructions. The runbook now limits
that action to the diagnostic. The retained package install section
declares only the multi-user target. Compare actual links and the
running invocation before and after enablement. This review did not
exercise systemd or establish current host state. W-051 starts with
the accepted handoff and remains untested across scheduled protection.

### Persistent pilot enrollment

Aaron approved and attended one enrollment. First contact was December
16 at 00:23:04 CST. Both host identities and admitted boots held.
The Parent remained read-only. The masked admission interval passed.
Five fresh payload paths produced a 1,691-byte configuration. The
protected original and candidate remain on the Child. The sender,
HTTP job and exclusions were preserved. No diagnostic caller replay.

- One start. The first running sample had no peer. The next sample
  showed one matching IPv6 pair and subsequent checks retained it.
  Aaron confirmed InSSL and the endpoints, both dashboard sessions,
  advancing charts, five workload pairs, two HTTP successes and history
  availability. Four LAN connections were refused. Only loopback
  listeners remained after enablement.
- The first enablement guard used local command substitutions in error.
  It exited before enablement. Readback showed disabled, unchanged PID,
  zero restarts and no target link. The bounded journal check found no
  enable command in that interval. The corrected remote guard passed
  separately before enablement. One enable succeeded with the expected
  multi-user link. Debian also synchronized the same service's SysV
  startup links for runlevels 2 through 5. The precheck covered systemd
  links only. Both updater units remained masked. Invocation and peer
  were unchanged. No intentional reboot, rollback or containment.
- Across nine running samples, Child Agent CPU averaged 12.66% of one
  core and sampled memory peaked at 122.25 MiB. Parent Agent totals
  were 7.52% and 375.77 MiB. Child available memory stayed at or above
  5,782 MiB sampled. Both Nautobot HTTPS families passed, slowest 719 ms.
  These are setup observations only.
- Aaron accepted Uptime Kuma and console response and owns the review.
  The interval runs December 16 at 00:35 CST through December 17 at
  00:35 CST (06:35 UTC each day). W-051 chart continuity, AC-011 cost,
  final AC-012 checks and actual reboot behavior remain unverified.
  No scheduled reminder. Preserve the retained baseline.

## Acceptance results

| Plan criterion | Observed result | Status | Evidence and tested revision/target |
| --- | --- | --- | --- |
| AC-001 | Repository definitions and guides reviewed | Pass | [Foundation](#foundation) |
| AC-002 | Parent and pilot installed. Fresh fleet path unproven | Not tested | [Pilot installation](#pilot-installation-attempt) |
| AC-003 | Parent retained chart data across restart | Pass | [W-039](#parent-acceptance) and [receiver](#receiver-attempt) |
| AC-004 | Ordinary DNS and verified HTTPS worked over both families | Pass | [Browser](#browser) and [receiver](#receiver-attempt) |
| AC-005 | Cloud login and signed-out denial passed. Direct access rejected | Pass | [Browser](#browser) and [receiver](#receiver-attempt) |
| AC-006 | Encrypted inbound peer and denial checks passed | Pass | [Attended outcome](#w-041-attended-outcome) |
| AC-007 | Loopback only and four LAN denials | Pass | [Child](#child-activation) |
| AC-008 | One Parent and one pilot in both Room sessions | Pass | [Attended outcome](#w-041-attended-outcome) |
| AC-009 | Five workload pairs and journal checks passed after the [initial failure](#child-activation) | Pass | [Attended outcome](#w-041-attended-outcome) |
| AC-010 | ML online and classifying. Training coverage under review | Partial | [Recovery](#ac-013-recovery) |
| AC-011 | Corrected day and shorter baseline | Accepted with limits | [December 24 disposition](#december-24-pilot-disposition) |
| AC-012 | Paired checks and all 288 scheduled Munin polls | Accepted with limits | [December 24 disposition](#december-24-pilot-disposition) |
| AC-013 | Bounded interruption, automatic reconnect and sampled backfill | Passed | [Recovery](#ac-013-recovery) |
| AC-014 | Five Agents live. Remaining inventory review pending | Partial | [Wave](#december-24-agent-upgrade) |
| AC-015 | Record reconciled. Final review pending | Not tested | [Ledger](WORK.md#tasks-and-findings) |
| AC-016 | Native PostgreSQL and Redis monitoring cancelled by Aaron | Withdrawn | [Decision](#w-049-cancellation) |
| AC-017 | Nine containers on three stores. [Parent alarms verified](#december-24-silent-alert-verification). [Cloud status verified](#w-057-zero-readback) | Partial | [Deployment](#december-24-agent-upgrade) |
| AC-018 | Both proxy streams and charts verified through role changes | Passed | [Proxy acceptance](#december-24-proxy-acceptance) |

## Fresh installation and reproducibility

W-002 and W-003 distinguish the existing Bookworm installation from
a fresh build. W-016 and W-035 cover startup and listener defaults.
W-045 checks the Trixie candidate against actual inventory. The existing pilot passed installation. No clean replacement,
upgrade or package reversal was observed. W-015 covers renewal independently of initial TLS acceptance.

## Failure and recovery

[W-034](#w-034-activation-outcome) and [W-036](#parent-acceptance)
returned to containment before W-039. [DNS v1](#browser) stopped before
publication. [W-043](#w-043-reassessment) stopped observation and did
not modify services. Aaron attended activation. No evidence establishes
independent unattended observer-loss detection, backup acknowledgement
or automatic recovery. No reminder was scheduled for local testing.

## Residual work and permanent documentation

[Operations](../../netdata/docs/OPERATIONS.md) owns installation,
verification and recovery. The [design](../../netdata/docs/NETDATA_DEPLOYMENT_PLAN.md)
still governs one claimed Parent and private Children. [Ledger](WORK.md#tasks-and-findings)
items W-002, W-005–008, W-015, W-019, W-037, W-041, W-047 and W-053 retain the gaps.

## Completion decision

No fleet acceptance decision. The Parent, dashboard and masked pilot evidence supports
their stated scope only. Pilot enrollment and wider rollout
remain separate from workstation qualification.

## December 19 enrolled day review

Partial. Reviewed the enrollment record and local Netdata pilot evidence.
No subsequent retained export established December 16 00:35 through
December 17 00:35 CST coverage for both hosts. Five workload pairs,
scheduled protection, chart continuity and resource comparisons remain
unverified under W-051 and W-052. No conclusion about host retention,
service failure or capacity follows from the missing export. No live check.

## December 19 retention inspection

Monitoring checked both hosts over pinned SSH. Both Agents were active
with start times before the interval. The Child uses RAM with retention
set to 3600. Its journal begins December 16 at 20:05 CST. The Parent
uses a 14-day, 60 GB tier zero. Files created December 14 and updated
December 17 span the window. The installed CLI rejected the retention
command. File dates cannot prove chart coverage.

The December 16 Nautobot producer receipts passed the same bounded checks
as the [pilot records](../../../homelab-server-configs/Nautobot/docs/ROADMAP.md#december-19-host-receipts).
The authenticated Parent session was unavailable. Check gaps, stream
freshness, both Agents, resource margins and all five CPU and memory
pairs across protection against the accepted baseline. Reconcile
availability and service evidence before accepting AC-011 or AC-012.

Private evidence `overdue-20261219.yLvCgh5Y` covers retention and protection.
Monitoring retains its logs through the pilot acceptance review.

## December 19 authenticated review

Aaron signed into the Parent. Monitoring recovered December 16 00:35
through December 17 00:35 CST on both nodes. The earlier access limit
is resolved. W-051 failed. AC-011 remains open and AC-012 lacks complete
service and recovery evidence. No rollout or corrective deployment.

### Protection and recovery

The December 16 producer receipt passed the bounded checks recorded
above. In the finer chart query, scheduler CPU and RAM ended at 03:20:12,
web at 03:20:16 and worker at 03:21:28 CST. PostgreSQL and Redis continued
through all 288 five-minute buckets. The HTTP check reported bad status
around protection and returned to success by the bucket ending 03:26.
Bucket boundaries do not establish precise outage duration or alert receipt.

No replacement series appeared for the three roles during the day or
in the December 19 recent view. All five units were active at readback.
Nautobot health returned 200 over IPv4 and IPv6 in 232 and 211 ms.
Both Agents were active and the Parent had an established Child socket.
Only PostgreSQL and Redis still matched the installed paths.
The [renderer](../../netdata/render.py) binds full container IDs.
Replacement invalidates those selectors. The application recovered
while monitoring stayed incomplete. Correct the maintained selection
and fresh-install path before requalification. Preserve exclusions.

### Day measurements

Each cell with two values gives p95 and maximum of five-minute averages.
The 288 uptime buckets increased on both hosts. Short gaps or spikes
can be hidden. Neither host showed swap activity or OOM kills.

| Measurement | Child | Parent |
| --- | --- | --- |
| Agent process CPU, percent of one core | 7.77 / 8.11 | 3.96 / 4.46 |
| Netdata service CPU, percent of one core | 12.55 / 12.93 | 6.02 / 6.47 |
| Service anonymous memory, MiB | 152.78 / 153.21 | 444.79 / 448.52 |
| Minimum available RAM, MiB | 5926 | 14957 |
| Host CPU including I/O wait, percent | 8.91 / 59.28 | 4.09 / 5.03 |
| I/O wait, percent | 0.15 / 0.18 | 0.17 / 0.30 |
| Combined reads and writes, KiB/s | 134 / 640 | 959 / 1937 |
| Root used space change, GiB | +0.001 | +0.373 |
| CPU temperature, Celsius | 50.19 / 57.52 | 42.73 / 43.36 |

The Child HTTP response chart showed 245 / 261 ms without a family
split. The short enrollment CPU averages were 12.66% and 7.52%.
Anonymous memory excludes other service charges. The incomplete
baseline cannot establish matched daily cost or incremental Parent
load. Keep historical dual-stack latency, alert correlation, exact
stream continuity and reboot acceptance separate.

Monitoring retains sanitized chart summaries and selector readback
in the same private evidence directory through pilot disposition.

## W-051 replacement selector

December 19, local qualification. Aaron reports daily Kuma interruptions
around 03:20–03:25 CST. The writer pause is expected. The
[observed defect](#december-19-authenticated-review) is missing data
after recovery. No notification evidence was needed for this finding.
Keep alert delivery and recovery checks separate.

The [renderer](../../netdata/render.py) still requires five exact
payload identities. Its output now follows replacements under those
five service paths. The retained v2.13.0 matcher source compiled with
local allocation and string adapters passed 35 positive and negative
checks. The UID 999 rule occupies 1,610 bytes. The matcher accepts a
nonempty direct suffix and does not enforce the ID format at runtime.

The retained enrollment overlay and base matched their recorded
identities. Fresh rendering changed only the selector. Local checked
replacement, exact restoration and rejection of altered input passed.
Thirty pilot, renderer, peer and bootstrap tests passed. Monitoring
holds the private candidate and review record in
`w051-20261219.fvUz5htt` through deployment and recovery review.
It is a configuration candidate only. No live Agent loaded it.
Verify actual chart rediscovery under the [enrolled update procedure](../../netdata/docs/OPERATIONS.md#update-an-enrolled-pilot-selector).

## W-051 attended update

December 19, 15:08–15:10 CST. Aaron confirmed console access and Kuma
coverage and signed into the Parent. Both pinned hosts passed admission.
The approved file and source pins matched. The current five mappings
produced the reviewed rule. The enrolled path in
[pilot_target.py](../../netdata/pilot_target.py) uses the existing checked
replacement with active service checks. Twenty-one local pilot tests
passed including protection refusal, recovery and original-file drift.

The Child saved and read back the original under the private recovery
directory identified by the operation ID. Only netdata.conf changed.
The Child restarted once. The first readback showed a disconnected
stream. One encrypted connection then matched both host sockets and
the authenticated Parent. CPU and RAM samples advanced for each of
the five current payloads by 15:10. Both hosts passed dual-stack
HTTPS checks, memory and disk margins. Boot identities, Parent
invocation, workload PIDs and swap and OOM counters were unchanged.
The Child stayed enabled with loopback listeners and masked updaters.
No rollback. Monitoring retains the private operation ID, source pins,
recovery copy and readbacks under the W-051 review reference through
acceptance and separate retention disposition. Do not repeat the update.

## W-051 handoff

Aaron requested handoff and approved one scheduled check-in via pinned
SSH to svmf with HTTP confined to loopback. The stateful scheduler
was healthy with persistent storage and one of 100 slots occupied.
The approved Pushover, Discord and Mailgun routes matched. Codex
registered one informational reminder for December 20 at 03:05 CST
(09:05 UTC). The definition and occurrence matched the exact preview.
The private W-051 evidence directory holds the creation receipt and
readback. Verify delivery when Aaron resumes. Keep the receipt through
separate retirement. No deletion or repeat send authorized.

For [methodology W-014](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/WORK.md),
this change had one deployment approval, no repeated authorization,
one separate reminder decision and no corrective deployment or rollback.
Aaron asked what to authorize and what Kuma coverage meant. The login
and recovery confirmation could have been combined more clearly.
The preliminary reconnect and native chart discovery were acceptance
observations. No extra service or observer was added. The checked
enrolled update now requires maintenance. No operational stop, scan
alert or verified false positive. Historical prompt counts are unknown.

## W-051 morning review

The new standing decision supersedes the 03:05 check-in. Verified
07:15 CST December 20 in both Apprise views, then removed only the
unchanged old occurrence and verified absence. See [Notification W-028](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#standing-reminders).
Delivery and acceptance are pending.

The December 19 native mappings and advancing chart summaries establish
a baseline. The authenticated review recovered three-day-old chart
history, and producer receipts survived earlier cycles. Read the latest
freshness state before the next daily cycle can replace it. The 03:19
cutoff on December 21 is a conservative review boundary, not a retention
guarantee. Verify coverage immediately before the pause and after
recovery. If an intervening replacement cannot be mapped, keep the gap
open. No production schedule, supervision or restart changed.

## W-051 December 20 verification

**Passed for this scheduled cycle.** The authenticated Parent retained
both CPU dimensions and RAM for all five workloads across protection.
The three writers acquired new container IDs. Both database IDs stayed
the same. The December 19 readback and current Child cgroups matched
the respective chart suffixes. Both host boot IDs and both Netdata
invocation IDs matched the post-update record.

All times below are December 20, 2026 CST. Service events come from
the user manager. Chart times are returned one-second timestamps for
both CPU and RAM. A service start does not establish application readiness.

| Role | Last prior sample | Unit stopped | Unit started | First replacement sample |
| --- | --- | --- | --- | --- |
| Scheduler | 03:20:11 | 03:20:12 | 03:22:07 | 03:22:10 |
| Web | 03:20:16 | 03:20:16 | 03:22:05 | 03:22:08 |
| Worker | 03:21:28 | 03:21:28 | 03:22:03 | 03:22:05 |
| PostgreSQL and Redis | Continuous from 03:10:00 through 04:12:00 | No stop | No replacement | 3,721 timestamps per series |

No missing returned seconds within any mapped segment. Each replacement
continued through 04:12. All ten current charts also returned 61 consecutive
points through 10:01:09. Numeric points can include interpolation. HTTP
bad status was visible during protection. The success dimension returned
to 1 by 03:25:30 and stayed there through 04:12. This is neither exact
outage timing nor proof of alert delivery. A read-only Kuma lookup on
svmf failed to open the database. The live Kuma owner is a separate
host outside this two-host review. No Kuma incident times are claimed.

The retained producer receipts passed the maintained
[receipt checks](../../../homelab-server-configs/Nautobot/ansible/scripts/inspect-recurring-cycle.py#L43).
Protection started 03:20:00, writer recovery was verified at 03:25:00
and protection finished at 03:25:47. Logical comparison, ordered capture,
resume, upload, integrity, snapshot delta and disposal passed. The user
journal records the scheduled freshness service starting and finishing
successfully at 04:05:03. The later freshness file recorded true at
09:50:48. That mutable file alone cannot prove the 04:05 execution.

Aaron confirmed the 07:15 check-in receipt. The private preview identified
one matching completed run. After immediate comparison, retirement removed
only that occurrence and left the other three records unchanged. The
scheduler reported three of 100 slots used. No restart, replay, new
notification, rollout or recovery action. The review browser was closed.

Monitoring retains the chart summaries, role comparisons, service journal,
receipt results and reminder closure in private netdata-w051-review.AdHaWTnx
alongside the December 19 W-051 reference through pilot disposition. This
cycle resolves replacement discovery. It cannot fill the December 16 gaps
or settle W-052 resource, dual-stack, alert or service acceptance.

Workspace verification covered WORK and RESULT and selected no additional tests. Portfolio audit, whitespace and scoped hooks including Gitleaks passed.

## W-052 December 20 reconciliation

**Original day reviewed. Acceptance withheld.** The enrolled interval
ran December 16 at 00:35 CST through December 17 at 00:35 CST.
Monitoring compared retained five-minute summaries with the
[baseline](#w-043-reassessment), [day measurements](#day-measurements)
and [operating margins](PLAN.md#approved-masked-installation-limits).
These margins screen for risk. They do not establish a new daily cost
allowance or make the expected writer pause a failed installation.

### Kuma correlation

Aaron authorized a read-only inspection on j2-svpi3bmf. Monitoring read
only Nautobot monitor IDs 25–27, status and time for 03:10 through 04:12
CST on both dates. This resolves the earlier lookup on the wrong host.

| Day | Retained events across all three monitors | Interpretation |
| --- | --- | --- |
| December 16 | DOWN 03:22:49–50 and UP 03:25:49–50. Only those two rows per monitor remain in the window. | Recovery matches Netdata HTTP success by 03:26. The first failing probe and precise outage length cannot be recovered from these rows. |
| December 20 | Each monitor retained 62 rows. Five consecutive pending checks began 03:20:48–49. UP resumed 03:25:48–49. No DOWN row. | Consistent with the [observed recovery](#w-051-december-20-verification). Pending checks establish neither a DOWN transition nor alert delivery. |

These are endpoint observations. The writer stop times come from service
and chart evidence. The monitors cannot establish three container states
or receipt of notifications. No alert was tested.

### Acceptance disposition

- **AC-011 remains open.** Both hosts retained 288 increasing uptime
  buckets. Minimum available RAM was 5,926 MiB on the Child and 14,957 MiB
  on the Parent. Minimum available root space was 870.775 and 1,727.064 GiB
  respectively. Child peak host CPU 59.28%, I/O wait 0.18% and temperature
  57.52 °C stayed within reference margins at this resolution. Peak CPU
  exceeded the shorter baseline peak by 3.45 percentage points and minimum
  available RAM was about 107 MiB lower. These differences do not isolate
  Agent cost. The baseline covered only 8 h 25 min. Throughput cannot
  establish device busy time. Continuous throttle state, brief peaks and
  incremental Parent cost remain unproven.
- **Original workload coverage failed.** Each writer retained only 34 of
  288 five-minute buckets on its old series with no replacement coverage.
  PostgreSQL and Redis continued. The later W-051 success closes the defect
  for the tested cycle. It cannot reconstruct the original missing samples.
- **AC-012 remains partial.** Enrollment and later paired HTTPS probes
  passed. The original HTTP chart does not distinguish address families.
  Complete day-end owner checks, historical family latency and continuous
  stream identity cannot be inferred from those snapshots. AC-013 backfill
  and reboot behavior require separate authority and evidence.

**W-053 proposal.** Use a full retained day starting after the December 19
selector handoff, including December 20 protection. Verify retention first.
Check both nodes, chart gaps, device utilization, available controls,
restarts, encrypted peer and repeat owner checks over both families.
Compare like-for-like metrics. Preserve the historical baseline limitation
and flag unsupported measurements for Aaron's disposition. No new sampler,
job replay or deployment. This proposal schedules no observation and
confers no rollout authority.

Monitoring retains netdata-w052-kuma.7WnIBeXF (filtered events and read
status), overdue-20261219.yLvCgh5Y (day summaries) and the W-051 reference
through pilot disposition. No host state changed.

Workspace verification covered both updated records. No further tests selected. Portfolio audit, scoped hooks including Gitleaks and whitespace checks passed.

## W-053 interim review

December 20, 10:24 CST. Aaron approved a retained post-correction day
and paired read-only service checks. The interval is December 19 at
15:10 through December 20 at 15:10 CST (21:10 UTC both days). It covers
the [normal protection cycle](#w-051-december-20-verification). No new
sampling job, restart or rollout. The original W-052 gaps remain.

Pinned owner checks found unchanged boot IDs and Agent invocations since
the update, one established stream socket per host, no failed units,
zero swap and OOM counters and no throttle flags. Neither Agent unit
reported a finite CPU quota, memory high or memory maximum. Workload
services, Munin, both Agents and Parent Apache, Apprise and Mailrise
were active. Backup timers were active and both jobs idle with success.
All five current containers reported zero restarts. This does not erase
the known writer replacements.

| Interim observation | Child | Parent |
| --- | --- | --- |
| HTTPS 200 IPv4 / IPv6 | Nautobot 210 / 213 ms | Dashboard 63 / 63 ms |
| Available RAM | 5,924 MiB | 14,727 MiB |
| Minimum available space across checked paths | 870.77 GiB | 1,726.11 GiB |

The Child Munin invocation changed. The journal shows an orderly stop
and start at 00:57:38–39 CST on December 20. The nearby package log
showed no transaction. Cause and any collection gap remain unknown.
Check that interval independently. Netdata invocation IDs were stable.
A socket count does not prove stream encryption or uninterrupted history.

Aaron selected a 15:15 CST retained review. Verified scheduler health,
persistence, destinations, capacity, uniqueness and the single 21:15 UTC
occurrence. Monitoring retains the creation receipt, private readbacks
and service checks in netdata-w053.TMzrk7un through pilot disposition.
Delivery remains unconfirmed. The reminder cannot resume Codex.

At handoff Aaron resumes Codex and signs in to the Parent. No console
attendance needed while waiting. Use [the enrolled-day review](../../netdata/docs/OPERATIONS.md#evaluate-the-enrolled-day)
on both hosts. Confirm endpoints, timestamps, resolution, gaps, workload
identities, stream encryption, resource margins and end-state services.
If missed, recover retained data promptly and report missing intervals.
No precise retention cutoff established. Reconcile the receipt under
standing authority. AC-011 and AC-012 remain open pending evidence.

Workspace verification covered WORK and RESULT with no additional tests. Portfolio audit, upcoming review listing, scoped hooks including Gitleaks and whitespace checks passed.

## W-054 Netdata MCP assessment

**Recommend a Cloud MCP pilot.** December 20. Aaron explicitly approved
Codex reading all available Netdata MCP data for portfolio work, including
logs and diagnostic functions. This supersedes the initial metrics-only
assumption. It does not grant mutation, external publication or unrelated
service access. The [2.13.0 tool table](https://github.com/netdata/netdata/blob/v2.13.0/src/web/mcp/mcp-tools.c#L129-L248)
marks all 13 active entries read-only, including function execution.
Treat that annotation as a description. Check the actual Cloud catalog and
function semantics before use and after upgrades. Stop on state-changing
or ambiguous calls. Keep raw sensitive results private.

### Observed access boundary

Pinned read-only inspection on svmf found an active 2.13.0 Parent,
bearer protection enabled, the packaged nd-mcp bridge and an owner-only
0600 key file. Only file metadata was checked. Both address families
expose forced TLS dashboard traffic on 19998 and streaming on 19999.
The two proxy addresses are the dashboard allowlist. The enrolled Child
is the streaming peer. No explicit MCP listener or MCP allowlist was
found in the active host's main configuration. The [versioned listener
contract](https://github.com/netdata/netdata/blob/v2.13.0/src/web/server/README.md)
separates dashboard and MCP permissions.

The [Caddy route](../../../homelab-server-configs/Caddy/configs/caddy/conf.d/20-netdata.caddy)
proxies the allowed LAN to the dashboard port. On both families the
unauthenticated control GET returned 412 and GETs to /mcp and /sse
returned 451. WebSocket upgrade requests also returned 451 without
switching protocols. Curl reported incomplete bodies on those two denials.
TLS verification passed. No MCP initialization, POST or authenticated
session was attempted. These observations cover the tested paths only.
At the upstream socket the client is a proxy. Allowing those proxy IPs
alone cannot distinguish Codex from another forwarded client.

### Alternatives

| Path | Assessment |
| --- | --- |
| Local Parent | The [2.13.0 MCP documentation](https://github.com/netdata/netdata/blob/v2.13.0/docs/netdata-ai/mcp/README.md) requires a claimed Agent and MCP key under bearer protection. It describes sensitive functions including logs. A bridge cannot narrow that key. Reusing the streaming port or broadening the dashboard breaks the existing boundary. No per-client revocation or useful caller attribution was established for the shared key. |
| Netdata Cloud | [Homelab qualifies in the published offering](https://www.netdata.cloud/blog/netdata-cloud-mcp-server/). The design records this plan. No authenticated billing, Room membership or effective account permission check occurred. Cloud avoids new inbound rules. The [token scope](https://github.com/netdata/netdata/blob/master/docs/netdata-cloud/authentication-and-authorization/api-tokens.md) grants MCP endpoint access and tokens have no automatic expiry. Even a Room-limited [Observer](https://github.com/netdata/netdata/blob/master/docs/netdata-cloud/authentication-and-authorization/role-based-access-model.md) may run read-only functions. No evidence establishes a server-side per-tool restriction or complete audit trail. |
| Workstation | Codex CLI 0.179.0 was present. No matching Netdata server appeared in the user configuration. [Codex](https://developers.openai.com/codex/mcp/) supports Streamable HTTP, a bearer environment reference and tool allowlists. Such filtering constrains this client only. Avoid a new bridge, paid upgrade or custom gateway without demonstrated need. |

### W-055 proposed Cloud pilot

Use the existing Homelab subscription if the actual Space supports it.
The [Cloud endpoint](https://learn.netdata.cloud/docs/netdata-ai/mcp)
uses outbound HTTPS and needs no new Caddy path, firewall opening or
Parent key. The 451 responses describe the current end-to-end route.
They do not identify Caddy as the rejecting component. Anonymous denial
is desirable. The dashboard listener does not advertise MCP, so passing
a key through that route is not a supported plan. Keep the browser fallback.

1. Check connected nodes, Space membership and the available token scope
   without displaying tokens. Prefer a separate Space-appropriate identity
   where it improves attribution. Observer omits sensitive diagnostics.
   Evaluate Troubleshooter for those reads. Do not add seats or grant admin
   privileges just for this integration. Verify actual role enforcement.
2. Propose a dedicated revocable scope:mcp token. Store it separately
   in Doppler. The [Doppler CLI](https://docs.doppler.com/docs/accessing-secrets)
   supports named retrieval. On local Codex, qualify a small trusted
   [HTTP header helper](https://developers.openai.com/codex/mcp/) with a
   dummy value before provisioning. Request just the named secret, return
   its authorization header only to the client over the private process pipe
   and fail closed on missing access. Never log headers, put values in
   settings or launch Codex under Doppler. Follow [workspace custody](../../../homelab-docs/docs/doppler-secrets-management.md).
   A named lookup does not narrow the underlying Doppler principal.
3. Verify tools, attribution and actual data visibility. Compare [W-051](#w-051-december-20-verification)
   and [W-052](#w-052-december-20-reconciliation) within retention. Require
   matching node identities, timestamps, five CPU/RAM pairs, three
   replacements, database continuity and honest gap and rollup reporting.
   Check alert history and one bounded read-only diagnostic. If expired,
   use a matched normal cycle. Keep producer receipts, Kuma and native
   service proof independent. Do not replay jobs.
4. Assess time and sign-ins saved on a second session. Verify revocation
   at Netdata, end cached sessions, verify denial and retain browser
   access. Rotate by replacing the credential and testing the new connection
   before revoking the old one. Removing a Doppler value alone does not
   revoke a token. Prefer local Parent access only if Cloud fidelity,
   availability or data handling is inadequate and a separate protected
   route is justified.

Monitoring retains netdata-w054.5OAzk5pY privately through disposition for
the sanitized Parent and edge findings and reviewed upstream references.
No key contents, credential creation, server registration, proxy changes
or subscription changes. Cloud access and Doppler integration remain untested. W-053 remains independent.

Workspace verification covered all three records with no additional tests selected. Six portfolio tests, audit, whitespace and scoped hooks including Gitleaks passed.

## W-055 Netdata Cloud MCP pilot

December 20. **Workstation integration qualified.** Installed the
[helper](../../netdata/codex_headers.py) owner-only and added one
[Codex entry](../../netdata/docs/CODEX_MCP.md) without changing existing
servers. The operator provisioned the dedicated Doppler secret. The
client reached the existing Homelab Space and both expected nodes. The
Cloud catalog differed from the local Agent table. Fourteen tools were
marked read-only. The installed allowlist exposes those 14 and excludes
trigger_report. Newly published tools require review. No paid change,
report creation, service restart or infrastructure modification.

- Local tests covered named lookup, missing, malformed and multiline
  values, timeout and refusal of regular-file output. Codex 0.179.0
  accepted a helper path string. A disposable loopback server confirmed
  authentication, refresh with a changed dummy credential and refusal of
  an unchanged rejected one. An isolated Cloud client with the helper
  unavailable discovered zero tools. A fresh client using the installed
  registration recovered the same historical CPU and alert results without
  browser sign-in. No live token revocation was attempted. The configured
  token's exact scope and account audit history were not independently read.
- Profile, node discovery, metric metadata search, alerts, node tool
  discovery and one bounded mount-point read worked. Metric node filtering
  required a UUID. The 62-minute W-051 interval returned eight CPU and eight
  memory series covering three replacements and two continuing databases.
  Narrowed one-second windows matched all three last prior and first new
  timestamps against the [Parent record](#w-051-december-20-verification).
  The Child alert query returned six transitions. This comparison verifies
  timing and gaps, not every raw dimension or the fidelity of every tool.
- The single W-052 day request counted 288 timestamps but omitted the
  full table. Four six-hour queries per metric reproduced 34 populated
  five-minute buckets per writer and 288 per database in both contexts.
  No missing interval was filled. W-053 must check actual rows and use
  independent service evidence. Its existing reminder and holds stand.

December 20. [Methodology W-039](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#ac-020-evidence-storage)
retired nine unintended plugin clones from the isolated client directory
and confirmed the retained evidence by content. Treat the remaining
client files as historical evidence. Never launch a client from this copy.

Monitoring retains netdata-w055.0E5G0rhD privately through integration
review. It contains bounded tool responses, isolated client checks and
the nonsecret registration. Keep historical evidence private. No header
values belong in logs. The running conversation may need a fresh Codex
session to discover the installed tools.

Workspace verification covered seven files. Both helper tests and all six portfolio tests passed, as did the audit, scoped hooks, whitespace and Gitleaks checks.

## W-053 corrected day

December 20, 2026. Resumed at 15:15 CST. The retained window covers
December 19 at 15:10 through December 20 at 15:10 CST, 21:10 UTC on
both dates. The enrolled Child and Parent were reachable in Cloud.
Checked four six-hour tables per metric with the node UUID, 72 rows
each. Three final requests hit rate limiting. Bounded retries returned
the missing tables. Verified all 288 distinct interval ends per host
metric at five-minute spacing. Uptime increased throughout.

### Corrected measurements

Paired values are nearest-rank p95 and maximum of five-minute means.
Host CPU includes wait. Agent CPU uses one core as 100 percent.
Service memory is anonymous memory only. Disk utilization covers sda
on the Child and nvme0n1 on the Parent.

| Measurement | Child | Parent |
| --- | --- | --- |
| Agent process CPU, percent | 7.86 / 8.10 | 4.06 / 6.37 |
| Netdata service CPU, percent | 12.59 / 12.88 | 6.11 / 8.41 |
| Service anonymous memory, MiB | 150.00 / 150.49 | 603.28 / 609.59 |
| Minimum available RAM, MiB | 5,921.49 | 14,691.23 |
| Host CPU, percent | 8.85 / 59.47 | 4.18 / 4.70 |
| CPU wait, percent | 0.15 / 0.19 | 0.17 / 0.20 |
| Disk busy, percent | 0.52 / 1.08 | 0.19 / 0.25 |
| Combined disk throughput, KiB/s | 135.73 / 617.30 | 960.49 / 1,625.70 |
| Root used change, GiB at reported precision | 0.00 | +0.30 |
| CPU temperature, Celsius | 49.24 / 55.68 | 41.04 / 41.38 |

**AC-011.** The [reference margins](PLAN.md#approved-masked-installation-limits)
held at this resolution. Neither host showed swap traffic or OOM kills.
Child peak CPU exceeded the shorter baseline by 3.64 percentage points.
The Parent service anonymous memory peak increased by about 161 MiB
from the [first day](#day-measurements). W-006 should compare the trend
against retention and available RAM before adding peers. This is not
an estimate of incremental Child cost. The accepted baseline covers
8 h 25 min. Short peaks, matched full-day cost and continuous throttle
state remain unproven. Hold final cost acceptance for disposition.

### Coverage and owner checks

- Both CPU and memory covered every five-minute bucket for PostgreSQL
  and Redis. Each writer had 147 consecutive old and 142 consecutive
  new buckets overlapping in the replacement bucket. That is 288 unique
  buckets, not uninterrupted operation. The [one-second review](#w-051-december-20-verification)
  identifies the actual pauses, recovery, integrity and freshness.
  [Kuma events](#kuma-correlation) record the associated outage.
  All five latest chart suffixes matched current payloads.
- Pinned paired checks found unchanged boots and Agent invocations,
  unchanged resource controls, active owner services and timers, idle
  successful backups, no failed units or throttle flags. All five
  workloads matched the interim identities with zero restarts.
  Minimum free space across checked paths was 870.77 and 1,726.03 GiB
  respectively. Nautobot HTTPS returned 200 in 208 / 220 ms over IPv4
  and IPv6. Parent HTTPS returned 200 in 70 / 63 ms. Nautobot history
  showed 289 / 313 ms without a family split.
- Cloud lacked the streaming function. Direct browser requests returned
  412. The authenticated Parent Live view returned 200. After normalizing
  IPv6 socket brackets, two advancing reads matched exactly one online
  encrypted inbound Child by node ID and both socket endpoints. InSince
  was December 19 at 15:08:39 CST. This supports continuity without
  proving every second, cipher or certificate check. Browser closed.
- **AC-012.** Paired end checks passed. Child Munin service CPU had
  45 populated one-second rows ending 00:57:16–00:58:00 CST, including
  the [observed restart](#w-053-interim-review). This cannot establish
  master collection or cause. Monitoring to check retained polling
  evidence or document the accepted limitation. Historical dual-stack
  latency remains unknown. Keep overall acceptance open.

### Handoff

Aaron confirmed the reminder. Discord recorded the matching Netdata
check-in at 15:15:00 CST. The first scheduler reads needed JSON content
negotiation and nested limits parsing. No mutation occurred on either
failure. The protected preview matched one successful unchanged run.
Immediate recheck and retirement preserved the three unrelated records,
with three of 100 slots used. Monitoring retains private end samples,
chart summaries, reminder and retirement receipts in netdata-w053.TMzrk7un
through pilot disposition. No new send, restart, replay or rollout.

W-056 reopens the access choice for the demonstrated streaming gap.
Prefer checking whether a restricted Parent alone can answer it before
considering any per-host access. Preserve Cloud, authenticated fallback,
Doppler custody, current ingress restrictions and cost. No deployment
authority. AC-010 training, AC-013 interruption and expansion remain
separate. Do not repeat the day automatically.

## December 24 pilot disposition

Aaron accepted the measured December 19–20 pilot with explicit limits on
AC-011 and AC-012. Keep the 8 h 25 min pre-install baseline and corrected
24-hour observation. Neither a matched baseline nor historical latency by
IP family exists. Five-minute means cannot establish short peaks or
continuous throttle state. Do not repeat the day or extrapolate fleet cost.

The two retained master update logs cover 288 distinct five-minute polls
ending after 15:10 CST December 19 through 15:10 December 20. Every Pi 4
worker exited 0 without a signal. The 00:55 and 01:00 polls bracketed the
00:57:38 node stop and start at log rotation. The installed postrotate
action requests a restart. This establishes polling continuity at scheduled
resolution. The journal cannot independently identify who invoked the restart.

W-006 still applies. Cloud returned 114 hourly Parent service anonymous
memory means through December 24 at 09:00 CST. Peak 616.25 MiB. The
December 22 restart breaks trend continuity. The first complete hour
starting at 15:00 CST after restart ended at 286.06 MiB. The last mean
was 463.26 MiB. Available RAM at readback exceeded 14 GiB and the current
service reported no OOM events. Review stabilization against retention
before adding peers. Preserve the private Monitoring series
`netdata-w053-20261224/hourly.txt` until that review and authorized retirement.
No rollout or reboot approved.

## December 24 expansion decision

Aaron moved the memory review to follow-up. Cloud showed 466.26 to
468.39 MiB in five ten-minute means ending at 09:50 CST for J1-SVMF
`systemd.service.memory.ram.usage`, instance `systemd_netdata.mem`,
dimension `anon`. Host MemAvailable was 15,336,128 KiB and the service
reported zero OOM events. The service started December 22 at 14:29 CST.
These readings establish headroom only.

At December 29 16:15 CST compare 168 complete hourly intervals starting
December 22 at 15:00 CST with effective retention, cache, peer changes,
available RAM, swap and OOM counters. Verify uptime and service continuity.
Split at restarts and report missing samples. Investigate sustained growth
or pressure before proceeding further. No new collector or enrollment.

W-028 verified a single enabled occurrence for 22:15 UTC in both lists.
Monitoring retains the saved definition under netdata-w053-20261224
as w006-checkin.json through delivery review and authorized retirement.
The reminder does not start Codex.

## December 24 workload samples

W-057 and W-058. Read-only collection under the existing owners found
three svmf, one Pi 3 and five Pi 4 containers. All nine returned CPU,
memory and task counters from matching cgroups. No missing or unmapped
containers in those stores. Both proxies returned native HTTP, upstream,
reload and runtime metrics without exposing another listener. Monitoring
retains the five portfolio-20261224-review .resources snapshots through
host qualification. These samples establish source access only.
[Host acceptance](../../netdata/workloads/README.md) still needs installed
service timing, restricted reader access, overhead, local charts and
Parent parity. No stream interruption, new enrollment or workload change.

## AC-013 readiness

December 24. Pilot system.cpu reported a 4096-second span at one-second
resolution. The Parent enables one hour of replication. These are bounds,
not proof of contiguous samples. Monitoring retains the private
portfolio-20261224-review admission log through AC-013 acceptance.

For an attended pilot, first check the [authenticated peer](../../netdata/docs/OPERATIONS.md#verify-the-authenticated-stream)
and capture aligned one-second samples on both hosts. Recheck retention,
boot and service continuity. Qualify an automatically expiring interruption
limited to the pilot and the Parent stream port on both configured families.
Require independent expiry even if the controller disappears. Leave Agent,
SSH, dashboard, workload and Munin traffic intact. Obtain scoped approval
before interrupting anything.

Proposed test window is 60 seconds of interruption and five minutes to
reconnect and compare. Verify a real gap in Parent arrivals, uninterrupted
Child collection, then compare the complete interval and both shoulders
by timestamp and dimension without averaging. Confirm exactly one
encrypted peer, unchanged identities, no duplicate points, normal Parent
health and continuing model training. On drift or failed recovery remove
only the owned interruption if still present, verify connectivity and
stop expansion. Do not restart the RAM-backed Child or replay the test.

## December 24 enrollment checks

W-006. The isolated kernel test blocked only TCP 19999 to both Parent
addresses. Port 19998 remained reachable. Both families were blocked
at 58 seconds and reachable at 62 without cleanup. A first test could
not inspect PID 1. The harness now compares its own namespaces before
and after isolation. Native Pi 4 check-only validation passed with no
table installed. All 150 one-second CPU points had values. Cloud showed
both nodes but lacked the streaming function. Require a signed-in Parent
view before any live interruption. No backfill claim.

W-057 and W-058. Three native samples on each of five hosts completed
in at most 1.018 seconds. The disposable Bookworm systemd test verified
the proxy drop-in, read-only setgid handoff, two atomic writes, duplicate
installation refusal, retention and removal. This did not run a real
Agent. Verify reader discovery, timer cost, alerts and Parent parity
under the approved node stages.

| Prospective Child | Admission findings |
| --- | --- |
| Pi 3 | Trixie, constrained profile, stable route sources. No configured Netdata candidate. Check live memory and storage limits. |
| Preferred proxy | Bookworm, IPv6 source was the floating .56 VIP. Do not use that identity for streaming. |
| Standby proxy | Bookworm, currently uses its own .54 address. Verify source stability through role changes on both nodes. |

Both proxies offer a different distribution package. Both reported
failed certificate expiry checks tracked by Caddy W-024. Caddy and
Keepalived remained active. No occupied Agent ports on the three hosts.
Direct signature checking reported a second unknown signer alongside
a valid pinned signature. Isolated APT using the scoped key accepted
both upstream indexes. All six ARM64 root hashes matched 2.13.0.
Complete per-host dependency simulation, archive verification and
admission before changing packages. Never replay the Pi 4 installer.

Monitoring retains fleet-20261224-next expiry2, pilotvalidate, measure,
host cost and route summaries, insttest, instfinal, signed and aptiso receipts
through rollout review.

The service now defaults to an unconfigured account. An explicit drop-in
and a matching effective owner are required. The final isolated install
and recovery test passed again after that change. Workload and renderer
tests passed. The workspace verifier covered 19 of 24 files across this
review. Native nft check-only validation, systemd verification, sender
registry tests, isolated Caddy and candidate policy covered the five
omitted formats. No live stream operation or installation started.

## AC-013 recovery

December 24, 2026, CST. Aaron authorized one attended Pi 4 interruption.
The authenticated Parent showed one matching TLS peer. Both clocks were
synchronized. The initial 30 seconds matched across 120 CPU values.

At 13:15:17 the Pi 4 filter interrupted only the Parent stream for 60
seconds. Both address families recorded rejects. The Child lost its
socket and 21 of 26 live samples lacked Child user CPU. The filter
expired independently. The same Child reconnected over TLS at 13:16:26,
nine seconds after expiry. Replication returned to 100%. Both boots and
Agent invocations stayed unchanged. Only the matching temporary table
was removed and its absence verified. This approval is consumed.

The Parent returned all 100 one-second timestamps spanning the gap.
All 400 comparisons for user, system, softirq and iowait matched within
0.005 percentage points. This verifies sampled backfill. Live latency
and other dimensions were outside the comparison.

ML was online before and after. Trained dimensions fell from 3,224 to
2,451, 2,400 and 2,292 at 22, 43 and 154 seconds after reconnect.
No warning or critical alert was raised at the final room check.
W-006 will compare training coverage and eligible dimensions during
the December 29 memory review. The cause of the count change is unknown.

Monitoring retains the private fleet-20261224-next admission, filter,
cleanup, CPU and ac013-verified records through rollout review and
authorized retirement. No Agent installation or restart occurred.

## First workload deployment

December 24, 2026. Automatic review stopped the first request before
execution. Aaron then approved both named installations. Monitoring
installed J1-SVMF first and checked advancing Parent charts before
installing j2-svpi4mf. Each host passed the boot and Agent invocation
checks, file verification and first sample before timer enablement.
The root and Nautobot writers published 0640 snapshots for netdata.
The reader could read but could not write the file. Neither Agent
restarted. The existing stream and Munin nodes remained active.

| Host | Running containers | Completed snapshots observed | Parent charts |
| --- | --- | --- | --- |
| J1-SVMF | API, sidecar and Mailrise | 18 | 8 |
| j2-svpi4mf | Redis, PostgreSQL, web, worker and scheduler | 16 | 10 |

Both timers were active and enabled. No missing or unmapped names.
The first Pi 4 Cloud query ended before the first retained interval.
A later query showed all five workloads. A remote filter quoting error
was corrected by parsing loopback output locally. At 13:40 CST all 36
returned Pi 4 dimensions agreed with the local charts within 0.001%.
Cloud omitted 36 zero dimensions. Those lack independent readback.
No warning or critical alert was raised in the room at review. This
does not prove alert delivery or coverage for missing workloads.
Anomaly classification continued on both nodes. W-006 retains training
coverage and the memory review. Aaron chose earlier enrollment. Rebase
the observation after the final Parent restart. No restart occurred here.

## Remaining Child package review

December 24. The initial request for a gzip index failed. The signed
release lists XZ. Verified both XZ and expanded indexes. APT selected
2.13.1 dependencies against the 2.13.0 roots. A private family preference
resolved the mismatch. Empty-cache no-download checks failed, including
a repeated check where the command still specified no-download.
After reviewing the full command, separated the dependency projection
from the cache check. All 46 distinct downloads matched expected sizes
and hashes. Each host then verified its own files and produced the same
ordered install and configure actions offline as in its projection.

| Host | Version | New packages | Archive bytes | Upgrades or removals |
| --- | --- | ---: | ---: | ---: |
| j2-svpi3bmf | 2.13.0 | 24 | 175651994 | 0 |
| j1-svpihole0 | 2.13.0 | 22 | 174915098 | 0 |
| j1-svpihole00 | 2.13.0 | 22 | 174915098 | 0 |

Only disposable staging changed on these hosts. Pi 3 had 551 MiB
available, 7 MiB swap used, zero kernel OOM kills and no Kuma cgroup
OOM events. Memory PSI was absent. Compare swap deltas, cgroup events,
available memory and Kuma latency before and during installation.
The package scripts can grant plugin capabilities, add group memberships
and request Agent startup. The pilot caller enforces Pi 4 transport and
a 3 GiB admission floor. Preserve it. W-007 needs a Pi 3 caller using
the shared guarded tasks, constrained history, admission controls,
recovery and scoped approval. No package install or peer change here.

W-058. The preferred proxy selects the floating IPv6 address. Both
IPv4 sources already carry dashboard traffic and the renderer rejects
overlap. Qualify a destination-specific preferred source for the Parent
ULA on each proxy with Network, following the
[previous route work](../../../homelab-network/host-network/nautobot/HISTORY.md).
Keep the verified TLS hostname. Verify actual socket selection across
roles, fallback behavior and DNS and Caddy continuity. No route change
or VIP transfer occurred. Never replay the Nautobot operation.

Monitoring retains the netdata-workloads-20261224 admission, deployment,
chart, package and simulation receipts through fleet acceptance and
authorized retirement. The 55 Netdata tests and localhost Ansible
syntax and foundation checks passed.

## Pi 3 masked installation

December 24, 2026. W-007. The separate Pi 3 entry point uses the shared
package window and foundation selection. The Pi 4 entry point retains
its own identity and package checks. Only the new host receives the
private version preference. The controller binds the staged inputs,
offline actions and package checksums. The Agent and both updater
units must remain masked through configuration.

The 55 Netdata tests and playbook syntax passed. The target verified the
staged archives and recorded its original package inventory and control
state. Admission observed more than 535 MiB available, stable Kuma
invocation, HTTP 302, no new swap-out or OOM kills and over 22 GiB free.
Monitoring owns netdata-workloads-20261224/pi3 through acceptance and
authorized retirement. Keep the temporary target stage only through
verification or unresolved recovery. The install stage excludes activation.

Aaron approved one masked installation on j2-svpi3bmf. The approved
play consumed that authorization. The offline simulation matched all
48 ordered actions. The original play returned 2 on the post-install
swap check. The recovery block restored both APT timers after verifying
holds. No second installation ran.

Independent readback compared the installed inventory with the pre-change
copy. All 24 additions matched, with no upgrades or removals. All 17
Netdata packages were held. The Agent and both updater units remained
masked and inactive. File ownership, protected configuration hashes,
temporary policy removal and the package audit passed. The first manual
readback failed in local shell quoting. The replacement read-only check
verified the package state without invoking the installer.

Aaron accepted transient installation memory spikes. The original check
compared the entire transaction with the admission counter. The revised
check records installation swap-out separately and retains the OOM,
Kuma continuity and post-installation stability checks. The original
executed inputs and outcome remain in the private review.

The swap-out counter increased from 24,538 to 39,743 pages during the
transaction, about 59.4 MiB of cumulative writes. Six samples across
303 seconds after timer restoration showed no further increase. No
kernel or Kuma OOM kills occurred. The boot and Kuma invocation were
unchanged, HTTP returned 302 and Munin remained active. The last check
reported 557 MiB available and 30 MiB swap occupied. Repeated control
and package checks matched. Accept the masked installation under the
revised transient-spike decision. Runtime capacity remains untested.

Cleanup initially stopped on an APT-owned auxiliary directory. Verified
both APT-owned directories were empty, matched the review, state and
archive hashes, then removed only the temporary host stage. The maintained
revision passed 57 local tests and playbook syntax validation. No replay,
activation, Parent change or reminder change occurred.

## December 24 Agent upgrade

Aaron approved one attended wave. W-007 upgraded J1-SVMF, j2-svpi4mf
and j2-svpi3bmf in that order. Each host passed its own simulation
and installed 17 upgrades plus netdata-ip-intel-data, with no removals.
The initial selection missed the charts.d and python.d change from all
to arm64. Reconciled both architectures and the new DEM dependency with
signed indexes. The first no-download simulation lacked the APT cache
filenames. Verified canonical cache names and the full offline delta
before stopping any Agent. The 2.13.0 and 2.13.1 upstream cgroup source
files matched byte for byte. Historical installers still describe the
older closure. Refresh and requalify them before a fresh installation.

Each host restored its cold archive into private scratch, compared
content and checked the available SQLite databases. No downgrade ran.
The package preset reported a masked unit during each controlled stop.
Verified all three Agents enabled and running afterward, 18 holds each,
updaters still masked, APT timers active and clean package audits.
The Parent receiver matched its prior render before adding only the
Pi 3 peer. Both HTTPS front doors returned 200. The first Pi 4 store
read failed in the login directory. Rechecking from the filesystem root
confirmed all five containers. The pilot returned to Cloud after a
transient stale reading.

Pi 3 verified the Parent TLS chain over both families. The first
listener query ran before startup completed. Without another start,
the Child exposed only the two loopback listeners and connected via
its permanent IPv6 address. All three nodes reported 2.13.1 in the
intended Cloud Room. At 14:26 CST the ten returned Kuma dimensions
across six charts matched local values within 0.001%. Cloud omitted
zero dimensions. No raised warning or critical alerts were observed.
This did not test notification delivery or HA changes.

The Parent restarted at 14:17:43 CST. W-006 compares 168 complete
hours from December 24 at 15:00 CST through December 31 at 15:00 CST.
The December 31 15:15 CST reminder was verified in both lists before
retiring the unchanged December 29 entry. The bounded list includes
occurrences in addition to the saved fields. Confirmed the single
expected occurrence and nine occupied slots after retirement.
Aaron resumes Codex without console access. Review promptly if missed.

Monitoring retains netdata-workloads-20261224/upgrade privately for
package, peer, chart, recovery and W-006 evidence, including the new
w006-checkin.json. All three temporary host stages were retired.
Each host retains its private pre-upgrade archive under
/var/backups/netdata-20261224-pre-2.13.1 until recovery review and
authorized retirement. Do not replay this wave.

The Pi 3 recorded about 19.5 MiB of additional system swap-out during
activation and cleanup. The counter then stayed flat from 14:27:57
through 14:28:55. At the last sample 474 MiB remained available.
Kuma returned HTTP 302 in under 4 ms with no service restart or OOM.
Memory PSI was unavailable. W-006 will compare swap and service trends.
W-059 tracks held-version visibility. No new update scheduler was deployed.

The 57 Netdata and seven portfolio tests, localhost foundation check,
Markdown checks, portfolio audit and private evidence audit passed.
The focused test invocation needed the tests directory on the import
path. All 11 focused checks then passed.

## December 24 held release and health checks

W-059. APT-only coverage was insufficient. The Pi 3 returned its installed
version with no Netdata index. The first admission confused an idle
shutdown helper with package activity. After checking locks and services,
one approved signed source refresh passed. GPG initialized an incidental
root keybox and trust database. Retain them. A truncated output pipe
returned 141 after hold and boot checks. Independent readback confirmed
Kuma, Agent and 18 holds. All three trusted stable candidates and installed
versions matched 2.13.1. Cloud reported all three reachable.

Aaron approved the [workstation timer and attended command](../../netdata/docs/OPERATIONS.md#held-agent-maintenance).
The timer was enabled and active. First catch-up eligibility December 24
at 15:15 CST. One labeled test returned 200 and Aaron confirmed all intended
destinations. The 60 Netdata tests passed including suppression, recovery,
cancellation and stopping on failure. Verify the first scheduled result,
then qualify a separately reviewed patch with restored holds and streams.
No package transaction or Agent restart occurred during this check.

W-057. Installed [silent rules](../../netdata/workloads/README.md#parent-health)
on J1-SVMF under scoped approval. Reloaded health only. All six missing
and freshness instances reached clear with zero missing and fresh one.
The Agent PID and both streams persisted. A dump command did not produce
parseable JSON. Native read-only health transitions supplied the evidence.
Verify a missing transition and recovery separately. No paging claim.

W-058. Both Caddy services and Keepalived were active. Each private socket
reported seven healthy upstreams and zero unhealthy. Preferred still selected
the floating address ending in 56, standby selected 54. Neither has an
Agent installed. Default Debian APT offered 1.37.1. Qualify stable source
selection through failover and signed package projections before enrollment.
Continue fail-forward and review resources on schedule.

Monitoring retains fleet-followup-20261224 privately through the first
patch and workload acceptance. No independent host effects are authorized
by this record.

### W-058 source qualification

The default selection on the preferred proxy used the VIP even for TCP
19999. Network found table and priority 19999 unused on both hosts.
[Isolated routing check](../../../homelab-network/host-network/netdata/qualify-source.sh)
uses a disposable network namespace to distinguish stream and backend
traffic. The minimal image lacked the TCP name and the added socket probe
reversed its address and port arguments. Numeric protocol 6 passed route
lookups for both roles. Correcting the socket argument order verified both
ports. TCP 19999 selected each permanent address before, during and after VIP loss. TCP 8443 retained the original selection with the VIP present.
No live operation or successor is pending. Require real HA, fallback,
TLS and persistence checks before acceptance.

### W-059 scheduler admission

December 24 at 15:15 CST. The first scheduled check failed before
authentication. The user manager selected a different SSH identity.
All three samples failed. The relay command returned SSH 255. A hostname
check under the same manager failed public-key authentication. The
manager preview failed for all three hosts and the same preview with the
working shell agent passed for all three. Disabled the timer under the
approved failure plan. Preserved pending.json and the failed journal under
fleet-followup-20261224. No retry of the notification. Require scoped
identity binding, successful manager execution and timer readback.
The local binding test passed with an isolated Unix socket after the
sandbox denied socket creation.

Aaron approved the scoped SSH correction. The workstation now pins the
verified public identity and refreshes a user-only runtime link from
interactive Bash. No private key was copied. A fresh manager preview
and actual service execution both found all three releases current.
The old failed record remains archived. No pending record or replay.
A second truncated display triggered the timer disable trap after the
successful service run. Rechecked the journal and restored the timer
without repeating the service. Full readback confirmed active and enabled.
For future checks retain full output before limiting its display.
After WSL restarts open Bash with the reviewed key loaded. Check Monday
December 28 at 09:15 CST or next waking catch-up. If missed, inspect the
user journal and agent before relying on release coverage.

The final suite passed 61 Netdata tests and two relay tests. The binding
and service fix also passed native SSH and systemd checks. The Vexp review
omitted systemd units, the alert configuration and inactive Caddy YAML.
Separate systemd, live health and Caddy policy checks covered those
formats. Kuma unit verification excluded the absent workstation dependency.
Production relay activation remains open.

### December 24 follow-up admission

The fresh W-059 command again found no newer candidate on any enrolled
host. W-057 recorded only initialization and clear transitions. No actual
outage occurred. The live W-058 route check still selected the floating
source on the preferred proxy. Keep the two proxy packages and route
changes out of the Caddy credential transaction.

### December 24 silent alert verification

The [attended test](../../netdata/workloads/verify_transitions.py)
on J1-SVMF verified both streams and six clear rules. With automatic
timer restoration armed, one extra expected name was absent from the
real store. No container stopped. The missing alarm was observed
critical 37 seconds after baseline and the stale alarm at 127 seconds.
The timer resumed, the guard retired and all six were clear on a fresh
sample at 157 seconds. These are observation bounds. No alert was sent.
Retain the test interval in monitoring history. This proves the Parent
rules, not Child-specific failure injection or omitted Cloud dimensions.

### W-058 live source review

On December 24 the standby and then primary temporarily selected
permanent IPv6 sources for Parent TCP 19999. Actual socket checks on
the primary changed from the VIP to its permanent address and back
after removal. The standby stayed on its permanent address. TCP 8443
was unchanged. Both checks removed their exact additions. All twelve
independent DNS and HTTPS probes passed and all four VIPs remained on
the primary. No failover, package installation or Parent change.

The first projection stopped at shell parsing. Corrected private
simulations on both Bookworm hosts matched all 18 verified 2.13.1
archives, five Debian dependencies and the same 46 install and configure
actions. Zero upgrades or removals. The older 22-package projection
is superseded. The existing Pi 3 installer binds another host and
release. Its package verifier expects 17 family members. Keep those
limits for that operation. Qualify the proxy-specific 18-member
transaction, persistent routing, IPv4 denial and separate peer admission
before the [attended HA handoff](../../../homelab-network/host-network/netdata/README.md#dedicated-attended-handoff).
Aaron requested preparation only for the handoff. Monitoring retains
fleet-continued-20261224 through acceptance and recovery review.

The cross-repository completion helper covered 32 of the initial 46
paths. Remaining configuration and manifest checks used the Caddy
policies, host profile, sender registry and paired readbacks directly.
The sender unit tests, workload tests and fleet sender tests passed.

### December 24 persistent source policy

Aaron approved the persistent helper and unit. The first disconnected
test exposed iproute2 rendering TCP as ipproto-6. After accepting that
equivalent spelling both isolated roles passed start, duplicate rejection,
VIP loss and return, and matching removal. Deployed on standby then
primary. Both passed stop, removal, start, enabled state, socket selection
and subsequent independent readback. DNS, HTTPS and TCP 8443 retained
normal behavior. No reboot or real HA handoff was performed. Retain
fleet-mobile-20261224 under Monitoring through HA acceptance.

The proxy caller uses distinct inventory keys and Bookworm 2.13.1.
The common package verifier preserves the original 17-package default
and takes an explicit 18 for proxies. Syntax and 61 Netdata tests passed.
The pinned Netdata release signature and Packages digest matched. A
second signature has no key in the selected keyring. The reviewed
signer remains the authority. Require exact per-peer offline admission.

The workspace completion helper recognized 12 of 19 files. Direct
checks covered both route inputs, the Ansible syntax, and native Caddy
parsing for the mobile fragments. Both named Netdata test files passed.
The proxy credentials and archive caches remain owner-private for the
pending masked installations. They are not live enrollment evidence.

### December 24 proxy enrollment preparation

Aaron approved masked installation, then a separate receiver restart,
standby and primary enrollment, W-059 checks and a dedicated HA handoff.
The previous package path does not cover receiver recovery. Check that
the receiver refuses missing peers, a changed boot or changed files and
restores a matched pair on restart failure before use. These checks
cannot prove live reconnection. Require actual sockets and fresh charts.
The active receiver files matched the two-peer rendering byte for byte.
The four-peer rendering preserves dashboard access and adds only the
two permanent proxy ULAs for streaming.

### W-058 handoff reassessment

[Caddy W-068](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-068-recurring-keepalived-parser-check)
owns recurrence prevention independently of the accepted handoff.

Both configurations matched the accepted artifacts and the linked
release. Both processes remained active with their original service
start times and default arguments. The unnecessary Keepalived parser
invocation returned 143 twice, consistent with the documented self
termination on these hosts. It supplied no acceptance evidence. Do not
repeat it. A subsequent local here-document syntax error prevented the
timer qualification command from launching. No watchdog or handoff
was attempted by that command. Recheck timer absence before proceeding.

The two preparation errors involved ad hoc checks outside the maintained
observation path. Use the native service manager and the approved health
probes in one maintained procedure. Rehearse the bounded baseline and
an idempotent timer start against active Keepalived. Check both normal
and transferred ownership decisions and failure handling before the
attended stop. Only live operation can establish transition behavior.

The native test timer started the already-running unit and systemd
recorded successful deactivation of the transient service. The preferred
primary retained PID 853. The verifier expected a different journal
phrase and stopped before any transfer. Reuse the same-boot test
record and original PID. Match the actual successful service exit,
then complete the full baseline. Do not rearm the qualification timer.

The baseline-only argument was not accepted by the Python entrypoint.
No SSH call ran. Reconcile the exact argument binding and exercise
the entrypoint through baseline, transfer and recovery decisions before
live use. Preserve the no-replay limit and the single transfer.

### December 24 proxy acceptance

W-058 and AC-018 passed. Monitoring installed the 23 reviewed packages
on standby then primary. The first archive extraction preserved numeric
ownership. Reconciled staged inputs before entry and documented root
extraction for replacements. Both simulations matched all 46 steps.
Each masked installation passed the five-minute checks, timer restoration,
18 holds and independent service checks. Both new signed indexes were
refreshed separately without list cleanup. No workload restart was needed.

J1-SVMF restarted Netdata at 17:02:24 CST after matching the private
backup. Both prior streams and six alarms recovered. Enrolled pihole00
then pihole0. Verified each private Caddy reader, TLS, permanent stream
source, loopback-only Child listeners, resource headroom and updater
masks. The Parent had four streams and twelve clear silent alarms.
Cloud reported five reachable nodes and both proxies had request,
response class, mean latency, upstream, reload, runtime, memory and
freshness data during the handoff. Aggregated data cannot rule out
sub-sample interruptions. The role change did not exercise a broken
upstream or a failed Caddy reload.

Aaron attended. The [Network procedure](../../../homelab-network/host-network/netdata/README.md)
verified the armed independent start timer before stopping primary
Keepalived. All four VIPs moved to standby around 17:13:58 CST and
returned to primary around 17:15:13 CST. Verified stable observations
for at least one minute on each side, coupled ownership, unchanged
backend selection by role, DNS, HTTPS, both permanent sources and
timer retirement. Five queue deliveries and five Discord DNS markers
were observed with no new pending, inflight or dead-letter residue.
These counts do not establish receipt on every destination.

W-059 verified 2.13.1 installed and current on all five nodes through
the pinned weekly identity. The first scheduled result and an actual
attended patch remain open. The initial sandbox suite lacked RPC,
ACL and socket support. All 63 tests passed under native conditions.
Monitoring retains fleet-mobile-20261224 for recovery, installation,
health and reminder verification through the next patch and resource
review. Both remote installer and reader stages were retired.

W-006 now covers December 24 at 18:00 CST through December 31 at
18:00 CST. The replacement 18:15 CST reminder passed full and bounded
list checks. Retired only the matching 15:15 definition and verified
nine occupied slots. Aaron resumes Codex without console access.
Review retained measurements promptly if missed.

## December 25 integration coverage

W-060. The old preparation step inventoried Agent state without matching
each device and workload to the integration catalog. Both DNS inventory
members pihole0 and pihole00 run Unbound and Netdata. Both have packaged
defaults, no site Unbound job under /etc/netdata, and extended statistics
enabled. Neither netdata account can write the root:unbound 0660 control
socket at /run/unbound.ctl. Both nodes were reachable in Cloud. No Unbound
metric matched the preceding hour. The control certificate query was
unsupported. No permission, daemon or collector change was made.

[Review procedure](../../netdata/docs/OPERATIONS.md#node-integration-review)
now covers preparation, rebuild and acceptance. Monitoring owns the
five-host retrospective and DNS owns access review. Verify safe counters
and socket recreation on standby before any approved rollout. W-058
established only Caddy coverage.

December 25. Notification verified the W-059 December 28 09:15 CST
occurrence in both scheduler views. Retain the portfolio-20261225-review
receipt through delivery and retirement. The timer still requires WSL.

### Five-node review

December 25, Agent 2.13.1. All five nodes reported CPU, RAM, disk I/O,
network and temperature in the Parent view. The four Children had fresh
local samples in the selected contexts. A short comparison did not
prove movement for every slow sensor. The go.d package and stock job
files establish availability only.

| Node | Observed hardware and services | Coverage and disposition |
| --- | --- | --- |
| J1-SVMF | Pi 5 rev 1.1, NVMe, eth0, wlan0, Podman, Apache, Orb, ntpviz, Munin master, Webmin, backup jobs | SMART, voltage, Apache requests and fleet tasks for Apprise, sidecar and Mailrise. Check Orb, rendering and backups with their service owners. |
| j2-svpi4mf | Pi 4 rev 1.4, USB sda, eth0, wlan0, zram, Webmin, rootless Nautobot stack | SMART, zram, fleet tasks and HTTP check. Keep the five containers in scope and database jobs under AC-016. |
| j2-svpi3bmf | Pi 3 B+ rev 1.3, microSD, eth0, wlan0, zram, Podman, Kuma, relay and backup timer | zram and fleet tasks. No disk SMART for microSD. Check relay and backup results independently. |
| j1-svpihole00 | Pi 5 rev 1.0, NVMe, eth0, PWM fan, DNS and proxy stack | SMART, voltage, fan and Caddy requests. Unbound missing at entry. Standby first. |
| j1-svpihole0 | Pi 5 rev 1.0, NVMe, eth0, DNS and proxy stack | SMART, voltage and Caddy requests. No matching fan measurement. Unbound missing at entry. Primary second. |

Both proxies run Pi-hole 5.18.3 with FTL 5.25.2. The
[packaged integration](https://github.com/netdata/netdata/blob/v2.13.1/src/go/plugin/go.d/collector/pihole/integrations/pi-hole.md)
requires v6. DNS owns reconsideration on upgrade. No lighttpd status
endpoint was confirmed. DNS should check an existing private endpoint
before adding a lighttpd job. Keep Keepalived under the existing D-Bus
and VIP checks. No dedicated packaged collector was identified.
Gravity Sync needs separate timer and result checks.

Monitoring should compare NVMe health fields with smartctl on the three
Pi 5s before adding privileged nvme jobs. No dedicated NVMe context was
seen. Review eth0 driver counters against ethtool, logind sessions and
systemdunits against active SSH, cron, time, network, Munin, Webmin and
timer requirements at the next node review. Generic process and journal
visibility cannot establish job success. Check dnsquery and httpcheck
against existing service probes and Prometheus against already exposed
endpoints before duplicating probes. Reopen on hardware, service or
plugin changes. No additional endpoint or access grant is implied.

Monitoring retains the w060-ntp-20261225 review inputs and verification
through integration acceptance. Aaron approved the four reviewed files,
standby before primary, with one Child restart each. The adapter exposes
only stats_noreset. Existing Munin readers can reset counters. Check
for discontinuities across a poll before interpreting rates.

### W-060 rollout

December 25 CST. Aaron authorized the standby followed by the primary.
The existing control socket was usable by unbound. Both netdata
accounts lacked access. Keep that boundary. The separate local socket
rejected resetting requests. The permitted request matched native
queries, hits and misses exactly at activation on each node.

| Child | Native queries, hits, misses | Advancing local charts | Parent query and cache samples (UTC) |
| --- | --- | --- | --- |
| j1-svpihole00 | 154, 152, 2 | 24 of 24 | 16:57:20–16:57:40 |
| j1-svpihole0 | 145, 117, 28 | 24 of 24 | 17:01:47–17:02:11 |

An early standby read had no charts, then a 404 before the first
data point. The next reads showed matching query and cache activity
locally and on the Parent. The 11:00 Munin poll passed and reset
Unbound counters. The affected ten-second standby rate fell to 0.009
queries/s and recovered to 1.588 on the next sample. Aaron accepted
this limitation for both nodes before primary activation. Exclude reset
intervals from precise rate analysis. A change to Munin semantics
requires separate review. Do not grant Netdata administrative access.

Only the two Child Agents restarted, once each. Both socket units are
enabled. DNS passed locally and via the VIP over both families.
Unbound, FTL, Keepalived, Caddy and Munin invocations stayed unchanged.
Both HA roles and all four VIPs were preserved. Check socket recreation
at the next normal maintenance. No resolver restart or group change.

The proxy play skips fact gathering. The replacement task reads the
hostname explicitly. Ansible syntax and localhost checks and 64 tests
passed. The four reviewed files ran on both existing hosts. No fresh
machine was installed. Monitoring retains w060-ntp-20261225 through
the next rebuild check.

At 11:05 CST both Munin workers finished successfully. The primary
rate also dipped across the reset and recovered on the next sample.
The DNS owner should reassess Munin readers before any use requiring
continuous rate accuracy. Keep this independent of the accepted rollout.

## W-056 Parent access

December 25. Authenticated Cloud discovery returned all five nodes. The
live J1-SVMF tool list still omitted streaming. The previous authenticated
Parent Live view proved inbound identity and advancing encrypted connections
with paired socket evidence. Chart coverage alone cannot establish this.
Keep Cloud first and the signed-in Parent for stream checks. No recurring
decision needs unattended stream access. Another credential and interface
would add maintenance without closing a current acceptance gap. Reopen if
the dashboard cannot provide the required evidence or repeated checks
require automation. Require read-only, revocable access with no new listener.

## W-057 zero readback

December 25, 14:30–14:45 CST. Cloud metric metadata returned ten
dimensions for each of nine workloads across all three stores. The
minimum and maximum for present, running and resources_available
were one. All 61 constant zero dimensions were explicit. Each of
cpu_usec, memory_bytes and tasks had nine workload dimensions.
All five nodes were reachable. Fresh local snapshots aged 2 to 21
seconds showed matching workload identities, state and zero counts.
This closes the current omission. It cannot reconstruct missing
historical samples. Retain the earlier Parent alarm and recovery tests.

Pi 3 used 48,896 KiB of swap. Three reads showed unchanged 55,195
page-ins and 85,993 page-outs. Available memory exceeded 433 MiB at
the last two reads. No PSI file. Pi 4 and svmf showed zero swap usage.
The sample shows no active paging during the check. Retain W-006 for
the longer trend and ML review. No service change.

## December 25 evening inventory

W-007 and W-059. Seven production profiles comprise one Parent and six
Children. Cloud returned five reachable nodes. SSH confirmed the Parent
and four enrolled Children active with four established stream connections
on the Parent and one on each Child. Each Child verified the current Parent stream certificate against the SVMF name and Apache public leaf. All five native package checks
returned installed and candidate 2.13.1 with 18 holds each. No patch
delta exists in those indexes. The weekly scheduler check remains due.
Neither constrained NTP host reported an installed Netdata package.
Review both after W-008 before proposing enrollment. The development
Jetson is outside this production inventory.

W-019 and W-037. The authenticated Cloud journal query returned a matching
Parent Netdata service entry. In an isolated profile, the ordinary LAN name denied
anonymous access. Cancelling with browser Back and immediately retrying
returned to Cloud sign-in. No login was submitted. Verify the intended
browser role and authorized journal separately. Cloud CPU series advanced for Apprise API,
sidecar and Mailrise at 00:43:30 and 00:44 UTC December 26. The last
00:44:30 bucket was incomplete. Two later native samples 22 seconds apart
showed the same three running processes with positive CPU deltas. This
supports coverage, not rate equality across different windows. Fifteen
local tests passed for TLS, release, agent, workloads, access, peers and
resolver coverage. Keep training and patch activation open.

## December 25 Cloud check

Cloud returned five reachable ARM64 agents at 2.13.1 and no raised
critical or warning alerts in the fleet room. This snapshot leaves
browser authorization, collector gaps and the next patch review open.

## December 25 Parent rotation

W-015. Aaron approved one attended Parent-only stop, rotation and start.
Exclude the previous shared key from recovery. Keep Child services and
the W-008B observer, alert route and time service untouched. The existing
receiver test covers two connections and returns to the prior files.
Use disposable pairs to check atomic directory exchange and retention
under a private parent, rejection without partial publication, and the
four distinct peer requirement. Stop at that boundary. Verify actual
trust files, both ports, service identity, stream return and fresh Cloud
metrics on the enrolled fleet. Hold on uncertainty. Return results to
[Foundation W-010](../../../homelab-server-configs/changes/2026-12-20-pihole-foundation/WORK.md).

Five local tests passed. Both proxies verified the original Parent.
The replacement passed against each installed Child root file. The
review bound receiver configuration, source, old and new identities
and staged file digests. Parent admission checked the live boot and
all four connections. The old pair moved to protected storage as a
unit. Netdata started at 21:57:39 CST with the new pair. No Child
restart, key restore, second start or replay authorized.

The operation returned failure at 120 seconds with two connections.
This bound came from the two-peer receiver check. It did not establish
a fleet recovery objective. Keep the failed result separate from later
service observations. Parent logs recorded standby at 65 seconds,
Pi 4 at 77 seconds and preferred at 122 seconds. Pi 3 recorded a
failed TLS attempt during shutdown. Its independent trust probe passed
against the running replacement. Both incident timers stayed active.

At 22:00:31 CST Pi 3 returned at 172 seconds. All four native sessions
had new sockets, unchanged Child invocations, boot identities and CA
files. The Parent retained boot, receiver configuration and Apache,
Webmin and Apprise sidecar invocations. The new service stayed active
with zero automatic restarts. The previous pair remains under a root-only
directory as evidence. No service reverted. No partial state occurred.

Both proxies verified the replacement on 19998 and 19999 and the
protected endpoints rejected unauthenticated access. Both LAN dashboard
families returned trusted 200. Cloud showed exactly the five expected
reachable nodes and five fresh CPU series through 22:01:07 CST.
This proves service return, not complete historical backfill. The new
expiry is July 5, 2027 at 18:59:59 CDT. Aaron monitors expiry independently.
Do not treat the old two-peer timeout as a service failure diagnosis.
Before reuse review the expected peer addresses and distinguish the
first check from continuing observation. The failed invocation is consumed.

W-008B advanced from 415 to 427 reports without alarms or hold. Both
supervision timers stayed active. Each proxy obtained trusted Apprise
status 200. No alert was sent. Monitoring retains the private nd-prefixed
receipts in fleet-advance-sEIFpdCv through coordinated retirement review.
