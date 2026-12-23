# Independent operation supervision evidence

2026-12-19 transfer review. Partial. [Installation readback](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-021-and-w-022-installation-readback)
and [dispatch review](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-022-incident-delivery-and-escalation-review)
separate offline coverage from target proof. Preserve publisher evidence.
Return the observed detection, escalation and safe-state checks to NTP.
No change to restart deadline, recovery action or acceptance.

## December 22 coverage

W-021 compared [W-006](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md#w-006-early-exit) with retained staging receipts, deadline and dispatch units and [W-022](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#december-22-incident-handoff). Both staging stages exited successfully. Staging did not arm an operation. The ten-second deadline tick and dispatch two seconds after completion are separate. Neither establishes live continuity. The 26 offline native, observer and handoff tests passed with simulated transport.

| Event in UTC | Evidence still required |
| --- | --- |
| Worker exit 19:26:23 | No matching receipt by 19:29:23. A later reminder cannot substitute. |
| Restart 19:26:37 | Recovery began after 14 seconds. Require independent safe-state checks through timeout, fresh dual-stack proof and attended acceptance. |
| Monitor exit 19:28:13 | No matching receipt by 19:31:13. Prove dispatch survives collector loss and that a stalled capture also alerts within the bound. |

For the next authorized qualification, retain one operation identity across collector loss, deadline ticks, claimed dispatch, actual receipt, signed acknowledgement and escalation on silence. Preserve the 180-second receipt limit and original recovery clock. A solo exercise needs independent automatic recovery without workstation, observer or notification service. Where human backup is required verify distinct responder receipt. No new timing fixture, incident or retry.

## W-021 pairing review

December 22. Aaron requested credential pairing, authenticated acknowledgement and escalation qualification. The current isolated handoff uses a synthetic password. It cannot show that separately staged verifiers select the right host or that a cross-account request fails. Exercise the actual pairing code with disposable credentials and a network-disabled native Caddy route. Stop after matched and rejected accounts, preservation of weekly access and existing reply and silence tests. Keep the incident and NTP holds.

Pinned inspection found no active instances or password directory. The installed observer, collector, deadline service and both timers matched. The dispatch service and delivery adapter require replacement together. Both address families selected the registered source and VIP and returned 403 for GET. No account values read.

The evaluator applied the 30-second missing-receipt fallback only to observer loss. A silent worker or monitor exit could wait five minutes for acknowledgement, beyond the three-minute receipt limit. Use the existing W-006 timeline to check primary silence, a signed timely receipt and independent backup expiry. Keep the stricter 60-second test and original recovery deadline. This is a demonstrated W-021 gap.

## W-021 qualification and staging

The corrected evaluator now escalates worker and monitor exits on missing receipt just as it handles observer loss. Separate signed receipt and acknowledgement were checked. The initial attendance case had only an acknowledgement and correctly escalated after the fix. The revised suite covers both outcomes. Ten isolated handoff tests and twenty Monitoring tests passed, including the actual controller pipe handoff with disposable inputs, signed responses, solo identity mismatch and replay, observer loss, the five-minute acknowledgement limit and preserved recovery clocks. These tests do not prove live scheduling or receipt.

Aaron approved [inactive pairing](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-065-inactive-pairing-accepted) only. The dispatcher generated the password locally. Root owns the 0400 single-link source. The service user cannot read it directly. No operation instances were active. Do not regenerate the pair. After the separate route release, replace observer.py, delivery.py and the dispatch service under a reviewed installation with predecessor backups. Confirm independent recovery before admitting a solo operation. Require real delivery, challenge-bound attendance, silence escalation and observer-loss timing before returning evidence to NTP W-023. Do not replay the failed NTP trial.

## W-021 inactive installation

December 22. Aaron approved one inactive replacement on j2-svpi3bmf.
The installed evaluator, adapter and dispatch service differed from the
reviewed candidates. The collector and both timers matched, as did the
network-isolated deadline service. The collector timer belongs to the
worker. No operation database directory was required before arming.
Credential-free GETs reached the accepted edge from both intended source
addresses and returned 403.

Thirty Monitoring and handoff checks and six Notification checks passed.
The offline replacement and restoration rehearsal used the actual
predecessors. In production the owner verified the idle state and protected
inputs, backed up all three files, replaced each atomically and reloaded
systemd definitions. The runner returned zero. Independent readback matched
all seven files, all three backups and the admitted boot. Both credential
references were confirmed through the manager. No overrides, pending reload,
active operation, timer start, send or recovery. No password changed.

Monitoring retains the private supervision-inactive-review candidate,
prior22, inactive22, confirm22 and manager22 receipts until live acceptance
and recovery review. Preserve the root-only backup at
`/var/backups/operation-supervision-w021-20261222`. Restoration would
reintroduce the exit-alert gap and previous transport. Hold dispatch and
reconcile grants before any separately authorized recovery. The [Notification
handoff](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-022-inactive-installation)
still requires actual receipt, attendance and escalation evidence.

## W-021 first controlled dispatch

December 22. Aaron approved two test-only grants and one isolated credential
diagnostic. The deadline timer ticked independently with no gap. A detected
missing heartbeat 61 seconds after arming. The failed adapter caused a solo
hold at 62 seconds. This demonstrates failure escalation only. Both test
timers and the automatic stop timer were stopped. A's grant was retired.
B remains unattempted. Preserve private TEST-ACK state, arm22A and q22A
receipts through requalification. [Notification owns the credential reader](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-022-first-controlled-dispatch).
Do not replay. Receipt, attendance, replay rejection, silence and actual
observer termination remain unproved.

## W-021 live observer loss

December 22. Each short-lived test reporter wrote one preparation heartbeat
and exited. The installed deadline timer ran independently on j2-svpi3bmf
without another report. No timer gap appeared. Both cases used a 60-second
lease. Times below are seconds after the last heartbeat.

| Case | Loss detected | API accepted | Authenticated attendance | Solo escalation |
| --- | ---: | ---: | ---: | --- |
| TEST-ACK2/C | 61 | 63 | 81 | None |
| TEST-SILENT2/D | 61 | 64 | None | 90 |

Aaron confirmed all three channels in each case. C matched the personal
audit UID, incident and challenge. The authenticated response did not clear
the observer-loss hold. D had no recorded attendance and escalated exactly
30 seconds after lease expiry. Both grants were retired. See [Notification
evidence and closeout](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-022-solo-delivery-qualification).
The first A failure remains recorded. No send was replayed.

This proves independent timer detection after the test reporter exits.
It does not cover remote worker exit, workstation monitor exit, capture
stall, timer-host failure or actual NTP recovery. Qualify the remaining
failure paths and independent safe recovery before any solo workload.
[W-023](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md)
retains the trial hold.

## December 22 failure-path review

W-021 and W-023 resumed for engineering and qualification. The existing
interruption tests begin after a receiver write. Before the first intent,
cleanup can restart service without the cleanup receipts needed to launch
independent verification. Test interruption before the first write and
preserve the untouched active-service case. Monitoring also needs a
recovery-first observation. The current collector drops worker liveness
during recovery and the evaluator can miss an early exit between polls.
Use the existing tests to check failed and normal recovery, partial
observations, monitor exit and the seven-minute progress boundary. Keep
journal exit time separate from detection. No receiver action or replay.

### December 22 qualification boundary

Use short-lived, independent test processes for the worker and monitor.
The prior observer-loss exercise stopped its only reporter. It could not
show whether an observed process exit reaches the operator while reports
continue, or whether live heartbeats conceal unchanged segment progress.
Exercise real elapsed time, exact source invocations and the installed
collector and deadline logic with no receiver access. Stop after one
bounded observation per failure. This cannot qualify receiver reversal,
production source transport or workstation loss across a real trial.
Preserve the independent recovery hold.

### Controlled test design

The service host can measure two disposable child exits while the other
child and the independent deadline timer continue. Record a monotonic
bound and UTC for each exit. Keep a third pair alive with a fixed committed
segment for 420 real seconds. Fresh reports distinguish stalled progress
from reporter loss. Qualify the source-to-dispatch path on the timer host
only. No claims about production cross-host timing. Use one grant per
reason and stop at a failed or uncertain attempt. A timeout must not
depend on the terminal. No privileged receiver commands are needed.

## December 22 exit and progress qualification

Aaron authorized one 25-minute window on j2-svpi3bmf. Monitoring
verified idle state and installed the reviewed collector and evaluator
with predecessor backups. A workstation quoting error stopped the first
launch before SSH. The corrected invocation started E once.

E and F each produced one claim and one accepted submission. Aaron
confirmed all three destinations for both. E recorded authenticated
attendance 18 seconds after the worker exit event. F was detected in
the monitor exit second and submitted after three seconds. The supplied
operation identifier differed in case. The laptop reported unconfirmed
attendance. The private database contained zero replies and escalated
at 30 seconds. The test stopped and retired the grant. Keep F consumed
and the disclosed challenge out of records. Readbacks verified idle
instances and preserved holds. Only E met authenticated receipt criteria.

The first two tooling issues were distinct. The launcher had invalid
local quoting. The F response used an unbound identifier. The runner,
collector and grant remained consistent. Preserve exact comparisons.
Use copyable case-sensitive IDs for a fresh case and test its grant
before use. The stalled capture remains unattempted at this checkpoint.

### G and H reassessment

Aaron approved G and a fresh monitor exit H under the original deadline.
The fresh H grant preview passed offline. G kept both processes alive.
After 420 seconds of unchanged progress, the evaluator detected the stall
in the threshold second. The single submission succeeded one second later.
Aaron confirmed Pushover, Discord and email. The laptop reported no
confirmation for uppercase YES. The runner timed out with status 1.
The database retained the hold, one claim, no attendance, no escalation
and no timer gap. The 30-second exit fallback does not apply to a stall.
The test ended before the ordinary five-minute acknowledgement deadline.

Stop here. E, F and G grants retired and all instances stopped. H never
started. Installed files still matched the reviewed installation at
closeout. No receiver, real workload or production dispatch ran.
Monitoring retains the private December 22 fleet receipts
`w021-exit-review`, `w021-exit-h-review`, `live21E` through `live21G`,
the corresponding `q22` readbacks and `w021closed` through W-023
disposition. Keep the host predecessor backups for recovery.

F and G both failed during manual input after successful delivery.
F shows why exact incident binding matters. G shows unnecessary case
sensitivity in a human answer. Keep identifiers and challenges exact,
clarify the prompt and accept the full word yes regardless of ASCII case.
Exercise the prompt through its call to attendance, including refusal
and exact argument preservation. Recheck the installed path under a new
grant before taking credit for either outstanding response. Preserve E,
the previous observer-loss and silence results and the failed cases.

The local prompt now accepts any ASCII capitalization of the full word
yes. The regression test checks that other answers cannot invoke
attendance and that all three bound inputs pass through unchanged.
All 32 Monitoring and seven Notification tests passed, including
authenticated attendance and replay checks. Installation still uses
the same evaluator and dependencies. The installed evaluator still
requires lowercase `yes`. Recheck its predecessor, preserve a backup
and verify the updated prompt before new live cases. Do not reuse
the prior grants or change the sealed runners.

### December 22 prompt installation and fresh tests

Aaron approved a new attended 25-minute window for J and K. Monitoring
verified the host, synchronized time, installed files, idle units, unused
IDs and unchanged recipient configuration. The only installed change
was the reviewed observer prompt. The previous evaluator remains in
the host backup named `operation-supervision-w021-prompt-20261222`.
The service account verified uppercase YES with attendance isolated
from live state. The evaluator retained exact identifiers and challenge.

TEST-EXIT2/J terminated the disposable monitor. The evaluator detected
the exit in the same second. Apprise accepted the only submission
three seconds later. Aaron confirmed Pushover, Discord and email.
The personal login recorded receipt and attendance at 22 seconds,
before the 30-second fallback. No escalation or timer gap occurred.
The hold remained. The grant retired and the test instances stopped.

TEST-STALL2/K kept both disposable processes alive with unchanged
capture progress. Detection occurred at exactly 420 seconds. Apprise
accepted the single submission one second later. Aaron confirmed all
three destinations. The bound login recorded receipt and attendance
16 seconds after detection. No escalation or timer gap occurred and
the hold remained. Both runs exited successfully. Final readback
verified inactive units, retired grants, installed files and backup.

Monitoring retains the private December 22 fleet package
`w021-prompt-jk`, installation and closeout receipts `w021JKinstall`
and `w021JKclosed`, `live21J`, `live21K` and corresponding `q22`
readbacks through W-023 disposition. All 32 Monitoring and seven
Notification tests passed. No new installation dependency. The two
test IDs are consumed. Keep earlier failures in the record.

Return these local failure checks to [NTP W-023](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md).
They do not establish remote collector identity, clock alignment or
independent receiver recovery. No production dispatch or retry authorized.

## W-023 remote readiness

December 22. [NTP findings](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md#qualification-disposition)
cover the worker, native stop hooks and short clock comparison.
The timer has the reviewed evaluator and collector. The svmf timer
and service templates match. Its collector differs only in reporting
worker liveness during recovery in `combine`. That runs on the ingest
host, where the fix is present. The svmf `collect` path is unchanged.
Its evaluator also differs and serves no evaluation role in that mode.
Reconcile the deployed set at staging. No active collector instance
or operation SSH configuration was found on svmf.

Aaron proposed j2-svnjn2gbdev in place of the workstation. The pinned
Jetson runs Python 3.8 and systemd 245. SSH is active and an IPv6 route
to .51 exists. The source parsed under Python 3.8 grammar. Imports,
end-to-end access and uptime through logout remain unverified. The
observed login has lingering disabled. The workstation had no port 22
listener. Neither host is an admitted monitor.

Before a rehearsal, bind a restricted monitor identity to a persistent
user manager and verify its bus and working directory after logout.
The [client](../../../homelab-ntp/ntpsec/scripts/receiver-client.py)
currently assumes the workstation key and privileged remote commands.
Provide narrowly scoped peer status and .51 receipt access before using
the Jetson. Keep this separate from svmf's three forced commands and
the publisher. No account, key, time setting or service changed.

## Receiver-free transport rehearsal

The approved worker and monitor failure tests used local processes.
They could not verify the svmf route, forced commands or logout
independence. Use a bounded preparation-only worker and Jetson monitor
under the system manager, a private timer database without dispatch,
and distinct temporary SSH identities. Check one matched collection,
cross-role refusal and host and invocation drift. Never issue a decision
or enter capture. Keep clock observations separate from the full pilot
budget. Use an isolated SSH check before asking for remote changes.

### Transport reassessment

The unmounted Debian package probe stalled and was stopped. Building
the disposable image with workstation DNS succeeded. The test container
has no external network. Its SSH service exhausted startup attempts
before disposable host keys existed. Resetting that failed state after
key generation enabled SSH. The manager then rejected nested namespace
setup for the sleep unit at USER. No remote changes occurred.
Keep the real unit sandbox unchanged. In the isolated SSH test alone
supply disposable systemd sleep units under the same unprivileged
identities with the container providing isolation. Check the manager
invocations, restricted roles, commands, private ingestion and retirement.
Leave the target sandbox and SSH policy for live admission.

The minimal image also lacked a system bus for unprivileged unit
reads. With dbus installed in the disposable image, both sources
and ingest authenticated. Ingest rejected the first pair in the
arming second. The existing replay check requires a strictly newer
sample. Start collection after a second boundary without changing
the timer or replay policy. Confirm the exact units and private
database and verify role denial before any live attempt.

### Remote entry

The isolated exercise used real forced SSH commands with distinct keys,
private source records, a system manager and private timer database.
Both command substitution and wrong-role access failed. The matched
pair reached preparing in under one second. All temporary identities
retired. The live source units additionally require native namespace
isolation. The Jetson system unit does not require user lingering.

The reviewed December 22 rehearsal stages only the source reader,
collector, evaluator and test driver in a fresh root-owned run directory.
The three test SSH roles accept only svmf at its observed address,
with key expiry and no forwarding or PTY. The only caller on svmf is
the existing service account. Preserve the private result and retire
the temporary role and tree on each admitted host. Hold after any
uncertain setup and reconcile the named tree and account explicitly.
No production timer, incident, decision export, receiver or service
change is part of the test. The clock owner compares independent
timestamps with .50 on both sides of the run. This measures only the
rehearsal interval. The full rate bound remains open.

### R1 live setup and retirement

December 22, 2026 CST. Aaron approved one 15-minute receiver-free
rehearsal and cleanup. All four hosts passed admission. svmf generated
the temporary keys and .51 started its sandboxed worker. The Jetson
created its temporary login and installed the restricted public key,
then failed to start the monitor because /usr/bin/sleep was missing.
The controller exited 1. No ingest setup, collection, alert or admission
export occurred. The receiver and time service were untouched.

The controller retired .51 and svmf. It only registered roles for
cleanup after successful setup. The Jetson's partial role therefore
needed separate reconciliation. The normal close path also depends
on /usr/bin/systemctl, absent there. After checking the pinned host,
boot, operation, UID, home, exact authorized key, script hashes, tree,
absent unit and idle account, the operator-approved cleanup removed
only the matching key, account and temporary files. Independent reads
verified unchanged boots, absent test paths, accounts and units on all
four hosts. Keep R1 consumed.

Monitoring owns the blocking W-021 correction. The Jetson uses
/bin/sleep and /bin/systemctl. Verify trusted absolute executable paths
before staging and use them consistently for startup, sampling and
retirement. Track partial setup before creating a login. Prove safe
cleanup after interruption and rejection of unrelated state. Check both
filesystem layouts, the complete transport and the native sandbox before
seeking a fresh attempt. The container's merged layout missed this
difference. No new package or host symlink is indicated.

Both NTP peers selected PPS before and after. The collector, timer and
Jetson selected .50. The Jetson's latest packet was marked ignored at
both checks. All five boots matched and the sampled UTC versus monotonic
elapsed differences were below 0.01 ms. These snapshots cannot establish
clock continuity during a successful round or the full pilot bound.
Return the failed attempt to [NTP W-023](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md).
Retain the private December 22 fleet receipts in `rehearsal-R1`,
`jr1partial`, `jr1cleanup`, `jclosed*`, `r1admit-*` and `r1after-*`
through the W-023 disposition.

### R2 qualification scope

R1 checked the service manager but did not resolve the executable
paths used later. Its partial setup escaped controller cleanup.
Before another attempt, exercise the same trusted paths on the
merged Debian layout and verify those paths on the Jetson. In the
disposable transport test interrupt setup after key installation
and after unit launch. Require cleanup to preserve unrelated state.
Verify the complete SSH round and reverse retirement. Do not repeat
the failed live operation.

### R2 entry decision

December 22. Ready for a new attended decision. R1 remains failed and
consumed. No live setup occurred during R2 preparation. The exact
reviewed controller passed read-only checks on svmf, .51, the Jetson
and j2-svpi3bmf. Both source hosts executed a zero-duration sleep and
queried the absent test unit. The Jetson retained the /bin paths and
Debian resolved them under /usr/bin. No new packages or links required.

The isolated SSH round took 0.48 seconds. The command and wrong-account
checks rejected substitution. Interrupted key setup and interrupted
unit launch both retired. Changed UID, changed key and an unrelated
tree entry prevented cleanup. A simulated monitor setup failure called
close on monitor, worker and collector in that order without ingest.
The test exercises the controller failure branch separately from the
real SSH exercise. The local container supplies outer isolation.
Native sandbox activation, live role authentication, timer ingestion
and observed skew across a completed round still need the live check.

Monitoring retains the December 22 private fleet records
`jt-r2final` and `rehearsal-R2` through W-023 disposition. The
[runbook](../../supervision/README.md#receiver-free-rehearsal) governs
the next check. Limit one approved attempt to 15 minutes. Revalidate
the reviewed inputs and endpoint state, compare clocks with .50,
then stage svmf, .51, the Jetson and the timer. Require one matching
pair, no published decision and verified retirement. Stop on drift,
partial or uncertain action. No replay or receiver authorization.

### R2 live failure and retirement

December 22, 2026 CST. One approved 15-minute attempt. The sealed
controller verified all four hosts and staged all roles. Both system
units started. The Jetson rejected the collector login at 17:03:29.
The ingest handler rejected the incomplete pair. The controller exited
one. No paired evidence, admission, alert, receiver or time service
change resulted. R2 is consumed.

The Jetson logged pre-authentication closure from the expected svmf
address. Its OpenSSH 8.2 manual documents expiry in local system time.
The runner appends a UTC Z suffix. This is a compatibility hypothesis.
The journal does not identify the reason. Preserve expiry, source
restriction, command binding and all other key controls.

Automatic close retired the Jetson and svmf. The worker and ingest
keys were revoked before userdel encountered active systemd user
managers. Both recorded processes exited normally by 17:03:41.
After verifying idle accounts, matching boots, ownership and absence
of test units, the sealed close handler removed both residual accounts
and trees within the window. Independent reads on all four hosts found
no temporary role, test unit or run directory. No forced stop or replay.

Both peers selected PPS at both checks. All consumers reported .50,
with the latest Jetson packet marked ignored. Five boots matched and
sampled UTC and monotonic elapsed differences were below 0.01 ms.
No successful round or full-interval clock proof can be claimed.

After two live failures, reassess the whole path before another bundle.
R1 exposed split filesystem assumptions. R2 cleared that boundary but
the isolated image did not exercise the Jetson SSH parser or the native
session lifetime. Monitoring owns both blocking corrections. Qualify
the exact restricted key on a compatible server with positive and
expired cases. Bound the wait for the verified per-user manager to
exit after revocation. Hold on unknown processes or expiry. Prove
paired ingestion and retirement together before requesting fresh
authority. Keep [W-023](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md)
held. Retain private fleet records `rehearsal-R2`, `r2admit-*`,
`r2after-*`, `r2ssh*`, `r2state*`, `r2session*`, `r2retire*`
and `j2closed*` through W-023 disposition.

### R3 reassessment

R1 and R2 are consumed and clean. R2 passed the path, staging and
unit checks. It reached the expected source address with generated
keys, then failed at Jetson authentication. No complete pair reached
the timer. Revocation succeeded but account removal raced user manager
shutdown. Keep operator SSH and collector authentication separate.
Use Aaron’s existing workstation identity only for administrative
connections. Keep three per-role private keys on svmf. No password,
agent forwarding, key reuse or production access is needed.

The Debian test alone cannot resolve the parser difference or prove
retirement with an active login manager. Use a disposable Focal 8.2
server and Debian server to compare the previous timestamp, valid and
expired restricted keys in local time, cross-account denial, paired
ingestion and retirement. Observe the actual user manager. Check
the timeout and unrelated-process branches without killing anything.
Stop at the receiver-free boundary. Recheck current host prerequisites
read-only. No live authentication as the rehearsal accounts.

### R3 entry decision

December 22. The isolated Ubuntu Focal OpenSSH 8.2p1 server rejected
the previous Z suffix. With the same key and restrictions it accepted
a valid local timestamp. Debian accepted both forms. Both rejected
expired keys, arbitrary commands and cross-role authentication.
The local timestamp uses the server timezone and rejects repeated
wall times. The absolute epoch guard remains. This reproduced a
compatibility defect. The Jetson log alone did not identify its cause.

Both network-disabled runs collected a complete pair in under a
second. With systemd PAM active, reverse retirement took about
10.1 seconds on the Focal comparison and 10.4 seconds on Debian.
The 16-second wait after revocation covers the observed shutdown
with margin. Checks rejected an unrelated process, a simulated
timeout and a repeated daylight-saving hour. Partial launch and
foreign-state safeguards passed. The Focal binary ran on x86-64 in
a Debian container. It used the Ubuntu updates build without the
Jetson ESM patch. Neither run proves the ARM host or its sandbox.

The reviewed TEST-W023-DEC22R3 passed read-only preflight on all
four hosts. All reported CST. Monitoring retains private fleet
receipts `jt-r3f2`, `jt-r3d1` and `rehearsal-R3` through W-023
disposition. [Operating limits](../../supervision/README.md#receiver-free-rehearsal)
remain in force. One fresh attended 15-minute decision is pending.
Revalidate hosts and clocks, stage svmf, .51, Jetson and timer, then
collect once. Require matching identities and timing, verify retirement
in reverse and stop on drift or uncertainty. No replay, alert, decision
publication, receiver action or time change. Return actual transport
and clock evidence to [W-023](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md).

### R3 live transport and retirement

December 22, 2026 CST. Aaron approved one attended 15-minute attempt.
TEST-W023-DEC22R3 passed. All four hosts passed fresh checks and
staging. The svmf collector used separate generated keys for .51,
the Jetson and the timer. The authenticated round took 4.11 seconds
against the 15-second ceiling. The timer accepted the preparing pair
three seconds after its tick. Both boots and unit invocations matched
the independent setup records, operation and reviewed stage.

All four close actions succeeded in reverse order. Separate same-boot
reads confirmed that temporary accounts, units and staging trees were
absent. No manual intervention, replay, alert, receiver access, time
change, production timer activation or admission publication occurred.
This approval is spent. R1 and R2 retain their failed outcomes.

Both NTP peers selected PPS with leap zero. svmf, Jetson and timer
reported .50 before and after. The latest Jetson and timer packets
were marked ignored at both checks. Across all five unchanged boots
the sampled UTC and monotonic elapsed differences were below 0.01 ms.
These short observations do not prove continuous synchronization,
the full drift bound or sustained collector and timer operation.

Monitoring retains the private December 22 fleet records
`rehearsal-R3`, `r3admit-*`, `r3after-*` and `j3closed*` through
[W-023 disposition](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md).
The exercise used disposable processes and one private timer tick.
Production monitoring still requires its own scoped access, fresh
identities and qualification. No permanent installation change.

### Sustained coverage scope

One R3 transaction cannot show that fresh reports survive a full
heartbeat interval or that the independent clock keeps ticking without
the controller. Use five source rounds at 20-second intervals and
independent ten-second ticks in a private database. Require advancing
identity-bound reports, no missed heartbeat, no replay or hold and
bounded retirement. Use finite transient schedules without incident
delivery, admission export or receiver access. This can test several
cadences, not the 56-hour budget. Keep the signed-off R3 package intact.

### R4 sustained rehearsal

December 22, 2026 CST. The isolated Debian run passed cadence, access
rejections and partial retirement. It substituted the source service
sandbox. The attended live run used the native sandbox on .51 and
the Jetson. From 17:21 to 17:23, svmf delivered five matching pairs
20 seconds apart over 80 seconds. The slowest round took 4.052 seconds
or less against a 15-second limit. The independent timer recorded
initialization and eleven scheduled ticks. No heartbeat gap or hold
occurred. The controller exited zero. Separate checks confirmed removal
of temporary units, accounts, keys and staging on all four hosts.

Both servers selected PPS with leap zero before and after. All five
boots stayed unchanged. The three consumers used .50. The difference
between wall and monotonic elapsed time was below two microseconds
using the first reading of each set. Across all combinations of start
and end readings it was below 34 microseconds, including sampling noise. This measures elapsed time on each host.
It cannot bound absolute skew or guarantee the full 56 hours.

| Consumer | Ignored packet | Calculated offset | Evidence of acceptance |
| --- | --- | --- | --- |
| Jetson | 169 | −1.225 ms | 170 advanced the synchronization marker at 17:22:41 CST |
| Timer | 555 | −0.310 ms | Earlier 553 was ignored and 554 accepted at 16:36:26 CST. At 17:24 the last packet was still 555. |

Both remained synchronized with a 2,048-second poll interval. The
[245](https://github.com/systemd/systemd/blob/v245/src/timesync/timesyncd-manager.c)
and [257](https://github.com/systemd/systemd/blob/v257/src/timesync/timesyncd-manager.c)
filters can discard individual samples based on delay and recent
variation. The prior sample windows are unavailable. The exact rejection
branch is unknown. No clock change or filter override warranted.
Preserve selected source, accepted sample age and interval uncertainty
as separate inputs when assessing the production clock budget.

Monitoring retains private rehearsal-R4, j4closed, jt-dur1 and r4
clock receipts through W-021 disposition. The operation is consumed.
No receiver, incident, production timer or decision export was involved.
Temporary schedules add no permanent installation dependencies.
Production still needs restricted access to real monitor evidence and
receipt submission, duration and clock bounds, and
[NTP recovery evidence](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md#w-023-verification-after-restart).

The workspace verification covered ten W-021 and W-023 files and
identified the isolated transport test. The transport run passed.
The 32 Monitoring and seven Notification regression checks and NTP
repository hooks passed. The portfolio audit reported no errors.

### Production access and clock coverage

The [NTP access checks](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md#independent-monitoring-access)
confirm native routing and status. Production now targets the Jetson
system manager. The handoff fixture initially failed because it selected
the monitor by user bus. Selecting by unit name exercises both system
units. The 32 Monitoring and seven Notification checks passed, including
rejection of a missing second of coverage, excessive drift and worker
mismatch.

The protected clock must cover 203,880 seconds from fixed worker
readiness, including stop and verification. The previous check ran only
after restart and could accept a short anchor. The sampler now checks
before the first active pair and on every production worker report.

Even with no other errors, the strict 30-second ceiling permits less
than 147.15 ppm. Deduct the bracket half-width, timer and reference
uncertainty and include any anchor lead before computing the actual
limit. First same-boot exchanges in private w23clock and r4after
receipts span about 2,879 seconds. Bracketing each monotonic reading
by workstation send and return gives less than 1.01 ppm difference in
average rates over nearly coincident spans, assuming stable workstation
time. This cannot establish maximum slew, reference continuity, holdover
behavior or transfer skew. Retain observations through W-021 disposition.

Next verify independent timer source continuity and defensible bounds
for both clocks through holdover. Qualify the three Jetson access roles,
the independent publisher and the protected clock record before any
baseline. Preserve the separate recovery decision and W-006 hold.

At 17:44:42 CST the timer accepted packet 556 from .50 and the
synchronization marker advanced. Both original boots and .50 selections
were intact at the follow-up. This resolves the pending observation for
555. Keep private w23poll receipts through W-021 disposition.

Workspace verification covered twelve files and identified the native
handoff and receiver trial suites. Both passed. All 13 receiver checks,
NTP repository hooks, affected Markdown checks and redacted scans passed.
The diagnostic parser accepted separately retained native status and
client responses without emitting a receipt. This checks compatibility
only. No live role installation, clock change or recovery occurred.

## Reusable supervision component

December 22. Monitoring owns the [runtime and guide](../../supervision/docs/operations.md).
Notification owns delivery. NTP owns its pilot and safe recovery.
Repository layout changes preserve installed paths. The separate NTP
bundle still requires its original flat filenames. No installed service
or previously approved bundle changed.

The isolated transport test passed five paired rounds over 80 seconds,
credential refusal and retirement. The 22 component, ten handoff and
seven Notification checks passed with unit validation. The pairing test
uses the published W-065 revision because current server-configs main
lacks its helper. Keep private split1 and jt-layout21 receipts through
the next qualification. W-021 remains unqualified for production.

## December 22 publication and pause

The scoped commits reached the verified main branches. Repository
validation passed in all five. Monitoring and Notification also passed
CodeQL. NTP passed Harness Score. The committed supervision files
passed the 39 local tests again with the published Caddy dependency.
NTP passed its offline suite. The live failure exercise was not repeated.

| Owner | Published revision | Scope |
| --- | --- | --- |
| Monitoring | a2881d4 | Reusable component, operation guide and NTP integration |
| Notification | 97acb79 | W-022 reader, route guidance and controlled results |
| NTP | f37858f | Recovery and source checks, passive assessment |
| Homelab Docs | 342394f | Portfolio intake |
| Personal Codex Skills | 3c42db9 | Methodology evidence links |

Monitoring retains the private layout publication, test and validation
receipts through the next qualification. Reconcile any later retirement
separately. No temporary worktree, test image or build scratch remains
from this reorganization. Earlier live test grants were retired and R4
temporary access removal was verified. This pause did not inspect live
state. The installed components, existing route and credential pairing
remain under their owners. No teardown or incident was requested.

[Operating and retirement duties](../../supervision/docs/operations.md#pause-or-retirement)
apply on resumption or cancellation. W-022 controlled primary delivery
is complete. Human backup delivery remains unproven if a future owner
requires it. W-023 and AC-014 remain open for the separate unattended
pilot. No reactivation, receiver retry or publication carries forward.
