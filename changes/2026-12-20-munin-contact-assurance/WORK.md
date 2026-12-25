# Munin contact assurance

## Current position

December 25. [W-047 activated](RESULT.md#w-047-master-activation) with Aaron attending. Both scheduled checks and [delivery](RESULT.md#w-047-delivery-acceptance) passed.

December 24. [W-045 passed locally and on one live read](RESULT.md#w-045-december-24-check).
[Private monitor 29](RESULT.md#private-monitor-29) detected a bad binding and observer silence. Both recoveries reached Discord.

[W-046 passed in isolation](RESULT.md#w-046-rebuild-qualification) on December 24.

## Next action

None. W-047 complete. Requalify on a routing or include change. Do not replay activation or either delivery test.

## Tasks and findings

| ID | Criterion | State | Owner and closure |
| --- | --- | --- | --- |
| W-045 | AC-001 | Resolved | [Observer and recovery](RESULT.md#private-monitor-29) verified on the master and Discord. W-046 owns rebuild continuity. |
| W-046 | AC-002 | Resolved | [Rebuild and rollback](RESULT.md#w-046-rebuild-qualification) verified in isolation. |
| W-047 | AC-003 | Resolved | Monitoring. [Live routing](RESULT.md#w-047-master-activation) and [both receipts](RESULT.md#w-047-delivery-acceptance) passed. |

W-047. Monitoring, high. Earlier tests covered the ten active origins
only. The network-disabled native limits test now checks replacement
problem and recovery messages, unrelated exclusions and preservation of
prior routes. Stop at local selection and message proof. Live activation
requires separate review of the complete publication and recovery.

Return each result to [Notification W-039](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md#contact-evidence)
and keep unmet criteria open. No dependency on Pi-hole enrollment.

### December 24 isolated qualification

The existing observer test starts from a complete mirror. Check that
the tenth contact produces those exact bytes from nine and that both
the gate and independent checker accept the restored publication under
Munin. Stop before live publication or delivery.

## Portfolio

```json
{
  "schema": 1,
  "project": "munin-contact-assurance",
  "owner": "homelab-monitoring-observability",
  "status": "resolved",
  "last_reconciled": "2026-12-25",
  "next_action": null,
  "blocked_by": [],
  "decisions": [],
  "reviews": []
}
```

## December 24 verification scope

Aaron approved W-045. The existing submission tests require a transition
and the helper. Neither can detect a vanished marker between transitions.
Use the current three reviewed inputs in an isolated Munin image. Check
healthy, missing marker, digest mismatch, replacement inode, held lock and
restoration without SMTP. Stop at a verified independent exit status.
Read the live binding without injecting failures. Only an approved scheduled
observer and demonstrated independent notification can establish ongoing
coverage. Preserve W-046 separately.

The isolated checker test covers local outcomes only. Extend it to check
which outcomes send UP, DOWN or no heartbeat and reject invalid responses.
Stop there. Only a live monitor can demonstrate delivery and loss latency.

### W-045 attended stage

Aaron approved the December 24 installation on J1-SVMF and private Push
monitor 29, separate bad-pin test, timed silence under 22 minutes and
scheduled restoration. Master installation consumed. Retain the local
owner-only monitor token under ~/.local/share/munin-contact-check for
rebuild or authorized rotation. Keep the new monitor off the public page.

### W-047 qualification reassessment

The native limits run passed with the main file unchanged. The binding
image lacks patch and the initial disposable two-link setup failed
before admission. Keep patching on the workstation. Check both file
identities in the isolated filesystem before exercising the real
transition and failure recovery. Do not relax the two-link rule.
Live readback matched the accepted configuration and both includes.
No target writes or successor release. Require the entire offline path
before sealing a candidate.

### W-039 delivery check

Aaron requested both controlled tests. The October worker validates
only .51 and its retired activation format. Use the accepted W-047
worker intent and readback for .50. Check exact bytes, receipt binding
and refusal before operator acknowledgement offline. No fixture can
prove delivery. One submission per state, no production fault or replay.
