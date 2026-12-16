# Independent operation supervision

W-021 is an offline candidate. No collector, scheduler or delivery route is
installed. A running process or a successful transport response cannot
establish coverage.

## Integration

Run [observer.py](observer.py) with Python 3 and SQLite on a trusted timer
host independent of the worker, workstation and reporting observer. Before
mutation, verify the timer, failure paths and responder coverage. Use a new
incident and operation ID for every run. Protect the database and outputs
in a local owner-only directory outside Git. Use integer UTC epoch seconds
from the timer host for every call. Stop on clock regression or storage loss.
Never initialize a replacement database to resume an uncertain run.

1. Arm with `store(path, now, policy)`. The
   [offline example](test_observer.py) shows the required fields. Supply
   independently admitted boot and invocation IDs, absolute restoration
   time and approved durations in seconds. Its receipt age, lead time and
   synthetic IDs are test inputs. Use the actual trial contract at deployment.
2. Feed `store(path, now, report=report)` from a trusted collector independent
   of both monitored units. Bind the actual unit results, latest verified
   receipt and committed segment to their observation times. Use the event
   time for exit reports. During recovery supply the original restart,
   measurement disposition and cleanup proof. Only NTP can attest to fresh
   client evidence and attended acceptance. Never accept untrusted reports.
3. Independently run `python3 supervision/observer.py PRIVATE_DB` on a timer
   even without reports. This evaluates deadlines and returns the durable
   alert map. Dispatch each key once per operation through Notification.
   Keep transport off the timer thread. Check private attempt records before
   dispatch after a restart. Reconcile unknown attempts without replay.
4. Feed only verified replies via `store(path, now, delivery=event)`. For
   known transport failure use the same key, operation and incident with
   status `failed`. Keep checking pending delivery after final recovery.
   A missed limit or unknown proof requires containment or a hold under
   the approved procedure. Never delay reversal for messaging.

## First pilot

Run `python3 -m unittest discover -s supervision` here. With the sibling
homelab-notification checkout and its proof dependency, run
`python3 supervision/qualify_handoff.py`. It uses W-006 relative times and
local signatures. Neither command sends messages.

Check units at least every minute and flag seven minutes without progress.
For the rehearsal, 60 seconds of silence plus 30 seconds awaiting primary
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
