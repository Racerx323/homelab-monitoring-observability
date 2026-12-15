# Netdata work ledger

[W-039 Parent activation accepted](#w-039-activation-outcome).
J1-SVMF is active, enabled and online. Approval consumed.
[Paired Caddy deployment accepted](#paired-caddy-deployment). Authenticated VIP access and live charts passed over both families.
[IPv6 logout verification](#browser-acceptance-before-dns) passed on repeat.
[DNS publication accepted](#dns-publication-outcome). Ordinary HTTPS passed
over both families. [Cloud sign-in and live charts](#ordinary-dns-browser-acceptance) passed. [Trixie projection and workload review](#trixie-closure-and-workload-history) complete. [Munin coverage](#matched-munin-history) reviewed. [Native comparison passed](#pilot-native-comparison-outcome). [W-043 observation](#paired-baseline-observation) started. Final review pending.

[Transition](PLAN.md) · [Architecture](../../netdata/docs/NETDATA_DEPLOYMENT_PLAN.md) · [Operator guide](../../netdata/docs/OPERATIONS.md).
This ledger owns findings for monitoring, server configuration and homelab docs. RESULT.md belongs to closeout.

| ID | State | Criterion and closure condition |
| --- | --- | --- |
| W-001 | Resolved | AC-001. Initialize the empty component, update ownership, model and both guides. |
| W-002 | In progress | AC-002. Keep NTP commissioning scoped. Test opt-in roots on existing and fresh paths. Nautobot repeat import compares original component metadata. Preserve that projection until deployment reconciliation. |
| W-003 | Open | AC-002, AC-003. Verify signed Bookworm and Trixie ARM64 package closure, updater and first-start controls and native configuration with the selected builds. |
| W-004 | Open | AC-003–007. Inspect svmf addresses, ports, certificate issuer, allowed sources, service baselines and storage under separate authority. Prove browser access through Caddy, backend isolation and recovery. |
| W-005 | Open | AC-008–010. Confirm paid Space, Room, permissions and claim privately. Review Nautobot collector access with its owner. Prove restricted journal queries, metrics, health and ML. |
| W-006 | Open | AC-011–013. Agree limits from measured baseline and complete the 24-hour pilot, reconnect and recovery checks. |
| W-007 | Open | AC-014. Enroll remaining eligible hosts sequentially and reconcile accepted component metadata with the inventory owner. |
| W-008 | Open | AC-015. Reconcile evidence, limitations and criteria before writing RESULT.md. |
| W-009 | Resolved | AC-002. Sandbox DNS failed. Public Bookworm InRelease carried one good documented signature and another unknown signer ending 5F56346. gpgv exited 2. Establish current upstream key policy and verify both suites before installation. |
| W-010 | Resolved | AC-002, AC-009. Signed indexes show the journal collector is separately packaged. Select and verify it explicitly alongside the Agent and Go plugin. |
| W-011 | Resolved | AC-001. One full worktree scan flagged 18 results. Locate paths without exposing values and check the actual delta separately. |

## Local evidence, 2026-12-14

- W-001. The three working trees contain the component, transition record,
  seven profile selections and the planned Cloud, Parent and pilot model.
  LikeC4 validated both edited sources and all 16 project files with no warnings.
- W-002. Six foundation tests passed. The localhost-only Ansible play resolved
  the three pinned roots and rejected a wrong hostname without mutation.
  Four renderer tests cover current inventory, empty and populated Parent
  configuration, Child isolation, malformed inputs and private output.
  Ansible syntax qualification covers installation and configuration.
  Actual native APT, systemd and configuration behavior still require testing.
- W-009. Raw gpgv exit 2 remains recorded. Isolated APT with only the
  documented signing key accepted both stable indexes with error-on-any
  enabled. No extra key or trust exception was added. The second signature
  remains unidentified. Revalidate before live use and stop on APT failure.
- W-010. Both ARM64 indexes offered 2.13.0. The [candidate manifest](../../netdata/manifests/packages.yaml)
  records the Agent, journal and Go package hashes by suite. Foundation
  explicitly selects and verifies all three. This does not resolve the
  host-specific dependency delta or prove native plugin functionality.
- W-011. All 18 full server-tree Gitleaks findings were confined to the
  ignored .vexp/manifest.json. No values copied. The 13 server change files
  scanned clean. Monitoring and docs full worktrees and changed files also
  scanned clean. Leave generated index data outside publication.
- The workspace vexp verification helper reported no Git repository at the
  multi-repository parent. Use per-repository lint, diff and test results.
  No production inventory was contacted. No receipt, result or approval exists.

## W-003 public repository recheck, 2026-12-14

The first local comparison looked for InRelease above the APT lists directory.
The corrected comparison used fresh isolated APT state and the documented
key. Both stable ARM64 suites selected 2.13.0 for all three roots. All six
index SHA-256 values matched the [manifest](../../netdata/manifests/packages.yaml)
at SHA-256 `5d60ca8b679d01176ebbf2879718c98785590d0c48b789802b1db9d929768e27`.

Both signed indexes were dated 2026-11-19 15:18:10 UTC with no Valid-Until
field. This establishes what the endpoint served, without proving freshness
beyond that timestamp. Revalidate before installation.

| Suite | InRelease SHA-256 |
| --- | --- |
| Bookworm | `f2075531ddc5e3ef8ae4441e3092f78d6cfce8ea938d0ea4712b4c1546baf8fb` |
| Trixie | `46e801802e8cdc2381bc77be507cd8ba985be50ed249023cd52bc8bf117a87e0` |

No current svmf package snapshot was established locally. W-003 and W-004
remain open pending explicit read-only host authority. No host connection,
package download, Cloud enrollment or publication occurred.

## Read-only svmf baseline, 2026-12-14

The operator authorized SSH inspection of packages, APT policy, networking,
listeners, certificates, storage, resources and service health only.
Approval reference 9b45df8d-32dd-4ecc-95a7-9c514c3ace0b.
No host changes, enrollment, notification or publication are authorized.

- W-012 (Resolved, AC-002). The host's Debian candidate is 1.37.1-2. Verify
  dependency selection against signed 2.13.0 roots and observed installed state.
- W-013 (Resolved, AC-004). OpenSSL could not read the default Webmin PEM as a
  certificate. Identify the active serving certificate and assess whether
  trusted Netdata issuance is still required. Preserve unrelated private keys.

### Inspection results

Both SSH reads returned zero with the known ED25519 alias and J1-SVMF
hostname. The boot ID matched across the inspection. Private evidence lives
under the workspace evidence root in
`homelab-monitoring-observability/netdata-svmf-20261214.HP4SEf8t`.
The root and policy subdirectory hash lists verified the inspection inputs,
separate outputs and exit statuses. The first observation was at 13:59:32 CST.

- W-003. Debian 12 Bookworm ARM64, 894 installed packages and 16 residual
  configuration records. No Netdata package, unit, hold or existing Netdata
  directory was observed at the checked locations. APT recommends are on.
- W-004. eth0 had the intended IPv4 and ULA and a second SLAAC ULA. Neither
  Netdata TCP port had a listener. Apache, Munin node, Apprise API and
  Mailrise were active. No failed service units were listed. This verifies
  process state only. No application requests or notification tests ran.
- Root NVMe had 1,855,745,245,184 bytes available. Memory available was
  15,487 MiB, swap use zero. Two one-second intervals showed 99–100%
  CPU idle. These snapshots do not establish production capacity.
- W-013. Webmin config points to miniserv.cert. The configured Apache and
  Webmin certificates matched svmf.local.theama.co and showed Sectigo
  Public Server Authentication CA DV R36 with expiry 2027-01-19 23:59:59 UTC.
  The earlier PEM parse failure concerned the wrong file. No private keys
  were retrieved. W-004 initially assumed independent key provisioning. See the superseding
  wildcard decision below. Remaining checks include
  renewal ownership, approved administrator addresses and browser validation.

### W-012 dependency comparison

A fresh isolated APT read reproduced the Bookworm InRelease digest above
and the three 2.13.0 ARM64 manifest hashes. The Netdata-only simulation
could not resolve Debian dependencies. With 39 cached host candidate
stanzas added, offline simulation still failed because no archives were
staged. A resolution-only simulation with the observed package state and
recommendations enabled returned zero. It projected 22 additions, no upgrades
or removals. Keep the offline verification requirement for actual installation.

- 17 Netdata packages at 2.13.0 include the three roots, user, dashboard
  and plugins for apps, chartsd, debugfs, DEM, network viewer, nfacct,
  OTEL, perf, pythond, scripts, slabinfo and systemd units.
- Debian additions are libbson-1.0-0 and libmongoc-1.0-0 at 1.23.1-1+deb12u3,
  libmongocrypt0 at 1.7.2-1, libnetfilter-acct1 at 1.0.3-3 and libsnappy1v5
  at 1.1.9-3. The optional eBPF lookup initially returned no ARM64 result
  and its parser failed after simulation. The index listed only amd64 for it.
- Discard the mixed-architecture estimate in projected-roots.yaml. Matching
  name, version and architecture and validating the three root hashes gave
  174,915,098 archive bytes and 605,986 KiB installed before database growth.
  Corrected private projection-arm64.yaml SHA-256 is
  `de716644bde6eb9ee4e053d3f302a73a05979e6028917db014e808689c395119`.
- W-003 remains open. The local projection uses selected cached Debian
  metadata, not a full native signed dependency review. Verify all archives,
  actual host simulation, updater policy, first-start containment and
  effective configuration before deployment. No packages were downloaded.

## Local archive and TLS review

- W-014 (Resolved, AC-002). Match every projected package to authenticated
  ARM64 or architecture-independent metadata and inspect downloaded bytes
  and startup scripts without executing them.
- W-015 (In progress, AC-004). Qualify key, chain and hostname checks locally.
  Compare native access with Caddy. A route change requires an operator decision.
- W-016 (In progress, AC-002). The Netdata postinst calls unmask and
  restart. Verify the actual Debian helper ownership marker, persistent
  masks and exact package-start policy before allowing APT to run.

### Qualification results, 2026-12-14

- W-014. Under the private baseline directory, archives/ contains the
  22 verified DEBs and simulation output. Authenticated Bookworm main with
  the Debian 12 archive key and Netdata stable with the manifest signer.
  Debian InRelease SHA-256 was
  `77737fa4b34f2693e982cc9ee35736816c35a7778fc2d326cc1bbf5b301fe1aa`.
  Netdata InRelease matched the previous digest. Every projected size,
  SHA-256, package name, architecture and version matched. APT simulation
  against the imported status and staged cache selected exactly those 22
  additions, with zero upgrades or removals. Omitting netdata-user in
  disposable storage caused exit 100. No package was installed or executed.
  Simulation SHA-256 was
  `0d0fad3dbf52c450202c2c355d71453581246e386fdcb1ff310262b321fb405a`.
  Retain the private cache for candidate review. Retire it on supersession
  or terminal disposition after preserving required receipts. Revalidate
  on target with the other configured origins before accepting a delta.
- W-016. The inspected Debian init-system-helpers 1.65.2+deb12u1 requires
  its own state marker to undo a mask. The restart wrapper honors policy
  exit 101. Netdata ships a daily updater timer. The reusable guard now
  checks persistent masks, effective inactivity, absent ownership marker
  and exact foundation denial before APT and configuration. Local Ansible
  stat checks passed with a valid fixture and rejected a wrong policy,
  missing timer mask and helper-owned mask. Native systemd behavior is open.
  Check actual group additions, setuid helpers and collector capabilities
  against the host before authorizing installation. In particular the journal
  collector requests DAC read access and the Go collector network privileges.
- W-015. Disposable controller tests accepted the intended Parent name
  and rejected another hostname, untrusted issuer and mismatched private key.
  No operational certificate was requested. Existing server certificate
  metadata does not establish access to a suitable key or renewal process.
  The initial review left the native browser route in place pending the
  operator decision recorded below. Certificate provisioning remains open.

## Caddy browser access decision, 2026-12-14

The operator selected the existing Caddy pair for the single Parent dashboard
to keep browser trust and client restrictions consistent with other services.
This supersedes workstation access to port 19998. The decision covers design
and planning only. No route, DNS record or firewall change has been deployed.

- W-017 (Open, AC-004, AC-005). Follow [Caddy onboarding](../../../homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md).
  Check frontend SAN coverage, both proxy source addresses, verified upstream
  TLS, approved client networks and health probe behavior. Close after both
  proxies serve the same approved release, existing routes pass and ordinary
  clients cannot reach the backend. Coordinate trust and renewal with W-015.
- W-018 (Resolved, AC-004). Use the [DNS owner](../../../homelab-dns/Unbound/docs/host-record-deployment.md)
  after W-017. Verify both resolvers return the planned proxy VIPs, preserve
  the canonical PTRs and prove normal-name browser access over both families.
- W-019 (In progress, AC-005, AC-006, AC-009). Verify Cloud sign-in returns to the
  browser alias, live charts and authorized journal queries work, unauthorized
  requests fail and direct Child streaming remains independent of Caddy.
  Record recovery evidence under each owner's operation.

The design update passed Markdown checks after correcting a bare URL.
LikeC4 validated the edited model and all 16 sources. Both repository diff
checks and the monitoring worktree secret scan passed. Workspace verification
remains unavailable at the common parent. These checks cover documentation
and model consistency only.

## Parent readiness review, 2026-12-14

- W-015 (In progress). The [frontend TLS snippet](../../../homelab-server-configs/Caddy/configs/caddy/Caddyfile)
  uses the release full chain. Local release metadata and a certificate
  matching svmf do not prove coverage of netdata.local.theama.co. Read the
  selected public leaf and first served-chain certificate on each proxy.
  Verify names, validity, issuer, fingerprint agreement, chain trust and
  expiry-check history. If coverage fails, follow the [certificate owner](../../../homelab-server-configs/Caddy/docs/OPERATIONS.md#certificates)
  before route activation. Never overwrite the current release.
- W-015. The initial review preferred a dedicated key pending operator
  direction. The wildcard decision below supersedes that proposal.
- W-017. The proposed fragment name is 20-netdata.caddy. Use one backend
  at 10.1.3.83:19998 with TLS SNI svmf.local.theama.co and a verified trust
  chain. Dual-stack frontend access does not require two backend paths.
  The node management addresses 10.1.0.53 and 10.1.0.54 are candidates
  only. Measure the selected source to 10.1.3.83 from each node. Prior
  routes for Nautobot's IPv6 destination cannot establish these sources.
  Use the measured addresses in the Parent ACL only after review.
- W-017, W-019. The [onboarding contract](../../../homelab-server-configs/Caddy/docs/APPLICATION_ONBOARDING.md#approval-inventory)
  requires exact client networks, Host handling, measured health response,
  authentication failure and retry, transport and recovery. Keep the accepted
  config tree and release manifest unchanged. Resolve probe parameters from
  the claimed Agent's actual behavior. No assumed HTTP 200, credentials in
  probes or replay of login requests. The lifecycle manifest already contains
  Nautobot despite the shorter example inventory in the onboarding guide.
  Preserve it when constructing a future candidate.
- W-016. Rechecked the baseline and policy capture hashes, all 22 archive
  sizes and hashes, simulation and Debian helper against retained evidence.
  The packaged updater service sets RefuseManualStop=yes. Do not attempt
  to stop a running update. Hold until it completes and reconcile package
  state before admission. The timer is daily. Check the timer, service,
  masks, marker, package-start denial path, cron and competing package jobs
  afresh. The prior baseline predates any mask or guard installation.
  Actual mask enforcement and first start remain untested.

## Read-only readiness inspection, 2026-12-14

Approval b66de136-1e79-48d4-b7fd-6ca5e47e766b was consumed for pihole0,
pihole00 and svmf. Each SSH inspection verified its known ED25519 identity,
hostname and boot continuity and exited zero. Evidence hashes verified in
the private monitoring evidence directory `netdata-readiness-20261214.71xRxRX7`.
No private keys, credentials or configuration payloads were retrieved.

- W-015. Both proxies selected the same release. The selected leaf and first
  full-chain certificate on both nodes matched the configured Apache and
  Webmin certificates on svmf by SHA-256. Sectigo's wildcard covers both
  netdata.local.theama.co and svmf.local.theama.co through January 19, 2027
  UTC. Local chain and frontend hostname verification succeeded on both
  proxies. Both expiry check services last succeeded December 14. This checks
  configured material, not a served Netdata route or automated renewal.
- W-015. The browser requires no new certificate for current coverage.
  The Parent needs one TLS identity for both upstream and streaming listeners.
  Reusing the existing wildcard would require access to its matching key.
  At inspection time the key distribution decision was pending.
- W-017. Route lookup toward 10.1.3.83 selected 10.1.0.53 on Node A and
  10.1.0.54 on Node B. Keep the IPv4 upstream proposal. The ULA lookup on
  Node A selected the floating ::56 address and Node B selected ::54.
  Do not assume permanent IPv6 sources. Recheck observed peer addresses
  during authorized connection testing before accepting the ACL.
- W-016. Netdata and updater units were absent and inactive. No listener
  occupied 19998 or 19999. No checked package policy, helper mask marker,
  Netdata cron entry, package lock or dpkg audit output was observed.
  Both daily APT services were idle with timers present. The helper version
  matched 1.65.2+deb12u1. Repeat admission checks at execution. Guard
  enforcement and actual startup remain untested.

## Wildcard certificate decision, 2026-12-14

W-015 (In progress, AC-004). The operator selected the existing Sectigo
`*.local.theama.co` certificate and matching key for the Parent through the
same provisioning and renewal process as Apache and Webmin. This supersedes
the separate-key proposal. Caddy retains its own release procedure. Children
receive only public CA trust for TLS. No additional certificate order is planned.

Confirm the protected source, deployment and renewal owner, group membership,
expiry monitoring and recovery of the prior pair. Close after verifying the
deployed chain, restricted key access and renewal on both Parent ports.
The shared key increases the scope of a compromise to other wildcard users.
This design decision grants no credential retrieval or live deployment authority.

## Wildcard handoff qualification

- W-020 (Resolved, AC-004). The operator guide verifies intermediates
  supplied separately. A missing intermediate in the actual parent.pem
  could escape that check. Require successful hostname and chain validation
  from the served file against public roots alone. Exercise replacement,
  rejection and recovery with disposable material before any real transfer.
- W-021 (Resolved, AC-004). The [Apache vhost](../../../homelab-server-configs/Apache2/configs/001-munin.theama.co-ssl.conf)
  identifies separate leaf, key and CA bundle destinations. Webmin uses
  miniserv.cert. [Caddy's Doppler source](../../../homelab-server-configs/Caddy/docs/REPRODUCIBILITY.md)
  does not establish the Apache or Webmin handoff. Confirm the existing
  release source and renewal responsibility without retrieving credentials.

W-020 local evidence. The [handoff check](../../netdata/docs/OPERATIONS.md#verify-the-wildcard-handoff)
now runs on the controller before Parent configuration transfer. Disposable
wildcard issuance, replacement and restoration passed in memory. Negative
cases rejected missing intermediates, wrong hostname, mismatched key,
stale fingerprint, unsafe key mode and private material in the Child trust
bundle. Four render tests, Ansible syntax and YAML checks passed.
Workspace vexp verification was unavailable at the common parent.
These checks establish the input contract only. No live key, host, secret
store, Netdata restart or real renewal was involved.

W-021 disposition. The operator confirmed manual Sectigo wildcard renewal
and supplies the approved files for svmf. Use the same handoff for Netdata
as for Apache and Webmin. Caddy retains its separate release process.
No actual files were provided or inspected in this decision. W-015 remains
open for key access, served-chain checks, expiry monitoring and recovery.

## Parent installation review preparation

- W-022 (Resolved, AC-002, AC-003). Bind the svmf-only review to
  current sources, projected package identities and a zero-Child render.
  Check the exact inputs locally and separate remaining live conditions.
- W-023 (Open, AC-002, AC-013). The installation tasks check three root
  hashes and the simulated delta. The caller must verify the full cache,
  own temporary controls and retain recoverable pre-change state. Close
  before live use with the reviewed caller, evidence and containment path.

W-022 disposition. [Review manifest](parent-review.yaml) SHA-256
`034b8deb1b986ed8d4f30f382c1ea6fe9a3445d867f7cb858cf306275a9359f1`. Rechecked every
listed working-tree input and all 22 retained DEBs by digest. Verified
package identities and sizes against the prior ARM64 projection. The
private temporary render through the CLI reproduced all four output hashes
with no enrolled peers. Temporary test inputs were retired automatically.
The prior offline simulation remains local evidence. This review does not
bind an operator wildcard, Cloud secret or target package simulation.
No host, Cloud or secret-store contact occurred.

W-024 (Resolved, AC-001). Gitleaks flagged the inventory-key digest.
Verified it equals SHA-256 of the public inventory name and a newline.
Used a YAML block scalar for that checksum and verified the complete parsed
manifest was unchanged. No scan exclusions added.

## W-023 local caller qualification

- W-023 (In progress). Test whether the single-host package phase admits
  exactly the reviewed offline cache before applying package controls and
  restores only its own temporary denial on success or failure. Exercise
  the real control tasks against disposable paths. Retain persistent service
  masks and require reconciliation after an uncertain package change.
- W-025 (Resolved, AC-002). The evidence directory also contains helpers.deb.
  Check a separate private cache against the exact manifest. Extra files,
  changed archives or a different simulated selection must stop APT.

### W-023 disposition

W-023 (Resolved for local qualification, AC-002 and AC-013). The
[Parent caller](../../netdata/ansible/parent-packages.yaml) imports the
[controlled window](../../netdata/ansible/package-window.yaml). Updated
the unexecuted review in place to bind the new caller, full-cache verifier,
control tasks and changed installation path. The previous W-022 digest is
historical. The current parent-review.yaml SHA-256 is
`e8c54dd5e2daaa5961ab9e88e6c950ffa1a00590d4ec61ba79ac3a8bdf91bcac`.

- W-025. The [local qualification](../../netdata/tests/qualify_parent.py)
  takes the retained archives directory as its only argument. It rechecked
  source hashes, all 22 package hashes, the retained simulation selection
  and four rendered files. Seven Ansible tasks passed with local transport
  and substituted host facts. No TLS transfer or package action ran.
- The cache rejected changed, missing, extra and symlinked archives and
  version drift. The policy test exercised the actual foundation denial
  and cleanup in a private directory with substituted ownership. Success
  and injected failure restored absence. Existing and replaced policies
  remained intact. The readback task accepted the local dpkg package and
  rejected a mismatched version. Nine tests passed across the suite and
  focused readback run. Syntax checks covered both imported phases.
- No production contact or secret use. Persistent masks, initial backups,
  admitted identity, exact native simulation, source trust and post-install
  holds remain the outer operation's responsibility. Native startup,
  package reversal, actual service recovery and W-015 remain untested.
  Cleanup on lost connectivity requires manual reconciliation. Local
  qualification does not close live acceptance criteria.

## Bounded Parent operation input review

Decision on 2026-12-14: hold live execution. The review used retained evidence
only. The W-023 manifest digest, 20 listed source inputs, four render hashes,
both SSH evidence sets and the original simulation digest matched. The cache
check accepted all 22 reviewed archives in disposable storage. None of their
package names was installed in the 894-package snapshot. This is consistent
with the local projection and establishes no current target delta.

- W-026 (Open, AC-004). The controller verifier checks the operator files.
  The target copy sets root:netdata 0640 but the caller does not establish
  who can read that group or whether existing paths redirect writes. Before
  transferring the shared key, verify group members including primary GIDs,
  effective ACLs, directory ancestry and file ownership after package setup.
  Stop on unexpected access or pre-existing unowned material. Record only
  sanitized outcomes. W-015 remains open for the actual pair, independent
  fingerprint, two served chains, expiry monitoring and renewal recovery.
- W-027 (Open, AC-002). The native simulation needs the third-party origin
  and complete cache. Earlier SSH approval is spent. Define a scoped native
  preflight using isolated signed APT state with all effective target origins,
  pins and architectures. Preserve system sources and package state. Capture
  ordered native transaction lines and before-state, then compare all names,
  versions and architectures against the manifest and repeat at admission.
  Staging target files requires explicit authority. Never substitute the
  workstation lines or approve an unreviewed delta.
- W-028 (Open, AC-013). Static inspection of the verified Netdata 2.13.0
  prerm and postrm established removal requires an inactive service and
  invokes updater handling. Purge deletes the database and cache. Normal
  removal can leave masks, overrides and the service account. Exclude purge
  from recovery. Bind a tested readable backup, prior policy, masks, APT
  selections, keyring, files, group state and exact reverse impact before
  allowing removal. Reconcile the shared key separately. A failed or partial
  install defaults to containment and manual review if rollback is unproven.
- W-029 (Open, AC-002, AC-013). The package caller assumes admitted host
  identity, staged cache, sources, persistent masks and recovery material.
  Bind these outer steps, operator window, stop conditions and private
  inputs to the eventual operation. Keep the approved scope to svmf.
  Activation and Cloud registration need explicit scope. Caddy, DNS and
  Child changes stay outside the Parent operation.

## W-026 through W-029 preparation

The reviewed ARM64 archive supplies an empty root-owned 0755 ssl directory.
Check the initial path before changing ownership, again before transfer and
after placement. Reject additional group readers, ACLs, redirected paths or
unowned material. Exercise those boundaries locally without real credentials.
For W-027 compare the exact native candidate selection to the reviewed cache.
For W-028 retain containment when reversal cannot be proven. W-029 concerns
operation preparation only. No target staging or execution is in scope.

### Review input disposition

W-026 (Resolved locally). [Access checks](../../netdata/docs/OPERATIONS.md#parent-key-access)
cover primary and supplementary membership, UID and GID aliases, ACLs,
ownership, modes, symlinks, hard links and unexpected TLS files. The
sandbox refused ACL creation with errno 22. The same test outside the
sandbox passed with an actual extended ACL on an empty disposable file.
Thirteen tests passed, including simulated removal drift and policy recovery.
Seven localhost Ansible preflight tasks passed against reviewed inputs.
Live access and key verification remain under W-015.

The revised unsealed [manifest](parent-review.yaml) has SHA-256
`9891e1d1e98379f1d3dfb6af446afa2ddf41a18fb4e1000a3efe72820cd79954`.
This supersedes the W-023 input digest. The archive set is unchanged.
The private baseline directory now contains comparison-9891e1d1e983.json,
SHA-256 `307a5de343dd13fc399c5522ae1227c86a102a738cbc9d6266fdf97eaa23f7ee`.
It binds three pinned roots, 22 expected additions and their full reverse
names. Retire with the reviewed cache after preserving required evidence.

- W-027 (Open for native evidence). The [comparison procedure](../../netdata/docs/OPERATIONS.md#native-comparison-for-the-first-parent-installation)
  and transcript checker are ready for review. The checker accepted the
  retained local simulation. It cannot establish origin trust or target
  currency. Capture native policy and status separately.
- W-028 (Open for recovery evidence). The full reverse list assumes every
  addition was absent before installation and is still the reviewed version.
  Validate those assumptions against live pre-state. Preserve readable
  protected copies or explicit absence for sources, trust, configuration,
  policy, holds, masks, overrides, accounts and service state. Simulate
  removal only after actual package reconciliation. Contain on uncertainty.
- W-029 (Open for operation binding). Proposed next scope is pi@10.1.3.83
  only, with strict SSH identity and J1-SVMF hostname, private temporary
  APT staging, policy and simulation readback, cleanup and before/after
  verification. Allow up to 1 GiB scratch and 15 minutes including cleanup.
  Stop on host or boot drift, changed inputs, resource or service regression,
  unexpected writes or insufficient cleanup time. Record any residue for
  reconciliation. No live source edits, package changes, wildcard transfer,
  service actions, Cloud, proxy, DNS or Child work. No approval consumed.

W-030 (Resolved, AC-001). The scan identified the access checker source
digest as a possible credential. Verified it against the Python file and
used a block scalar without changing the parsed manifest. Rebound the
private comparison input to the revised byte digest. No exclusion added.
Workspace verification remains unavailable at the common parent.

## Approved native comparison

Approval 1899d989-d778-496b-a7a6-a5fc0fcfc945 covers one svmf-only
comparison with at most 1 GiB temporary staging and 15 minutes including
cleanup. No installation, persistent configuration, certificate transfer,
service actions or Cloud contact. Bind the target program separately from
the unchanged installation manifest. Hold on inconsistencies and preserve
the result rather than replaying an uncertain operation.

### Native receipt, 2026-12-14

W-027 (Resolved for the inspected baseline). The comparison approval above
was consumed once. The [native program](../../netdata/native_compare.py)
ran on J1-SVMF under strict SSH host verification with the reviewed manifest
`9891e1d1e98379f1d3dfb6af446afa2ddf41a18fb4e1000a3efe72820cd79954`.
The separate comparison source SHA-256 was
`af82baebed9d32b03f08588d923a032412d6719dbee102d5b6c73d816eb084a0`.
Its stream header SHA-256 was
`05a7142065400d33ab57e39500dd657375bd65fe21c4dd505f79f3491a539cf3`.

- The controller authenticated the same signed Netdata index. The target
  checked the bound InRelease and Packages digests, used its cached host
  lists and native policy, and verified all staged archive hashes. No
  target index refresh or permanent origin change occurred. The previously
  recorded index date and freshness limitation still apply.
- All three roots were absent and selected 2.13.0. Native offline APT
  returned zero with 22 additions, zero upgrades and zero removals.
  The controller validated the 44 ordered install and configure lines
  against the review. They matched the earlier projection exactly.
- SSH returned zero with empty stderr. The operation elapsed 7.27 seconds.
  Staging input was 324,542,241 bytes plus directory and filesystem overhead,
  below the 1 GiB admission limit. The private target directory was removed.
  Boot ID and monitored file hashes matched before and after. Apache,
  Munin node, Apprise API and Mailrise remained active at readback.
- Evidence resides under native.Blx8tTQH in the private svmf baseline
  directory. The receipts.sha256 inventory verified. Native transcript
  SHA-256 `6c6d03fddda0df89d72890b3ffe1183a124d3629ffe1f26584b8156369df29d8`.
  Ordered delta.json SHA-256
  `5ddd8f59fe30561c4794bf494f856e355c9331faeb232194720d5bbedfa102b7`.
  Revalidate the signed candidates and target state at future admission.
  Reconcile any difference before proceeding. No package or recovery action
  was executed. No wildcard files or Cloud credentials were transferred.

## W-028 and W-029 transaction binding

Operator decision 6c9de7bd-cf04-4a96-ad50-e5a6670d86a8 covers local binding
to the verified native comparison. It grants no host, Cloud or key access.
Check that the retained native actions and recovery set agree with the
unchanged W-027 review. Reject drift, a nonempty baseline intersection
or a partial installation before permitting a full reverse review.

The [binding record](parent-binding.yaml) SHA-256 is
`a3e7c0927088b71e8dbe604ee16a03d9df2497359910d1d2b6be51737c2e7a30`.
It supplements the unchanged W-027 review and binds the retained stdout,
stderr, status, native transcript, ordered delta, comparison input and new
control sources. Preserve the original receipt directory and its parent
comparison file for both admission and recovery.

- W-028 (In progress, local inputs bound). All 22 recovery names,
  architectures and versions agree with the native install actions.
  [Recovery validation](../../netdata/bind_parent.py) refuses a partial
  install, mismatched versions or unrelated inventory changes. Actual
  backups, restore verification and any needed reverse simulation remain
  specific to the authorized operation. No package removal is authorized.
- W-029 (In progress, package admission bound). The
  [outer import](../../netdata/ansible/bound-parent.yaml) checks the
  independent pre-state, reads the current inventory and derives the 44
  effective actions from the verified receipt before the existing guarded
  phase. Nine localhost-only tasks passed with workstation dpkg data,
  a synthetic inventory alias and the package import excluded. Temporary
  readback removal was verified. Two binding tests passed for drift and
  recovery. No target admission or actual rollback was performed.
- Before execution require separately approved scope, verified SSH identity,
  operation-local boot continuity, protected TLS handoff, recovery copies,
  isolated source and cache preparation, persistent containment and
  post-change checks. Keep activation, Cloud, Caddy, DNS and fleet changes
  outside this local binding decision.

### W-015 protected staging and admission review

- W-015 (In progress). Created a new operator-owned directory outside the
  workspace and evidence store. The private baseline's handoff-location.json
  records the exact path, owner, review and retirement trigger. Verified
  the 0700 Parent directory, 0600 non-secret files, ownership and ACL checks.
  All four rendered files match the W-027 review. No peers, service key,
  certificate, trust bundle or token were supplied during preparation.
  Keep credentials out of receipts. Retire the protected render after verified
  installation or on supersession or withdrawal. Do not archive the key.
- Use the [manual handoff](../../netdata/docs/OPERATIONS.md#verify-the-wildcard-handoff)
  in the prepared svmf directory. Verify the operator's independent leaf
  digest, current validity, hostname, trust chain and matching key locally
  before transfer. The prior disposable rotation test passed again. No
  production TLS verification or renewal is implied.
- W-028. Reverified receipt hashes, bound source identities, 22 archive
  hashes, 44 native actions and all 22 recovery identities. Current target
  backups are outstanding. At admission preserve a fresh dpkg inventory,
  readable rollback copies or explicit absence, prior trust, holds, masks,
  account access, temporary policy and service state. Keep private key
  recovery under operator control. Contain on partial or uncertain state.
- W-029. Before execution bind a separately authorized operation, host
  identity, current boot ID, window, measured resource limits and recovery
  authority. Verify the signed index and native delta again, establish
  persistent masks and source controls, then enforce the target access
  checks before key placement. Verify monitoring and expiry after start.
  Cloud claim, proxy release, DNS and pilot work remain outside this preparation.

### W-015 local wildcard handoff result

The operator supplied the SHA-256 of the original leaf PEM file. The first
fingerprint comparison rejected that value as a DER digest. Confirmed the
exact original file hash, then independently matched the leaf DER fingerprint
to all six prior public certificate observations across both Caddy nodes,
Apache and Webmin. Use the DER value in the private handoff-public-check.json
receipt for netdata_leaf_sha256. Revalidate it on replacement.

Tightened the four supplied files from 0644 to 0600 inside the protected
directory. Preserved original public inputs alongside the render. Verified
the supplied full chain, staged the leaf and two intermediates in parent.pem
and isolated the system-trusted USERTrust root in parent-ca.pem. The local
TLS handshake passed with the matching key and svmf hostname. Render hashes
and owner-only access checks passed. No key bytes entered the receipt.
The leaf expires January 19, 2027 UTC. Recheck validity before admission.
No host contact, transfer or live acceptance occurred.

### Bounded admission and recovery review

W-029 (In progress, AC-002, AC-013). Hold the installation request.
[bound-parent](../../netdata/ansible/bound-parent.yaml) starts with an
admitted host and supplied recovery inventory. The only play found importing
it in the monitoring and server repositories is the [syntax check](../../netdata/tests/syntax.yaml),
which skips execution. The guarded phase assumes prepared APT state, cache
and masks. Its cleanup covers the temporary policy on a reachable host.
It does not capture backups, restore outer controls or verify final holds.

Before requesting live authority, bind the missing steps in the existing
Ansible workflow to one svmf play and a reviewed input manifest. Qualify
its handoff to the guarded phase and its failure cleanup locally. Verify
that failed admission leaves the host untouched, that a pre-APT failure
restores owned controls and that uncertain package state stays contained.
Use the existing tests where applicable. No target capacity or native
recovery conclusion follows from local checks.

W-028 (In progress, AC-013). The proposed recovery scope permits containment
and verified restoration of owned changes only. Actual backups, receipt
readback, host continuity, service checks and any reverse simulation require
a new operation. The [recovery procedure](../../netdata/docs/OPERATIONS.md#maintenance-and-recovery)
still applies. No removal authority is proposed.

Local recheck on December 14 matched both base commits, source hashes,
review and binding digests, 22 archives, 44 native actions, 22 reverse
identities and four rendered files. The protected TLS check passed again.
These checks used the W-027 receipts and W-015 handoff. Current signed
indexes and live state remain unobserved in this review.

Four binding and delta tests, guarded import syntax, Markdown lint and
redacted change-directory scan passed. The workspace verify_done helper
reported no Git repository and supplied no checkout verification. Ran
the checks directly in homelab-monitoring-observability. Proposed limits
are review choices. No operator window has been booked or consumed.

### W-029 execution play qualification

In progress (AC-002, AC-012, AC-013). Check whether the single-host play
reaches the bound import only after admission and whether its cleanup
distinguishes an unchanged pre-install host from an uncertain transaction.
Use the admitted boot, reviewed package inventory and owned control
identities as discriminators. Test a changed boot, failed admission,
owned cleanup and uncertain package state locally. Hold execution on
any discrepancy. Live systemd, recovery access and capacity remain untested.

Local review found that resuming automatic updates after an uncertain
package change could release an unheld install. W-029 now retains stopped
timers with the masks until the reviewed holds are verified. Reconcile
promptly by console if interrupted. A local test initially published the
same temporary input twice after the publication step moved. Corrected the
test sequence and rechecked exclusive creation and recovery.

W-029 (In progress, implementation and local qualification complete).
The [play](../../netdata/ansible/svmf.yaml) and [procedure](../../netdata/docs/OPERATIONS.md#run-the-contained-svmf-installation)
use the unchanged W-027 review and W-028 binding. Private W-027 evidence
now includes w029-proposal/proposal.json with SHA-256
`641a4a0d696a23d5aa03a1dc0bbbd223778ec3027a638a05926ef956dd5b7f66`.
It binds the plan, inventory, play, helper files and protected references.
The IP and DNS ED25519 entries agreed. The canonical path passed review
after the checker refused a relative one. The unconfirmed proposal and
an altered digest both failed before reservation. No attempt was consumed.

All 19 local tests passed. The Ansible handoff test used temporary files,
local transport, synthetic dpkg input and substituted receipt output.
The real private review independently verified archives, native receipts,
render and TLS. Local apt-config parsed isolated lists and dpkg hooks with
update and install excluded. Syntax, YAML, Markdown, whitespace and
redacted scans passed after clarifying the public signing key digest name
that triggered a generic secret match. Workspace verify_done had no Git
root or impacted tests. Checks ran directly in the monitoring repository.

W-028 and W-015 remain in progress. Require console confirmation, the
actual approved window and a new digest. Confirm the proposed local
probe endpoints with service owners. Native signing and update behavior,
timer state, boot continuity, package hooks, live file access, hold
enforcement, service health and recovery remain unproven. Scratch and
resource limits are sampled, with operator supervision between checks.
No SSH, key transfer, Cloud, publication, activation or removal occurred.

### W-029 attended installation request

Console recovery confirmed by operator (0eca321b-8bcf-4980-b8ff-f8c1a4397d8b).
Earliest attended start requested (6eced61f-15a1-4c12-81be-779b09a7d022).
Reviewed the [local probes](../../netdata/parent_host.py) against
[notification defaults](../../../homelab-notification/apprise-api/scripts/health-check.sh),
[Munin loopback](../../Munin/master/configs/munin.conf) and prior Apache
and Webmin listeners. Actual endpoint reachability is an admission check.
Stop before persistent changes on a failed baseline. No message delivery.

Private w029-proposal/operation.json passed local review. Its only changes
from the checked proposal are console confirmation and start time.
SHA-256 `12913dace469502ccc7c4c94f6568eed7c5827d28b65374fb801bd02acd5522a`.
Start December 14, 2026 from 15:35 CST to before 15:40 CST. Allow 45 minutes from
admission under the [contained limits](PLAN.md#contained-installation-window).
Requested scope is one svmf attempt including checks, guarded installation,
protected transfer, verification and bounded recovery. At preparation the operation had no authority and no reservation.

Approved by 876690b8-22d2-4193-9554-984afa3254cd. Single attempt consumed at 15:35:04 CST for the digest above. No replay.

### W-029 contained installation result

Resolved for the masked installation only. On December 14, 2026 admission
at 15:35:06 CST and completion by 15:45:57 CST were within the approved
window. Private W-027 evidence under w029-proposal retains operation.json,
attempt receipts and live/log with status zero. Log SHA-256
`4a0f1545d3b151e0ce988ca5e09010c8af64bf45a33bc2df7bf7d078628e5345`.
No unreachable, failed, rescued or ignored tasks.

- AC-002 on svmf. Signed indexes, offline simulation, cache, dpkg audit
  and complete inventory comparison passed. Netdata 2.13.0 installed
  with 21 other additions. All 17 Netdata packages held. No other package
  changes. Agent and both updater units inactive and persistently masked.
  Ports 19998 and 19999 closed. Fresh-host and fleet acceptance remain open.
- W-028. Baseline and control receipts agree across 910 prior inventory
  records. Temporary policy removed, both prior APT timers restored,
  target scratch retired. No reversal required or tested. Preserve private
  recovery receipts. Do not reuse the first-install play.
- W-015. Protected transfer, matching public key, file metadata and
  access checks passed. Verified and removed the temporary controller
  svmf render and key after success. Preserved original public inputs.
  Served TLS, monitoring, renewal and restart recovery remain open.
- AC-012. The local status and connection checks passed before installation,
  after timer restoration and after five minutes. No notification sent.
  No activation, claim, Caddy, DNS, firewall, Child or publication change.

### Parent activation preparation

- W-031 (In progress, AC-003, AC-005, AC-008, AC-012). Prepare a single
  attended claim and restart with closed ingress. Verify the existing
  installation, account, Room, roles and notification posture, remove
  bootstrap material and prove identity, history and service continuity.
  Stop and remask on a failed check. Preserve Cloud and database state.
- W-032 (In progress, AC-004, AC-006). The approved global connection
  list contains only the two IPv4 proxy sources. A workstation or local
  Parent handshake cannot qualify the installed path. Check trust, SNI,
  served leaf and actual source on both ports from both proxies without
  publishing a route. Test the probe locally against a temporary TLS
  listener and a wrong fingerprint. A mismatch must fail closed. A denied
  handshake leaves verification open. Do not broaden the ACL to pass.

W-031. Check whether the operator can stage only a Space token and
one Room UUID without shell arguments, echoed input, repository files
or overwriting an existing claim. Require the documented claim.conf
format. Reject line injection and noninteractive credential input.
No Cloud action is part of this check.

Prepared the [operation limits](PLAN.md#parent-activation-and-cloud-registration)
and [activation runbook](../../netdata/docs/OPERATIONS.md#activate-the-installed-parent).
Preserved the exact W-029 plan as approved-PLAN.md alongside the consumed
private operation and checked it against that operation's SHA-256.

- W-031. Checked the archived 2.13.0 service unit and Agent commands.
  The unit restarts on failure after 30 seconds. Monitor immediately and
  stop on failure. Verified the release claim instructions and bearer API
  exclusions. The [claim helper](../../netdata/stage_claim.py) created
  isolated 0700 directories and 0600 files with disposable values, rejected
  injected lines, invalid Room IDs and noninteractive input. No real token
  supplied. Require verified isolation even before bearer sign-in works.
- W-032. The [probe](../../netdata/probe_parent.py) passed a loopback
  TLS test with a temporary CA, a protected endpoint denial and a rejected
  fingerprint mismatch. Sandbox socket creation was denied. The same
  localhost test passed outside it. No live sockets were tested.
  Distinguish the [release ACL denial](https://github.com/netdata/netdata/blob/v2.13.0/src/web/server/web_client.c)
  from authentication. A 451 does not establish bearer enforcement.
- Markdown, whitespace and redacted scans passed. Workspace verify_done
  lacked a Git root and named no tests. No SSH, Cloud enrollment,
  credential transfer, service change, proxy release or DNS action.

### W-031 operator handoff

Verified the operator-supplied staging directory and file ownership,
0700 and 0600 modes, link and ACL checks, single Room UUID syntax,
nonempty token field, official HTTPS endpoint and certificate verification.
The baseline's private w031-handoff-location.json records only the file
reference, identity and retirement trigger. Recheck before use. No token
or Room value was recorded. No online validation or transfer occurred.
The Space, membership, delivery settings and effective ingress isolation
remain unconfirmed. Keep the Agent masked.

### W-033 bootstrap isolation

Operator confirmation 5de8befa-3af9-4e4a-8b40-ff9b3f0ff758 covers the
paid Space and Room, administrative access and disabled outbound Cloud
notifications. No Cloud call made. W-031 registration remains pending.

W-033 (In progress, AC-003, AC-005, AC-012). The W-029 listener set
permits both proxy sources before claim. An unpublished Caddy route and
inactive service cannot prove isolation after start. Qualify a temporary
loopback-only configuration against the installed digest with no firewall
change. Check that the original can be recovered byte for byte and that
a wildcard, additional listener, wrong process or configuration drift
stops progression. Require native socket and external denial evidence
in the attended operation. No prior authorization covers host access.

W-033 local qualification passed. Recreated all four public render files
against W-029 control receipts. Private w033-isolation contains the
configuration pair only. SHA-256 values for the reviewed transition are

- installed.conf (original and recovery)
  `f80424558a307d92aacf1737211f8bb3515c9a34439a768c24583a3b50fe0f3e`
- bootstrap.conf
  `835f8b763cb4ce9b21df9c5d6f971ed580fa2f7f7d3701b4c10a05a279474c6c`
- [bootstrap_parent.py](../../netdata/bootstrap_parent.py)
  `e49403cde1ac5375d12cb1803d275247ebaeece8013655e89a438f927d11249d`

Only the bind and connection and dashboard allowlists change. Streaming
has no listener. TLS, bearer protection and the empty peer set remain.
The [release listener implementation](https://github.com/netdata/netdata/blob/v2.13.0/src/web/server/web_server.c)
treats failure to set up sockets as fatal. Keep one explicit loopback
socket. The existing planned restart restores LAN bindings after claim.

Six local render and isolation tests passed, including rejection of
unexpected listeners, PID mismatch and configuration drift. A real
workstation loopback socket verified ss attribution, wrong PID rejection
and cleanup. This was not the ARM64 Agent. Only a live first start can
confirm effective bindings, proxy refusal and outbound Cloud operation.
No target connection, credential transfer or activation performed.

Markdown, whitespace and redacted scans passed. Workspace verify_done
had no Git checkout and named no tests. Used the repository checks directly.

### W-034 activation binding

In progress (AC-003–006, AC-008, AC-012). Bind one attended attempt,
the exact operator procedure and reviewed helper bytes, the three host
keys, claim reference and W-029 recovery inputs. Refuse receipt drift,
changed handoff metadata, stale authorization or a reused attempt.
Qualify a matching private review and rejection of a changed digest.
W-033 requires actual TCP refusal while isolated. After LAN release
Netdata may accept TCP and close before TLS for a disallowed source.
Distinguish these outcomes from a timeout, missing route or certificate
error before using workstation evidence.

W-034 local binding resolved. The [attended procedure](../../netdata/docs/OPERATIONS.md#bind-one-attended-activation)
and private w034-1612/activation.json under the W-029 evidence root
are proposed for December 14, 2026. Start from 16:12 CST to before
16:17 CST. Allow 45 minutes from reservation with the final 15 for recovery.
SHA-256 `2eee12c04ba71b4a4d3958968ab64897f6f8518978d1612ed1e4f349516e5b22`.
One claim, one planned restart and conditional enablement on svmf only.
Read-only isolation and TLS probes on pihole0 and pihole00. No publication
or changes to proxies, DNS or Children.

The binder checked 29 inputs including the W-029 baseline, exact original
and bootstrap bytes, host inventories and the protected handoff reference.
All three known IP and FQDN ED25519 keys agreed per host. Workstation
route lookups selected eth0 for both families. No live reachability inferred.
The actual boot, backup verification and operator Cloud observations
remain admission and runtime evidence. No proof of independent Parent
expiry monitoring was found in the retained installation receipts.

Private review passed. Wrong digest and early reservation were rejected
without creating an attempt. IPv4 and IPv6 loopback checks distinguished
refusal, unexpected connection and closure before TLS. Seven host,
bootstrap and binding regression tests passed. Markdown, whitespace and
redacted scans passed. Workspace verify_done reported no repository and
named no tests. No host contact, claim transfer or Cloud action occurred.

Operator confirmed Cloud attendance and console recovery
(200c1826-c68f-4e7d-a5d3-7d8a2ecbeb06). Aaron owns the independent
Parent certificate expiry check (de2f8391-8511-4d70-bd99-9b6b1f992c31).
One activation approved for the W-034 digest and window above
(585aae1f-e688-4404-890f-725c61b18c22). Awaiting window opening.

W-034 approval consumed at 16:12:00 CST before reservation. No replay.

### W-034 activation outcome

December 14, 2026 CST. Private w034-1612/attempt retains start, phase
times, logs, stderr and statuses under the approved activation manifest.
Reserved once at 16:12:01. Both proxy identities, routes and the Parent
baseline passed. Proxy login shells emitted PS1 warnings, with successful
route and identity readback. Package delta, 17 holds, TLS metadata,
matching key, certificate trust and January 19, 2027 expiry passed.
Aaron confirmed manual expiry ownership. No scheduled check was installed.

- W-033 (Blocked, AC-003, AC-005). At 16:13:48 first start began with
  the exact isolated configuration and an owned claim file. The MainPID
  had the expected 127.0.0.1:19998 and additional 127.0.0.1:8125 and
  [::1]:8125 TCP listeners. No Agent LAN TCP listener appeared in this
  snapshot. The isolation check refused the extra sockets and the start
  step stopped the service with status 23 and zero observed restarts.
  UDP at startup, remote refusals, W-032 TLS and API probes, restart,
  history and enablement were not reached. Do not infer exposure or
  successful isolation from this partial evidence.
- W-035 (Open, AC-003, AC-005, AC-012). Review the 2.13.0 StatsD
  collector, including TCP and UDP defaults and launch diagnostics.
  Determine why additional sockets appeared, qualify a correction for
  both phases and preserve strict listener checks. Check the private
  failureCategories receipt. Journal counts and keywords alone do not
  establish all causes. Reconcile before another startup.
- W-031 (In progress, AC-008). Local Cloud identity files were created
  and the journal recorded an ACLK connection. No online identity or
  Room acceptance was established by the CLI. Preserve the registered
  identity, database and credentials. Do not repeat the claim.
- Recovery passed on the same Parent boot. Agent stopped and remasked,
  exact W-029 configuration and modes restored, previous package inventory
  and holds unchanged, updater units masked, co-resident checks healthy
  and no Netdata, 8125, 19998 or 19999 sockets in final TCP/UDP checks.
  Verified matching claim file before removal. Retired both bootstrap
  credential copies and target staging. No Caddy, DNS or Child changes.
  No operational acceptance or automatic retry.

Private receipt.sha256 readback passed. Its SHA-256 is
`02b050f60fecdf800ca1271e5da279b576d10a689349b3e1396e14742a90f723`.

### W-035 StatsD correction

Operator 180a2143-e5b0-4192-9b83-8add6bf82307 confirms J1-SVMF offline
and approves investigation and qualification only. Preserve the local
identity and reconnect without a Space token. No live startup authorized.
Rechecked the W-034 receipt checksum and preserved the consumed monitoring
inputs under private w035-review/prior before editing. W-029 original
bytes remain the rollback source. Verify the only steady-state change
is disabling StatsD, reject the W-034 TCP observation and UDP 8125,
and check the corrected isolation and LAN configurations separately.

W-035 (In progress, local correction qualified). The W-034 PID owned
both TCP loopback 8125 listeners. UDP was unmeasured at startup.
[Netdata 2.13.0](https://github.com/netdata/netdata/blob/v2.13.0/src/collectors/statsd.plugin/statsd.c#L364-L368)
defaults to TCP and UDP localhost independently of the web listener.
The [actual enable switch](https://github.com/netdata/netdata/blob/v2.13.0/src/collectors/statsd.plugin/statsd.c#L2573)
is plugins / statsd. The [early exit](https://github.com/netdata/netdata/blob/v2.13.0/src/collectors/statsd.plugin/statsd.c#L2674-L2676)
precedes socket setup. No fleet StatsD consumer is declared. Disable
only this collector across Parent and both Child profiles. Preserve
the original installation as a masked recovery configuration only.

In w035-review, SHA-256 values are

- render.conf (isolation)
  `863447d0c6e6c5adbce0fd56ce7465d23f8e602fd78fe6bbd072fa364df21396`
- render-lan.conf (LAN)
  `8d8c0b696bb7a5206056202d0beccf91789299cb1fbee6208d6ebca8656342e4`
- qualified-inputs.json (local review only, no reservation)
  `e6dbab8b9b332bc29b1d83aacad62edb53da645657c5bab52acc71f6cde274e3`

All 21 tests passed. The updated guard rejected the retained TCP
observation and actual temporary workstation UDP 8125 bindings on
both loopback families. Cleanup passed. Checked the LAN candidate
against the current fleet render and the isolation changes against LAN.
Validated 32 reconnect inputs without a token. Markdown, whitespace
and redacted scans passed. Workspace verify_done lacked a repository
and named no tests. No host contact or service changes occurred.

Close after a separately authorized native reconnect verifies both
listener sets, no StatsD sockets, stable prior identity and service health.
Review startup errors with the owner on that operation. The earlier
keyword counts alone cannot explain every journal entry. Keep W-033 and
W-032 open until isolation and live TLS are observed.

### W-036 attended reconnect

In progress (AC-003–006, AC-008, AC-012). Private w036-1630/activation.json
SHA-256 `abc671c139b9f3fa0c4b76f8f4ccaee523b0dcae12574fee466da342165c73a6`.
Start December 14, 2026 at 16:30 CST or later and before 16:35 CST.
Allow 45 minutes from reservation. Stop forward work at minute 30.
One attended [token-free reconnect](../../netdata/docs/OPERATIONS.md#bind-one-attended-activation)
using the retained identity, corrected isolated and LAN configurations,
read-only proxy and workstation checks, one planned restart, conditional
enablement and [bounded recovery](PLAN.md#parent-activation-and-cloud-registration).
Aaron owns expiry monitoring. Confirm console access and Cloud observation
at admission. No Caddy, DNS, firewall, Child or account changes.

Binder review passed. All 32 inputs, host keys, limits and recovery
references matched the W-035 qualification receipt after excluding only
the two window timestamps. No attempt reserved. Approval pending. Close
on a recorded disposition and verified acceptance or recovery. Rebind
if the interval expires before reservation or any input changes.

Operator 5ca41707-4274-464b-a222-67bec641b3de confirmed attendance and
console recovery and approved this one token-free W-036 activation.
Reservation pending the approved interval. No authority for a new claim.

W-036 single approval consumed at 16:30:00 CST before reservation. No replay.

Reserved 16:30:00 CST. Host and proxy identities verified and new boot
IDs admitted. Corrected isolated start 16:31:34, online and claimed with
unchanged local identities at 16:31:38. Both proxies saw refusals on both
ports and families. No extra TCP or UDP listener. No new claim.

W-037 (Open, AC-009, AC-010, AC-012). Startup diagnostics include
unavailable pressure and EDAC data, duplicate cgroup chart IDs and
inactive optional collectors including perf and ioping. Check native
availability, map duplicate cgroups to actual workloads and reconcile
required coverage before accepting application metrics. Review Cloud
request cancellation messages if queries fail. Preserve the private
W-036 startupReview observation. No collector or kernel edits authorized.

Operator confirmed one online J1-SVMF with advancing charts in the
intended Room. Native CPU counters advanced 7 busy ticks of 400 over
16:33:24–25 CST with 15,675,744 KiB available memory at the end.
This is an independent host reference. Verify retained charts across
the restart. Native pressure files and EDAC directory were unavailable.

### W-036 activation outcome

December 14, 2026 CST. W-036 resolved by verified recovery. Activation
remains unaccepted. Private w036-1630/attempt/receipt.sha256 readback
passed with SHA-256
`2e466c5346026c6af1433ece81fa394fc94e01fc0c21ae6eb9f708d16899ac23`.

- W-033 and W-035 resolved for svmf isolation and StatsD. The retained
  identity was online at 16:31:38. Both proxies received refusal on both
  ports and address families. The Agent listened on loopback 19998 only
  for over five minutes. No extra TCP or UDP listeners in either phase.
  The operator confirmed one online entry and advancing charts.
- W-031 partial. After one planned restart the PID changed, local identity
  references matched, ACLK was online at 16:36:59 and database files grew.
  No claim token was used. Prior interval readback and Room confirmation
  after restart were not reached. AC-003 and AC-008 remain open.
- W-032 partial. The LAN configuration matched the approved candidate.
  Four intended listeners were present. Node A verified TLS 1.3 and the
  approved wildcard on 19998 and 19999. The first anonymous metrics
  query returned 412. lanChecks exited 1 before functions, Node B LAN
  tests or workstation checks. No exposure demonstrated. AC-005 remains
  incomplete. No second observation interval or enablement.
- Recovery at 16:37:16 restored both configuration digests and inactive
  masks. No remaining Agent sockets. Co-resident probes, inventory,
  holds, boot and identity continuity passed. Database retained.
  The finalRecovery step retired staging and verified services, then
  invoked the listener helper for installed file access by mistake
  (exit 2). The separate readback used check_parent_access.py installed,
  confirmed cleanup and verified package and hold equality (exit 0).
  No repeated mutation or Cloud identity change.

### W-038 activation reassessment

Open (AC-003–006, AC-008, AC-012). Pause successor preparation after
two procedure failures. W-034 missed independent StatsD defaults.
W-036 assumed 401 or 403 for an anonymous request. Both local checks
encoded assumptions about release behavior. W-036 proved corrected
socket behavior but its synthetic 403 did not establish the native
unauthenticated result. The [2.13.0 HTTP definitions](https://github.com/netdata/netdata/blob/v2.13.0/src/libnetdata/http/http_defs.h#L33-L36)
assign 412 to a missing bearer, distinguish 403 for insufficient rights
and 451 for ACL rejection. The [API dispatcher](https://github.com/netdata/netdata/blob/v2.13.0/src/web/api/web_api.c)
checks ACL and permissions separately. The observed status fits denial.
The probe discarded the body, so this cannot establish all access criteria.

Before another window, trace both exact v3 endpoint permission paths,
qualify expected missing-bearer rejection without accepting generic
errors or protected content, and check both proxy paths and the distinction
between ACL close and transport failure. Review all remaining transitions
against retained evidence, including native socket behavior, source,
TLS, workstation refusal, history readback, Room continuity, health,
enablement and rollback. Verify the exact helper and phase pair for each
readback. Preserve W-037 diagnostics. Use the existing playbook and
attended procedure. Outstanding live evidence needs separate authority.
No new candidate, further activation or proxy release prepared.

W-038 review in progress. Preserved the exact W-036 monitoring inputs
in private w038-review/prior. Verify the pinned release maps missing
bearer to its specific plain-text denial for each protected API. Reject
a wrong body, generic status, redirect, wrong source or leaf without
logging content. Test workstation refusal and early close separately
from errors and successful TLS. Check whether the package unit can be
enabled and returned to its previous state in a disposable systemd
root. Reconcile old and new observations before any new reservation.

### W-038 qualification result

Resolved for procedure review and local qualification only. The prior
attempts remain failed. The [operator procedure](../../netdata/docs/OPERATIONS.md#bind-one-attended-activation)
now names the input script and arguments for each phase, including
check_parent_access.py installed for recovery. Preserve W-037 separately.

- Rechecked all W-036 receipt checksums and the original manifest.
  The [binder](../../netdata/bind_activation.py) now verifies both
  recoveries. The W-036 recovery evidence is recover plus readback.
  The intermediate finalRecovery exit 2 remains recorded. The local
  input check passed for 33 paths with new claims forbidden. No historical
  boot ID is used as a new admission condition.
- Reconciled eight proxy refusals, stable isolated PID and online identity
  across the interval, the new LAN PID with unchanged identity, Node A
  source, both TLS leaves and the first signed-out status. The interval
  from first online readback to pre-restart check exceeded five minutes.
  Package and hold comparisons matched after rollback. The first baseline
  samples were over one minute apart. Schedule subsequent observations
  against the prior measured timestamp, allowing SSH overhead. Record
  missed observations rather than inferring continuous coverage.
- In 2.13.0 [allmetrics](https://github.com/netdata/netdata/blob/v2.13.0/src/web/api/web_api_v3.c#L38-L42)
  and [functions](https://github.com/netdata/netdata/blob/v2.13.0/src/web/api/web_api_v3.c#L168-L172)
  use distinct dashboard ACL bits and require the same data permission.
  [Bearer protection](https://github.com/netdata/netdata/blob/v2.13.0/src/web/api/web_api.c#L140-L146)
  removes this permission from unsigned requests. The
  [access check](https://github.com/netdata/netdata/blob/v2.13.0/src/web/api/web_api.c#L201-L208)
  distinguishes ACL rejection from the
  [missing-bearer code](https://github.com/netdata/netdata/blob/v2.13.0/src/libnetdata/user-auth/http-access.h#L85).
  The [plain-text denial](https://github.com/netdata/netdata/blob/v2.13.0/src/web/server/web_client.c#L57-L70)
  also occurs in the retained ARM64 binary. The revised probe compares
  only bounded response bytes in memory. W-036 retained no body and
  cannot be upgraded to a pass.
- All 23 local tests passed. Loopback TLS exercised the complete proxy
  sequence for both simulated source choices, source and leaf rejection,
  wrong body at 412 and incorrect codes with the expected body. Workstation
  checks covered both loopback families, early close, TCP refusal, TLS
  success, timeout, route and certificate errors. No simulated source
  establishes actual Node B behavior.
- The initial offline systemd root lacked the workstation's /usr/lib unit
  path and reported not-found. With the merged path and exact W-029
  package unit hash, systemctl --root verified disabled, enabled with
  the expected wants link, disabled and masked. No host manager was
  changed. Retain the rollback copy through post-enable verification.
- Remaining live evidence includes both protected API bodies on both
  proxies, Node B TLS, workstation denials, operator comparison of the
  same completed chart buckets across restart, one online Room entry,
  health and ML readback, the second five-minute interval and conditional
  enablement. Stop on missing evidence and follow the recovery procedure.
  No production contact, credential transfer, deployment or publication.

Workspace verify_done reported no repository and named no tests. Direct
Markdown, whitespace and redacted scans cover the edited component and
change record.

### W-039 attended reconnect

Resolved for Parent activation (AC-003–006, AC-008, AC-012). Private w039-1650/activation.json
SHA-256 `c61e815be59ef730091ca01ddec7da79ea7a227e83cd74a7c9fdf62064b17c74`.
Proposed December 14, 2026 from 16:50 CST to before 16:55 CST.
Allow 45 minutes from reservation. Stop forward work by minute 30.
Require the operator for Cloud observation and console recovery.
The original proposal required rebinding on expiry or drift.

One [attended reconnect](../../netdata/docs/OPERATIONS.md#bind-one-attended-activation)
on svmf with the retained identity, one planned restart, conditional
enablement and [bounded recovery](PLAN.md#parent-activation-and-cloud-registration).
Include read-only checks from both proxies and the workstation. No new
claim, Caddy, DNS, firewall, Child or account changes.

Reviewed all 33 inputs. Compared with W-036, the only artifact changes
are the corrected denial probe, updated binder, operator procedure and
added W-036 recovery receipt. Host keys, leaf, limits, configurations
and rollback inputs matched. Require both denials on each proxy and
operator confirmation of the same completed CPU and memory buckets
across the restart. Close on verified acceptance or recovery.

Approval dcc51cc6-8ad4-4128-a3e8-2efeb98d7044 confirms attendance,
console recovery and one W-039 attempt for the digest and scope above.
The single approval consumed at 16:50:00 CST before reservation. No replay.

W-039 admitted 16:50:00 CST. Masked baseline spanned 62 seconds.
Retained identities matched. Isolated online at 16:51:33, eight proxy
refusals and no additional Agent listeners. Operator saved completed
CPU and memory chart points privately. One planned restart after
301 seconds of isolated samples. At 16:56:46 the LAN PID was new,
identities unchanged and ACLK online. Operator confirmed both saved
points matched in the reloaded Room, one online node and new samples.
No raw user chart data retained.

W-040 (Open, AC-012). Review journal diagnostics alongside W-037.
The planned stop reported a child reclaim timeout. That PID was absent
on follow-up. SSL read errors occurred during probe activity. Do not
infer their cause from timing alone. Check recurrence outside probe
intervals before proxy onboarding. Both live TLS paths and protected
API denials passed the first LAN checks. No failed service units.

### W-039 activation outcome

W-031 and W-039 resolved. AC-003 passed. Database files grew and the
operator verified retained history across the planned restart. The same
Parent remained online through 306 seconds of LAN observation. At
17:02:21 CST we enabled the service. Systemd synchronized SysV links.
Final readback confirmed the same LAN process, zero automatic restarts,
unchanged identities, no claim file and both updater units masked and
inactive. Package inventory and 17 holds matched admission. The package
audit was clean. We removed the verified activation staging files and
confirmed the directory was gone. No recovery or reboot occurred.

W-032 resolved. Both rounds verified TLS 1.3, SNI, trust and the approved
wildcard leaf from 10.1.0.53 and 10.1.0.54 to 10.1.3.83 on ports 19998
and 19999. All eight signed-out API probes returned the expected HTTP
412 missing-bearer response. Both ports closed workstation connections
before TLS over IPv4 and IPv6. Aaron monitors Parent expiry independently
of Caddy. The leaf expires January 19, 2027. W-015 renewal remains untested.

AC-012 passed for svmf. Apache, Webmin, Apprise API, Mailrise and Munin
checks showed no regression. No failed units, kernel errors or swap
activity observed. Health and ML workers ran. Model training completion
remains unverified. W-037 and W-040 remain open.

AC-008 covers the Parent only so far. AC-004 through AC-006 still need
frontend, browser authentication and actual Child stream tests. No
Caddy, DNS, firewall, account or Child changes occurred.

Private w039-1650/attempt/receipt.sha256 verified. All recorded command
statuses were zero. Receipt SHA-256
`8f8bc92b011299f8fb716f09355d290ca84bb352185bb96d4cbb12bdc5428995`.

### Parent diagnostic review

December 14, 2026 CST. Verified both private attempt manifests against
their files. Reviewed W-036 startupReview and historyReference alongside
W-039 lanDiagnostics, lanFollowup, laterDiagnostics and both LAN checks.
This review used retained evidence only. W-039 approval is spent.

W-037 (In progress, AC-009, AC-010, AC-012). Native W-036 observations
also found all three pressure files and the EDAC directory unavailable.
This explains the collection gaps at that observation. It establishes
neither the kernel cause nor zero pressure or memory errors. Perf and
ioping produced no data. Neither is required by the
[collector scope](../../netdata/docs/NETDATA_DEPLOYMENT_PLAN.md).
The libreswan and opensips checks alone establish no service outage.
Leave kernel, permissions and optional plugins unchanged.

Two chart collisions disabled a cgroup each while another group with
the same chart ID remained enabled. Redacted paths cannot distinguish
nested scopes from distinct workloads. Compare live service and container
cgroup paths with the enabled and skipped groups. Record any missing
workload and verify chart coverage before accepting cgroup metrics.
Pilot application, journal and trained model evidence remain separate.

W-040 (In progress, AC-012). The planned stop logged one child reclaim
timeout. The PID was gone on follow-up. A separate socket removal
warning has no confirmed cause.
The truncated command cannot identify the plugin. The stable replacement
process and service checks support retaining the accepted Parent.
Check the original journal for process identity and later occurrences.
Do not restart to reproduce the timeout.

At 16:57:18 the capture included three TLS read errors. Two named
10.1.0.53, one per port. The third peer was unknown. The
[probe](../../netdata/probe_parent.py) ends its handshake-only connections
without an HTTP request. That could explain a read error, but the capture
lacks exact event times and full errors. The later snapshot contained
six pending-request cancellation notices. The operator verified chart
continuity. No failed chart query was established. That snapshot preceded
the repeat checks at 17:01:58 and cannot exclude later recurrence.

Next request one read-only svmf inspection. Compare journal timestamps,
peers and error classes around both checks with the interval after
17:03 CST. Check journal coverage, service continuity, residual children
and workload mapping. Investigate recurring errors outside probes or
unaccounted processes before onboarding. If records have rotated, retain
the gap. No live probe, service change or route publication in this review.

### svmf diagnostic outcome

December 14, 2026, 17:11–17:12 CST. Approval
`0d53f769-0f79-4e43-91cc-636a4f0a8e10` covered read-only SSH on svmf.
Verified the pinned SSH key, hostname and boot continuity. The Parent
was enabled, active, claimed and online with the W-039 LAN PID and zero
automatic restarts. No failed units. Apache, Webmin, Munin, Mailrise and
Apprise API were active. Apprise status returned HTTP 200.

W-037 (In progress, AC-009, AC-010, AC-012). The kernel interfaces
for pressure and EDAC remained absent. Leave optional plugins unchanged.
Service process ancestry and native counters mapped the two Podman
scopes to Mailrise and Apprise API. In each case Netdata kept the outer
scope and skipped its nested container. CPU usage matched within each
pair. The main metadata database contained the same 22 chart IDs for
each workload, including CPU, memory and I/O. This read excluded the
active write-ahead log. Only Mailrise had visible open counter files
across repeated snapshots. Chart registration alone cannot establish
current samples. During authenticated dashboard acceptance verify both
workloads advance against native counters, especially Apprise. Investigate
missing or stale data before accepting coverage. No need to change
collector privileges or delay preparation of browser access.

W-040 (Resolved for onboarding, AC-012). The Netdata journal namespace
covered 16:51:29 through 17:11:43. The old OpenTelemetry plugin disconnected
after 4,329 collections and exited abnormally during the planned stop.
The reclaim warning and socket cleanup warning were confined to shutdown.
The old PID was absent and replacement plugin processes were present.
Recheck cleanup at the next planned restart. No restart performed here.

All six TLS read errors fell within the two probe rounds, three per
round. Five named authorized proxies and one had no identifiable peer.
None recurred in the remaining journal through 17:11:43. Timing supports
a probe association without proving cause. Reopen if errors occur with
ordinary Caddy traffic or cleanup failures persist. Ten cancellation
notices lacked a demonstrated chart failure. Check browser queries during
onboarding. No service, proxy, DNS or Cloud changes.

Private w037-040-readonly receipts verified, all four SSH reads exited
zero. SHA-256 of complete.sha256
`a51d87f3cfc3e8c7fde9707d451e7074a9f39dc6e1d2f33c0aadc00d2f46fdf8`.

### Dashboard onboarding preparation

W-017 and W-019 (In progress, AC-004, AC-005, AC-009). Netdata owns the
[application proposal](../../netdata/proposals/20-netdata.caddy), SHA-256
`0d74da9844a9f703893e273dc80bc458609d0e208bcc48b9fdbcd874891bc968`.
The [operator procedure](../../netdata/docs/OPERATIONS.md#onboard-the-dashboard-before-the-pilot)
covers staging, authentication, both address families and recovery.
Propose the same LAN ranges as Kuma with application-owned Cloud login.
Use one verified HTTPS upstream, no retries or passive ejection, and a
credential-free health check matching W-039. Caddy checks status and a
body substring. Keep the stricter independent denial check. Confirm
the public Host behavior, role restrictions and actual health traffic
before acceptance. Preserve W-037 live chart comparison.

W-018 (In progress, AC-004). The [DNS addition](../../netdata/proposals/netdata.local-data.conf)
has SHA-256
`bc1de0bcf22f26cda7cf5511645dae3e824addee4d2e9700bd2473563a83abb1`.
The repository zone has no dashboard entry and uses a static local zone.
Expected baseline and restored answer is NXDOMAIN for each type, subject
to live verification. Desired NOERROR answers are A 10.1.0.56 and AAAA
fd36:5aa8:6971:1::56. No PTR delta. Repository zone input SHA-256
`451d8494f03cb00d06652771ce4047f155f7448b8008a050178327daeb2c2ddc`.

Offline qualification used network-disabled rootless Podman with the local
Caddy application validation image. Caddy 2.11.4 adapted and validated the
combined repository configuration for both node identities with disposable
TLS material. Unbound accepted the combined zone. Isolated loopback queries
returned the exact dashboard, proxy and uptime addresses with TTL 3600 and
both canonical proxy PTRs. This establishes local configuration compatibility
only. The installed builds, selected releases, authentication, real address
families, effective DNS includes and cache behavior still need live checks.

Next request read-only readiness on both HA nodes. Recheck identities,
release and helper hashes, certificate coverage, HA ownership, source
routes, DNS baselines and probe responses. Then bind separate owner
operations and recovery inputs. No deployment stream, accepted inventory,
live DNS, proxy, Parent or Cloud changes. Workspace verify_done had no
Git root and named no tests.

### Paired proxy and DNS readiness

W-017–019 (In progress). December 14, 2026 CST. Approval
`8636f32e-86b9-4523-a9dd-30e5c3ca093b` covered read-only inspection of
pihole0 and pihole00. Pinned keys, hostnames and per-node boot continuity
checked. Caddy, Keepalived, Unbound and Pi-hole were active with no
failed units. Node A held all four VIPs in both samples.

Both selected the accepted December 7 Nautobot revision and payload
manifest. File checksums passed. Running binaries matched installed
Caddy 2.11.9. Both chains verified the dashboard name with the same leaf
expiring January 19, 2027 UTC. Both installed finalizers and reconcilers
matched accepted identities. Node A's isolated validator matched and had
a protected root-owned path and mode 0755. Node B lacks this helper as
expected for the installed callers. Account for their validation traffic.
The first path check stopped with status 3 on the generic lsyncd unit.
The owner unit caddy-lsyncd was active on A and both reconcile paths were
waiting. No sync or activation exercised.

All eight verified HTTPS requests from the expected IPv4 sources to the
Parent dashboard returned 412 with the expected denial body digest for
both protected paths and both backend and public Host values. This covers
anonymous backend behavior only. Verify actual Caddy probe health, served
TLS, authentication, browser origin and existing routes during onboarding.

Both full Unbound configurations validated. Local zones matched the
repository input, root-owned mode 0644. Resolver executable hashes agreed.
Across both loopback families, node addresses and both DNS VIPs queried
from each host, 24 dashboard queries returned NXDOMAIN. All 48 proxy and
uptime controls returned expected VIPs and 24 reverse answers retained
the proxy name. No SOA supplied a negative TTL. Bind a bounded cache
hold and independent client checks in the later DNS operation. Do not
infer immediate cache expiry. Recheck topology and inputs at admission.

Private paired-1718 receipt chain verified. SHA-256 of complete.sha256
`0e9a77f7e6e596f54fade1735841185b01013b45371c3adef7511692118b124d`.
No configuration, restart, release or DNS publication performed.

W-017 preparation. Approval 6bed37f6-9178-4d2a-af6c-5ab0be1bf593 covers
local operation preparation and qualification only. The transaction uses
curl with fail-on-error and requires a 2xx or 3xx route probe. Keep 412
for active health only. Verify a public static page separately before
authorization. The application suite's owner case needs verified TLS to
the proposed backend. Use its disposable wildcard and simulate the
observed health response, then check real Caddy routing in both families.
Keep the existing failure and recovery cases. This cannot establish the
actual dashboard response, sign-in or capacity. The accepted reconciler
is available privately. An independent accepted finalizer is still needed.

### Caddy route qualification

W-017 (Blocked, AC-004, AC-005). Registered the
[paired application operation](../../../homelab-server-configs/Caddy/manifests/serving-health-operation.yaml)
against the verified December 7 release. The
[input recipe](../../../homelab-server-configs/Caddy/manifests/certificate-release-inputs.tsv)
binds the existing TLS source, installed tools, staged publisher and proposed
fragment. GET /index.html with 200 is provisional. The independent active
health check still expects 412. Do not authorize until both proxy sources
confirm the public Host response with verified upstream TLS.

The [qualification suite](../../../homelab-server-configs/Caddy/tests/application-onboarding-regression.py)
now handles the owner's TLS backend in its existing alternate-source case.
A network-disabled Podman check with a disposable wildcard exercised both
node identities and shared addresses in both families. All eight simulated
page requests succeeded and both disallowed-source probes returned 403.
This checks routing to a simulated backend only.

The host application profile, eight lifecycle and policy checks, shell
syntax, ShellCheck, canonical formatting, variable collision check, diff
and patch secret scan passed. Workspace verify_done had no Git root and
named no tests. Private evidence is under netdata-caddy-review.

Authorization readiness rejected missing full qualification evidence.
The accepted reconciler digest matched the retained private file. Obtain
the installed finalizer privately from Node A under read-only authority,
match the accepted digest and run the offline paired launcher, negative
evidence verification and authorization policy before requesting execution.
Check recovery before primary exposure, hold DNS on partial replication
and preserve staging for manual reconciliation on uncertain cleanup.
No live contact, replay, publication or configuration change in this step.

### Paired application qualification

W-017 (In progress, AC-004, AC-005). December 14, 2026 CST.
The requested read-only inspection verified both / and /index.html
from each pinned proxy using the browser Host, verified Parent SNI and
identity encoding. All four GETs returned 200 in under 51 ms. The
index.html transport probe is confirmed. No login or route activation.
The installed Node A finalizer matched the accepted inventory before
transfer and on private readback. Both retained fixture hashes matched.

The existing offline paired launcher passed all 19 scenarios. The
alternate-source case selected Netdata and both simulated releases
contained the exact proposed fragment. Failure cases cover the shared
publisher, primary recovery, replication, timeout, tampering and
incomplete recovery. They do not simulate a Cloud login or production
failover. The host verifier lacked access to simulated sync directories.
Running both checks under podman unshare preserved their ownership and
modes. Nine altered-evidence cases were rejected and the restored control
and authorization-ready policy passed.

Private receipts in netdata-caddy-review/readiness and qualification1
reference /tmp/caddy-application-qualification-c4ifd6hd. Keep the full
suite evidence private through operation review and disposition. Recheck
the graph and evidence before live use. Requalify on loss or drift.
Reviewed outer runner SHA-256
`e42707b821a6b025962e3856248ee363d0bd378781eefb6dbb024493b15f4742`.
This is a candidate for one separately authorized primary-first Caddy
release. Confirm the two proposed LAN client ranges with that decision.
DNS, browser acceptance, Child enrollment and publication remain separate.

W-017. Approval b2b42140-c622-4189-8831-fd1e48595c13 consumed 2026-12-14T17:43:23-06:00 for one paired release at the reviewed runner hash. No replay.

### Paired Caddy deployment

W-017 resolved for proxy deployment. W-019 remains in progress for
private browser acceptance. W-018 DNS remains unpublished. December 14,
2026 CST. The approved digest and authorization graph passed immediately
before execution. Pinned hostnames and keys, boot continuity, the previous
selection, certificate validity and all four VIPs on Node A were verified.

One attempt at 17:43:23. The primary passed before exposure. Both nodes
accepted the same child of the December 7 release. Runner, readbacks and
both staging dispositions exited zero. No rollback. See the
[terminal receipt](../../../homelab-server-configs/Caddy/manifests/serving-health-terminal-result.yaml)
and private netdata-caddy-review/route-1743 receipts. The consumed
definition remains pending terminal commit and annotated archive.

Both node addresses and shared VIPs returned the dashboard with trusted
TLS over IPv4 and IPv6. Sixteen signed-out protected requests returned
412 with the exact expected body digest. Both upstream counters showed
zero failures. Kuma and Nautobot controls passed. The DNS-only Pi-hole
name returned default denial 421. The configured node and shared admin
names returned health 204 and admin redirect 302 across both families.
VIP ownership and services remained stable at readback.

Use [private browser checks](../../netdata/docs/OPERATIONS.md#test-before-publishing-dns)
with temporary overrides. Cloud sign-in, logout, live updates, authorized
journal access and W-037 chart comparison remain unverified. No DNS,
Child, Cloud account or Git publication changes.

### Browser acceptance before DNS

W-019 (In progress, AC-004, AC-005, AC-009). Fresh isolated Chromium
sessions mapped the dashboard name to each node and shared VIP over IPv4
and IPv6. All six actual remote addresses matched and the trusted HTTPS
landing pages requested sign-in. The page exposes host metadata including
hostname, Agent and OS versions, hardware and collection counts to allowed
LAN clients before login. Review this visibility before DNS publication.
Do not interpret landing-page counts as authenticated live charts.

All 24 signed-out checks returned 412 with the exact expected denial
body. Tested allmetrics, functions, CPU data and a journal function
request without credentials. No journal content retained. Private
netdata-caddy-review/browser/anonymous.log SHA-256
`417a7c1728a39e472bddc144c9a419f23fd7b3a9341d360bad0cbc0aa62560f2`.

Authenticated VIP access passed over both families. Two separate
ephemeral browser profiles connected to the verified IPv4 and IPv6
proxy VIPs on port 443 with browser-only name overrides. The operator
completed private Cloud sign-in and confirmed the intended Room and
advancing CPU and memory samples on J1-SVMF. Both profiles displayed
eight chart canvases at the dashboard origin without a sign-in prompt.
Four canvases changed during an 8.5-second IPv6 check. IPv4 remained
usable concurrently. No credentials or browser state exported.

The operator reported a renewed IPv6 sign-in prompt after logout and
continued IPv4 access. IPv4 stayed on the chart view. The IPv6 automation
still observed one chart view without a prompt and could not retest the
original page because its tab had closed. This does not prove continued
access to fresh data. Recheck logout in the surviving dashboard tab with
a reload and a protected request before closing W-019. Both temporary
browser sessions ended. The authenticated checks covered the shared VIPs.
Individual nodes were tested signed out only. Cancelled sign-in and retry,
authorized journal access, W-037 and normal DNS remain separate checks.

The isolated IPv6 repeat resolved the logout discrepancy. The same
profile showed eight chart canvases after Cloud sign-in. After operator
logout the dashboard requested sign-in. A fresh navigation to the
dashboard origin again showed the prompt and one landing-page canvas.
A same-origin functions request with default browser credentials and
cache bypass returned 412. The test profile closed. No DNS changes.

### DNS publication preparation

W-018 (In progress, AC-004). The DNS owner requires current effective
includes, executable identities, service and restart configuration and
journal cursors. The previous proxy inspection lacks those inputs.
Check whether the existing local-zone worker can capture these with
both VIPs and canonical PTRs. Use an opt-in extension for missing reads.
Reject an incomplete capture before assembly. Test matrix scope locally
and use an isolated resolver for the proposed addition and restoration.
No production contact or live DNS edits during preparation.

The private dns-preparation candidate appends only the two
[reviewed forward records](../../netdata/proposals/netdata.local-data.conf)
to the W-018 zone baseline. Full candidate SHA-256
`468ca7c53792f99afd6ba025e5876c7eda00d47c905986e27915c78c50b0749c`.
Keep the owner zone unchanged until live acceptance. Isolated native
Unbound validation passed on the baseline, candidate and restored baseline.
IPv4 and IPv6 loopback queries verified absence, both new answers with
3600-second TTL and restored absence. Proxy, Kuma, Nautobot and both
proxy PTR controls survived. This does not qualify production includes.

The [baseline worker](../../../homelab-dns/Unbound/scripts/inspect-local-zone-baseline.py)
now accepts paired=true in each sealed target. The private readiness
index SHA-256 is
`6f10a8ad886416b05ee0caa856b64c433d713e93c1e4545492ac79bb35258b5f`.
Compared worker and helper bytes to the DNS checkout and verified the
closed five-file index. The read-only request covers one capture each
on .54 then .53, 240 seconds per host, 66 queries each. Capture boot
continuity, configuration graph, binary hashes, versions, service
properties, cursor, ownership and controls. No host contact yet.

Use the [owner procedure](../../../homelab-dns/Unbound/docs/host-record-deployment.md#deployment-readiness)
to compare captures before binding the separate write operation. Confirm
restart support, non-owner first, full restart of both DNS services per
changed node, linked VIP convergence and reverse-order rollback. Require
direct answers immediately after convergence. For stale client cache only,
recheck within 300 seconds then hold for review. After withdrawal allow
for positive caches up to the observed TTL. Do not flush shared caches.
Preserve the signed-out metadata disclosure for the publication decision.

DNS suite passed 46 tests and the helper suite passed 27. The host lacked
unbound-checkconf so the native checks above used network-disabled Podman.
Workspace verification lacked a Git root and named no tests. Diff and
redacted secret checks passed. No deployment archive or live authority.

### DNS readiness result

W-018 (In progress, AC-004). December 14, 2026 CST. Approval
cd82a3a9-0077-4fa5-ba88-50fd8324c035 consumed for the W-018 readiness
index above. One capture per node, .54 then .53. Each finished with
status zero, pinned host key and hostname, continuous per-host boot,
stable configuration, unchanged service identities and a journal cursor.
All four services were active on each host. Both ownership samples per
host placed all four VIPs on .53. Reconfirm the non-owner at admission.

Both deployed zone files matched the exact candidate parent and were
regular root-owned files with mode 0644. Both five-file include graphs
expanded identically, included the zone once and contained no dashboard
name. Current Unbound 1.17.1 checks passed. All 132 queries matched.
There were 24 NXDOMAIN answers for Netdata and 108 successful forward,
reverse and public controls. No DNS or service changes occurred.

The protected versions read returned ValueError on both nodes. Retain
that gap. All six observed binary hashes matched across nodes. The
Pi-hole launcher matched the accepted December 7 DNS operation and FTL
matched the [recorded v5.25.2 binary](../../../homelab-server-configs/Caddy/manifests/reproducibility-production.yaml).
These are identity comparisons. Do not claim freshly read version strings.
Reconcile full restart support before sealing the separate write operation.

Private dns-preparation/receipts.sha256 verified with SHA-256
`c770aa58f02d40f5fbca1e1d9632a0c90e235d8b25349a801e86066036a90717`.
Replacing only the exact baseline fragment in each private expansion
produced SHA-256
`fba39d2580c43779539e333884f672b94600c107bb6eb6049163dcfda92fc699`.
Target validation of the proposed configuration remains pending.

### DNS transaction qualification

W-018. Approval f09096ee-2887-46a0-b5b8-0c7d5b515334 covers offline
qualification and sealing only. The [restart contract](../../../homelab-dns/Unbound/docs/host-record-deployment.md#deployment-readiness)
requires two full restarts per changed node on apply and recovery.
The existing code checks service health but could accept an ineffective
restart. Compare systemd invocation IDs across each restart command and
reject unchanged IDs. Test with the owner suite and native isolated
systemd, including failed restarts and restoration. Real FTL behavior,
installed configuration validation and live HA remain target checks.

The [Pi-hole control review](../../../homelab-dns/Unbound/docs/ntp1-ipv6-prerequisite-review.md)
establishes that the plain restartdns command selects full restart.
Retained launcher and FTL comparisons are recorded above. The fresh
versions-file read remains unavailable. The
[updated procedure](../../../homelab-dns/Unbound/docs/host-record-deployment.md#authorized-execution-sequence)
requires changed systemd invocation IDs and direct answers before accepting
the restart sequence. The actual production result remains untested.

December 14, 2026 CST. Passed 44 transaction, three baseline and 27
helper tests. The offline systemd suite passed commit and reverse
restoration across a simulated VIP move, each service's restart failure
and preservation of foreign drift. Verified 15 new invocation IDs.
The suite uses real Unbound with dnsmasq and HA substitutes. This does
not prove target FTL or physical failover. The identical expanded
candidates passed Unbound 1.17.1 checkconf using the isolated image's
packaged trust anchors after a missing and an empty anchor failed.
Both target checkers must independently accept the candidate before
replacement. All 120 recorded local and reverse responses passed the
sealed checker. The live public control is example.org. Compare it separately with
the readiness sample's example.com. Both require successful resolution.

Private dns-preparation/publication/deployment.tar SHA-256
`acb71a7f0788e93ce77b2d92bb96b87fd49cb4ee1cb1c47dc8a909f8a87475c9`.
Runner check and byte comparisons passed. DNS base c073061c62675ae2a84362a1b9b0425a84048396
plus reviewed working-tree inputs. Use runner.py check with that archive
digest and absolute publication directory before any authorized step.
Read review.md for the one-use phases, limits and recovery. Start before
19:10:31 CST. Stop forward work by 19:30:31. No phase starts at or after
20:05:31. Rebind on expiry or input changes. No phase invoked yet.

W-018 remains open for exact approval and execution, normal-name checks
and owner reconciliation. No live contact or publication in qualification.
Workspace verify_done had no Git root or named tests. DNS transaction hook,
Markdown, diff and redacted patch checks passed.

W-018. Approval 6069e302-66df-4339-870d-c41caf9725c4 consumed at 2026-12-14T18:12:14-06:00 for the single reviewed DNS publication. No replay.

### DNS publication preflight

W-018 (Blocked, AC-004). December 14, 2026, 18:12 CST. Archive, source
and baseline comparisons passed locally. The one approved attempt stopped
at the initial secondary snapshot on pihole00. The before controller
exited 1, gate accepted=false. The SSH command returned 1 with unsafe_file,
zero stdout bytes and 243 stderr bytes. The initial gate did not advance
to pihole0. No apply or rollback invocations, DNS writes, backups, service
restarts or Caddy changes. Preserve the consumed archive and receipts.
Private failed-gate.sha256 verified, SHA-256
`9d8169a9a633b020bd39b10f2c845dd22152d4fd6fb949bbe5cf87a55f47d433`.

The [snapshot handler](../../../homelab-dns/Unbound/scripts/verify-host-records.py)
retains a failure class and byte counts. The [node verifier](../../../homelab-dns/Unbound/scripts/apply-host-records.py)
uses one unsafe_file classification for open failures, nonregular files
and files over 8 MiB. The observed length is consistent with the FTL
binary in the direct file check. It does not establish the rejected
path or reason. Readiness hashed all six executables but did not bind
their size or verify the transaction size limit. Offline restart tests
used substitutes. No evidence of a DNS outage or a changed executable.

Next request read-only metadata and digest comparison on the six bound
executables and five configuration files per node. Check file type,
link status, size and open result without exporting contents. Reconcile
the mismatch before qualifying a new operation. Preserve safe path and
hash checks. Retain a bounded path identifier and reason on rejection
before another attempt. No replay or further live authority.

### DNS file inspection

W-018 (Blocked, AC-004). December 14, 2026 CST. Read-only approval
f0dc8eee-61dc-4876-a72e-4f63142b25f6 covered both nodes and the eleven
bound files per node. Both pinned SSH inspections exited zero with
hostname and boot continuity verified. All 22 files were stable regular
files with matching SHA-256 digests. Only /usr/bin/pihole-FTL failed the
[transaction's size predicate](../../../homelab-dns/Unbound/scripts/apply-host-records.py#L69-L86)
on each node. Its size was 20,475,288 bytes against an 8,388,608-byte
limit. Both copies were root-owned, group root, mode 0755, one link,
with the accepted FTL hash. This explains the admission failure on .54.
No target contents exported, mutations, restarts or publication.

Private dns-preparation/file-review/receipts.sha256 verified, SHA-256
`009736ef4074c69e28d53dd6ed364e9bcde37afa97bc077afb7a9c209c3f2ace`.
Next qualify bounded streaming verification for executable inputs while
preserving configuration and backup limits, regular-file and no-follow
checks, stable identities and exact hashes. Bind the size and retain a
safe identifier and reason on rejection. Exercise a representative large
file and relevant failures before sealing a new operation. Keep the
consumed bundle immutable. The prior approval cannot authorize a retry.

### Executable verification correction

W-018 (In progress). Approval 57e1f02a-9281-46f0-8d42-24ae1129e75c
covers implementation and offline qualification only. Compared both
node definitions in the accepted December 7 and consumed Netdata bundles.
The earlier four executable inputs excluded Unbound itself and FTL.
Adding both without checking the common 8 MiB ceiling exposed a gap in
preparation. The original native scenarios had empty binary inventories.

Require each executable's measured size and SHA-256. Use a 32 MiB ceiling
for the observed maximum of 20,475,288 bytes, 64 KiB reads and unchanged
8 MiB configuration and recovery limits. Reject size, digest, type or
identity drift and report a bounded reason. Check the actual new bundle
against the retained measurements and exercise nonempty executable
verification in the isolated transaction before sealing. No live access.

The [DNS deployment guide](../../../homelab-dns/Unbound/docs/host-record-deployment.md)
now documents separate executable verification. The regression exercised
the measured FTL length with synthetic bytes, including a changed final
byte. Symlink, missing execute bits and replacement checks passed. DNS
repository tests passed (46 and 3), along with 27 readiness tests and
the offline transaction hook. DNS Markdown, diff and redacted patch
checks passed. Workspace vexp verification was unavailable at the
non-Git parent and supplied no impacted tests.

Private dns-preparation/qualification-v2 recorded four isolated scenarios
with a real Unbound executable in the inventory. Commit and reverse
recovery, each restart failure and foreign drift handling passed.
Observed 15 changed systemd invocation IDs. The test used dnsmasq
and simulated Pi-hole and Keepalived behavior. Real ARM64 FTL,
physical HA and current node state remain live checks.

Verified the original archive digest and preserved its receipts.
Rechecked all 11 files per node against the inspection and baseline.
The replacement binds six exact executable sizes per node. Compared
operation inputs with the consumed bundle. Only sizes, operation
identity, backup names and times changed. Zone and expanded bytes,
SSH trust, runner and dispatcher matched. All four packaged scripts
matched repository source. Replayed 120 retained baseline DNS responses.
Offline archive verification passed without target contact.

Private dns-preparation/publication-v2, netdata-dns-20261215T002019Z.
Authorization SHA-256 for deployment.tar
`d1bbf9481e5e4412c00eed8addff45296dc05439b7514948b52ffba0de68e3f2`.
December 14 CST, prepared 18:20:19. Start before 19:20:19, reserve
recovery from 19:40:19, no new phases from 20:15:19, expiry 20:20:19.
Await fresh authority for one attempt. Recheck both nodes and current
VIP ownership before changing .54 then .53. Retain the full restarts,
dual-stack checks, normal-name HTTPS and reverse recovery in the
review. No DNS publication, live checks or Git publication this turn.

### DNS publication outcome

W-018 (In progress, AC-004). December 14, 2026, 18:21–18:23 CST.
Approval 93b69d3a-fde4-4559-9ec1-f506acf2ee12 consumed once for the
[corrected archive](#executable-verification-correction). The five phases
in private dns-preparation/publication-v2 exited zero. Both nodes passed
executable verification. Applied pihole00 then pihole0. Each full
Unbound and Pi-hole FTL restart returned zero with a new invocation ID.
Both nodes retained backups in /var/backups/netdata-dns-20261215T002019Z.
No recovery required.

Before, between and after changes, paired observations agreed on pihole0
as owner of all four VIPs. Boot continuity, service health, direct and
VIP DNS checks, proxy PTRs and unrelated controls passed. The
[owner zone](../../../homelab-dns/Unbound/configs/pihole-local-zone.conf)
matches both applied receipts, SHA-256
`468ca7c53792f99afd6ba025e5876c7eda00d47c905986e27915c78c50b0749c`.
DNS repository tests and diff checks passed after reconciliation.

Ordinary workstation resolution reached 10.1.0.56 and
fd36:5aa8:6971:1::56 without overrides. Both families verified TLS,
returned HTTP 200 for the dashboard and HTTP 412 for signed-out
/api/v3/functions. The earlier authenticated browser sessions used
address overrides. Repeat the [browser checks](../../netdata/docs/OPERATIONS.md#publish-and-recover)
over ordinary DNS for W-018 and W-019. No Child enrollment or Git push.

### Ordinary DNS browser acceptance

December 14, 2026, 18:24–18:28 CST. Approval
671b0340-4787-4b67-9a87-e1606603a1ff covered Cloud sign-in and live
charts. W-018 resolved. W-019 remains in progress.

Two isolated Chromium sessions reached the dashboard through ordinary
DNS with trusted HTTPS and no address mappings. The default session
used fd36:5aa8:6971:1::56. The IPv4 session suppressed AAAA lookups
only for its resolver and reached 10.1.0.56. Both returned HTTP 200.
After private Cloud sign-in both returned to the dashboard origin
with J1-SVMF, CPU and memory visible. Four of eight canvases changed
over 8.2 seconds in each session. Aaron confirmed both windows showed
the intended Room with CPU and memory advancing.

Separate browser requests to /api/v3/functions using default browser
credentials returned 412 on both addresses. These probes did not use
application authorization headers and establish no journal access.
Cancelled sign-in and retry, authorized journal checks and independent
Child streaming remain outside this result. Both temporary sessions
closed. Automatic console logs and snapshots were removed. No host
changes or pilot enrollment.

### Pilot enrollment preparation

W-041 (In progress, AC-005–009). Can one pilot join the zero-Child
Parent without changing dashboard access? The governing design reserves
dashboard access for proxies. The renderer checked peer collisions but
accepted a Child source as an administrator. Require disjoint lists,
compare a paired render with the reviewed Parent and test rejection
of overlap. Hold on any unrelated configuration delta. Use only an
ephemeral test UUID. No live credential or access change.

W-042 (In progress, AC-002, AC-010–014). Determine the native package
delta, resource headroom, owner workload and recoverable state on the
actual systems before selecting limits. A local render cannot establish
host capacity, TLS enforcement, metrics, journal rights or backfill.

The [pilot scope](PLAN.md#first-child-enrollment) and
[operator procedure](../../netdata/docs/OPERATIONS.md#prepare-the-first-child)
cover both resource windows, protected streaming, Nautobot HTTP and
cgroup comparisons, local journal access through the Parent, interruption
and recovery. Inventory and DNS agree on the ULA. The zone and Nautobot
contract agree on IPv4. Neither establishes the actual outbound source.
The generic install and configuration imports need a qualified Child
caller. The previous Parent activation checks pin the zero-peer files
and cannot admit a live peer update.

The paired render test reproduced the overlap before correction and
now passes. The expected Parent configuration differs only in global
and stream source lists plus the receiver stanza. Nine focused render,
bootstrap and binding tests passed. Pilot shell syntax and Markdown
passed. Workspace verify_done had no Git root and named no tests.
No target measurements, host contact, package staging, credential
generation for deployment or changes to accepted inventory.

Next seek one read-only SSH snapshot on j2-svpi4mf and svmf. Include
identity, packages, service and timer state, route sources, listeners,
configuration fingerprints, resource counters 60 seconds apart,
workload mappings and ordinary Nautobot health requests. No changes,
raw logs, secrets, Cloud actions, long observation or stream tests.

### Pilot read-only baseline

W-041 and W-042 in progress. Aaron approved the two-host read-only
baseline. December 14, 2026, 18:36–18:39 CST. Pinned IP host keys,
expected hostnames and boot continuity verified. Both clocks synchronized.
Observed timesync offsets were +93 µs on the pilot and +76 µs on svmf.

| Host | Interval | CPU busy excluding I/O wait | I/O wait | Available MiB start → end | Read / written MiB | Root free bytes |
| --- | --- | --- | --- | --- | --- | --- |
| j2-svpi4mf | 60.04 s | 5.13% | 0.054% | 6097 → 6091 | 0 / 6.22 | 935650717696 |
| svmf | 60.02 s | 1.70% | 0.138% | 15201 → 15256 | 0.04 / 8.49 | 1855068729344 |

Both hosts had zero swap use and traffic, no throttling flags and no
failed system units observed. Whole-device busy times were 128 ms
on sda and 152 ms on nvme0n1. Neither kernel exposed I/O PSI. These
observations cannot establish pressure stalls, peak workload, growth
or 24-hour capacity. No numeric limits approved.

Pilot confirmed Trixie ARM64, 841 installed packages, no holds, clean
dpkg audit, no Agent units, managed paths or listeners on 8125, 19998
or 19999. Local APT policy had no Netdata candidate. No indexes refreshed.
Both journal directories exist. Journal access by a future Agent is
unproven. Route sources matched 10.1.2.170 and fd36:5aa8:6971:1::170
on eth0. The Parent name resolved to both expected addresses. Nautobot
HTTPS health returned 200 through each proxy VIP in about 219 ms.
Protection timer present, last service result successful at 03:25 CST.

Five rootless Nautobot services were running. In a separate 60.82 s
interval, container PIDs and cgroup v2 paths stayed stable, restart
counts were zero, CPU counters advanced and memory event counters
ended at zero. Final memory.current / memory.max in MiB follows.

| Web | Worker | Beat | PostgreSQL | Redis |
| --- | --- | --- | --- | --- |
| 546.3 / 1536 | 368.4 / 1536 | 218.2 / 384 | 187.6 / 1536 | 24.2 / 512 |

Parent confirmed Bookworm ARM64, clean dpkg audit, held 2.13.0 Agent,
Go and journal roots, masked updater service and active enabled Agent.
Both live configuration hashes matched the zero-peer render. Cloud
link reported online. Both ports bound on both intended addresses.
The dashboard returned trusted HTTPS 200 over both families. The local
certificate expires January 19, 2027 UTC. Recent database file writes
do not establish retention. Both Munin CPU files updated within four
minutes. Apprise and Mailrise were running. No delivery test performed.

Private w042-readonly-1836/receipts.sha256 verified with SHA-256
`2058fb28c38d76941edf35f830f98672d0540595a1a33e7327a2bce830bb2c65`.
Initial readers stopped on empty unit selection and missing PSI.
Confirmed zero units independently and repeated only affected counters.
The first Podman query lacked working directory access. The separate
service-owner read from / completed with SSH status zero, empty stderr,
two full sets and final continuity marker. The outer tool reported
exit 1 despite the saved zero status. Preserve that discrepancy.

No installation, staging on targets, restarts, Cloud changes or
stream probes. Next review the signed Trixie archive closure against
the saved package inventory and identify comparable workload history
before proposing a longer observation or native staging.

### Trixie closure and workload history

December 14, 2026 CST. Approval d8852e3d-d127-4921-82c0-608a72d11267
covered local signed dependency qualification and historical review.
W-003, W-006 and W-042 remain open for native evidence. No SSH, host
staging, installation, service or Cloud action.

Verified the [pilot inventory receipt](#pilot-read-only-baseline) and
reconstructed 841 installed package identities. Isolated ARM64 APT used
Netdata stable and Debian Trixie main, security, updates and backports.
The controller Ubuntu package index supplied the Debian keyring digest.
The Bookworm archive signature authenticated the Trixie keyring package.
Rechecked all four Debian releases with that keyring. All five package
indexes matched signed SHA-256 and size. APT recorded zero for both
updates. The second command wrapper reported exit 1 despite the retained
zero APT status. Independent signature and content checks covered the
resulting lists.

Netdata served the [same November 19 index](#w-003-public-repository-recheck-2026-12-14)
without Valid-Until. The pinned primary signature verified. Standalone
gpgv returned 2 because a second signature lacked public key
F9177B5265F56346. No additional key was trusted. All three root hashes
matched the [manifest](../../netdata/manifests/packages.yaml). Refresh
and compare again at native admission.

Reconstructed installed metadata from exact signed name, version and
architecture matches for 734 packages. The remaining 107 retain only
observed identities. Both identity-only and enriched simulations
selected identical ordered install and configuration actions. Ignore
the differing unrelated pending-upgrade counts. Raspberry Pi and Webmin
indexes, native APT preferences and full installed control records were
not available in the snapshot. No native transaction is inferred.

| Projected additions | Version |
| --- | --- |
| Netdata Agent, user, dashboard and 14 plugins including Go and systemd journal | 2.13.0 |
| libbson-1.0-0t64, libmongoc-1.0-0t64 | 1.30.4-1+deb13u5 |
| libmongocrypt0 | 1.13.2-1+deb13u2 |
| libnetfilter-acct1 | 1.0.3-4+b3 |
| libsnappy1v5 | 1.2.2-1 |
| libutf8proc3 | 2.9.0-1+b2 |

23 additions, no upgrades or removals. Verified all 175,504,006 archive
bytes by signed index digest, identity, size, dependency metadata and
payload listing. Installed-Size totals 612,901 KiB before runtime
growth. The repository cache and delta checks passed. The projected
post-install dependency check and reverse simulation removed only the
23 additions in simulation. Compared 18 maintainer script and trigger
entries across 17 Netdata packages with the Bookworm set, all identical.
This cannot establish native first-start containment or successful rollback.

Private w042-closure-1841/receipts.sha256 verified, SHA-256
`b80987f9f2f1c1e03020ed885b062259b8da769098583ec56c5dac4484ed2d26`.
The archive mapping expected.json has SHA-256
`25a899974ef1d12fd73f5ca863e455df61a99ebcfa32d5a4bdab696408bd3e5e`.
Keep the cache private for native comparison. Reconcile selection,
file hashes and recovery inputs before proposing installation.

#### Historical measurements

Three retained Nautobot windows used five-second sampling on an earlier
boot. Times are CST. Private history.log records source hashes and
sample coverage. Available memory is the observed minimum.

| Window | Samples | Duration | Available MiB | Peak °C | Disk writes MiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dec 7 14:01 workload | 363 | 30m 10s | 5984 | 61.84 | 378.09 |
| Dec 7 18:19 lookup | 120 | 9m 55s | 6079 | 51.61 | 66.83 |
| Dec 8 03:18 backup | 564 | 46m 55s | 5868 | 61.35 | 395.42 |

No sampled swap use, throttling or recorded storage errors. Only the
first window measured all five services. Peak memory in MiB was web
626.6, worker 479.9, Beat 218.4, PostgreSQL 227.1 and Redis 25.3.
That workload result was incomplete. The backup window covered the
03:20–03:25 job. Local backup checks passed but the daily receipt lacked
final acceptance. These observations describe resource use only.

Local Parent activation samples include a masked interval. They cannot
represent steady service. No matched full day on both systems was found
in the reviewed records. Do not extrapolate CPU percentiles, disk
growth or safe Agent limits from these windows. Next inspect existing
Munin history for both hosts over the same complete day, including
backup windows. Quantify gaps before requesting any new observation.
No installation authorization requested.

### Matched Munin history

W-006 and W-042 remain open. Approval
5bf08dab-6f24-499b-b7c7-3bd128673081 covered read-only Munin history
on svmf for both hosts. Verified the pinned host key, hostname and
boot continuity. No pilot SSH, configuration change or observer started.
Private w042-munin-1846/receipts.sha256 verified, SHA-256
`c134f354121a5439f472a4fc9753502fa0bc182f87dbdcbf35b0a95e2459b410`.

December 13 18:45 through December 14 18:45 CST, 2026. Used the last
common closed five-minute CPU boundary and excluded the open bucket.
All 25 selected series per host had 288 finite averages. Consolidated
averages cannot rule out shorter gaps or spikes. Duplicate disk series
were identical and counted once. CPU busy excludes idle and I/O wait,
normalized across all cores without double counting guest ticks.
P95 uses nearest rank. Peaks are maxima of five-minute averages.

| Metric | j2-svpi4mf | svmf |
| --- | ---: | ---: |
| CPU mean / p95 / peak | 5.25 / 5.21 / 54.81% | 1.33 / 2.33 / 11.24% |
| Peak CPU I/O wait | 0.18% | 0.76% |
| Minimum free RAM (MiB) | 4771 | 12501 |
| Peak temperature (°C) | 54.92 | 43.36 |
| Peak backing device utilization | 1.23% | 3.39% |
| Approximate writes (GiB) | 10.25 | 58.39 |
| Root usage change (percentage points) | +0.00013 | +0.03648 |

Swap use and paging were zero. The pilot interval ending at 03:25
overlapped the [observed protection job](#pilot-read-only-baseline).
CPU fell to 7.43% in the next interval. Preserve this peak in comparisons.
The Parent series covers the scheduled 02:30 backup window. The RRD
alone does not prove job completion. Its CPU peak was at 15:40.

The [Parent restart](#w-039-activation-outcome) preceded only 21 full
five-minute intervals from 17:00 to 18:45. The earlier day includes
installation, activation and other changes. Munin free RAM differs from
MemAvailable. Writes do not measure retained growth. These series lack
per-service latency, cgroup counters and independent backup outcomes.

For AC-011 retain Munin for the shared host metrics. Before installation
collect the missing measures on both hosts across a matched 24-hour
window with the current Parent and scheduled backups. Include available
RAM, workload and Agent memory, restart and OOM counters, health latency,
backup results and filesystem free bytes. Compare aligned intervals,
report gaps and agree limits before enrollment. Repeat with the pilot
active. Neither window nor installation is authorized by this inspection.

### Pilot observation and comparison preparation

W-043 (In progress, AC-011–012). Approval 37e40d3d-cd67-4f8f-9fce-46f6164a3081
covers preparation only. Can a controller collect matched five-minute
observations across a full day without recording credentials, concealing
missed slots or resuming across reboots? Exercise the schedule, counters,
identity and failure handling locally. Native timing and workload
coverage require a separately authorized observation.

W-044 (In progress, AC-002–003). Can the existing bounded comparison
admit only the reviewed Trixie input and reproduce the projected 46
actions? Exercise the full retained archive set with isolated APT
and reject identity, input and transaction drift. Keep the Parent
path separate. No target staging, index refresh or installation.

### Pilot comparison and observation review

W-044 qualified locally against W-042 on December 14, 2026.
The [offline exercise](../../netdata/tests/qualify_pilot.py) used
isolated APT state, retained signed lists, enriched installed metadata
and the actual comparison staging and simulation code. All 23 archive
digests, three candidates and 46 ordered actions matched. Reversing
the order failed. Local staging input was 237,165,116 bytes. Real
target lists may differ. Verified the five captured source hashes.
The new profile binds all 845 dpkg records including noninstalled
states, rather than just the 841 installed identities.

Private w043-044-preparation/comparison.sha256 binds the repository
reader, payload, manifest and pinned SSH keys. Verified SHA-256
`3ae47ed31e45c71da300e35d800430c6fd50ae5017f274084613dd7620d7282b`.
Input stream 175,886,671 bytes. Header SHA-256
`3c30200da03da49c86637ea7655f0a3345447693e7d911355c0f1803c80c7b8f`.
The [native procedure](../../netdata/docs/OPERATIONS.md#compare-the-trixie-transaction)
still needs actual Trixie policy, cache freshness, effective origins,
SSH transfer, privilege, user-service, space and cleanup verification.
No native result inferred from the controller.

W-043 prepared in the same private directory. The [observation procedure](../../netdata/docs/OPERATIONS.md#collect-the-paired-pre-installation-baseline)
uses input SHA-256
`1672b2d0dee3779a293e4c815555f5e26ee5e5f5058cd511ecb83e929bab4845`.
The earlier backup evidence showed 13 samples with web and scheduler
inactive and seven with all three writers inactive during protection.
Record a protection pause only with the job active or activating and
require recovery at the next slot. Keep database and Redis mandatory.
Native service properties, sampling overhead, workstation continuity,
resource headroom and actual backup coverage remain unmeasured.

Sixteen focused tests passed including a simulated 24-hour schedule,
late slot, wrong identity, boot drift, source and inventory drift,
transfer digest failure and protection state checks. No target contact,
reservation, scheduled work, package change or live authority consumed.
Next request the [bounded native comparison](PLAN.md#pre-installation-limits)
before starting a separately approved measurement window.

Validation note. The secret scanner initially classified the known_hosts
file digest as an API key. Verified its provenance and clarified the
constant name. Recomputed the observation digest and reran the tests.
Markdown, diff and working-tree secret checks passed. Workspace vexp
verification was unavailable at the non-Git parent and named no tests.

### Pilot native comparison outcome

W-044 resolved for the inspected package state. Approval
9e9db91c-2165-4b1d-9f0d-f5b2ac0953f0 consumed once against the
[reviewed comparison digest](#pilot-comparison-and-observation-review).
December 14, 2026, 18:57:02–18:57:22 CST. Rechecked all five signed
release and package index pairs in separate controller state. Bytes
matched the retained closure. Verified source, pinned host keys,
stream header and all 27 input members before SSH.

The ARM64 Trixie target selected 2.13.0 for all three roots. Native
offline simulation matched all 46 ordered actions for the [23 reviewed
additions](#trixie-closure-and-workload-history), zero upgrades and
zero removals. Controller delta verification passed independently.
Staging inputs totaled 337,957,970 bytes. SSH returned zero with empty
stderr after 20.22 seconds. The private stage was removed. Boot,
package state and APT fingerprints matched at exit. Munin and all five
Nautobot units passed both active-state checks.

Private w043-044-preparation/native.receipts verified, SHA-256
`377d45b30b942cc3cbb6e72ebe870ffcc4eed2b5a7e5d57e99def8c936154046`.
No installation, target index refresh, configuration change, restart
or rollback. Revalidate at installation admission. W-043 remains
unstarted. Its separate approval would cover one pre-installation
observation under the [existing limits](PLAN.md#pre-installation-limits).

### Paired baseline observation

W-043. Approval fd8baa59-9ac9-4ee3-8523-89dcea307e66 consumed once
at 18:59:18 CST on December 14, 2026. Verified both repository sources
and the [approved input digest](#pilot-comparison-and-observation-review)
before launch. The private w043-044-preparation/observation.jsonl header
binds 19:00 CST December 14 through 19:00 CST December 15. The outer
deadline is 19:05:18 CST December 15. Review observe.status, observe.end,
observe.stdout and observe.stderr with the paired records. Do not replay
on a missing controller handle or infer acceptance from elapsed time.

The first paired record at 19:00 CST passed. Both hosts returned HTTP
200 over both address families, with zero failed system units and no
throttling flags. All five pilot workloads were present. Verified one
active workstation controller after admission. Shell session 46755
owns the foreground run. Keep the workstation awake and connected.
The controller records its own exit status. Review 289 pairs and both
backup outcomes after exit or inspect partial evidence on an early
stop. No installation or automatic successor is authorized.
