# Munin contact assurance evidence

December 20. Registration only. [W-039](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-039-munin-and-ntpviz-local-smtp)
identified the following residual risks.

- W-045. [December contact incident](../../Munin/master/configuration-lifecycle.md)
  and [subsequent registration repair](../2026-12-10-j2-svpi3bmf-munin/WORK.md)
  demonstrate why graph freshness cannot verify alert readiness. Preserve
  the repair. Ongoing detection remains unverified.
- W-046. The [original installer](../../Munin/scripts/install_ntp_contacts.py)
  and [ntpviz preparation](../../Munin/scripts/prepare_ntpviz_contacts.py)
  require different starting states. The later identity-bound marker
  cannot be passed back through the older preparation unchanged.
  Existing component tests leave the complete rebuild sequence unproven.

No new runtime or recovery acceptance. Record subsequent evidence here.

## December 24 switch maintenance

Aaron confirmed firmware updates on multiple Ubiquiti switches caused the
Ethernet interruption. J1-SVMF lost carrier at 08:00:34 CST and regained
stable carrier at 08:03:17. The 08:03 collection could not bind its source
address. The upstream spool passed. The 09:03 publication succeeded and
Munin recorded OK at 09:05:25. No network repair is pending. Keep this gap
in the December 25 NTP evidence review. A successful transition cannot
establish independent detection of a failed contact under W-045.

## W-045 December 24 check

The master had scheduled graph jobs and a transition-driven gate. No
independent periodic gate check was found in the inspected Munin jobs
or master timers. The [independent check](../../Munin/docs/ntp-contact-reviews.md#independent-binding-check)
passed once over pinned SSH as Munin, using reviewed repository identities.
The full master file matched, including eight j2-svntp1 graphs, J1-SVMF
transport and ntpviz, the disabled default and the excluded replacement
transport. Gate and helper bytes matched. No SMTP call or live fault.

In the disposable network-disabled master image the same probe detected
missing and stale markers and a different two-link inode with identical
contents. Lock contention returned unknown. The restored binding passed.
The graph configuration did not need to disappear for the marker test.
Run from the monitoring checkout with the local validation image.

```bash
podman run --pull=never --rm --network=none --volume "$PWD/Munin:/source:ro" \
  --entrypoint /usr/bin/python3 localhost/munin-master-validation:bookworm \
  -IB /source/tests/check_contact_isolated.py
```

AC-001 remains open for scheduled independent indication, measured loss
latency and receipt after recovery. W-046 remains separate. Return the
evidence to [W-039](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/WORK.md#contact-evidence).

## Private monitor 29

December 24 CST. The five-minute timer and service passed unit verification.
The network-disabled Munin image exercised the binding checker and verified
the reporting decisions with transport isolated. The master had no existing
units or conflicting paths. Boot, journal boundary, HTTPS and binding passed.
The [playbook](../../Munin/master/install-contact-check.yaml) installed the
observer with nine successful tasks, five changes and no failures.

Kuma recorded UP at 10:06:24 before Apprise Alert was assigned. A separate
wrong-pin invocation started at 10:07:09 and exited 2. Kuma recorded DOWN
at 10:07:10. Discord recorded matching Kuma and Munin markers at 10:07:12.957.
The valid invocation began at 10:07:36 and Discord recorded UP at 10:07:39.160.
These timings exclude waiting for the next five-minute poll.
The contact itself stayed operational. Monitoring owns the private receipts
under munin-w045-20261224 through acceptance and authorized retirement.

Kuma recorded the last healthy observation at 10:07:36. Only the new
timer stopped at 10:07:53 after arming a local 21-minute restart.
Kuma detected silence at 10:17:57, 621 seconds after the last heartbeat.
Discord recorded DOWN at 10:18:00.538. One Discord read failed. A later
history read recovered both transitions without another send.
The master resumed the timer at 10:18:18 and cancelled the fallback.
Kuma recorded UP that second and Discord recorded UP at 10:18:20.977.
Discord history confirms channel delivery. Aaron separately confirmed
email and Pushover receipt on December 24. The independent route bypasses the Munin gate
but still depends on Kuma, Apprise and network connectivity.

AC-001 passed. The 10:20 CST calendar trigger completed with status zero.
The cursor-scoped journal showed four healthy reads. The same boot,
checker and both unit digests matched. Settings and token remained root
0600 and 0400 respectively. The enabled timer remained active with its
next poll at 10:25. Kuma stayed UP. The test browser closed. See [W-046](#w-046-rebuild-qualification)
for the subsequent rebuild and rollback proof.

## W-046 rebuild qualification

December 24. The isolated observer rebuilt the tenth ntpviz origin from
nine, added the subsequent disabled registration and matched the entire
reviewed master including unrelated contacts and disabled defaults.
The gate and checker ran as munin after publication and restoration.
Missing or stale bindings failed, and a held lock returned unknown.
The separate native transaction suite passed success, restore, publication
loss, foreign helper, foreign recovery proof and preflight drift. These
checks cover locked transaction recovery and restored contact binding
in separate runs. No production contact, token or delivery changed.

Monitoring retains portfolio-20261224-review/munin.log and registered.log
through successor qualification. Return to Notification W-039 for
transport disposition. On any identity change repeat the binding checks.

## W-047 replacement alerts

December 25. [W-039](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#december-25-replacement-alert-gap)
requests .50 routing. Master configuration, helper, gate and marker
matched, including the two-link identity. All eight .50 graphs and
both master graphs have native limits. The replacement ntpviz include
explicitly disables that route. The three-file observer cannot attest
to includes. Preserve the unrelated Pi 3 include. Monitoring retains
w060-ntp-20261225 through reconciliation. No live change.

The [offline candidate](../../Munin/master/replacement-contacts.patch)
keeps the accepted mirror intact. Apply with zero fuzz to disposable
copies of the three Munin files. Use the reviewed Bookworm image with
network disabled, read-only inputs, private temporary storage and
[the native test](../../Munin/tests/test_replacement_limits.py).
The test imports the existing limits harness and compares four module
hashes before running as Munin. The first command check counted
commented examples. The corrected check allows only the active gate
and substitutes a local capture sink.

The native engine emitted 20 CRITICAL and 20 OK messages with expected
subjects and addresses. Generic df stayed silent. The helper rejected
four wrong host or graph pairs. No SMTP, production publication or
replay. This tests selection, not gate execution. The current marker
does not bind the ntpviz include. Before proposing live work, bind the
effective include set in the publication, gate and observer, check
the unrelated Pi 3 entry and qualify rollback with the prior identities.
Return problem and recovery receipt evidence separately to W-039.

The installed .50 ntpviz include matched the maintained example.
Both includes were single-link root-owned files. Both NTP master
updates completed at 11:15. Six existing contact tests passed.
Workspace verification recognized 25 of 32 paths. Direct checks covered
the candidate patch, Ansible, systemd units and collector configuration.

## W-047 offline return

December 25. A narrower candidate passed. The existing .50 ntpviz
include selects all ten additional origins. The main publication and
unrelated Pi 3 include remain byte-identical. Both standalone readers
now check the complete directory against reviewed content and metadata.
The full limits run included Pi 3 and passed all 40 messages.

The image lacks patch. Render on the workstation. Overlay copy-up
gave the packaged file inconsistent inode numbers despite two links.
Creating both links in the disposable upper layer resolved that test
setup failure. Native checks as Munin then passed with the original
identity requirements. The publisher survived a partial write failure,
restored all prior bytes and the original marker, preserved the proof
links and refused replay. The gate and observer rejected changes to
either include and an added file. Recovery refused foreign inputs.

Monitoring retains the reviewed W-047 manifest, previous marker, source
identities and test logs in w060-ntp-20261225 through live acceptance
and recovery reconciliation. The installed baseline matched at review.
Both NTP workers and the observer completed at 11:25 CST. The existing
wildcard 8025 listener remains with Notification W-034. No live
publication, controlled send or downstream acceptance. Return this
[proposal](PLAN.md#bounded-master-activation) to W-039.

The focused workspace check covered 11 of 13 paths without parse or
import errors. Both named native tests passed. The rendering and native
runs exercised the omitted patch and include template. The Munin
scaffold, Markdown, link, whitespace and secret checks passed.

## W-047 master activation

Aaron approved one attended activation with conditional restoration.
On December 25 at 11:30:40 CST the master published the five reviewed
inputs and rebound the marker after limits had completed at 11:30:22.
The native parser resolved eight node contacts per server and four
master contacts. All five readback digests matched the reviewed files.
The main configuration retained its original two-link identity.

At 11:35 the raw datafile alone showed no contacts. It stores graph
data separately. Reading the base configuration and merging the
datafile and limits as the installed limits engine does confirmed
all twenty effective routes. The independent observer reached Kuma.
The scheduled workers and limits completed without a new submission.
The workstation rebuilt every sealed file byte for byte.

At 11:40 CST all four workers and the limits run completed again.
Both cycles showed 22 healthy fields on each server and 15 across the
four master graphs. Monitor 29 recorded both scheduled pushes. Both
Kuma NTP monitors remained up. Generic defaults stayed disabled and
the Pi 3 had no NTP contacts. No suppression record appeared. The
submission timestamp remained at the prior 10:35 event. No rollback,
restart, forced fault or controlled send. Genuine downstream delivery
for the new routes remains unverified.

The release and rollback files, single-use record, readback, native
limits and observer evidence are retained by Monitoring under the
private w060-ntp-20261225 reference through W-039 acceptance and
recovery review. The verified master staging copies were removed.
Keep the master claim. The accepted source is the rendered replacement
profile described in [the lifecycle guide](../../Munin/master/configuration-lifecycle.md#replacement-route-qualification).
No second mutable copy of the rendered readers is needed.

Activation closeout checked 14 of 17 workspace paths without parse or
import errors. Both named offline suites passed. The exact rebuild
exercised the omitted patch and template. YAML lint covered the omitted
initial observer play. The scaffold, working-tree secrets scan, links,
Markdown, whitespace and ten portfolio views passed.

## W-047 delivery acceptance

December 25. Aaron confirmed both .50 ntp_health test messages on
Pushover, Discord and email. [W-039 receipts](../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#w-039-confirmed-delivery)
complete AC-003 alongside the native selection and live checks. No real
fault was induced. Both single-use operations are consumed. Keep the
[replacement sender](../../Munin/scripts/replacement_delivery.py) with
the activation evidence. Never use the October .51 approval for .50.
