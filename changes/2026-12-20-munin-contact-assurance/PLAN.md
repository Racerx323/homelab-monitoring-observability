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

## W-047 Replacement alerts

AC-003. Qualify the eight node graphs, transport and ntpviz for .50
without changing the prior ten origins or enabling generic contacts.
Require the master gate and independent observer to cover effective
routing, including the ntpviz include. Verify replacement, recovery
and problem and recovery delivery before closing Notification W-039.
This work starts offline. Activation requires reviewed live authority.

## Bounded master activation

Aaron may approve one attended W-047 activation on J1-SVMF within
30 minutes of approval during waking hours. Use the privately reviewed
December 25 W-047 candidate. Aaron remains available for console
recovery. Monitoring owns observation through recovery. No unattended
handoff. Review any later attempt separately.

1. Verify strict SSH identity and hostname. Bind the current boot at
   admission. Check both time servers, recent graph and limits cycles,
   Mailrise, Apprise, monitor 29, timer and contact status. Verify the
   protected master publication, both include files, gate, observer,
   unit, helper, binding, marker, lock and absence of concurrent changes.
   Compare the sealed manifest and every staged byte to the independent
   private review before running any staged code. Use a new root-only
   stage. Stop on stale state, absent coverage or mismatched proof.
2. Run the [publisher](../../Munin/scripts/publish_replacement.py)
   check action. Enter between five-minute cycles after limits and
   observer completion with at least two minutes before the next cycle.
   Under the exclusive contact lock, claim once and withdraw the marker.
   Replace only the helper, checker, private binding, gate and .50 include.
   Rebind the marker last. The main file, original two links and Pi 3
   include stay intact. Brief lock contention may delay or suppress an
   alert. Preserve evidence of any missed transition. No automatic replay.
3. Verify the gate and observer as Munin. Confirm both native polls,
   limits and observer success over two consecutive scheduled cycles.
   Check both transport graphs, ntpviz and node graphs, unrelated routes,
   submission status and suppression evidence. Reconcile the repository
   to the accepted readback. Retire only matching staged copies after
   preserving the approved review, intent and recovery evidence.
4. Stop on interruption, lost attendance, drift, service impact or failed
   checks. Inspect the lock, claim, marker and file identities. Restore
   only exact owned changes under the lock on regression, then verify
   original binding, polling and observer health. For foreign state or
   an unexpected boot, leave unrelated files alone and hand off to
   Aaron. Do not retry activation or suppress alerts to obtain a pass.

No NTP node changes, forced faults, restarts, recipient, listener,
credential or schedule changes. Only real scheduled alerts may flow.
Controlled delivery requires the [one-use procedure](../../Munin/docs/ntp-contact-reviews.md#one-use-exact-sender-and-receipt-confirmation)
after accepted activation. Do not repurpose the .51 sender. W-039 owns
separate .50 test qualification, downstream confirmation and the
existing SMTP listener review.
