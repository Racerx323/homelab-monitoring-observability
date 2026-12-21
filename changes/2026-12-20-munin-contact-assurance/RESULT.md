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
