# Independent operation supervision

## Current position

December 22. W-021 is a [reusable capability](../../supervision/docs/operations.md) with production qualification open. Pause the .51
integration. [Publication and pause record](RESULT.md#december-22-publication-and-pause) covers all five repositories.
[NTP W-018](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md#w-018-serial-fallback-assessment)
uses existing monitoring. It needs no timer, incident or publisher.
No operational authority carries forward.

## Prior qualification

December 22. W-021 must reject a short recovery-only clock budget
before admission. Use the existing handoff test with an insufficient
expiry, excessive drift and a full interval. This tests enforcement.
It cannot establish physical clock performance or reference continuity.

December 22. [Inactive pairing and offline acknowledgement checks passed](RESULT.md#w-021-qualification-and-staging). [Controlled observer loss, attendance and silence passed](RESULT.md#w-021-live-observer-loss). Production dispatch remains held.

December 22. [Coverage review](RESULT.md#december-22-coverage) returned the remaining proof to NTP. [R4 passed short sustained monitoring](RESULT.md#r4-sustained-rehearsal). Solo operation remains held.

2026-12-20 CST. The [W-035 return](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-035-shared-host-qualification)
covers the separate repository credential and offline adapter checks.
The pilot has the updated adapter, dispatch template and evaluator. Independent recovery,
schedule continuity and operational notification remain unqualified.
[Corrected prompt installed. Monitor exit and stalled capture passed with authenticated attendance](RESULT.md#december-22-prompt-installation-and-fresh-tests). Worker exit passed earlier.

## Next action

W-021. Apply the [reuse decision](../../supervision/README.md#reuse-decision)
when a fleet owner proposes consequential unattended work. Then
compare native progress, alerting and recovery with its failure deadlines.
Reuse qualified components only for a demonstrated gap. Keep service
recovery with that owner. No recurring job or general rollout.

## Paused NTP integration

W-021. The [inactive pair is staged](RESULT.md#w-021-qualification-and-staging). [W-065 edge accepted](../../../homelab-server-configs/changes/2026-12-19-caddy-notification-integration/RESULT.md#w-065-live-edge). [Remote readiness reviewed](RESULT.md#w-023-remote-readiness). The [receiver-free path](RESULT.md#receiver-free-transport-rehearsal) passed in isolation. [Live R1 stopped during Jetson setup. Cleanup verified](RESULT.md#r1-live-setup-and-retirement). [R2 path and partial retirement checks passed](RESULT.md#r2-entry-decision). [R2 failed and cleanup was verified](RESULT.md#r2-live-failure-and-retirement). [R3 compatibility and bounded retirement passed in isolation](RESULT.md#r3-entry-decision). [Live R3 transport and retirement passed](RESULT.md#r3-live-transport-and-retirement). [R4 passed five rounds](RESULT.md#r4-sustained-rehearsal). [Full-duration enforcement passed offline](RESULT.md#production-access-and-clock-coverage). Only if the pilot resumes, verify physical clock limits, reference continuity and restricted production roles. Coordinate independent recovery with [NTP W-023](../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md) before solo admission.

## Standing limits and handoffs

Pairing, installation, diagnostic and test approvals are spent. No incident, publication, cutover, live installation, send,
reboot, retry or cleanup is authorized. Keep production activation and the NTP retry held. Prior publication authority is spent.
Use the [plan](PLAN.md) for incoming dependencies and [results](RESULT.md)
for returned evidence. Preserve IDs from the [origin](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/WORK.md#service-handoffs).
Link proof back to each requesting owner for independent acceptance.

## Tasks and findings

| ID | Criterion | State | Owner and closure |
| --- | --- | --- | --- |
| W-021 | AC-001 | Reusable, production qualification open | [Activation review](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#w-021-and-w-022-activation-review). Monitoring owns detection, incident state and escalation timing. Verify the [candidate](../../../personal-codex-skills/changes/2026-12-15-engineering-methodology/RESULT.md#ac-014-installation-and-handoff) with an independent collector and scheduler. [Observer loss passed](RESULT.md#w-021-live-observer-loss). [E passed, F and G delivered without authenticated attendance, H unstarted](RESULT.md#g-and-h-reassessment). [J and K passed](RESULT.md#december-22-prompt-installation-and-fresh-tests). [R3 paired preparation passed](RESULT.md#r3-live-transport-and-retirement). R4 passed short sustained coverage. Require production access, clock bounds and independent recovery. |

## Portfolio

```json
{
  "schema": 1,
  "project": "independent-operation-supervision",
  "owner": "homelab-monitoring-observability",
  "status": "in-progress",
  "last_reconciled": "2026-12-22",
  "next_action": "W-021",
  "blocked_by": [
    "Solo NTP activation remains held. Reassess access, clock bounds and independent recovery only if that pilot resumes."
  ],
  "decisions": [],
  "reviews": []
}
```
