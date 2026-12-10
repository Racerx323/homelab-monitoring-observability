# J2-svpi3bmf Munin onboarding

Use the requested node and master stages to collect Debian system metrics over
IPv4. Preserve Uptime Kuma and existing fleet registrations and alert routing.

- AC-001. Install the Debian node and core plugins with required dependencies.
  Bind to the node's LAN address and permit the master's source address.
  Verify node identity, selected system readers and active Kuma service.
- AC-002. Add one registration after a successful master-side protocol check.
  Pin the live master configuration against the repository mirror. Verify
  installed bytes and scheduled RRD samples before updating the mirror.
- Recovery. Stop the node on unsafe configuration. Restore the prior master
  configuration if registration disrupts collection. Preserve package logs
  and existing time series.
