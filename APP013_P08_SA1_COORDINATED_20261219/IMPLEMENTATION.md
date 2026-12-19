# APP-013 / 3A / P08 / SA1 · Coordinated runner review

**Local implementation complete. Hold live work.** The owner approved implementation and synthetic tests against [the coordinated proposal](README.md) at governance 5e4305fe3021aad7ed4bc8f3526abe9db261bb35. This supersedes the proposal's implementation decision only. Keep the relative two-hour plan unscheduled. Engineering selected the following bounds for review. No scope deviation.

[Backend 847799f6e1a5e2d60abeb1cdc91d8fcae17d0073](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/commit/847799f6e1a5e2d60abeb1cdc91d8fcae17d0073) on `codex/p06-r08-recovery-20260918` builds on f4df7fc. Four existing related prerequisites since e01ef47 cover identity, repository policy preservation and registry qualification. Only build.py, launch.py, transport.py, test_release.py and ten dependent manifests changed in this section. SA1 manifest SHA-256 `ee87c508cbf4232936d75c708ecf5d7df8ffb05b790821b663e05183e5a7405b`. Historical decisions, pinned comparisons and receipts retain their original source requirements. Do not rebaseline them.

## What to inspect

1. In transport.vectors and authorize_native, compare the exact Build inventory and committed decision. An old decision lacks the required coordinatedReview with visibility and cleanup attestations, verified principal and role, account pin, absolute start and purge bounds, and one forward refresh. The attestations require supporting independent evidence. The code checks their values and scope. It cannot establish their truth. No new decision exists.
2. In Build.preflight, the active owner precedes a separate 30-second maximum config-helper request with a 3,570-second minimum lifetime. All three streams go to the null device. The subsequent bare-token result must match the immutable cache with expiry strictly after purge. Independent closeout checks owner, token and cache again without repeating the helper. No real SDK call occurred. A requested lifetime does not establish issuance.
3. Check the [pinned project and account](../APP013_P08_SA1_QUOTA_REMEDY_20261219/assignment.json) and [role record](../APP013_P08_SA1_QUOTA_REMEDY_20261219/ROLE_CREATED.md). The old assignment times and ID are excluded. Require the exact enabled GA single-permission role, service enabled and an exact [v3 explanation](https://docs.cloud.google.com/policy-intelligence/docs/reference/policytroubleshooter/rest/v3/iam/troubleshoot) showing missing allow and no deny for the custom identity. Missing or inconsistent fields stop before grants. This response alone cannot prove complete visibility or eliminate other access boundaries.
4. Compare two [project policy reads](https://docs.cloud.google.com/resource-manager/reference/rest/v1/projects/getIamPolicy) requesting version 3. Inspect project_edit and project_iam for the single [policy write](https://docs.cloud.google.com/resource-manager/reference/rest/v1/projects/setIamPolicy) with version 3, current [etag](https://docs.cloud.google.com/iam/docs/reference/rest/v1/Policy), bindings and etag mask. Only Logs Writer membership and the operation-specific conditional quota binding change. The quota interval is [Build start, purge), or [T+57, T+115) minutes. Other conditions, writers and audits survive. The inverse checks the complete policy, role, exact condition, etag and durable grant fingerprint. Both writes need a changed etag, matching acknowledgement, fresh role and independent policy readback. Only hashes and bounded state enter the private journal. Closeout compares the restored fingerprint including etag. Uncertain writes or drift remain UNKNOWN with no repeat or speculative removal. Cleanup of the bucket and repository is independent.
5. After the 420-second wait, recheck the project and role, then require a single 600-second Build credential and both exact permission sets before any create-only upload. Recheck remaining lifetime before the Build identity reads the source. Preserve generation, archive, digest, provenance and single-submission checks. Observe immediately, then at eight-second monotonic targets through 1,336 seconds, bounded by workEnd. Late or lost responses cannot extend deadlines or authorize resubmission. An owned cancellation is possible. A foreign Build must be left alone.

## Evidence and readiness · December 19, 2026 UTC

Source for every implementation row is backend 847799f. Evidence reviewed at 14:40 UTC. Engineering owns local verification. The owner controls scheduling, visibility evidence, cost and separate one-use decisions. These observations grant no authority.

| Check | Local outcome | Remaining prerequisite |
| --- | --- | --- |
| Runner and typed native transport | 123 tests passed in 79.213 s, including 11 new cases. Synthetic successful and failed reads, exact JSON bodies, discarded output, cache match and expiry, stale role, omitted permissions, concurrent drift, lost acknowledgements, persistence failure, interrupted cleanup, late poll and one-use controls | SDK command behavior, current SDK and configuration pins, key restrictions and real provider serialization UNKNOWN |
| Restart and retention | Independent driver reopened the journal, verified prior state and refused conflicting ownership. Existing local purge, private file and lock checks passed | Actual process exit, current cleanup rights, propagation, IAM visibility, authoritative readbacks and purge UNKNOWN |
| Source and release | Python syntax, tabnanny, SA1, native authority, qualification and committed byte checks passed. All 14 files matched. Release DISABLED | Fresh target, new scoped source review, credential evidence, renewal, qualification, Build and cost decisions absent |
| App regression | Offline disposable build and lint passed. Architecture passed. Jest 134 suites passed, one skipped, 2,706 tests passed, three skipped | No browser, SQL, schema or customer path change. No UI or live database QA. Authentication and payment evidence unchanged |
| Governance | Frozen baseline, cross-repository queue and documentation checks, 25 governance tests and whitespace checks passed | Owner acceptance unchanged |

**Observed synthetic counts** from the same BuildTests fixture and fresh driver closeout, including both phases. CLI internal activity is outside the direct HTTPS count. These are fixture measurements, not a provider traffic forecast.

| Fixture | Forward CLI / HTTPS / cache | Total CLI / HTTPS / cache | Outcome |
| --- | --- | --- | --- |
| Immediate success | 19 / 21 / 1 | 31 / 31 / 2 | Synthetic BUILT after independent closeout |
| Still working after 168 forward polls | 19 / 186 / 1 | 31 / 207 / 2 | One owned cancellation, unconfirmed |
| Lost submission and empty reconciliation | 19 / 18 / 1 | 31 / 29 / 2 | No retry, no cancellation, unconfirmed |

Forward maximum is 19 CLI and 188 direct HTTPS with last-poll success and two provenance reads. Cleanup reserves 18 CLI, 28 direct HTTPS and one cache read. The HTTPS reserve covers up to 12 cleanup polls, three reconciliation reads, one cancellation and up to six calls each for repository and project policies. The CLI reserve covers the two cleanup passes for bucket, account and role plus independent owner checks. The new minimum Build inventory budget is 37 / 216 / 2. Hard caps remain 40 / 220 / 2 and zero SQL. Qualification remains 20 / 40 / 1. Per-call deadlines and stage cutoffs still apply even if unused calls remain. Slow responses can consume time before the count limit.

## Offline review

From the focused backend at 847799f with the adjacent focused governance checkout, inspect only this change and rerun local checks.

```sh
set -eo pipefail
git diff --check f4df7fc 847799f
git diff --stat f4df7fc 847799f
SIGNMONS_GOVERNANCE_REPO="$(cd ../signmons-governance-r08-recovery && pwd)" node scripts/check-governance-baseline.mjs
npm run arch:check
cd evidence/APP-013/p08-sa1-release-local-20261129
python3 -I -B -m tabnanny build.py transport.py launch.py test_release.py
python3 -B -c 'import contract as c; c.verify_local()'
python3 -B -m unittest test_release test_qualification test_integration test_lifecycle
```

Check test_joint_change_preserves_unrelated_rows_and_audits, test_restart_requires_full_policy_etag_and_role_match, test_effective_permissions_and_lifetime_gate_precede_upload and test_elapsed_poll_targets_cover_queue_and_runtime_with_latency. For application regression use the disposable build, lint and Jest portion of [the earlier procedure](../APP013_P08_LOCAL_RECOVERY_20261219/verify.zsh) with the current backend. The complete historical procedure is intentionally pinned to f4df7fc.

**Next observable result.** Engineering needs current proof of reviewer visibility, no conflicting boundary or deny and a missing quota allow for the pinned account. The [prior console result](../APP013_P08_SA1_POLICY_EXPLANATION_20261219/CONSOLE_REVIEW.md) cannot establish that coverage. Review the smallest separately authorized read-only qualification if existing evidence is insufficient. No access check, assignment, credential use, cloud Build or spending is scheduled. Never reuse the expired renewal, previous probes or old Build target. Project drift or lost acknowledgement could leave access requiring separate reconciliation. Logs Writer, repository and bucket access have no automatic expiry. Expiry of the quota condition does not delete the binding. Retained images, logs and source may incur cost. Authorized spend remains USD 0.

Rollback by reverting the scoped backend commit and corresponding documentation together while keeping release disabled. A code revert cannot undo a provider edit. No live action occurred here. 3A OPEN, automated qualification UNKNOWN, AUTH_OUTCOME_UNKNOWN. Accepted walkthrough 4/8 (50%), R1 newly closed 0/27. No change to product acceptance or basis for a whole-product percentage or ETA.
