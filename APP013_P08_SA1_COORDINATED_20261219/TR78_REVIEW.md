# APP-013 / 3A / P08 / SA1 · Operational package for owner review

**December 21, 2026 · HOLD.** Debynyhan Banks authorized [preparation for review](TR78_CARD.md) only. No clock has started for this proposal. The [review](TR78_REVIEW.json) and [advance copy](../APP013_P08_SA1_TR78_ADVANCE_20261221.json) are identical. Both leave authority false and decisions empty. There is no session reservation, final plan or active operator. Spending authorized here is $0.

Governance base `37788af4abf6d68b8ea5de2f7bc64cb4260751d6`. Focused backend `3acf9aeded35a8bf49d26bb547a38c2114140e69` unchanged. Review SHA-256 `7621d7cceb5bd3d307fd2c84b5459753ce8485a46184d50d7cf89e1b4955dc87`.

## What the owner should check

1. **Prior session.** [BQ23 expired without execution](../APP013_P08_SA1_BQ23_EXPIRED_UNEXECUTED_20261221.md). Its target and approval are retired. [R10](../APP013_P08_SA1_IT1_R10_COMPLETION_20261221.md) expires at 11:52:54 a.m. Eastern on December 21. TR77 remains reserved until 11:56:54 a.m. Eastern. No early closure. The new operation IDs come from the [rehearsed proposal](qualification_session.json).
2. **TR78 only.** A future decision would require availability without another Signmons operator for 122 minutes from recording, after the previous reservation ends. The [planner](on_demand_78.py) checks the predecessor, reviewed sources, SDK files and one-use record. A fresh, separately committed decision would permit one owner credential command for debynyhan@signmons.com. The SDK can refresh credentials, retry authentication internally, look up access boundaries and maintain its cache. Internal request count is unknown. Discard token output. Allow one conditional cache read to verify coverage through minute 51. The credential start is fixed two minutes after recording. Enter in its first minute and verify independent local cleanup before minute 4. No automatic retry.
3. **IT1-R11 only.** After confirmed credential success and purge, require separate approval of the exact [replacement](../APP013_P08_SA1_IT1_R11_PREDECESSOR_20261221.json) and [package](../APP013_P08_SA1_IT1_R11_EXECUTION_PACKAGE_20261221.json). Replace only the expired R10 binding for that owner on signmons-build@signmons.iam.gserviceaccount.com. Preserve other bindings, etag and existing SignmonsBuildAccessToken role with only iam.serviceAccounts.getAccessToken. One conditional policy write, at most two owner CLI calls and nine direct HTTPS requests. No role write or service account token issuance. Wait 420 seconds for propagation and verify. An uncertain write could take effect. Stop on ambiguity without retry or automatic rollback. Proposed expiry is minute 116.
4. **BQ24 only.** Review the [qualification terms](qualification_terms.json) in advance. Require verified IAM result and independent purge, then a fresh owner decision and no overlap through session end. Read-only checks cover project, billing status, services, storage, policies and registry metadata. Maximum 20 CLI calls, 40 direct HTTPS requests, one cache read and zero SQL. SDK authentication, retries and cache maintenance may occur. No resource changes or approved spend. [The guard](qualification_24.py) checks committed evidence, fixes the start once and admits one worker. It rejects replay, source or target drift, stale approval and missing cleanup.
5. **Stop after qualification review.** Even a passing qualification and purge only permit consideration of the exact target. Require fresh policy visibility and cleanup-access verification under separate authority. A subsequent Build package and decision must independently cover credentials, temporary grants, upload, spending, cleanup, attendance and submission time. The inherited $1 Build proposal is unapproved. This section supplies no Build launcher. Do not use the archived exact-gap reviewer for an earlier qualification.

## Timing risk

All offsets below are relative to credential start. Aim to record an R11 decision by minute 8 for a full entry minute. Recording must precede minute 9. Entry is no earlier than minute 5 or two minutes after recording, whichever comes later. Verification must finish before minute 25 and independent cleanup before minute 26. For BQ24, start at the later of six minutes after IAM purge and two minutes after recording approval. Record by minute 31. The latest start is minute 33 with one minute to enter, 18 minutes through purge and at least six minutes before the minute 57 Build anchor. Qualification coverage cannot establish later credential coverage. The target purge horizon remains minute 115 and attendance ends at minute 120.

| Synthetic IAM purge | Time left to record BQ24 | Effect of a 14m 23s delay plus 1m recording |
| --- | --- | --- |
| 15m 09s in the integrated rehearsal | 15m 51s | 28s left |
| 20m 35s in the R11 fixture | 10m 25s | 4m 58s too late |

These are stress cases. The earlier delay includes unknown message delivery time. Have the terms ready beforehand and present the exact decision promptly after cleanup. Stop if a deadline, proof, review, clock or attendance check fails. No sliding window or approval reuse.

## Evidence and reproduction

- [TR78 tests](test_tr78.py) and [77 checks](tr78_results.json) cover schedule contention, source drift, credentials, interruptions, cleanup and transfer to the renewal verifier. Source comparison covered 31 renewal files and 1,330 distinct SDK file hashes across the package.
- [R11 tests](../APP013_P08_SA1_IT1_R11_VALIDATION_20261221.py.txt) and [results](../APP013_P08_SA1_IT1_R11_RESULTS_20261221.json) cover 12 scenarios and 52 expected refusals, including a lost acknowledgment. An initial draft omitted the package verifier during template adaptation. It was restored before the final validation runs.
- [BQ24 tests](test_qualification_24.py) and [36 checks](qualification_24_results.json) use synthetic Git history, clocks, local receipts and proof-only transport. The closeout test substitutes a disposable export directory and clock, adapts fixture journal hashes and exercises real local purge. Only one concurrent reservation and admission won. Early entry, clock drift, cutoff, missing cleanup, wrong target and substituted receipt were rejected. The local archive pins reached pending review only.
- The [integrated rehearsal](QUALIFICATION_INTEGRATION_REVIEW.md) reproduced. The three new validations matched on repeat runs. The 138 SA1 tests, lint, disposable offline Prisma and Nest build, architecture, 25 governance tests, frozen baseline and cross-repository consistency passed. No browser or database behavior changed. No credentials, SDK commands, provider requests, IAM changes, SQL, uploads, cloud Builds, deployments, payments or customer operations occurred.

Review the pending markers in the [renewal worker](../APP013_P08_SA1_IT1_R11_OPERATOR_TEMPLATE_20261221.py.txt) and [qualification worker](../APP013_P08_SA1_BQ24_OPERATOR_TEMPLATE_20261221.py.txt) and the corresponding [renewal](../APP013_P08_SA1_IT1_R11_CLOSEOUT_20261221.py.txt) and [qualification](../APP013_P08_SA1_BQ24_CLOSEOUT_TEMPLATE_20261221.py.txt) cleanup checks. From the focused governance root at this checkpoint, with the pinned backend and SDK files, run only these offline comparisons. Each should exit silently.

```sh
set -eo pipefail
python3 -I -B APP013_P08_SA1_IT1_R11_VALIDATION_20261221.py.txt | cmp - APP013_P08_SA1_IT1_R11_RESULTS_20261221.json
cd APP013_P08_SA1_COORDINATED_20261219
cmp TR78_REVIEW.json ../APP013_P08_SA1_TR78_ADVANCE_20261221.json
python3 -I -B test_tr78.py | cmp - tr78_results.json
python3 -I -B test_qualification_24.py | cmp - qualification_24_results.json
```

Review acceptance alone starts nothing. Live qualification, Build principal access and subsequent credentials remain UNKNOWN. Release DISABLED. AUTH_OUTCOME_UNKNOWN. Walkthrough 4/8 accepted, 3A OPEN, R1 newly closed 0/27. Overall completion and delivery date remain unverified. No scope deviation.
