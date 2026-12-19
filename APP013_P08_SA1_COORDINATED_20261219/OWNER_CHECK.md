# APP-013 / 3A / P08 / SA1 · Owner access before policy changes

**Local proof complete. Live Build on hold.** The owner approved the [bounded engineering correction](CARD.md) after the [December 19 policy check](../APP013_P08_SA1_BQ20_POLICY_VERIFICATION_20261219.md). The 4:47 p.m. Eastern BQ20 entry passed without a decision or dispatch. Its qualification remains historical. No live access, CLI credential action, IAM change, upload, paid Build, deployment, database or customer action occurred. USD 0 authorized.

## Inspect the change

1. Review [backend 6f77aee](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/commit/6f77aee3afcfe03180ffff0c72667a548a9e9d85) in `evidence/APP-013/p08-sa1-release-local-20261129`. In build.py, follow preflight from owner identity and credential horizon through initial resource, policy and quota checks to require_owner_permissions. The runner reuses qualification's exact permission sets with the owner credential before recording a grant intent. It rechecks the bucket fingerprint and remaining submission time before the first edit. Build-principal checks still run separately before any upload.
2. In launch.py and qualification.py inspect the shared response check. It accepts a reordered complete string list, with the existing optional Storage response kind. A missing, duplicate, malformed or additional permission fails closed. In transport.py inspect the HTTPS descriptor and four owner requests. These are one project POST, one bucket GET with repeated permission parameters, one repository POST and one service account POST. The same 21 permissions include all three policy read/write pairs, Build observation and cancellation, tag access and token issuance rights. None of the tests grants access. The journal stores request identifiers and digests, with no new raw permission data.
3. In test_release.py review test_owner_permission_wire_before_grants, test_owner_check_leaves_insufficient_time_before_first_write, test_legacy_build_inventory_excludes_required_owner_check and the maximum-poll case. Inspect [results](owner_results.json) alongside [the offline replay](owner_review.py). The previous receipt validates against its original candidate. Changing only the expected source digest rejects it with QUALIFICATION_BINDING. The old inventory fails BUILD_INVENTORY. No earlier receipt or validator was edited.

## Limits and effectiveness

| Measure | Local result |
| --- | --- |
| Synthetic permission responses | One complete result passed. Each of 21 single omissions and nine malformed, refused, interrupted or late cases stopped before any grant intent, IAM edit, Build token, upload or submission. Insufficient remaining time also stopped before a write. |
| Calls | 36 descriptors. The four new calls replace four forward polling slots. At most 164 forward polls, with the first immediate and the last targeted at 1,336 seconds. Peak success used 16 CLI, 192 HTTPS and one cache read forward. Both cleanup phases retain 12 CLI, 28 HTTPS and one cache read combined. Overall ceilings remain 40 CLI, 220 HTTPS, two cache reads and zero SQL. |
| Timing | The observed request sequence gives 1,000 seconds of nominal call caps and propagation wait through submission in a 1,200-second window. The new gate needs strictly more than 758 seconds from the first edit, measured against both clocks. The margin can be consumed by late entry and local overhead. It guarantees neither latency nor future rights. |
| Recovery | Seven simulated Build paths, two synthetic successes. Late tag denial, slow polling, continued work and both lost-response paths remained unconfirmed. Peak 215 direct HTTPS. Interrupted recovery consumed 318 of 360 independent seconds under modeled call caps. All 15 prior ownership cases matched, including drift, replacement, lost acknowledgements and restart. No real worker, credential or provider was used for the replay. |

## Reproduce without live access

Use the focused governance root with the sibling backend at the linked commit. These commands run synthetic checks only.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B -m tabnanny owner_review.py
python3 -I -B owner_review.py | cmp - owner_results.json
cd "../../signmons-backend-r08-recovery/evidence/APP-013/p08-sa1-release-local-20261129"
python3 -I -B -m tabnanny build.py launch.py qualification.py transport.py test_release.py
python3 -B -m unittest test_release test_qualification test_integration test_lifecycle
cd ../p08-native-entry-local-20261101/source
python3 -B -m unittest test_entry.EntryTests.test_final_source_gate_and_separate_test_provenance
```

The original runner failed the two new permission and time tests with 32 failures across subcases. After correction all 133 tests and the separate native provenance test passed. The first new replay fixture returned working after terminal success. Keeping the terminal response stable during cleanup corrected the fixture. Two successful runs matched byte for byte. Verified 407 path references in ten manifests, all 15 committed files, the local source gates, disabled binding, compilation and indentation. The new SA1 manifest digest is `625ec138eb465df05b4e75b860208b2dc8ea0ef74742c9fa15173f8a16a7496d`.

Architecture, lint and the offline Nest build passed. Client generation took place in a disposable copy with no migration. The sandbox denied temporary HTTP listeners on the first Jest run. Rerunning with local ports allowed passed 134 suites and 2,706 tests, with one suite and three tests skipped. There was no UI, schema or application behavior change requiring browser or database QA.

## Review boundary

The owner permission result is a point-in-time prerequisite. Subsequent loss of access or policy drift can still leave a residual. Keep independent verification, full credential coverage, policy visibility and cleanup evidence mandatory. The three unconditional memberships still have no automatic expiry. The technical checks do not replace a separate one-use decision or authorize an attestation about future access.

Engineering must bind the new source, inventory and timing in a fresh review before any later qualification. Keep timing relative until the owner selects another attended window without overlap. No active schedule. Do not reuse the BQ20 plan, prior access approvals or one-use checks. Withdrawal would revert the runner and pins together and leave the release disabled. No customer milestone advanced. Release DISABLED, AUTH_OUTCOME_UNKNOWN, 3A OPEN, accepted walkthrough 4/8, R1 newly closed 0/27. No scope deviation.
