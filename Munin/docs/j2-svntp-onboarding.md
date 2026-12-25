# j2-svntp Munin onboarding candidate

The December 3 node inventory found 29 generic plugins and an active node. The master had one NTP server stanza, j2-svntp1 at .51. This candidate adds the four NTP readers to the replacement's generic set and gives .50 one updater identity. P4-W-025 remains open until genuine scheduled updates and graphs pass.

| Node reader | Replacement input and access |
| --- | --- |
| ntp_health | Run as munin:munin. Query the local ntpd with /usr/local/bin/ntpq. Receiver pairing identified serial TOFF on /dev/serial0 as NTP0 and PPS on /dev/pps0 as NTP2. Postboot selected 127.127.28.2 (SHM(2)); the existing health reader recognizes that local PPS association. Check selected-source health, reach, leap, stratum and native offset/jitter predicates. |
| ntp_statistics | Run as root:root. Read metadata for loopstats, peerstats, clockstats and protostats under /var/log/ntpstats, counting each inode once across active/dated aliases. Mixed ntp/root ownership occurred on .50. |
| ntp_storage | Run as munin:munin. Read available bytes and free inodes on / and /var/log/ntpstats. Both were on the replacement root filesystem at admission. |
| ntp_jobs | Run as root:root. Read /var/lib/ntpstats-retention/last-success.json and /var/lib/needrestart-reporting/last-success.json independently. Missing evidence produces zero and an unknown age. Accept each job only after its own genuine scheduler correlation. |

Use the [owner readers](../node/plugins/ntp) and [plugin privilege configuration](../node/plugin-conf.d/ntp.conf). Preserve the current generic set; bind current configuration and exact plugin file/link identities before publication. Verify all 33 plugins from the master after seed and a separate warm fetch.

## Master changes

Append the [replacement stanza](../master/configs/j2-svntp.conf.example) to the exact admitted master configuration. Do not deploy the example or repository mirror wholesale. Preserve legacy identities, .51 RRDs, peer plugin bytes, existing master section and contacts. The later full December 3 master capture verified the exact post-ntpviz baseline and empty include directory. Follow the [master configuration lifecycle](../master/configuration-lifecycle.md) before sealing.

Publish the [transport plugin](../master/plugins/ntp_transport_j2) as a separate root-owned executable under the activation name **ntp_transport_j2_svntp**, with [its own plugin configuration](../master/configs/ntp-transport-j2-svntp.plugin-conf.example). Its two full Munin protocol checks bind 10.1.3.83 → 10.1.0.50 and fd36:5aa8:6971:1::83 → fd36:5aa8:6971:1::50 on TCP/4949. Both verify the replacement greeting, list, config and fetch frames. The master owns this transport graph; exclude it from contact activation during onboarding (explicit ntp_transport_j2_svntp.contacts none in the existing J1-SVMF section). Keep that initial exclusion until the [W-047 replacement stage](../master/configuration-lifecycle.md#replacement-route-qualification). The active profile adds ten .50 routes through the include.

Verify successive five-minute updates advance replacement RRDs, private HTML/PNG carries the correct host labels, both transport fields pass and peer updates continue. Keep the same canonical updater for both-family coverage. Bind restoration to the exact previous master file and only the new plugin/link/configuration. Preserve any newly created history for disposition. The host-specific master deployment wrapper and historical .51 receipts cannot be executed for .50.

## Incremental file publication

Use the [role-specific publisher](../scripts/publish_incremental.py) with the reviewed manifest and its digest. Run `prepare` for each role while both baselines still match. Node `publish` precedes the master’s seed and warm reader checks. Master `publish` enables the transport plugin; master `register` publishes the updater config after the transport check. Run `recover` in reverse role order after a partial or failed change. It checks the publication intent, file identity and contents before withdrawing owned changes. Bootstrap installs and service restarts are separate from these file operations. Retain each role’s private state until its recovery obligation is discharged.

On a master with active alerts, registration and config recovery take the existing contact lock and require withdrawal of the enable marker. Bind withdrawal, re-enablement and rollback in the same review. After registration obtain the candidate digest and device/inode from `contact-binding`, then validate the installed gate as the Munin account before accepting contact service. A successful poll or graph render covers collection only. The [contact owner procedure](ntp-contact-reviews.md#contact-integrity-after-incremental-master-registration) describes the validated two-link configuration and marker restoration.

For new incremental reviews, receive each archive with the owner’s [staging entrypoint](../scripts/stage_incremental.py) before extraction. Bind its source digest, the exact archive digest and byte count, and the absolute stage under /var/lib. Invoke the verified Python source with arguments `fresh STAGE SHA256 BYTES` for a new stage or `reuse-empty STAGE SHA256 BYTES` when the review explicitly admits the existing directory pair. Supply only archive bytes on standard input. The bootstrap source must be available independently of the archive it receives. On failure preserve partial staging for inspection. Successful readback precedes the existing extraction, member verification and publisher steps.
