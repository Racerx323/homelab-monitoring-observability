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
