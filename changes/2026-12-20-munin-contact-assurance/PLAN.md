# Munin contact assurance

Monitoring owns contact integrity and reproducible recovery for the NTP,
transport and ntpviz alerts on the Munin master. [Notification W-039](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-039-munin-and-ntpviz-local-smtp)
owns transport acceptance. The prior single-node registration remains closed.

## W-045 Contact integrity

High priority. A collector can remain healthy while its alert gate rejects
every transition. Start with the [binding procedure](../../Munin/docs/ntp-contact-reviews.md#contact-integrity-after-incremental-master-registration)
and existing scheduled checks. Determine how the operator would see a
failure when that same contact is unavailable.

AC-001. Demonstrate under the Munin identity that a valid binding passes
and a missing marker, stale digest or wrong file identity is detected
even while graphs update. Check the selected origins and exclusions.
Distinguish a planned lock-protected withdrawal from an unexplained loss.
Show an independent indication, its detection interval and recovery after
verified restoration. No SMTP invocation in the check. Record live proof
separately before claiming operational coverage.

## W-046 Installation and recovery

Medium priority. Map current source, installer inputs and recovery
instructions against the [master lifecycle](../../Munin/master/configuration-lifecycle.md).
Inventory can proceed in parallel with W-045. Use its integrity criteria
for final verification.

AC-002. In isolation prove a clean inactive baseline, the original nine
origins, the tenth ntpviz addition and a later identity-bound registration.
Verify unrelated contacts and disabled defaults survive. Demonstrate
interruption and rollback at publication, restoring matched configuration,
helper, gate, proof and marker under lock. Refuse foreign drift and stale
markers. Verify the restored set as Munin and reconcile maintained rebuild
instructions. Preserve existing single-link and approved two-link checks.

## Boundaries

Registration only. No activation, target inspection, send, consumed
receipt reuse or historical operation replay. Hold on ambiguous identity
or recovery evidence. Return integrity and rebuild results to W-039.
Neither establishes downstream receipt. W-044 owns shared delivery evidence.

## December 24 W-045 implementation

Aaron requested scheduling, detection timing and recovery evidence. This
supersedes registration only for W-045. Use a private Kuma Push monitor
outside the Munin contact. Keep the public page and external heartbeat
unchanged. Require a reviewed master stage and verified destination before
activation. Time a controlled failure and recovery, then missed checks.
Do not withdraw the production contact or presume delivery from HTTP.
