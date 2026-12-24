# Munin contact assurance

## Current position

December 24. [W-045 passed locally and on one live read](RESULT.md#w-045-december-24-check).
[Private monitor 29](RESULT.md#private-monitor-29) detected a bad binding and observer silence. Both recoveries reached Discord.

[W-046 passed in isolation](RESULT.md#w-046-rebuild-qualification) on December 24.

## Next action

None for rebuild qualification. Refresh pins on an identity change and verify
both the gate and observer. Notification W-039 retains listener evidence.

## Tasks and findings

| ID | Criterion | State | Owner and closure |
| --- | --- | --- | --- |
| W-045 | AC-001 | Resolved | [Observer and recovery](RESULT.md#private-monitor-29) verified on the master and Discord. W-046 owns rebuild continuity. |
| W-046 | AC-002 | Resolved | [Rebuild and rollback](RESULT.md#w-046-rebuild-qualification) verified in isolation. |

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
  "last_reconciled": "2026-12-24",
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
