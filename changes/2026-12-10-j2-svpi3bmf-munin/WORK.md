# Work ledger

Status: accepted after scheduled collection. Authority: operator requested conditional
installation, configuration, and master onboarding on December 10.

- W-001 (AC-001, In progress). Verified node identity over pinned SSH.
  Package, configuration directory and listener absent. Kuma active.
  Minimal APT simulation selects 15 new packages and zero upgrades/removals.
  Complete node and remote protocol readback.
- W-002 (AC-002, Open). Master source route uses 10.1.3.83. No matching
  registration found. Live baseline matches the repository mirror at
  a3c83d112584ea71a2cbf7ee4b51a5f40bd2458a811e1d8ad164f11efdb882f1.
  Confirm native scheduler data and mirror agreement after registration.

- W-001. Installed the minimal Debian package set. Bound TCP/4949 to the LAN
  address and added the master /32. First probe returned the FQDN. Setting
  host_name to the inventory name fixed it. The master read 31 advertised
  plugins and validated config and numeric fetch for load, CPU, memory,
  uptime and filesystem usage. Kuma stayed active.
- W-003 (AC-002, Resolved). Initial registration replaced the contact-pinned
  main file. Restored its original inode, two-link proof and baseline digest
  under the contact lock. The installed gate passed enabled() as munin with
  the original marker. Registration now uses the existing munin-conf.d
  include directory. No limits cycle occurred between replacement and repair.
- W-002. Installed include SHA-256
  8ed7433ce6797676c342ebcf29f43380cd8237258e8a658c78389e95530edec9.
  Resolved after the 11:10 CST scheduled poll on December 10. Worker exit 0.
  The master created 243 RRD files. Five sampled metrics had numeric values.
- W-001 (Resolved). All 33 package-enabled reader links returned status 0
  for config and fetch. Diskstats emitted no values on its first local read.
  The master worker completed the scheduled poll in 7.42 seconds.
