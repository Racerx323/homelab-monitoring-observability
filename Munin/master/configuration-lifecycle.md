# Munin master configuration lifecycle

Munin is a repository-managed production service. The accepted configuration
on svmf is the initial known-good baseline. Its exact bytes are mirrored in
[configs/munin.conf](configs/munin.conf); keep them synchronized after every
accepted change to `/etc/munin/munin.conf`. Preserve existing production host
names and their RRD history. Do not substitute a cleaned-up approximation.

## Baseline import and drift checks

An approved read-only `master-baseline` capture exports the exact config into
owner-private evidence. It pins the previously accepted production SHA-256;
unexpected drift stops export for review. The controller's exclusive receipt,
successful capture, target/spec identity and returned file hash must all match.
No credentials or raw include files are imported into the repository.

Use the [baseline synchronizer](../scripts/sync_master_baseline.py) after that
capture succeeds. It performs no target contact. `check` compares repository
bytes and exits 2 on drift. `import` first scans the exact payload privately
with Gitleaks, rejects destination symlinks and concurrent repository changes,
then atomically replaces the baseline and verifies its bytes.

```bash
python3 -I -B Munin/scripts/sync_master_baseline.py check \
    --directory APPROVED_CAPTURE --sha256 APPROVED_ARCHIVE_SHA256
python3 -I -B Munin/scripts/sync_master_baseline.py import \
    --directory APPROVED_CAPTURE --sha256 APPROVED_ARCHIVE_SHA256
```

Retain the capture timestamp and checksum in operation evidence/history. A local
check proves agreement with that capture, not current live state indefinitely.
No background target access or automatic production overwrite is introduced.

## Reviewed changes and acceptance

Keep deployment candidates separate from the accepted mirror. Pin both the
current production hash and candidate bytes in each sealed operation. Stop on
drift before mutation. Preserve unrelated node sections, native scheduler,
Apache service policy and actual success/submission records.

After successful deployment, require exact installed readback against candidate
bytes, then update the canonical repository mirror from that accepted readback.
After accepted restoration, retain the restored baseline instead. An operation
is not reconciled until the accepted production and repository hashes agree.
Repository changes do not authorize deployment; a live result does not authorize
unreviewed edits. Never reseal or modify consumed execution inputs.

The December 3 replacement registration changed the shared master configuration after contacts were active. Its rollback proof gave the new file a second hard link while the enable marker still pinned the preceding configuration digest. Scheduled polls and graphs continued. The peer reboot on December 5 exposed the mismatch when Munin tried to deliver the CRITICAL and OK transitions. For incremental registration and rollback, follow the [contact lock, marker and proof procedure](../docs/ntp-contact-reviews.md#contact-integrity-after-incremental-master-registration). Validate the installed gate under the Munin account before accepting alert delivery configuration.

## Cache and commissioning candidates

Keep cache policy separate from baseline synchronization. The proposed cache
resolution is direct-RRD operation, using Munin's native empty socket default.
The [candidate renderer](../scripts/qualify_master.py) removes only the reviewed
stale socket directive, preserves unrelated bytes and keeps new contacts `none`.
Do not install a cache daemon to satisfy a stale configuration entry.

Validate that candidate with installed native parser/update/graph code, qualify
actual CGI refresh and node restart/restoration, then seal deployment. Importing
production does not deploy this candidate. Exact message approvals, genuine
scheduled records, native scheduled polling/fresh graphs and delivered alerts
remain independent acceptance gates.

## Contact rebuild order

Start inactive. Verify the nine origins, add ntpviz, then apply the
later disabled registration. Compare unrelated contacts and defaults
before publication. Bind the proof and marker to the final file identity.
On interruption restore only matching inputs under the transaction lock.
Stop on foreign drift. After release run both gate and observer as munin
against reviewed pins before resuming scheduled checks. See
[W-046](../../changes/2026-12-20-munin-contact-assurance/RESULT.md#w-046-rebuild-qualification).

### Replacement route qualification

The [accepted W-047 profile](../../changes/2026-12-20-munin-contact-assurance/RESULT.md#w-047-master-activation)
has 20 routes. The main file alone still shows the original transport
exclusion. Munin merges the replacement include before evaluating limits.
Check both the parsed configuration and the merged scheduled data.

1. Rebuild the initial ten routes as above. Preserve the two-link
   publisher proof. Start with the disabled replacement include and
   the exact Pi 3 include. Install the initial observer before W-047.
2. Use [prepare_replacement.py](../scripts/prepare_replacement.py) with
   Python 3 and GNU patch on the workstation. Pass a new private output
   directory, verified initial marker file, protected master proof path
   and reviewed ready-manifest digest. Use the current machine's
   publication identity. Never reuse a previous operation or marker.
3. The [route patch](replacement-contacts.patch) and
   [include checks](../scripts/replacement_includes.py.in) render the
   accepted after-include, after-helper, after-gate, after-checker and
   after-binding files. These are the active profile. The original
   scripts and example remain the inputs for the preceding stage.
   Compare all five outputs against the approved release. Review any
   include change with both readers. Keep the master and Pi 3 unchanged.
4. Qualify [native limits](../tests/test_replacement_limits.py) and
   [binding recovery](../tests/test_replacement_binding.py) in a
   network-disabled disposable Bookworm master. Use a new reviewed
   single-use operation for activation. Follow the
   [master controls](../../changes/2026-12-20-munin-contact-assurance/PLAN.md#bounded-master-activation).
   Recheck 8 + 8 node selections, four master selections, disabled
   defaults, two scheduled limits cycles and monitor 29. Verify actual
   delivery independently.

For recovery use only the matching reviewed release and its intent.
Restore the prior include, helper, gate, checker, binding and marker as
one set under the lock. Stop on foreign changes. Never reinstall the
initial observer alone over the active profile.
