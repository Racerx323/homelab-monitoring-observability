# Munin fleet component

This directory owns Munin configuration for the fleet. Application repositories
may specify desired measurements and host requirements, but must not keep a
second deployable copy of a Munin plugin, plugin setting, or master entry.

## Layout and selection

- `node/plugins/<app>/`: custom plugin source. Source is not enabled by its
  presence in this directory.
- `node/plugin-conf.d/`: plugin user, group, and environment settings.
- `node/profiles/`: explicit plugin selections and their settings. A profile is
  a definition, not a host assignment.
- `master/`: master-side registration and accepted native configuration;
  acceptance remains specific to the reviewed hosts and operations.
- `tests/`: repository-only checks for profile completeness and plugin output.

Host inventory selects a profile explicitly; this component defines what that
profile installs. Do not infer selection from a hostname or copy every plugin
onto every node. The Caddy profile is a deferred candidate. There is no
accepted base profile. `scripts/render_fleet_node.py` now renders the selected NTP
profile in foundation-only (29 generic readers) or integrated (33 readers) form.
The existing `scripts/install_ntp_node.py` also supports an explicit
`ntp-foundation` profile for fresh pre-NTP installation. It protects bootstrap
time service, selects the canonical generic readers and retains guarded startup
and failure containment. Isolated native installation/containment checks pass;
this is not an accepted host assignment or proof of target plugin fitness.
The node installer waits for `dpkg` without a kill deadline and writes its stdout
and stderr to private operation files from launch. Diagnostics retain their
120-second bound. A controller interruption leaves package outcome uncertain;
recovery refuses service or policy changes until that outcome is reconciled.
Reserve time before starting package work; never replay it to obtain a receipt.
`scripts/prepare_fleet_install.py` binds the authenticated local package manifest,
explicit host/listener/poller inputs and current bootstrap state, then invokes
the same preflight as apply. APT provenance must be established before calling
it; the helper does not download or independently authenticate packages. The manifest
may use archive basenames or absolute paths directly inside the declared package
cache. After verifying the original manifest digest, preparation normalizes those
paths to basenames for the installation spec. Other directories, traversal,
noncanonical paths and duplicate filenames are rejected; package versions,
architectures and hashes must still match the actual archives exactly. The j2-svntp1 runtime and bounded expanded master
collection are accepted; delivery remains open. Inventory now selects `ntp`
for `j2-svntp1`; that desired assignment does not deploy it. The
[NTP candidate](node/profiles/ntp/README.md) now has an explicit metric/privilege
selection and locally qualified installer payload. No hosts are selected here.

For first installations and updates, present the node or master stage,
its archive identity, peer requirements and recovery limits together.
Bind the operator reply to the exact reviewed archive. Supply its digest
from the retained review when invoking the frozen runner. Stop on drift,
expiry or consumption. Do not ask for an extra checksum confirmation.
Node acceptance does not authorize contact activation or test delivery.

When a deployment workflow is approved, it should install custom plugin source
as executable files under `/usr/local/munin/lib/plugins`, link only the selected
names into `/etc/munin/plugins`, install the selected settings into
`/etc/munin/plugin-conf.d`, and register approved nodes in the master's
`/etc/munin/munin.conf`. Package-provided plugins remain package-owned. Record
exact host/profile selection and installed-file readback in inventory and
operation evidence; do not treat this candidate layout as an installer.

Before activating a profile, review `munin-node-configure --suggest`, test each
selected plugin with `munin-run <name> config` and `munin-run <name>`, confirm
the node's master allowlist and TCP 4949 reachability, then confirm the approved
master polls the node. Verify privilege and file access for each plugin. Caddy
specifically needs an on-host metrics endpoint and certificate read access;
these have not been live-validated for Munin. Install and rollback one node at a
time, with master registration only after node validation.

The [NTP dependency/profile review](docs/ntp-monitoring-review.md) carries the
OBS-02/OBS-07 prerequisites. The candidate selection and installer controls have
local qualification and an inventory assignment; the approved node bundle, master setup,
job-success producers and target polling/alerts remain separate gates.

The operator requires j2-svntp1 to match every applicable generic system statistic
from j2-svpi4mf alongside its NTP readers. The
[expanded-profile requirements](docs/ntp-generic-statistics.md) cover reference
comparison, target capability mapping and coordinated expected-set deployment.
The expanded selection is now deployed through the approved coordinated stages;
the later expanded observation accepted scheduled collection and all selected
dual-stack graph families; producer and alert gates remain separate.
The [coordinated expansion draft](docs/ntp-generic-deployment.md) defines the
isolated native qualification and ordered master/node/restoration stages.
Native v2 qualification now passes all 33 proposed instances, including both NFS
readers; concurrent full workloads took at most 15.50 seconds within 25 seconds.
Expanded settings and exact-set transport candidates are prepared. Guarded update
and recovery pass nine native cases. All three approved v2 stages committed and
reconciled the canonical mirrors. The node now selects 29 generic plugins plus
four NTP readers; final master transport requires all 33. Both source-bound warm
protocol families and existing HTTPS passed. The subsequent observation accepted
three expanded scheduled cycles, 280 fresh RRDs and all 120 verified HTTPS checks.
The separate October 22 [follow-ups](docs/ntp-source-attribution.md) accepted
genuine producer records and canonical IPv4 socket/worker source attribution.
The October 22 master follow-up also accepted fresh maintenance evidence/age
values. Native [limits/contact qualification](docs/ntp-limits-qualification.md)
found precision and graph-scope defects; the repository correction now passes
28 native cases. The guarded reader correction committed and reconciled October
22 at 11:35:57 CDT. Separate master acceptance passed at 11:54:45: three genuine
post-commit cycles, twelve fresh health/timing RRDs and ten verified dual-stack
HTTPS resources including both day graphs. Contact activation v3 later committed
and reconciled after twelve verified HTTPS checks, enabling only the reviewed
nine NTP/transport graph origins. Its proof-preserving successor passes sixteen
native contact cases and 28 limits cases against all seven pinned module hashes.

Both exact controlled test messages have Aaron's downstream confirmations.
The problem send recorded SMTP 450 despite arrival; recovery submission/status
passed after the bound problem confirmation. Automatic transport CRITICAL for
`mail` and subsequent transport OK notifications also arrived and are explicitly
operator-confirmed. The approved read-only follow-up accepted native mail sample
1, limits state ok, three genuine scheduled cycles and protected committed-input
continuity at 15:07:04 CDT. Supplied Apprise logs locate the partial-delivery
failure at a Pushover connection error; its underlying cause and long-term
reliability remain unproven. Status timestamps do not identify exact writers. The
[contact procedure](docs/ntp-contact-reviews.md) distinguishes these outcomes;
all three execution receipts are consumed and must not be replayed.

The [expanded observations](docs/ntp-expanded-observation.md) executed and accepted
all selected graph families and three genuine post-expansion cycles. Later
October 22 follow-ups accepted both real maintenance records before separate contact activation.

Run `bash Munin/tests/validate-scaffold.sh` for local repository validation.

Separate reviews cover [node installation](docs/ntp-node-installation-review.md)
and [master/dashboard acceptance](docs/ntp-master-acceptance-review.md).
The network/DNS owners accepted static master IPv4/ULA and both names October 21.
Sampled native Apache HTTPS also passed both literals. Node listeners and
independent TCP, expanded scheduled collection and fresh graphs are accepted;
canonical TCP source attribution and delivered alerts remain separate gates.
The [reconciled handoff](docs/ntp-monitoring-review.md#separate-stage-handoff) names
the sealed node/producer stages and [resolved master design](master/ntp-design.md).
Native master parser/activation/recovery qualification and commissioning are
accepted. Genuine producer records, native limits/transitions and downstream
delivery remain open.

The approved producer installation passed October 21. Following initial node
containment, the separately approved classifier correction/start passed at
13:04:08 CDT: all nine plugin paths, literal listeners, independent IPv4/IPv6 TCP
and NTP continuity. Munin-node is enabled/running; consumed stages cannot replay.
Later commissioning and expanded observations accepted master activation,
scheduled collection and fresh graphs. Genuine producer records, canonical
source attribution and delivered alerts remain open.
