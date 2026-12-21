# Independent operation supervision

## Current position

2026-12-20 CST. The [W-035 return](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-035-shared-host-qualification)
covers the separate repository credential and offline adapter checks.
The installed pilot has not received this revision. Independent recovery,
schedule continuity and operational notification remain unqualified.
Development stays frozen pending a demonstrated gap.

## Next action

W-021. Monitoring to compare retained journal and timer evidence with
[W-022 delivery criteria](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md) offline. Identify only missing proof
before any separate qualification proposal.

## Standing limits and handoffs

Offline only. No incident, publication, cutover, host operation, send,
reboot, retry or cleanup is authorized. Keep W-021 and the NTP retry held.
Use the [plan](PLAN.md) for incoming dependencies and [results](RESULT.md)
for returned evidence. Preserve IDs from the [origin](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/WORK.md#service-handoffs).
Link proof back to each requesting owner for independent acceptance.

## Tasks and findings

| ID | Criterion | State | Owner and closure |
| --- | --- | --- | --- |
| W-021 | AC-001 | In progress | [Activation review](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-021-and-w-022-activation-review). Monitoring owns detection, incident state and escalation timing. Verify the [candidate](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#ac-014-installation-and-handoff) with an independent collector and scheduler. Demonstrate worker exit, monitor exit, stalled capture and observer loss within the pilot limits. |

## Portfolio

```json
{
  "schema": 1,
  "project": "independent-operation-supervision",
  "owner": "homelab-monitoring-observability",
  "status": "in-progress",
  "last_reconciled": "2026-12-20",
  "next_action": "W-021",
  "blocked_by": [
    "W-021 requires W-022 delivery and independent recovery before live qualification"
  ],
  "decisions": [],
  "reviews": []
}
```
