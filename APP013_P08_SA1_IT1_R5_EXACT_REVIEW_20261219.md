# IT1-R5 · Proposed temporary token-issuance renewal

**Separate decision required.** This [local proposal](APP013_P08_SA1_IT1_R5_RENEWAL_PROPOSAL_20261219.json) follows [TR68](APP013_P08_TR68_EXACT_REVIEW_20261219.md) in the owner-confirmed December 19 window. No credential proof or live decision exists in this preparation. A TR68 approval cannot authorize IAM.

1. Require matching committed TR68 decision, one-use scope, timely VALID_THROUGH_CUTOFF strictly past 11:51 a.m. Eastern, worker exit, stable configuration, no residuals and independently verified purge before 11:04. Verify continued no overlap and obtain a separate exact owner decision after proof and before 11:05. This ordering requires operator review. The R5 template validates its own decision and does not independently load TR68 evidence.
2. For the [plan](APP013_P08_SA1_IT1_R5_PLAN_20261219.json), proposed admission is 11:05 until before 11:06 a.m. Eastern (16:05–16:06 UTC). Dispatch any eligible policy write before 11:15. Preserve 420 seconds for propagation. Verify readback before 11:25 and complete local closeout before 11:26. [Independent purge](APP013_P08_SA1_IT1_R5_CLOSEOUT_20261219.py.txt) must finish before 11:27. Stop if any boundary is missed. The proposed condition expires at 12:56 p.m. Eastern (17:56 UTC).
3. Qualification at 11:33–11:51 and Build at 11:57 through 12:55 are spacing checks only. Both need fresh evidence and separate review. No spending approved.

## Only eligible change

The [prior result](APP013_P08_SA1_IT1_R4_0644_RESULT_20261219.json) and [cleanup](APP013_P08_SA1_IT1_R4_0644_LOCAL_CLOSEOUT_20261219.json) document this morning's R4 write. Its condition expired at 8:40 a.m. Eastern. Current policy is unknown. Retain the R1 custom role `projects/signmons/roles/SignmonsBuildAccessToken`, its sole permission `iam.serviceAccounts.getAccessToken`, the single member `user:debynyhan@signmons.com` and target `signmons-build@signmons.iam.gserviceaccount.com`. Require the exact account and role, missing token permission with other prerequisites present, two matching version 3 policy reads and the same etag. Preserve unrelated bindings and audit settings.

| Condition | Title | Expression |
| --- | --- | --- |
| Existing | IT1-R4-a41113e3-3d7d-4a83-b069-598d2d100a1c | `request.time < timestamp('2026-12-19T13:40:00Z')` |
| Proposed | IT1-R5-7776aea0-544a-445c-9017-62eb1622ecb3 | `request.time < timestamp('2026-12-19T17:56:00Z')` |

The [pending operator](APP013_P08_SA1_IT1_R5_OPERATOR_TEMPLATE_20261219.py.txt) and [package](APP013_P08_SA1_IT1_R5_EXECUTION_PACKAGE_20261219.json) preserve the two CLI and nine direct HTTPS maxima, including at most one policy write and final role, policy and effective permission checks. SDK authentication, internal retries and cache maintenance may occur. No role changes, direct cache read, service-account token minting, quota assignment, SQL, retry, rollback or spending. A lost response can leave an effective grant. Stop and report uncertainty. Expiry does not remove the policy row. Local purge does not undo IAM.

## Evidence

Canonical plan SHA-256 `304929a878988176e06620177b27b46f5883c648a540fd7888a401a27d7f98b2`. Package SHA-256 `9a1c341cea519e0976da534e0d862fb67653e6000980ccc7ef7cb9f18b8edc57`. Follow the [TR68 reproduction steps](APP013_P08_TR68_EXACT_REVIEW_20261219.md) to recheck the [paired policy suite](APP013_P08_SA1_IT1_R5_OPERATOR_VALIDATION_20261219.py.txt). It reconstructs the full R1–R4 chain, demonstrates the R4 operator's refusal of the R4 output, tests the exact R5 replacement, and rejects all four previous IDs, stale policy, changed role, title collision, incorrect version, member drift, changed etag, conflicting writes and uncertain readback. Four synthetic entry paths cover stale authority, missing attendance, verified completion and interruption. No provider operation. Release DISABLED. No scope deviation.
