# Independent operation supervision

See [supervision readiness](../changes/2026-12-19-independent-operation-supervision/WORK.md) before use. A running process or a successful transport response cannot
establish coverage.

## Component guide

W-021 is reusable engineering with controlled test evidence. Production
coverage remains unqualified. Start with the [operator guide](docs/operations.md)
for installation, configuration, recovery and the evidence required for reuse.
The [NTP integration](integrations/ntp/README.md) is paused.

## Reuse decision

Use this review when missed failure could affect service, data,
a recovery deadline or a material observation. Routine retained-data
reviews need no deployment. The service owner records the decision
in the existing plan and ledger before exposure.

1. Name the failure, observable progress, deadline, responder and safe
   recovery. Compare native monitoring and recovery with those needs.
2. If a gap remains, review the [W-021 results](../changes/2026-12-19-independent-operation-supervision/RESULT.md)
   and [Notification delivery](../../homelab-notification/supervision/README.md).
   Reuse only applicable detection, delivery or attendance components.
   The .51 collector and receiver procedures are specific to that pilot.
3. Record the chosen coverage and evidence, or keep the operation
   attended where allowed or defer it. Verify independent observer-loss
   detection, acknowledgement and escalation on the intended path.
   Solo operation requires proven independent automatic recovery.
   Recheck at handoff. Prior tests confer no live authority.

Maintain shared code, tests and units here. Keep qualifications and
limitations in W-021, service recovery with its owner, and credentials
and private receipts outside Git. Never reuse an incident, grant or key.

## Integration

Run [observer.py](scripts/observer.py) with Python 3 and SQLite on a trusted timer
host independent of the worker, workstation and reporting observer. Before
mutation, verify the timer, failure paths and responder coverage. Use a new
incident and operation ID for every run. Protect the database and outputs
in a local owner-only directory outside Git. Use integer UTC epoch seconds
from the timer host for every call. Stop on clock regression or storage loss.
Never initialize a replacement database to resume an uncertain run.

1. Arm with `store(path, now, policy)`. The
   [offline example](tests/test_observer.py) shows the required fields. Supply
   independently admitted boot and invocation IDs, absolute restoration
   time and approved durations in seconds. Its receipt age, lead time and
   synthetic IDs are test inputs. Use the actual trial contract at deployment.
2. Use the restricted collector input described below, independent
   of both monitored units. Bind the actual unit results, latest verified
   receipt and committed segment to their observation times. Use the event
   time for exit reports. During recovery supply the original restart,
   measurement disposition and cleanup proof. Only NTP can attest to fresh
   client evidence and attended acceptance. Never accept untrusted reports.
3. Run the independent deadline timer even without reports. Read the
   durable alert map from the incident database. Use the [independent handoff](#independent-alert-handoff) for pending alerts.
   Keep transport off the timer thread. Check private attempt records before
   dispatch after a restart. Reconcile unknown attempts without replay.
4. Feed only verified replies via `store(path, now, delivery=event)`. For
   known transport failure use the same key, operation and incident with
   status `failed`. Keep checking pending delivery after final recovery.
   A missed limit or unknown proof requires containment or a hold under
   the approved procedure. Never delay reversal for messaging.

## Independent alert handoff

Monitoring owns the consumer on the timer host. Run it independently of
the collector and workstation. The deadline tick stays network-isolated.
The repository provides a one-pass consumer. No schedule, destination
or send authority is installed by these changes.

1. For fresh staging under separate authority, place the reviewed
   [Notification adapter](../../homelab-notification/supervision/delivery.py)
   beside the observer in the protected code directory. Verify its
   cryptography dependency. Keep the role map, database, previews and
   attempts in owner-private storage. The map associates each approved
   role with an actor label and route, for example
   `{"primary":["operator","apprise-api"]}` for approved solo staffing.
2. The timer owner can call `pending(path, now, delivery, routes)` or
   use `observer.py DATABASE --preview-routes ROLE_MAP` with the staged
   adapter. Protect stdout. This reads the durable alert map, evaluates
   elapsed deadlines and saves one preview per pending key. Repeated
   reads preserve unchanged challenges. A preview cannot refresh coverage,
   count as a tick or send a notification.
3. For an exact send, only after approval of the request and destination,
   a trusted caller may use
   `dispatch_once(path, directory, delivery, key, target, approved)`.
   Supply independent approval bytes as required by the adapter. The
   transaction checks the current preview and claims the attempt before
   network I/O. Unknown attempts require reconciliation. Never replay.
   A failed attempt escalates. A backup has its own attempt. Feed
   authenticated receipt and acknowledgement through the existing reply
   path. Transport acceptance alone proves neither.

For automated incident alerts, use the [operational authorization](../../homelab-notification/supervision/README.md#operational-incident-authorization)
explicitly included in that run's approval. Before arming, the trusted
owner checks the private decision and validates its canonical bytes
with `delivery.incident_policy(approved, now)` during the approved window.
Set `policy["alert_grant"] = grant_id(approved)` once from that record.
This local binding grants no authority by itself. Never derive approval
from a pending message or modify the armed policy to fit a later request.

The [dispatch service](systemd/operation-dispatch@.service) runs
`dispatch_incidents(path, directory, delivery, approved)` with the original
bytes and the same private operation directory on each pass. It checks
the binding, operation, incident, staffing and expiry before selecting
eligible alerts. Claims precede transport. An expired, changed or missing
grant cannot enable automation. Stop scheduling at closure or withdrawal.
Reconcile unknown attempts without replay. This checkout contains the
schedule only. No activation or live authority is implied.

For a separately approved installation on j2-svpi3bmf, use the same
operation ID for the service, private directory and database. Stage
the reviewed canonical bytes without a trailing newline in the root-only
file `/etc/operation-supervision/OP/incident.approved`. The unit loads
that file as a credential. Keep the database and claims in the protected
operation directory. The dispatcher checks its owner, permissions and
instance binding. Neither the credential nor recipient details belong
in the unit, arguments, repository or journal.

For the W-022 successor the dispatch unit also loads
`monitoring-supervision` from the separate root-owned 0400 file
`/etc/operation-supervision/apprise-password`. Give the service account
only its systemd credential. Never share the Kuma password or put
authentication material in the incident grant. Install the dispatch template, Notification delivery.py and Monitoring
observer.py together on the deadline host. Keep collector.py and both
timer templates compatible. Verify Python imports as the service user
and run systemd-analyze verify on both service and timer pairs. Reload
definitions and check the effective credential paths, deadline network
isolation and idle state before any separately authorized arming. When
replacing an existing set, retain verified root-only backups and restore
the matched set on failed installation under the approved recovery plan. A
missing source can prevent the unit from starting. Verify startup and
credential access before arming and observe the timer independently.
Follow [delivery recovery](../../homelab-notification/supervision/README.md#fleet-transport-and-recovery)
before resuming.

The [dispatch timer](systemd/operation-dispatch@.timer) runs independently of
the network-isolated deadline evaluator. It schedules a pass one second
after activation and two seconds after each pass ends, with one second
of timer accuracy. A pass has eight seconds to run and one second for
termination. A timeout can leave an unknown claim. A later pass must
skip that alert. Inspect unit outcomes and private attempt evidence.
A timer tick is not proof of dispatch or recipient receipt.

For planning, reserve 20 seconds for an occupied pass, termination,
scheduling and the next pass (8 + 1 + 2 + 1 + 8). This assumes the alert
fits in the next pass. Include queueing, startup, clock error, proof
return and scheduler delays separately. A timeout is a failure, never
a guarantee of completion. With 11 seconds of deadline scheduling and
up to eight seconds of evaluation, the rehearsal's 30-second warning
lead is too short for this budget. Evaluate a 60-second warning lead
offline, leaving 21 seconds for other costs. Do not adopt it for live
use without evidence. Never extend the restart window.

Before admission confirm event coverage, independent execution, protected
adapter, route membership and recipient path. Include consumer cadence,
transport and proof in the warning allowance. Hold if the actual path
cannot fit the limit. Preserve the original receipt and recovery deadlines.

## Failure reports and warning time

A failed monitor read leaves an explicit null monitor in the restricted
ingest record. The timer checks worker identity, stage, freshness and
ordering. It records the gap and negative worker evidence, including a
trusted recovery deadline. It cannot infer monitor exit, advance progress,
renew the paired heartbeat or receipt, admit the worker or accept the run.
An unreadable worker, including a failed clock mapping, yields a coverage
alarm without a service diagnosis. Lost ingest still relies on the
independent heartbeat. Preserve all holds and reconcile before proceeding.

Set `warning_lead` in seconds for every new policy. It must exceed the
ten-second tick plus one-second accuracy allowance and cover worst-case
execution, scheduling, clock uncertainty, handoff and delivery. The test
value is illustrative. Set `recovery_page` no later than 1,200 seconds.
The existing `recovery-overdue` escalation now becomes due at original
restart plus `recovery_page` minus `warning_lead`. It requests attendance
early. A late evaluation retains that due time and records actual detection.
Missing timely receipt after the limit raises `warning-unconfirmed`.
Never infer a restart from silence. Keep the original 1,920-second
deadline, independent verification, fresh client checks and attendance.

## Inactive supervision pairing

Follow [Caddy W-065](../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/WORK.md) and [Notification W-022](../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md). Use Python 3 with PyYAML on the controller, Python bcrypt on the dispatcher and the established SSH agent. Keep the sibling server checkout. The controller reuses the weekly admission pipes only. Never invoke weekly staging for Monitoring.

1. Verify the selected supervision-only credential operation, reviewed controller and outer identities, dispatcher identity and sudo access. Confirm idle units, absent source directory and both exact protected imports absent. Verify the weekly route and existing file on each proxy. Hold on conflicting state.
2. Only with exact pairing approval, use `python3 -IB supervision/scripts/pair_supervision.py --stage "$reviewed_pair" "$reviewed_outer"` from Monitoring. Do not recalculate authorization at launch. Both proxies admit before the dispatcher generates a random password in a root-only directory. Only its bcrypt verifier travels to the edges. Verify readback, boot and parent continuity and temporary payload cleanup. Keep the protected pair through replacement. Never log credential contents.
3. If interrupted, stop. Inventory the source and both imports by metadata, verify bindings privately and preserve partial state. Never repeat generation or overwrite files. Obtain a separate disposition for recovery. Inactive files cannot enable dispatch. For fresh replacement retain the approved sender source under protected custody or rotate the complete pair between operations.
4. Activate the source-restricted edge separately before replacing the dispatch unit, delivery adapter and evaluator together. Verify a controlled receipt and challenge-bound response before trusting attendance. Keep the operator-independent recovery requirement for solo operations. No credentials belong in a grant or repository.

## Solo attendance

For W-022 the timer host can verify Aaron's existing personal Linux
session and record receipt and attendance together. Use this only after
separate installation and qualification. Keep the signed procedure for
paired coverage and existing runs. Never switch modes to bypass a failed
check. The dispatcher and the timer do not need a new listener.

1. Before arming, verify that Aaron can reach the trusted timer independently
   of the workstation and observer. Establish a personal SSH login with a
   stable audit login UID. Exclude shared accounts and direct root logins.
   Verify the existing solo recovery prerequisites. Bind `solo_login` in
   the private operation policy to that numeric `uid`, the exact primary
   `actor` in the approved destination and an absolute UTC epoch `expires`
   covering the approved response window. Omit it to disable session replies.
2. Aaron is the trusted sole administrator. Keep his existing sudo
   privileges unchanged. Attendance grants no additional rights. This
   procedure attributes a response to a personal login. An administrator
   with root access can still alter the host and its records.
   At approved installation, use the reviewed root-owned observer.
   Protect the interpreter, script and parent directories from writes
   by the unprivileged login and service account. Use only the command
   below for attendance. Do not override the environment, add arguments,
   open a service shell or edit the incident database. Verify that the
   kernel login UID survives sudo and matches the invoking UID and
   the approved binding. Hold qualification if any check fails.
3. After receiving a critical alert, verify the host and run

   ```sh
   sudo -u operation-supervision /usr/bin/python3 -I -B /usr/libexec/operation-supervision/observer.py --attend
   ```

   Copy the operation, incident and challenge exactly, including case.
   Type lowercase `yes` for compatibility with earlier installations.
   The updated prompt also accepts `YES` and mixed-case `yes`. Confirm
   only if you received it and are taking responsibility. No receipt
   timestamp or identity is taken from your input. If the result is
   uncertain, reconcile the private incident record before proceeding.

The timer checks the accepted attempt and records both decisions in one
transaction. It preserves earlier receipt, missed limits and escalation.
A confirmation neither releases a hold nor authorizes a change. Keep
the original recovery clock and perform final acceptance separately.
Verify timely confirmation, denial from another account and replay
rejection before relying on the installed path. A failed or late response
must leave automatic recovery independent of Aaron and delivery.

## First pilot

Run `python3 -B -m unittest discover -s supervision/tests` here. With the sibling
homelab-notification checkout and its proof dependency, run
`python3 supervision/tests/qualify_handoff.py`. It uses W-006 relative times and
local signatures and simulated login identities. Neither command sends messages.

Check units at least every minute and flag seven minutes without progress.
For this [NTP pilot](../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md#proposed-minimum-controls-for-attended-long-runs),
use `exit_limit=180` seconds from actual worker or Jetson monitor
exit to confirmed operator receipt. Report immediately on detection.
The 60-second test input exercises a stricter boundary. Preserve that
test. The current sampled time cannot prove the exit instant. Check the
matching invocation even when recovery precedes the next poll. Hold on
missing evidence. The paired backup receipt limit stays 60 seconds.
For observer loss, worker exit and monitor exit, escalate after 30 seconds without confirmed receipt. A signed acknowledgement alone does not supply the separate receipt. A verified solo attendance confirmation supplies both. For the rehearsal, 60 seconds of silence plus 30 seconds awaiting primary
receipt plus 60 seconds for confirmed backup receipt leaves 30 seconds
for scheduling and clock uncertainty within three minutes. Reserve margin
within each limit, including polling and transport. A known failure
escalates immediately. Missing acknowledgement escalates at five minutes
from the first critical event. Keep minute 20 and minute 32 anchored to
the original restart. Confirm actual timer placement, collector behavior,
dependency independence and latency before admission.

## Single-operator admission

Default to paired staffing. For approved solo operations the trusted
admission owner must verify the actual independent timeout, reversal and
safe-state checks without the operator, workstation, observer or Apprise.
Only then supply `staffing="solo"`, `automatic_safe_state_verified=True`,
`requires_human_recovery=False` and the private `recovery_evidence`
reference. These inputs record an admission decision. They cannot verify
the infrastructure. Keep human backup if intervention is needed.

In solo mode an escalation sets the incident hold. The controller must
stop progression, preserve recovery deadlines and await attended final
acceptance. Never count another channel as backup staffing. The 60-second
backup receipt test applies to paired mode. Keep the three-minute first
receipt limit and five-minute acknowledgement deadline. Treat loss of
Apprise as loss of all shared channels including reminders.

## Hold through NTP recovery

For a recovery report, set `local_health` to `verified` only after the
trusted collector checks successful verifier exit and the protected
health receipt for this operation, admitted identity, restart window and
service invocation. Report a failed check as `failed`. Missing proof
keeps the hold. Never infer health from process startup. The final report
also requires independent fresh client evidence and attendance before
expiry. Preserve the incident hold on escalation. A local pass cannot
clear an escalation, reroute clients or authorize a new run.

For W-021 correlate the [NTP client round](../../homelab-ntp/ntpsec/docs/OPERATIONS.md#receiver-trial-recovery)
with the admitted restart and native service interval. Keep IPv4 and
IPv6 outcomes separate. A timeout leaves that path unverified. A
rejected readiness check alone cannot establish an outage or incorrect
time. Diagnostic samples cannot refresh the observer heartbeat, clear
the hold or extend the original 32-minute window. Continue independent
detection and escalation if the Jetson monitor exits.

### Independent coverage before an NTP observation

The [NTP restart record](../../homelab-ntp/ntpsec/scripts/receiver-trial.py)
uses the target's monotonic clock. A trusted collector must first bind
the operation, boot and service invocation. Bracket a same-boot monotonic
reading with independent UTC times and account for transport, clock
error and rounding. Map the elapsed interval back to the earliest
plausible restart second. Keep that anchor fixed for minute 20 and
minute 32. Never use report arrival or verifier startup as the restart.
The target's original deadline remains binding. Hold if the mapping is
uncertain, the boot changes or the clock steps.

Verify the collector and timer are independent of the worker and
Jetson and workstation before exposure. Require evidence of timer execution during
report silence, persistent incident state and bounded detection and
receipt times. A lost observer sets a hold immediately. Later reports
can document recovery but cannot restore continuous coverage. Continue
the existing recovery clock and escalation. Preserve the attended
final check and refer missing coverage to the operation owner.

### W-021 placement candidates

The [fleet inventory](../../homelab-server-configs/inventory/prod/hosts.yaml)
lists two Monitoring hosts. Evaluate the following split before choosing
a deployment. Neither assignment establishes installed coverage.

- [svmf](../../homelab-server-configs/inventory/prod/hosts/svmf.yaml)
  is the Munin master. A read-only collector here would need trusted
  reports from both the NTP worker and the Jetson monitor. Record
  the time of the last real observation. Never renew a heartbeat from
  cached data.
- [j2-svpi3bmf](../../homelab-server-configs/inventory/prod/hosts/j2-svpi3bmf.yaml)
  hosts Uptime Kuma. Keep the proposed incident database and independent
  timer here. Its timer must evaluate deadlines during collector silence
  without depending on Munin, Kuma, Apprise or the workstation.

Aaron accepts the shared svmf notification risk for solo operation.
No redundant route is required. If svmf fails, the proposed collector
and all notification channels could fail together. The independent
timer must still detect silence, persist the incident and hold progress.
Record missing receipt or acknowledgement. Keep recovery on schedule.
Check shared power, network and clock dependencies, including whether
the timer relies on the NTP service under observation. Confirm a trusted
report path, actual timer cadence and gap-free records from arming to
final disposition. The existing timer entry point only evaluates a
previously armed database. It cannot collect evidence or schedule itself.

### Collector and timer contract

These are proposed system units for a single authorized operation ID
`OP`. Use 1–96 ASCII letters, digits, underscores or hyphens, starting
with a letter or digit. Use the identical ID in the policy, SSH bindings,
unit instance and database path. Never reuse an operation ID.

| Host | Timer | Service | Proposed cadence |
| --- | --- | --- | --- |
| svmf | [operation-collector@OP.timer](systemd/operation-collector@.timer) | [operation-collector@OP.service](systemd/operation-collector@.service) | 20 seconds |
| j2-svpi3bmf | [operation-deadline@OP.timer](systemd/operation-deadline@.timer) | [operation-deadline@OP.service](systemd/operation-deadline@.service) | 10 seconds |
| j2-svpi3bmf | [operation-dispatch@OP.timer](systemd/operation-dispatch@.timer) | [operation-dispatch@OP.service](systemd/operation-dispatch@.service) | 2 seconds after completion |

The [collector](scripts/collector.py) runs one round per activation. The
[deadline evaluator](scripts/observer.py) runs locally without network access.
Budget one second of timer accuracy and up to five seconds per SSH step.
Measure actual latency before admission. The 60-second heartbeat and
three-minute observer-loss receipt limit still apply.

#### Trusted input boundary

On svmf the reviewed root-owned file
`/etc/operation-supervision/OP/ssh_config` must bind the literal aliases
`worker`, `monitor` and `ingest` to the admitted .51 worker host,
Jetson monitor host and independent timer host respectively.
Pin each host key, account and distinct operation-specific identity file.
Require identities-only authentication, no agent, proxy or forwarding,
and restricted server-side forced commands without shell or PTY access.
Each key's forced command must ignore the requested command and use
its fixed local binding. The client requests `/usr/bin/false` so an
unrestricted shell cannot interpret the payload as commands.
Keep keys and rendered configuration private. No discovery or fallback
to a different endpoint is permitted.

The worker and monitor commands must be independent read-only samplers.
Each returns one JSON object and exits. Together the encoded pair must
fit in 8192 bytes. Both supply `operation`, `role`, integer UTC second
`utc`, admitted `boot` and `invocation` strings and boolean `active`.
Record the observation time. Retain the original exit time separately
from the unit journal when assessing detection latency. Reject stale or unbound evidence.
The collector cannot establish identity from self-reported fields alone.

- During `phase=preparing` match both operating unit identities and the
  reviewed stage against the timer policy before activation.
- During `phase=capture` the worker also reports the latest verified
  client `receipt` time, committed `segment` number and `committed` time.
  Use −1 before the first segment. Never count a partial directory.
- During `phase=recovery` supply the independently bounded `restart`,
  `measurement` of `complete` or `failed`, and boolean `cleanup`.
  Forward verifier failure as `local_health=failed`. Only the separate
  trusted NTP acceptance owner may submit verified health, fresh clients,
  attendance and final disposition through the local observer interface.
- Bind the ingest key on j2-svpi3bmf to a fixed operation and a bounded
  forced command such as `/usr/bin/timeout 8 /usr/bin/python3 -EsB /usr/libexec/operation-supervision/collector.py ingest OP`.
  The receiver checks source roles, operation, freshness within 30 seconds
  and admitted identities. The older observation sets the heartbeat.
  Missing or rejected pairs cannot renew it. Loss of either input leaves
  independent deadline evaluation active.

#### Incident records and installation boundary

For a separately authorized installation, stage the collector and observer under
`/usr/libexec/operation-supervision/` as root-owned, non-writable code
and install only each host's templates in its system unit directory.
Use a dedicated unprivileged `operation-supervision` account on each host.
For a fresh host, check for account and group conflicts before staging.
Under explicit provisioning authority, create the missing system account
with a private group, locked password, nologin shell, no home directory,
no supplementary groups and no keys. Verify those properties. Keep the
publisher separate. Verify files and units without activating them.

Only for separately approved arming, provision a private 0700 directory for OP. The trusted
admission owner arms `/var/lib/operation-supervision/OP/incident.db`
once as this account, mode 0600. Use a fresh database with the current
schema. Preserve historical databases unchanged.

Start the deadline timer first. Require a recorded tick before accepting
reports. After arming the approved alert policy, verify a successful
dispatch pass with no pending incident. Start collection and verify
continuous coverage before exposure. Reconcile any unexpected alerts.
Stop dispatch at grant expiry, withdrawal or closure.
Keep timers active through recovery, final disposition and reconciliation
of outstanding delivery deadlines. Retire only under explicit scope.

The SQLite `state` row retains policy, identities, incident, deadlines
and alert decisions. Each transaction appends a `history` row with UTC,
kind, heartbeat, phase, deadline and hold flag. Compare actual `tick`
rows and unit journals against report times. A gap of one heartbeat
interval sets a persistent hold on the next evaluation. No stopped
process can detect its own outage while it is down. Retain native
receipts and timer-host clock evidence separately. The database alone
cannot prove an external action, independent recovery or receipt.

Offline checks use `systemd-analyze verify supervision/systemd/operation-*@*`
and the first-pilot tests above. Before deployment qualify native source
adapters, restricted SSH bindings, pre-exposure identity admission,
clock mapping, timer continuity and the separate acceptance and delivery
paths. The [source sampler](integrations/ntp/native.py) is an offline candidate. No credentials
or live approvals ship with these templates.

### Native reporting boundary

For the .51 baseline only, use the reviewed [NTP launch sequence](../../homelab-ntp/ntpsec/docs/OPERATIONS.md#baseline-supervision).
The forced source commands run `python3 -IB native.py ROLE OP ROOT`
with absolute, administrator-bound arguments and a private operation
root. Install the reviewed sampler outside that root. Restrict the
worker command to the protected .51 stage and the monitor command to
the Jetson bundle under its system manager. Check both service identities. Never grant arbitrary paths, commands or unit selection.

1. Start the proposed `ntp-receiver-monitor.service` system unit in the
   Jetson bundle. It publishes its boot and invocation and waits.
   The system worker `ntp-receiver-baseline.service` publishes its own
   identity before receiver activation. Both working directories must
   match their roots. Independently admit these identities, the reviewed
   stage and the unchanged operation policy. Never learn trusted IDs
   from the first incoming pair.
2. Supply the protected clock record described in step 4 before
   collection. Bind the verified admission receipt's original UTC timestamp as
   `receipt_utc` in the approved policy. Arm a fresh database and start
   the deadline timer. Require a tick followed by a matching active pair.
   Follow the [publication contract](#admission-publication-and-evidence).
3. Once NTP confirms the same worker started capture, release the waiting
   Jetson unit as documented by NTP. The source reads the accepted
   binary checkpoint until the first accepted monitor receipt. It uses
   the original receipt time and the explicit segment commit marker.
   Without that marker the segment stays at −1. Never count files left
   by interrupted writes.
4. Before the first pair, the independent timing owner
   must provide a protected `/etc/operation-supervision/OP/clock.json`
   on .51. Bind `operation`, `boot` and `worker` invocation to a
   `monotonic` reading bracketed by `earliest` and `latest` independent
   UTC seconds. Supply the [clock budget](#full-interval-clock-budget)
   through the monotonic `valid_until` limit. Hold without a defensible bound. The sampler
   floors the lower bound plus elapsed time. No new restart clock is
   created by polling, verification or service startup.
5. The recovery report carries the service invocation and verifier
   disposition. `recorded` requires matching restoration, local proof,
   successful verifier exit and current service invocation. It cannot
   grant acceptance. An unavailable verifier result leaves proof missing.
   Confirm transient unit metadata retention before use. Missing unit
   identity or timing evidence can interrupt collection. The independent
   timer must continue and NTP must honor the original recovery limit.

The [offline handoff test](tests/test_native.py) substitutes unit properties
and clocks. It does not qualify SSH, privileged access, publication,
systemd retention, cross-host timing or live admission latency.

### Admission publication and evidence

**Publisher.** The Monitoring admission owner on j2-svpi3bmf is the
sole proposed issuer. Use the local `issue_admission(path, approved,
reserve)` interface with an independently reviewed policy. The function
checks the current database under a write lock and consumes the export
before returning it. `admission()` alone only checks a snapshot.
The last tick at or before observation must still be fresh. A later
tick during transfer cannot renew the earlier proof.

Start the first collection promptly after the first tick. Count elapsed
time from the original workstation timestamp, including diagnostics,
launch, identity checks and database access. Reserve a measured upper
bound in seconds for clock error, commit, authenticated transfer,
protected write and final checks. Require that bound to fit strictly
inside the remaining 45-second receipt, 30-second tick and observation
limits and operation window. Hold without a defensible bound.

Keep the publication identity separate from collection and ingestion.
Require a fixed, operation-bound receiver on .51 that authenticates
the issuer, matches the stage, incident and both unit identities, and
atomically creates the private decision once. The NTP owner separately
releases the Jetson after confirming capture. Preserve the issue
record and destination receipt privately. On missing confirmation,
stop and reconcile. Never repeat an export. Use `publication(decision)` to obtain
canonical bytes and the expected acknowledgement. Compare all three
fields over authenticated transport. The [restricted receiver](../../homelab-ntp/ntpsec/docs/OPERATIONS.md#decision-receiver-and-verifier-exit)
requires separately provisioned SSH trust. There is no automatic send.

**Clock authority.** Monitoring owns the UTC bracket. The timer host
may supply UTC only after demonstrating a healthy reference independent
of .51 and the observed service, with known error and drift. Record
source selection, uncertainty and continuity under the operation ID.
Bracket a same-boot monotonic sample from .51 with this clock. Include
drift through the required validity interval in both bounds. Invalidate
on boot change, reference loss, clock step or expired bounds. NTP owns
the original monotonic restart deadline. Always honor the earlier limit.

**Exit evidence.** NTP retains the system manager records for the worker
and verifier. The Jetson owner retains the monitor's system manager
records. Preserve the unit, boot, invocation, entry and exit times,
process result and unit result in private operation storage before unit
unload or journal rotation. Correlate system records using `UNIT` and
`INVOCATION_ID`, user records using `USER_UNIT` and `USER_INVOCATION_ID`,
and verify the originating manager. Capture the verifier invocation at
launch and retain successful exit status alongside the protected local
health receipt. Keep records through attended closeout and incident
reconciliation under the existing retention policy. A missing unit,
a later healthy service or an absent error cannot prove success.
The [NTP verifier hook](../../homelab-ntp/ntpsec/docs/OPERATIONS.md#decision-receiver-and-verifier-exit)
retains the main process result. The sampler reads the protected exit
after unload. It still checks the running time service. Keep a missing
worker on hold unless the same-boot admission and recovery records bind
its identity. An exit record never grants attended acceptance.

### Full interval clock budget

Use seconds throughout except for the relative rate in parts per million.
The independent timing owner supplies the following measured or approved
upper bounds in the protected clock record. Retain their provenance.

| Field | Meaning |
| --- | --- |
| `earliest`, `latest` | Independent UTC readings bracketing the target monotonic observation, including acquisition and transport time |
| `reference_error` | Maximum reference error at the bracket |
| `timer_error` | Remaining timer clock and timestamp uncertainty through expiry |
| `relative_ppm` | Worst relative rate error of the two clocks, including holdover and allowed slew |
| `max_error` | Approved maximum uncertainty for this operation, strictly below 30 seconds |

Compute duration from the monotonic anchor through `valid_until`.
Require the anchor at or before restart and validity through the full
1,920-second restart deadline. Include any wait before restart.
Add half the bracket width, reference error, timer error and
`duration × relative_ppm / 1,000,000`. Do not count the same error
twice. Reject nonfinite inputs, missing bounds or totals above the
approved maximum. Map restart from the bracket midpoint plus elapsed
monotonic time, subtract the full error and round down. Rounding can
advance expiry by less than one additional second. Never move it later.

For publication, bind `transfer_clock_error` in the approved policy
to the worst simultaneous skew across workstation, issuer and receiver,
including timestamp resolution. Reserve strictly more than this bound
for the full transfer. The issuer deducts skew from the earliest of the
45-second receipt limit, 30-second tick limit and operation end. A single
poll, measured offset or configured distance limit cannot establish a
rate bound. Without qualified inputs keep admission on hold.

### Publisher identity and clock prerequisites

For the .51 pilot, use the dedicated local role `operation-publisher`
on j2-svpi3bmf. The timer owner alone issues the decision. Give the
publisher only the canonical export and expected acknowledgement for
the admitted operation. Keep database write access, general SSH access
and source credentials out of this role. In particular, do not give
the timer service or the collector access to the publication key.

Before use, verify a dedicated operation-specific Ed25519 public
fingerprint independently on both sides. Bind the publisher account,
source host, incident, stage, target host key and exact forced command
in the private approval record. Require a single destination principal
restricted to the [NTP receiver](../../homelab-ntp/ntpsec/docs/OPERATIONS.md#decision-receiver-and-verifier-exit).
Review the enforced privilege boundary for the protected stage. An
account name or a host key alone does not establish the publisher.
Hold if that binding, the protected export handoff or the authenticated
acknowledgement path is missing.

For a new publisher host, the [one-pass bootstrap](scripts/provision_publisher.py)
requires separate approval and verified SSH host identity. It creates
only the locked local account, private home and W-021 key pair on the
named timer host. It refuses existing state. Verify the private receipt
before relying on the identity. Never rerun to reconcile partial state.
Enrollment and receiver restrictions require their own matching operation.

For W-021 select the existing .50 PPS path through j2-svpi3bmf while
.50 is selected. Keep the normal .51 fallback. Its eligibility alone is
an accepted low risk for testing. Continue local tests without changing
fleet time settings. For independent evidence, check source selection
throughout the relevant interval. Mark any interval with .51 selected,
an unknown source or an unbounded clock step unqualified. Preserve the
original deadlines and independent recovery. Require verified bounds
and identity before qualification or paired observations.

A second status read of the same received packet cannot measure drift.
Do not count a configured distance threshold, current kernel error or
frequency correction as a future maximum.

For an anchor at baseline worker start, budget conservatively for the
56-hour runtime, 360-second stop allowance and 1,920-second verification
window. This covers 203,880 seconds. The sampler requires coverage through
that interval from the worker's fixed `ready_mono` timestamp before
reporting preparation. It checks the record again on each worker read.
Keep the protected clock record unchanged and stop on source or identity
drift. Include any earlier anchor lead.
Use the actual monotonic interval through expiry for the calculation.
Given the approved error ceiling, subtract the half bracket, reference
error and remaining timer uncertainty. Divide the positive remainder
by the interval and multiply by one million to obtain the largest
permissible relative rate in ppm. Verify the actual bound independently.
Keep the three-clock transfer margin separate from the recovery budget.

## Controlled failure checks

Use [qualify_failures.py](tests/qualify_failures.py) only under a reviewed,
single-use test grant on the Monitoring host. Bind fresh operation and
incident IDs before review. Verify the installed collector, evaluator,
dispatcher, target account and recipients. Keep production instances idle.
The runner uses disposable local processes. It cannot prove remote source
identity, clock alignment or receiver recovery.

Start the attendance prompt from the responder’s personal session.
Copy both IDs exactly, including case. Enter the challenge only there.
Confirm “Attendance recorded” against the private incident record and
verify each destination separately. On an unconfirmed response, stop
and reconcile the original incident without resubmitting. Check timer
and service inactivity and grant retirement before another case.

Keep the worker’s active state in recovery reports. If recovery starts
between polls, an inactive worker without a successful measurement
still requires a hold. Recovery cannot erase the failed measurement.

## Receiver-free rehearsal

Use [the rehearsal controller](integrations/ntp/run_rehearsal.py) only for a fresh,
reviewed, attended operation. The system manager runs a bounded sleep
process on .51 and the Jetson under temporary unprivileged identities.
This avoids depending on a personal session. The
[restricted handler](integrations/ntp/rehearse_transport.py) accepts only the fixed
request from the pinned svmf source. The exercise tests identity
and transport through preparation. It cannot enter capture or publish
a decision. The production baseline monitor still needs its own reviewed
access to peer status and receipt submission.

The operator workstation uses Aaron’s existing SSH identity for
administration. Disable agent forwarding. svmf generates a distinct
temporary Ed25519 key per destination and uses only public-key
authentication for the three forced commands. Transfer only the public
halves. Never copy the workstation key or configure password fallback.
Render the same absolute expiry on each server in its own unambiguous
local time. OpenSSH 8.2 rejects the UTC suffix used by R2. The handler
also checks the original epoch. Requalify expiry on server upgrades
or timezone changes.

1. Verify the host identities, SSH source address, system manager bus,
   idle names, native sandbox and .50 selection. Bind the four Python
   inputs, controller, three independent public pins and unused test ID
   in the private review. Keep private keys on svmf.
2. Compare clock readings against .50 before and after. Check both
   boot continuity and UTC against monotonic elapsed time. Keep a
   rejected packet separate from the selected source. Do not infer
   the full interval budget from a short comparison.
3. Use finite transient systemd timers on svmf and the independent
   database host. Verify systemd-run is available on both. Arm only the
   private database. Collect five pairs 20 seconds apart and check
   independent ticks every ten seconds. Require matching operations,
   boots, invocations, stage and timing across a heartbeat. Stop on a
   pending failed round, gap, drift or hold. Never replay a missed round.
4. Register each role before its first setup request. On failure,
   stop progression and retire verified test state in
   reverse order. Check any interrupted setup against the recorded
   role, UID, script hashes, boot and unit identity before removal.
   After revoking the key, allow up to 16 seconds for the verified
   systemd user manager to drain. On timeout, identity drift or an
   unrelated process, preserve the account for reconciliation. Do not
   force account deletion or kill processes. Expiry limits key use and service
   lifetime. It does not remove the account or prove cleanup.

Use `/bin/systemctl` and `/bin/sleep` on both split and merged
filesystems. Verify the resolved executable, ownership, writable bits
and parent directories before staging. Recheck after platform changes.
Do not create compatibility links. Bind the staging marker to the boot,
role, operation and reviewed digest. A missing ready record after launch
requires an exact unit description, user and working directory match.
Verify saved invocation, login UID and authorized-key digest when present.
On conflicting metadata or unexpected contents, retain the state for
manual reconciliation. A lost SSH session cannot prove retirement.

For the [isolated test](tests/test_transport.py), use a disposable Debian
systemd container with OpenSSH client and server, dbus and Python,
hostname `w023-lab`, networking disabled and this directory mounted
read-only at `/source`. Run `python3 -IB /source/tests/test_transport.py`
once per image variant with systemd PAM sessions enabled. For the
8.2 comparison mount the extracted Ubuntu Focal openssh-server and
libssl1.1 packages together at `/opt/focal` read-only. Also run with
the native Debian daemon. Require a valid pair, denial of expired and
cross-role keys, and verified account retirement. The container
supplies isolation for this test. Confirm native
unit controls separately on each approved target.
