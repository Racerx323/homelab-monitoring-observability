# Reusing operation supervision

Use the [planning decision](../README.md#reuse-decision) before choosing
components. Record the service owner, responder, required detection time
and safe state. A new service needs an adapter for its own progress and
recovery evidence. The existing evaluator understands the pilot phases
and deadlines. Check that they fit before adopting it.

| Component | Responsibility | Evidence and limits |
| --- | --- | --- |
| [Evaluator](../scripts/observer.py) | Track deadlines and attendance independently of the worker | Controlled worker, monitor, stall and observer loss, attendance and silence exercised |
| [Collector](../scripts/collector.py) | Submit fresh paired reports | Short receiver-free transport qualified. Sustained production access remains open |
| [Notification](../../../homelab-notification/supervision/README.md) | Deliver approved incidents | Controlled primary delivery qualified. Multiple channels to one operator provide no backup responder |
| [NTP](../integrations/ntp/README.md) | Map source evidence to the pilot contract | Paused. No unattended receiver authorization |

## Installation and configuration

1. Select separate failure domains using the [placement guide](../README.md#w-021-placement-candidates).
   Use the [configuration inventory](../configs/README.md). Record exact
   reviewed inputs, previous files, permissions, unit states and recovery
   authority before changing any host.
2. Follow the [installation procedure](../README.md#integration) and
   [dispatch requirements](../README.md#independent-alert-handoff).
   Preserve the installed flat paths. Install the collector with its
   observer import, and the evaluator with the matching Notification
   adapter where dispatch runs. Use only the relevant [unit templates](../systemd/).
   Verify file ownership, imports as the service user, unit definitions,
   access restrictions and inactivity before arming anything.
3. Bind a fresh operation, responder, evidence directory and incident
   grants. Verify progress, independent ticks and loss detection,
   receipt and authenticated attendance. Prove backup escalation when
   required or independent automatic recovery for a sole operator.
   Keep unproven workloads held. Qualification does not authorize launch.

## Operation and recovery

Monitor actual progress and fresh observations through final acceptance.
On stale evidence or loss, hold progression, preserve the database and
journal and invoke only the service owner's approved recovery. Never
delay recovery for an acknowledgement. Reconcile uncertain delivery
before another send. Do not recreate the database or replay a grant.

For a failed inactive installation, restore the verified prior files and
permissions under the approved recovery procedure. Reload definitions
and verify the prior unit states. For active workloads keep independent
coverage until safe state and service acceptance are verified. Retire
only owned timers, grants and credentials after reconciliation. Record
failure, recovery and acceptance separately in the owning ledger.

## Pause or retirement

Pause leaves the shared capability available. Before reuse, Monitoring
checks the installed versions, timer and incident state against the
owner's current requirements. Keep earlier operation IDs and approvals
retired. The [pilot status](../../changes/2026-12-19-independent-operation-supervision/WORK.md)
identifies the remaining service-specific checks.

If a project is cancelled, its service owner first reconciles workload
state, deadlines, safe recovery and client health. Keep existing
coverage until the service is safe. Monitoring accounts for owned
timers, temporary users, keys, grants and private evidence. Notification
reconciles uncertain delivery and pending check-ins. Before revoking a
shared credential or route, Monitoring and Caddy must verify remaining
consumers and agree on restoration if removal fails. Obtain explicit
authority for live changes, delivery, cleanup and publication. Record
what remains and why. Cancellation cannot convert failure into acceptance.

## Local qualification

Run from the Monitoring repository with Python 3.12, SQLite, bcrypt,
PyYAML, cryptography, Git and systemd tooling. Keep Notification and
server-configs in sibling checkouts. The pairing regression reads the
published W-065 pairing commit from server-configs via Git archive.
A shallow checkout must include the commit referenced by
[test_pair_supervision.py](../tests/test_pair_supervision.py). Only the
disposable offline transaction runs. Do not replay a pairing operation.

```sh
python3 -B -m unittest discover -s supervision/tests
python3 -B supervision/tests/qualify_handoff.py
systemd-analyze verify supervision/systemd/operation-*@*
```

Run the separate [isolated transport check](../README.md#receiver-free-rehearsal)
when changing transport or its packaging. Live tests require their own
review. Consult [W-021 results](../../changes/2026-12-19-independent-operation-supervision/RESULT.md)
for evidence boundaries.
