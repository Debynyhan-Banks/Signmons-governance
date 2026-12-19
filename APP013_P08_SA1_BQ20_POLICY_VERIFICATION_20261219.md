# APP-013 / 3A / P08 / SA1 · December 19, 2026 policy and cleanup verification

**HOLD the [coordinated Build candidate](APP013_P08_SA1_BQ20_BUILD_REVIEW_20261219.md).** Google Cloud reported a missing allow for the Build account. The operator had effective cleanup permissions at qualification. Coverage through the proposed 5:45 p.m. Eastern purge remains unverified.

## One attended read

Debynyhan Banks approved “I approve one read-only Signmons policy and cleanup-access verification now. I remain available through 5:50 p.m” following governance `1ed4aea7cc4795601ac0cd20b659645432e3aadf` and backend `4736bd99b1c19811c71fba9f7c9ef09b345df0b4`. The earlier 3:50–5:50 p.m. Eastern reservation recorded [no overlap](APP013_P08_TR69_DECISION_20261219.json). The latest response reconfirmed availability. No prior operation was repeated.

Engineering checked the existing Safari tab, signed-in account debynyhan@signmons.com, project signmons and exact query before clicking the results toolbar Refresh once at 21:42:49 UTC. The previous result cleared and the following result appeared by 21:42:54. Times are observations on the operator machine. No provider evaluation timestamp was shown.

| Field | Refreshed Google Cloud Policy Troubleshooter result |
| --- | --- |
| Principal | signmons-build@signmons.iam.gserviceaccount.com |
| Resource | `//cloudresourcemanager.googleapis.com/projects/signmons` |
| Permission | `serviceusage.services.use` |
| Outcome | Cannot access |
| Allow | No IAM allow policy grants access. Expanded Project Signmons showed Not granted. |
| Deny and principal access boundary | Console reported no policies of either type. No incomplete or unknown warning was visible for the evaluated tuple. |

At 21:43:06 UTC the Signmons project IAM page showed Owner (Legacy) for the same signed-in operator. No role was edited. The refreshed quota finding matches the [earlier project result](APP013_P08_SA1_COORDINATED_20261219/PROJECT_ACCESS.md). The Owner role belongs to the operator. The console observation cannot certify all policy visibility, current role contents, account ID, effective access on every resource or future credentials. The runner still requires its own exact automated policy explanation before mutation.

One-use authorization consumed. No retry, CLI authentication, cache access by engineering, impersonation, IAM change, upload, Build, deployment, billing action, SQL or customer activity. Console-internal requests and authentication were unmeasured. No raw policy, unrelated identities, screenshots or credentials retained. USD 0 authorized.

## Cleanup evidence and remaining gap

1. Compare the [qualification receipt](APP013_P08_SA1_BQ20_QUALIFICATION_RECEIPT_20261219.json) and [local closeout](APP013_P08_SA1_BQ20_LOCAL_CLOSEOUT_20261219.json) to governance `8befa2d0cfe1847f755844ada0c24d52bc23001a`. Both matched byte for byte. The owner passed effective access at 21:23:13 UTC. Worker exit and temporary root absence were verified at 21:24:10 for qualification alone. Build principal access remains PENDING_POST_GRANT.
2. In backend `4736bd9` under `evidence/APP-013/p08-sa1-release-local-20261129`, compare `transport.py` PERMISSIONS with `qualification.py` permissions and collect. Qualification requires complete returned sets including getIamPolicy and setIamPolicy on project signmons, bucket signmons_cloudbuild and repository us-east5/signmons, plus Build get, list, update and create. Verified the source manifest and these sets locally. No new effective permission request was made for the owner.
3. Inspect `transport.py` vectors and authorize_native. Only qualification includes owner_permissions. The Build decision requires VERIFIED_THROUGH_PURGE. A role label and earlier permission tests leave a gap before the first policy edit. Credential proof ended at 21:41 UTC. Actual credential expiry is unknown. The proposed in-stage helper and independent cache check still require separate authority. The candidate hash matched the review, decision remains null and release binding is DISABLED.

**Next engineering decision.** Review a bounded local change to repeat the existing owner permission tests inside Build preflight after credential validation and before any policy edit. Rehearse missing permissions, drift and insufficient time with zero writes, preserving independent cleanup reserves. Reconcile the new inventory, source pins and budgets before any fresh qualification. Do not ask the owner to certify a technical fact, reuse the Safari check, slide the proposed 4:47 start or issue a live decision from this evidence. Three proposed memberships have no automatic expiry. A lost cleanup right could leave access behind.

Review the saved observations and code only. No second provider call is required to review this record. Withdrawing this documentation cannot restore the approval. No application or contract change. AUTH_OUTCOME_UNKNOWN, 3A OPEN, accepted walkthrough 4/8, R1 newly closed 0/27. No scope deviation.
