# BQ22 policy and cleanup-access review · December 21, 2026

**The Build account lacks a grant for the required quota permission.** One read-only check completed. No access was granted and no Build is scheduled.

Debynyhan Banks approved one read-only Signmons policy and cleanup-access verification and confirmed attendance through 9:45:57 a.m. Eastern without overlap. Engineering first observed that decision at 13:37:38 UTC. Both focused upstreams matched governance `f9e19003c3cc2d7e8eecbc1e6855ad173273430e` and backend `6f77aee3afcfe03180ffff0c72667a548a9e9d85`.

## Live observation

In Safari, Google Cloud Policy Troubleshooter was already open to the exact query under debynyhan@signmons.com. Engineering used its Refresh control once at 13:38:01 UTC. The previous evaluation cleared. The renewed evaluation and expanded allow details were visible at 13:38:07 UTC. Times are operator observations. No provider timestamp, raw policy, screenshot or credential retained.

| Evaluation 1 | Observed result |
| --- | --- |
| Principal | signmons-build@signmons.iam.gserviceaccount.com |
| Resource | `//cloudresourcemanager.googleapis.com/projects/signmons` |
| Permission | `serviceusage.services.use` |
| Outcome | Cannot access |
| Allow | No IAM allow policy grants access. Project Signmons showed Not granted. |
| Deny | Permits access. No deny policies reported. |
| Principal access boundary | Permits access. No boundary policies reported. |

All three policy categories were visible for the exact query. No indication of missing visibility or unknown result appeared. This observation does not establish organization-wide visibility or guarantee future access. No retry. Browser authentication and background request counts were unmeasured.

## Verify the cleanup evidence without another query

1. Match the [qualification receipt](APP013_P08_SA1_BQ22_QUALIFICATION_RECEIPT_20261221.json) with its [call ledger](APP013_P08_SA1_BQ22_RESULT_20261221.json) and [independent closeout](APP013_P08_SA1_BQ22_LOCAL_CLOSEOUT_20261221.json). The receipt SHA-256 is `e9ad49e7a428cb8dc91d4dd9d9bba48fef965ec919cc59de7af7f27786166229`. Owner access passed at 8:19:10 a.m. Eastern and qualification cleanup passed at 8:19:58.
2. Compare transport.py PERMISSIONS and vectors to qualification.py and build.py in backend `evidence/APP-013/p08-sa1-release-local-20261129`. The pinned source, qualification and Build inventories matched. BQ22 tested 7 project, 5 bucket, 6 repository and 3 service account permissions, including getIamPolicy and setIamPolicy on the project, bucket and repository plus Build get, list, create and update. This was a local reconciliation of the signed-in owner’s prior effective tests. No second live owner request was made.
3. Match the [candidate](APP013_P08_SA1_BQ22_BUILD_PLAN_CANDIDATE_20261221.json) and [timing evidence](APP013_P08_SA1_BQ22_BUILD_CREDENTIAL_TIMING_20261221.json) to the [review](APP013_P08_SA1_BQ22_BUILD_REVIEW_20261221.md). Candidate SHA-256 `db3a879a2861130f460cf2b0f8e068642ff8aff46f656cb48f2ab85a1f9a0c3b` and scope `d287dda4b67c7e75e66b33901f1b9685afc81cf2d5dd0e716f678d7985ff2ebf` matched. The decision remains null. Credential evidence extends only through 8:36:57. Actual coverage strictly beyond 9:40:57 remains UNKNOWN.

## Decision boundary

The two review items are complete. Engineering must verify the exact policy and cleanup evidence, timing and decision before dispatch. The separately authorized runner would need to verify owner credential coverage beyond purge and all 21 owner permissions before any policy edit, then effective Build access before upload. Stop on drift or uncertainty. No simulated claim becomes live evidence. The proposed USD 1 allowance cannot cap ongoing charges. Three memberships lack automatic expiry. No CLI, credential cache, impersonation, IAM change, upload, Build, deployment, SQL, payment, customer action or spend in this check.

APP-013 / 3A / P08 / SA1 — December 21 BQ22 read-only policy and cleanup-access review consumed. See APP013_P08_SA1_BQ22_POLICY_VERIFICATION_20261221.md. At 8:38:07 a.m. Eastern the Build principal lacked an allow for serviceusage.services.use on Signmons. No deny or principal boundary reported. Prior BQ22 effective owner access matched 21 required permissions. Coverage beyond 9:40:57 remains UNKNOWN. Engineering must verify credentials and repeat access checks before any edit. Owner confirmed attendance through 9:45:57 with no overlap. HOLD for separate exact Build and cost decision under f9e1900 only while supported and timely. Full entry minute needs fresh recording by 8:40:57. No usable recording at or after 8:41:57. Retire on uncertainty or missed timing. No IAM, upload, Build, spending, automatic action or retry authorized. Release DISABLED, AUTH_OUTCOME_UNKNOWN, walkthrough 4/8 accepted, 3A OPEN, R1 newly closed 0/27. No scope deviation.

Documentation-only checkpoint. Frozen baseline, 25 safeguards, documentation consistency, architecture, source and receipt comparisons, Python compilation and whitespace checks passed. No application, UI or schema change. No change to overall completion or ETA.
