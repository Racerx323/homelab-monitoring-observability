# Work ledger for the Netdata fleet

## Current position

December 25 evening. W-015. [Parent rotated and all four streams recovered](RESULT.md#december-25-parent-rotation). The two-minute check failed.

December 25 evening. [Cloud check](RESULT.md#december-25-cloud-check) passed for all five enrolled nodes.

December 25 evening. [Five nodes verified](RESULT.md#december-25-evening-inventory). Two NTP profiles remain outside the enrolled set.

December 25. [W-060 evidence](RESULT.md#december-25-integration-coverage)
and [rollout](RESULT.md#w-060-rollout) cover all five hosts and both resolvers. W-058 remains accepted for Caddy.
Use the [shared HA checks](../../../homelab-server-configs/Caddy/docs/OPERATIONS.md#keepalived-preflight).

[Parent rules installed, weekly service recovered](RESULT.md#december-24-held-release-and-health-checks). [Parent transitions passed](RESULT.md#december-24-silent-alert-verification). Patch acceptance remains open.

December 24. [Version 2.13.1 is live](RESULT.md#december-24-agent-upgrade)
on J1-SVMF and four Children. [Both proxies accepted](RESULT.md#december-24-proxy-acceptance). W-057 covers nine containers in three
stores. The Pi 3 is enabled and reporting. Keep 18 package holds per
host between attended upgrades.

December 24. Aaron [accepted the measured pilot](RESULT.md#december-24-pilot-disposition)
with the documented AC-011 and AC-012 limits. W-053 is resolved.
Aaron provisionally approved expansion. The [memory review](RESULT.md#december-24-expansion-decision) follows independently. [AC-013 passed](RESULT.md#ac-013-recovery). Remaining hosts need individual review.

December 20. [W-051 passed](RESULT.md#w-051-december-20-verification).
All five chart pairs continued or recovered across normal protection.
The scheduled freshness check passed. Aaron confirmed the reminder and
its completed definition was retired. [W-052 reconciled](RESULT.md#w-052-december-20-reconciliation). The December 24 decision below supersedes the prior hold on pilot acceptance.

- December 16, 2026 at 00:35 CST. [Pilot enrolled](RESULT.md#persistent-pilot-enrollment) on j2-svpi4mf. Active and enabled. Aaron accepted response and review. No second start or fleet rollout.

[W-053 corrected day](RESULT.md#w-053-corrected-day) reviewed December 20.
Workload coverage and paired end checks passed. Reminder retired.

## Next action

W-015. Aaron monitors the July 5, 2027 expiry. Before the next rotation review the observed recovery timing and current peer set. Never restore the exposed key.

Apply the [node review](../../netdata/docs/OPERATIONS.md#node-integration-review) before every installation. Recheck the restricted job at the next socket recreation.

W-059. [No patch delta](RESULT.md#december-25-evening-inventory). Aaron to check the [weekly run](RESULT.md#w-059-scheduler-admission)
on December 28 at 09:15 CST or the next waking catch-up. Keep WSL running.
Verify all five results before relying on coverage. Notification verified the one-time reminder.
Check the user journal promptly if missed. Qualify the first attended
patch wave separately.
W-057. [Cloud zero dimensions verified](RESULT.md#w-057-zero-readback). Recheck at workload changes. [W-058 passed](RESULT.md#december-24-proxy-acceptance).
W-006 retains the training and memory comparison, including Pi 3 swap activity.
Review Parent memory on December 31 at 18:15 CST. If missed, read retained
metrics promptly and note any gaps. Verify reminder delivery and retire
the unchanged definition under Notification W-028. [W-056 retained Cloud and dashboard access](RESULT.md#w-056-parent-access).

## W-051 attended change

December 19. Aaron approved the proposed deployment, verification and
conditional recovery in chat. One enrolled Child configuration update
using the reviewed pair in `w051-20261219.fvUz5htt`, with private backup,
Child restart, diagnostics, conditional restoration and read-only review
through December 20 protection and freshness. Parent read-only.
No backup, notification, Nautobot or rollout changes. Consumed once at 15:08 CST. Read-only verification remains authorized.
The masked diagnostic requires an inactive Child. Use the enrolled
procedure and test its active-state guard and reverse replacement locally
before applying. A local test cannot establish Agent rediscovery.

## W-051 replacement coverage

The operator reports daily Kuma outages around 03:20–03:25 CST during
scheduled protection. The intended writer pause explains the interruption.
Missing charts after recovery are the defect. The original renderer test
only compares admission paths. Extend it to check replacement IDs,
unrelated paths and unchanged defaults. Check the native matcher once
against the rendered rules. Only a real protection cycle can establish
Agent rediscovery and recovery.

## Managing the change record

- [PLAN.md](PLAN.md) governs scope, criteria, limits and recovery.
- WORK.md owns tasks, decisions and execution authority across monitoring, server configuration, documentation and DNS.
- [RESULT.md](RESULT.md) owns observations, failure history, evidence and acceptance.
- [Architecture](../../netdata/docs/NETDATA_DEPLOYMENT_PLAN.md) and [operations](../../netdata/docs/OPERATIONS.md) own permanent guidance.
- [Fleet inventory](../../../homelab-server-configs/inventory/prod/groups/netdata.yaml) and [DNS ownership](../../../homelab-dns/Unbound/docs/host-record-deployment.md) remain with their maintainers.

## Tasks and findings

| ID | Task or finding | Acceptance/scope link | State | Closure requirement | Disposition / result link / follow-up |
| --- | --- | --- | --- | --- | --- |
| W-001 | Foundation and guides | [AC-001](RESULT.md#acceptance-results) | Resolved | Resolve inventory ownership and validate definitions | Updated. Design and operator paths established. [Result](RESULT.md#foundation) |
| W-002 | Fresh commissioning | [AC-002](RESULT.md#acceptance-results) | In progress | Prove opt-in install on fresh and existing hosts without changing NTP or import identity | Outstanding. Preserve the original Nautobot import projection. [Result](RESULT.md#foundation) |
| W-003 | Signed packages | [AC-002,AC-003](RESULT.md#acceptance-results) | Resolved | Verify signed closure and first-start controls on both releases | Updated. Both native closures and contained installations passed. Fleet rebuilds remain W-002. [Result](RESULT.md#pilot-installation-attempt) |
| W-004 | Parent readiness | [AC-003–AC-007](RESULT.md#acceptance-results) | Resolved | Verify Parent identity, storage, TLS, listeners and access boundaries | Already covered. Child-specific enforcement remains W-041. [Result](RESULT.md#parent-acceptance) |
| W-005 | Cloud and collectors | [AC-008–AC-010](RESULT.md#acceptance-results) | In progress | Verify Room, authorized journal, application metrics, health and trained models | Outstanding. W-037 and W-041 cover gaps. [Result](RESULT.md#parent-acceptance) |
| W-006 | Capacity and reconnect | [AC-011–AC-013](RESULT.md#acceptance-results) | In progress | Measure enrolled day, interruption and backfill at agreed limits | Baseline limitations accepted. [Runtime comparison](RESULT.md#w-053-corrected-day) available. [Interruption and backfill passed](RESULT.md#ac-013-recovery). Memory review due December 31. [Result](RESULT.md#w-043-reassessment) |
| W-007 | Fleet rollout | [AC-014](RESULT.md#acceptance-results) | In progress | Accept eligible hosts individually and reconcile inventory | Pilot accepted with limits. [Three offline transactions](RESULT.md#remaining-child-package-review) verified. [Pi 3 enrolled](RESULT.md#december-24-agent-upgrade). [Both proxies accepted](RESULT.md#december-24-proxy-acceptance). [Review both NTP profiles](RESULT.md#december-25-evening-inventory) after W-008. |
| W-008 | Closeout | [AC-015](RESULT.md#acceptance-results) | In progress | Resolve every required criterion and review residual risks | Outstanding. Results now tracked as work proceeds. [Result](RESULT.md#completion-decision) |
| W-009 | Repository trust | [AC-002](RESULT.md#acceptance-results) | Resolved | Resolve signature ambiguity without expanding trust | Already covered. Require scoped APT verification. [Result](RESULT.md#w-045-signed-refresh) |
| W-010 | Journal package | [AC-002,AC-009](RESULT.md#acceptance-results) | Resolved | Pin separate journal and Go roots in both suites | Updated. Verify journal access under W-005. [Result](RESULT.md#foundation) |
| W-011 | Scanner scope | [AC-001](RESULT.md#acceptance-results) | Resolved | Classify all 18 initial alerts | Not applicable. Generated index matches excluded from publication. [Result](RESULT.md#foundation) |
| W-012 | Debian candidate | [AC-002](RESULT.md#acceptance-results) | Resolved | Distinguish distro package from signed upstream roots | Already covered. Native delta reviewed. [Result](RESULT.md#w-012-dependency-comparison) |
| W-013 | Webmin identity | [AC-004](RESULT.md#acceptance-results) | Resolved | Identify configured certificate path | Already covered. Configured miniserv certificate inspected. [Result](RESULT.md#parent-tls) |
| W-014 | Parent archive integrity | [AC-002](RESULT.md#acceptance-results) | Resolved | Check every addition against authenticated metadata | Already covered. Full-cache check passed. [Result](RESULT.md#w-012-dependency-comparison) |
| W-015 | Wildcard lifecycle | [AC-004](RESULT.md#acceptance-results) | In progress | Prove handoff, served chain, renewal and recovery | [Renewal and stream recovery verified](RESULT.md#december-25-parent-rotation). Retain expiry follow-up with Aaron and review the short observation bound before reuse. |
| W-016 | First start | [AC-002](RESULT.md#acceptance-results) | Resolved | Prevent maintainer scripts from starting svmf | Updated. Persistent masks and temporary denial verified. [Result](RESULT.md#parent-installation) |
| W-017 | Caddy deployment | [AC-004,AC-005](RESULT.md#acceptance-results) | Resolved | Verify peer deployment, TLS and recovery | Updated. Both proxy nodes accepted. [Result](RESULT.md#browser) |
| W-018 | DNS publication | [AC-004](RESULT.md#acceptance-results) | Resolved | Prove ordinary dual-stack resolution and failover safety | Updated. Preserve rejected preflight and corrected attempt. [Result](RESULT.md#browser) |
| W-019 | Browser authorization | [AC-004,AC-005,AC-009](RESULT.md#acceptance-results) | In progress | Verify return, logout, cancelled sign-in retry and protected queries | [Cloud journal passed](RESULT.md#december-25-evening-inventory). Browser Back and retry reached sign-in. Verify the signed-in role and journal. [Result](RESULT.md#browser) |
| W-020 | Certificate validator | [AC-004](RESULT.md#acceptance-results) | Resolved | Exercise wrong name, key and chain rejection | Updated. Handoff checks precede transfer. [Result](RESULT.md#parent-tls) |
| W-021 | Renewal owner | [AC-004](RESULT.md#acceptance-results) | Resolved | Identify provider and responsibility for Parent key material | Already covered. Aaron supplies approved wildcard files. [Result](RESULT.md#parent-tls) |
| W-022 | Parent review | [AC-002,AC-003](RESULT.md#acceptance-results) | Resolved | Bind only svmf inputs to the approved version | Already covered. Historical binding only. [Result](RESULT.md#parent-installation) |
| W-023 | Package caller | [AC-002,AC-013](RESULT.md#acceptance-results) | Resolved | Verify complete cache, policy lifecycle and rollback boundary | Updated. Local controls and Parent readback verified. [Result](RESULT.md#parent-installation) |
| W-024 | Inventory digest alert | [AC-001](RESULT.md#acceptance-results) | Resolved | Determine whether flagged hash contained credentials | Not applicable. Identified public inventory marker digest. [Result](RESULT.md#foundation) |
| W-025 | Extra archive | [AC-002](RESULT.md#acceptance-results) | Resolved | Reject unrelated helpers in the install cache | Updated. Dedicated cache and exact membership. [Result](RESULT.md#parent-installation) |
| W-026 | Target key access | [AC-004](RESULT.md#acceptance-results) | Resolved | Reject unexpected readers before key transfer | Updated. Parent-only access checks verified. [Result](RESULT.md#parent-tls) |
| W-027 | Parent native delta | [AC-002](RESULT.md#acceptance-results) | Resolved | Compare complete selection with installed state | Already covered. Parent comparison consumed. [Result](RESULT.md#w-012-dependency-comparison) |
| W-028 | Recovery binding | [AC-013](RESULT.md#acceptance-results) | Resolved | Bind original state and limit reversal to known additions | Already covered. Parent controls restored, package reversal unexercised. [Result](RESULT.md#w-028-and-w-029-transaction-binding) |
| W-029 | Contained Parent install | [AC-002,AC-013](RESULT.md#acceptance-results) | Resolved | Verify package set, masks and service continuity | Updated. Never replay the first-install play. [Result](RESULT.md#parent-installation) |
| W-030 | Access checker alert | [AC-001](RESULT.md#acceptance-results) | Resolved | Trace scanner match to the reviewed checker | Not applicable. Source identity verified. [Result](RESULT.md#foundation) |
| W-031 | Cloud registration | [AC-003,AC-005,AC-008,AC-012](RESULT.md#acceptance-results) | Resolved | Confirm intended identity, restart and durability | Already covered. Accepted on W-039. [Result](RESULT.md#parent-acceptance) |
| W-032 | Listener TLS | [AC-004,AC-006](RESULT.md#acceptance-results) | Resolved | Check SNI, chain, proxy sources and bearer denial | Already covered. Actual sender test stays W-041. [Result](RESULT.md#parent-tls) |
| W-033 | Bootstrap isolation | [AC-003,AC-005](RESULT.md#acceptance-results) | Resolved | Prove effective containment before LAN exposure | Updated. W-034 failure corrected and retested. [Result](RESULT.md#w-035-statsd-correction) |
| W-034 | Initial activation | [AC-003,AC-005](RESULT.md#acceptance-results) | Resolved | Account for first start and containment | Not applicable. Failed attempt closed by recovery and W-035. [Result](RESULT.md#w-034-activation-outcome) |
| W-035 | StatsD | [AC-003,AC-005,AC-012](RESULT.md#acceptance-results) | Resolved | Eliminate TCP and UDP 8125 listeners | Updated. Both roles disable StatsD. [Result](RESULT.md#w-035-statsd-correction) |
| W-036 | Second activation | [AC-003,AC-008](RESULT.md#acceptance-results) | Resolved | Reconcile incomplete restart checks and recovery | Not applicable. Preserve failure and superseding W-039. [Result](RESULT.md#parent-acceptance) |
| W-037 | Collector coverage | [AC-009,AC-010,AC-012](RESULT.md#acceptance-results) | In progress | Verify advancing Apprise and Mailrise counters and training | [Cloud and native CPU advanced](RESULT.md#december-25-evening-inventory). Check aligned intervals and training. [Result](RESULT.md#parent-acceptance) |
| W-038 | Activation reassessment | [AC-003,AC-008](RESULT.md#acceptance-results) | Resolved | Correct observation sequence before new attempt | Updated. W-039 demonstrated retained chart points. [Result](RESULT.md#parent-acceptance) |
| W-039 | Parent activation | [AC-003,AC-008,AC-012](RESULT.md#acceptance-results) | Resolved | Verify restart, charts, enablement and cleanup | Already covered. Parent scope only. [Result](RESULT.md#parent-acceptance) |
| W-040 | Shutdown diagnostics | [AC-012](RESULT.md#acceptance-results) | Resolved | Assess recurring TLS and shutdown symptoms | Not applicable. No onboarding blocker, reopen on recurrence. [Result](RESULT.md#parent-acceptance) |
| W-041 | Pilot enrollment | [AC-005–AC-010](RESULT.md#acceptance-results) | In progress | Prove isolated peer, verified streaming, log access and metrics | Updated. Renderer tests alone could not establish installed key continuity. Private comparison and [live receiver](RESULT.md#receiver-attempt) passed. Interval replay passed with explicit masked and active states. HTTP parser rejected the raw dashboard denial. Exact raw denial checks rejected swapped responses. Pilot stopped and remasked after missing workload charts. [W-048 and remaining checks](RESULT.md#child-activation). [Local sender trial](RESULT.md#w-041-sender-trust-trial) passed. [Attended checks and recovery passed](RESULT.md#w-041-attended-outcome). [Persistent enrollment](RESULT.md#persistent-pilot-enrollment) started. W-053 accepted with limits. AC-010 training review remains open. |
| W-042 | Pilot readiness | [AC-002,AC-010–AC-014](RESULT.md#acceptance-results) | Resolved | Measure baseline and reconcile package and owner limits | Already covered. Baseline and owner limits reconciled for installation. Runtime overhead remains W-006. [Result](RESULT.md#pilot-installation-attempt) |
| W-043 | Baseline disposition | [AC-011,AC-012](RESULT.md#acceptance-results) | Resolved | Account for early stop and agree comparison evidence | Not applicable. Aaron accepted incomplete coverage without replay. [Result](RESULT.md#w-043-reassessment) |
| W-044 | First pilot comparison | [AC-002,AC-003](RESULT.md#acceptance-results) | Resolved | Verify original ordered actions and unchanged state | Not applicable. Passed for the former inventory only. [Result](RESULT.md#trixie-closure-and-workload-history) |
| W-045 | Combined masked installation | [AC-002,AC-012,AC-013](RESULT.md#acceptance-results) | Resolved | Qualify one conditional caller and recovery, then verify contained installation | Updated. One conditional attempt passed through cleanup. No package reversal exercised. [Result](RESULT.md#pilot-installation-attempt) |
| W-046 | Record reconciliation | [AC-015](RESULT.md#acceptance-results) | Resolved | Preserve all IDs and prior decisions, verify criterion coverage and links | Not applicable. Documentation only. Original records retained privately. All task IDs, criteria and local links checked. [Result](RESULT.md#record-migration) |
| W-047 | Ansible fact compatibility | [AC-002](RESULT.md#pilot-installation-attempt) | Open | Verify explicit facts in pilot and shared foundation checks before changing controller defaults | Outstanding. Monitoring and foundation owners must qualify the same assertions with implicit facts disabled. |
| W-048 | Rootless workload coverage | [AC-009](RESULT.md#w-041-attended-outcome) | Resolved | Select only the five Nautobot payloads and compare advancing CPU and memory to native readings | Updated. Historical samples alone could not test the selector. [Offline qualification](RESULT.md#w-048-workload-qualification) passed against captured paths and tagged defaults. All five live chart pairs matched two intervals. Refresh identities before future use. |
| W-049 | Native database metrics | [AC-016](RESULT.md#acceptance-results) | Resolved | Aaron withdrew the original requirement for native PostgreSQL and Redis metrics | [Cancelled](RESULT.md#w-049-cancellation) after the [identity check](RESULT.md#w-049-pilot-identity-inspection) and [interface review](RESULT.md#w-049-pinned-interface-review). No live jobs to remove. W-048 retains workload CPU and memory. |
| W-050 | Diagnostic exit status | [Attended outcome](RESULT.md#w-041-attended-outcome) | Retired | Preserve discrepancy for any future diagnostic maintenance | Outer exit 1 remains unexplained. Enrollment does not use this caller. |
| W-051 | Payloads across backup | [December 20 verification](RESULT.md#w-051-december-20-verification) | Resolved | Monitoring verified all three replacements and both unchanged workloads | Normal protection and freshness passed. Preserve the original gap under W-052. |
| W-052 | Native 24-hour review | [Reconciliation](RESULT.md#w-052-december-20-reconciliation) | Resolved | Monitoring reviewed original day and Kuma evidence | Review complete with coverage failure. Acceptance transferred to W-053. |
| W-053 | Post-correction evidence | [December 24 disposition](RESULT.md#december-24-pilot-disposition) | Resolved | Aaron and Monitoring | Measured day accepted with limits. Preserve W-006 memory review. |
| W-054 | Codex access to Parent history | [Assessment](#w-054-codex-access-to-the-netdata-parent) | Resolved | Monitoring and workstation maintainers | Aaron approved all read-only MCP data. Cloud preferred. |
| W-055 | Cloud MCP pilot | [Qualification](RESULT.md#w-055-netdata-cloud-mcp-pilot) | Resolved | Monitoring and workstation maintainers | Local integration enabled. See [recovery](../../netdata/docs/CODEX_MCP.md#recovery-and-retirement). |
| W-056 | Local MCP reassessment | [W-053 access gap](RESULT.md#w-053-corrected-day) | Resolved | Monitoring and workstation maintainers | [Keep Cloud and dashboard](RESULT.md#w-056-parent-access). Reopen on a repeated unmet stream evidence need. |
| W-057 | Podman monitoring | AC-017 | In progress | Monitoring to verify all three stores, missing workload detection and Parent parity. Keep API sockets private. | [Eight containers live](RESULT.md#first-workload-deployment). [Pi 3 verified](RESULT.md#december-24-agent-upgrade). [Six clear instances](RESULT.md#december-24-held-release-and-health-checks). [Parent missing, stale and recovery verified](RESULT.md#december-24-silent-alert-verification). Current [Cloud dimensions verified](RESULT.md#w-057-zero-readback). Review Pi 3 swap with W-006. |
| W-058 | Caddy monitoring | AC-018 | Resolved | Monitoring and Caddy to verify both proxies, bounded labels, freshness and HA continuity before acceptance. | [Offline selection verified](RESULT.md#remaining-child-package-review). [Port-specific source test passed](RESULT.md#w-058-source-qualification). [Temporary policy and package simulations passed](RESULT.md#w-058-live-source-review). [Both policies installed](RESULT.md#december-24-persistent-source-policy). [Both proxies and HA verified](RESULT.md#december-24-proxy-acceptance). Resource trend stays with W-006. |
| W-060 | Integration coverage | AC-019 | Resolved | Monitoring and DNS. Five hosts reviewed. | [Both resolvers verified](RESULT.md#w-060-rollout). Aaron accepted reset intervals. |
| W-059 | Held Agent updates | AC-014 | In progress | Monitoring, medium. Held releases can be missed. | [Checker and command](RESULT.md#december-24-held-release-and-health-checks) implemented. Timer restored after SSH identity correction. [Five-host check passed](RESULT.md#december-24-proxy-acceptance). Verify next weekly result and first approved patch wave. |

### W-006 prior offline evaluation review

W-043 has no installed Child and the attended receipts span minutes.
Use both to check cost calculations. In local tests remove a slot,
reset a counter and change the invocation to prove the report cannot
bridge gaps. Preserve failed availability separately from measured cost.
No simulated result can establish capacity, independent supervision or
a complete day. Stop at offline evidence.

### W-041 attended caller qualification

The separate helpers cannot prove start consumption, deadline routing or
recovery after a partial change. Exercise the actual caller locally with
controlled clocks, responses and temporary files. Check the successful
sequence and distinct failures at the mutation and recovery boundaries.
Stop before SSH. Live service and console observations remain separate.

### W-041 and W-048 local procedure qualification

Earlier samples lack full IDs and monotonic timing. Existing installation
checks cover steady phases only. Exercise the shared checks locally with
controlled /proc and cgroup inputs, explicit phase changes and a private
temporary configuration file. Check one complete sequence and failures
for identity, timing, limits and unsafe restoration. Stop at local file
readback. These checks cannot establish live identity or chart coverage.

[Local procedure checks](RESULT.md#w-041-and-w-048-local-procedure-checks)
passed. Preserve native uncertainty and the consumed start.

### W-041 sender qualification

The earlier probe could not establish how the packaged Agent handles a
rejected certificate. Run that sender on isolated loopback with disposable
trust and a disposable identity. Compare a trusted STREAM request with
rejection before application data under unrelated trust. Stop there.
This cannot establish the negotiated production session or host capacity.

The first isolated process exited before connecting. Adding the missing
package web and plugin directories allowed TLS 1.3. The first 256 bytes
did not satisfy the assumed direct STREAM check. The binary also contains
a stream_info request. Reassess framing, startup, API availability and
shutdown together. Use the same endpoint and key across trust cases,
classify the first complete request, account for discovery separately
and require a peer certificate alert before any data in the negative
case. Never infer accepted streaming from discovery or a successful TLS
handshake. No pilot operation or live successor is involved.

The untrusted peer completed TLS and received zero application bytes.
The sender reported certificate error 20 and rejected stream discovery.
The assumed handshake alert is too early for this build. Require both
zero bytes and explicit Agent rejection. Keep the trusted control,
API and shutdown checks. No change to production acceptance.

### W-049 fixture reassessment

Two disposable starts ended before collector admission. Both container
pairs were removed. Redis reached its socket. PostgreSQL exited during
bootstrap. The first check saw a temporary socket. The second captured
the failed bootstrap connection. The pinned entrypoint clears PGHOST
during setup. Use its standard socket directory, require the final server
as PID 1 and verify SCRAM, client login, sample data and denied access
before evaluating charts. Check delivery, rotation and disposal separately.
The third trial passed SCRAM, version and denial checks. Only one job
registered with repeated module flags and the standalone plugin awaited
Agent enablement. A two-job local check with absent sockets proved both
enable commands reached their connection checks. Use the actual job
registration and enable protocol, then check per-job measurements.
No production action or independent evidence of host readiness.

The initial slow-query count cannot prove scheduled repetition.
One 318-second collection verified two bloat queries and recorded
the collector output offsets around native reads. That interval check is closed. It cannot establish pilot capacity.

Round 7 shared a UID and sampled Redis memory at different connection
counts. Neither observation proves cross-identity access or explains
the extra client. Extend the disposable fixture once to compare mapped
UIDs, directory and socket modes, reconnect after restart and memory
with a reference connection held open and closed. Stop at local proof.
Reject excess access or missing post-restart metrics. Keep target
identity mappings and host capacity outside this result.

Round 8 proved socket recreation and distinct service UIDs. The Agent
still ran as the Podman owner. Test a separate unprivileged mapped
collector UID with only read-only mounts. Reject accessible secrets or
directory writes. Compare adjacent INFO requests on the same connection
to isolate request format from connection costs. Round 10 completed this test. No production inference.

## Execution record

All historical times are CST. The [record migration](RESULT.md#record-migration)
preserves the exact decisions, expiry, correction limits, private manifest
references and attempt identities. No prior attempt carries retry authority.

| Attempt and target | Decision and effects | Authority state | Result |
| --- | --- | --- | --- |
| W-041 and W-052, j2-svpi4mf with svmf read-only | [Enrollment decision](PLAN.md#pilot-enrollment-decision) approved with attendance, startup at boot, diagnosis and conditional containment | Consumed at 00:23:04 CST, December 16. No replay | [Handoff at 00:35 CST](RESULT.md#persistent-pilot-enrollment). Private w052-enroll.ufVmI8aq. |
| W-041 and W-048, j2-svpi4mf with svmf read-only | [Attended procedure](../../netdata/docs/OPERATIONS.md#attend-one-pilot-overlay-trial) | Consumed at 23:18:25 CST, December 15 | [Checks and restoration passed](RESULT.md#w-041-attended-outcome). W-050 tracks outer status. |
| W-027, svmf | December 14 native selection only | Consumed | [Comparison](RESULT.md#w-012-dependency-comparison) |
| W-029, svmf | December 14 contained install with protected handoff | Consumed | [Installation](RESULT.md#parent-installation) |
| W-034, svmf | First start and Cloud claim | Consumed | [Contained](RESULT.md#w-034-activation-outcome) |
| W-036, svmf | Reconnect corrected Agent without new claim | Consumed | [Recovered](RESULT.md#parent-acceptance) |
| W-039, svmf | Attended restart and enablement | Consumed | [Accepted](RESULT.md#parent-acceptance) |
| W-017, pihole0 then pihole00 | December 14 paired proxy release | Consumed | [Proxy](RESULT.md#browser) |
| W-018, DNS v1 then v2 | Separate approvals for preflight and corrected publication on pihole00 then pihole0 | Both consumed | [DNS](RESULT.md#browser) |
| W-019, LAN | Authenticated VIP and ordinary DNS sessions | Consumed | [Browser](RESULT.md#browser) |
| W-042, pilot and Parent | Read-only inspection and Munin history | Consumed | [Baseline](RESULT.md#pilot-read-only-baseline) |
| W-044, pilot | December 14 native comparison only | Consumed | [Selection](RESULT.md#trixie-closure-and-workload-history) |
| W-043, pilot and Parent | December 14–15 observation, followed by separate read-only diagnosis | Consumed | [Early stop](RESULT.md#w-043-reassessment) |
| W-045, pilot | December 15 limits and short inspection | Inspection consumed, limits retained | [Admission](RESULT.md#pilot-admission-inspection) |
| W-045, workstation | Aaron approved refreshed inputs and combined qualification only | Local work only | [Qualification](RESULT.md#combined-child) |
| W-045, pilot installation | One attended conditional installation including recovery. w045-proposal.IATw7V6e, approved at 20:16:57 CST | Consumed | [Live attempt](RESULT.md#pilot-installation-attempt) |
| W-041, workstation | Aaron requested local preparation using the W-045 handoff | Local review complete. Live receiver and Child activation separately unapproved | [Review](RESULT.md#pilot-receiver-review) |
| W-041, svmf receiver | [Single attended proposal](PLAN.md#w-041-receiver-decision), private w041-receiver.gwPIqvHP | Aaron confirmed attendance and approved one attempt on December 15. Consumed on admission. Accepted and cleaned up | [Live result](RESULT.md#receiver-attempt) |
| W-041, pilot | Aaron approved activation after receiver acceptance and confirmed attendance on December 15. Private w041-child.Bp361qdo | Consumed at 21:08:26 CST. Containment verified. No boot enablement or unattended evaluation | [Attempt](RESULT.md#child-activation) |
| W-049, pilot inspection | Aaron approved read-only SSH on j2-svpi4mf only | Consumed. No changes | [Inspection and stop](RESULT.md#w-049-pilot-identity-inspection) |
| W-049, local | Aaron requested disposable service qualification only | Complete. No production changes | [Trial](RESULT.md#disposable-database-trial) and [separate identities](RESULT.md#w-049-socket-and-memory-qualification) |

Aaron approved combining the native check with installation on December 15
and authorized local qualification and ledger migration. The decision
references are the combined procedure and W-046 requests in this session.
The [private proposal](RESULT.md#combined-child) binds the working tree,
not just the last commit. Recheck the original proposal and every input.
Only attendance and the agreed start epoch may change before reservation.
Any other difference requires reconciliation. The separate comparison
request is retired. Historical W-044 authority remains consumed.

Approval 8858c7b8-66d0-4060-b38b-a9167f34bcb2 covers one attempt and
bounded recovery on j2-svpi4mf only. Aaron confirmed attendance and
console recovery. Private original and execution identities differ only
in confirmed coverage and start time. Enter by 20:21:57 CST. No activation,
other hosts, automated retry or unattended handoff.

The reservation matched the reviewed execution identity at 20:17:38 CST.
Package entry deadline 20:37:38, holds deadline 20:47:38 and recovery
deadline 21:02:38 CST. The controller warned about deprecated implicit
Ansible facts. W-047 tracks migration before the controller default changes.

The attempt ended at 20:33:54 CST with final readback and cleanup confirmed. No remaining authority. Preserve the private render for W-041.

## Standing limits

Preserve the plan’s acceptance and recovery requirements. No operational
authority carries forward from a dated record.

## Portfolio

```json
{
  "schema": 1,
  "project": "netdata",
  "owner": "homelab-monitoring-observability",
  "status": "in-progress",
  "last_reconciled": "2026-12-25",
  "next_action": "W-059",
  "blocked_by": [],
  "decisions": [],
  "reviews": [{
    "task": "W-059", "due": "2026-12-28", "kind": "review",
    "resume": "2026-12-28T09:15-06:00", "reminder": "verified", "owner": "Aaron",
    "step": "Check the first weekly release run from WSL. No host console needed.",
    "evidence": "Inspect the user journal, SSH agent, five results and pending state. If missed, check the next waking catch-up. Do not replay.",
    "deadline": null
  }, {
    "task": "W-006", "due": "2026-12-31", "kind": "review",
    "resume": "2026-12-31T18:15-06:00", "reminder": "verified", "owner": "Aaron",
    "step": "Resume Codex for the seven-day Parent memory review. No console needed.",
    "evidence": "Compare hourly service anon, boot and service continuity, retention, cache, RAM, swap and OOM events. Separate changes in peer count. Check ML training and Pi 3 swap pressure. Start December 24 at 18:00 CST.",
    "deadline": null
  }]
}
```

## W-054 Codex access to the Netdata Parent

December 20. Aaron approved access to all read-only Netdata MCP data
for portfolio work. [Revised decision](RESULT.md#w-054-netdata-mcp-assessment).
Prefer Cloud to avoid new ingress. W-055 covers credential and client
provisioning, verification and recovery under a separate proposal. No
write access, subscription change or deployment. W-053 remains independent.

## W-055 Cloud integration

December 20. Aaron approved workstation implementation and qualification
with Doppler and all read-only MCP data. No service changes or subscription
changes. Use the local HTTP header helper. Existing chart evidence cannot
test helper failure or header handling. Check a dummy value and refusal
paths locally before live access. Compare authenticated history against
W-051 and W-052. Stop at credential or permission gaps. Preserve W-053.

### December 24 deployment preparation

Aaron requested AC-013, workload installation and enrollment. Before
live admission use an isolated network namespace to verify the exact
pilot-only filter. Existing chart tests cannot prove automatic expiry
after controller loss. Require both families to refuse the stream and
recover without intervention while control traffic continues. Stop
there and keep live reconnect and backfill evidence separate.

The source samples cannot prove installation ownership or recovery.
Use a disposable, network-disabled systemd host to check setgid handoff,
reader denial of writes, atomic replacement, stale reporting and removal
of only the installed files. Do not infer Agent or workload acceptance.

## W-007 installation memory check

The original counter comparison could not distinguish installation spikes
from ongoing swap-out. Aaron accepted temporary installation spikes.
Use the retained counter sequence for a focused regression covering
the phase boundary, continued swap-out and OOM. This verifies the
decision only. Require separate native Kuma and timer observations.

## W-059 held Agent updates

Aaron confirmed weekly notification and one attended fleet command on December 24.
Keep automatic upgrades disabled. Rebase W-006 after the final Parent restart.

December 24. Aaron approved the [Kuma release-checker and upgrade pattern](../../uptime-kuma/docs/OPERATIONS.md#application-release-checks-and-upgrades)
for Netdata. Monitoring owns both deliverables.

1. Check whether existing APT reports include held candidates. Reuse
   verified coverage. Compare every enrolled Agent with its signed stable
   candidate weekly. Send one Apprise fleet summary when updates are
   available and identify any hosts that could not be checked. Verify
   receipt, duplicate suppression and recovery after a failed check.
2. Provide one workstation command that previews the release, exact
   package changes, host order and recovery plan. Default to cancellation.
   Bind one explicit approval to the reviewed wave. Upgrade the Parent
   first, then one Child at a time. Manage APT holds automatically,
   verify service health and streaming before advancing, and stop on drift
   or failure. Report each host's version, hold state and recovery outcome.

Keep installation attended. Verify that cancellation leaves hosts unchanged
and a failed host stops the wave. Retain evidence of an approved upgrade
and restored holds before closing W-059.
