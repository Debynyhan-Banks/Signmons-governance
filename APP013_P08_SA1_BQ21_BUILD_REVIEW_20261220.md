# BQ21 · Coordinated diagnostic Build review · December 20, 2026

**Hold live execution.** The [approved local work](APP013_P08_SA1_BQ21_BUILD_CARD_20261220.md) is complete. The [candidate](APP013_P08_SA1_BQ21_BUILD_PLAN_CANDIDATE_20261220.json) has a null decision and the [request](APP013_P08_SA1_BQ21_BUILD_REQUEST_TEMPLATE_20261220.json) has no source generation. No cloud action was performed in this section. USD 0 approved. No action is scheduled.

## Smallest remaining decision

Authorize only a current read-only policy and cleanup-access review if continuing. Engineering needs to check whether the exact Build principal lacks an allow for `serviceusage.services.use` on Signmons, whether any deny or principal access boundary conflicts, and whether policy visibility is complete. Reconcile the result with the BQ21 owner tests and evidence of cleanup authority. Preserve uncertainty if visibility is incomplete or access has changed. Do not ask the owner to attest technical facts. No new access lookup was performed.

The [December 19 observation](APP013_P08_SA1_BQ20_POLICY_VERIFICATION_20261219.md) reported a missing allow and no deny or boundary. [BQ21](APP013_P08_SA1_BQ21_COMPLETION_20261220.md) verified owner permissions at 8:55:19 a.m. Eastern today and independent cleanup at 8:56:03. Its receipt leaves the Build principal at PENDING_POST_GRANT. The native policy check compares the exact principal, permission, project and time, missing allow and no deny. The requested fields in transport.py do not independently demonstrate the reviewer’s visibility of all applicable boundaries. An owner role label or successful simulation cannot establish that fact.

A later live decision also requires evidence supporting cleanup through purge, the specific changes and cost exposure below, and continuous attendance without another operator. Require the fresh credential gate and four effective owner permission tests before any edit. The decision fields for visibility and cleanup were simulated only. Never transfer those assertions into a live receipt. Stop if unsupported, ambiguous or late. If the operator window closes, retire the target without dispatch.

## How to verify the package

1. Compare the [qualification receipt](APP013_P08_SA1_BQ21_QUALIFICATION_RECEIPT_20261220.json) and [cleanup](APP013_P08_SA1_BQ21_LOCAL_CLOSEOUT_20261220.json) at governance `0fb1e153ad5d00d1acb50a191a365fa6f5820f57` with the [sealed plan](APP013_P08_SA1_COORDINATED_20261219/TR73_PLAN.json). The qualification file SHA-256 is `ae77b1fc188cfd8e796c0c487cf587c4baf85c1229177a3ad640be9d4f1e6ff6`. The Build target is `eae6db4c-7c13-5c1a-9036-1853011bb718`. Backend tool `6f77aee3afcfe03180ffff0c72667a548a9e9d85` uses application `a33d0bedcc3b1386f5c0cbed438daa6bccadc716`.
2. Match the candidate against the [local evidence](APP013_P08_SA1_BQ21_BUILD_LOCAL_VALIDATION_20261220.json) and [planner](APP013_P08_SA1_COORDINATED_20261219/on_demand_73.py). Engineering independently reconstructed both and verified equality. Candidate file SHA-256 is `1b34c7d0416802f7cd9f2ffb454672497d1aaa919f20caef291392b5e89b780c`. Canonical scope SHA-256 excluding decision is `1fa1b71e17bcbdcc15795d3c5582aa0b3ee46b81c52bdf959ef40fe1d57e9a96`. The current image digests came from BQ21. The in-memory 416-file archive changed only the two Node base references in Dockerfile. Resulting archive size 610,578 bytes, SHA-256 `14c3d37d4e96aea8fe980b00d0f5250612f75a435ddca951ba4985751f010956`. No archive or token was saved.
3. Reproduce the offline checks below from the focused governance root before any live decision. Compare the [entry and cleanup evidence](APP013_P08_SA1_BQ21_BUILD_CREDENTIAL_TIMING_20261220.json) and inspect the [inert operator](APP013_P08_SA1_BQ21_BUILD_OPERATOR_TEMPLATE_20261220.py.txt) and [local purge](APP013_P08_SA1_BQ21_BUILD_LOCAL_CLOSEOUT_TEMPLATE_20261220.py.txt). Never invoke the operator for review.

```sh
set -eo pipefail
python3 -I -B APP013_P08_SA1_BQ21_BUILD_LOCAL_VALIDATION_20261220.py.txt > /dev/null
python3 -I -B APP013_P08_SA1_BQ21_BUILD_CREDENTIAL_TIMING_20261220.py.txt | cmp - APP013_P08_SA1_BQ21_BUILD_CREDENTIAL_TIMING_20261220.json
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B session_review.py | cmp - session_results.json
python3 -I -B owner_review.py | cmp - owner_results.json
```

## Proposed clock and access

Eastern time on December 20. The original TR73 attendance plan runs through 10:22:03 a.m. The BQ21-specific confirmation concerned qualification through 9:13:03. Confirm continued availability separately before any live operation.

| Time | Bound |
| --- | --- |
| 9:19:03 to before 9:20:03 a.m. | Initial operator admission only. Check both tips, candidate and decision hashes, 36 descriptors, 1,330 SDK files, source, environment, private directory and exclusive ownership. |
| Before 9:39:03 | End submission phase including initial checks, any separately approved edits, 420-second wait, access checks and single submission. No automatic submission. |
| Before 10:04:03 | End forward work. At most 164 forward polls spread over 1,336 seconds. |
| Before 10:10:03 | Normal cleanup and worker exit. Start recovery as soon as needed. |
| Before 10:16:03 | Independent reconciliation and exit, only after confirming primary exit. |
| After 9:39:03 and before 10:17:03 | Require both exits and sanitized evidence before local purge. Qualification and proposed quota condition end at 10:17:03. R6 expires at 10:18:03. |

The shared ceilings are 40 CLI calls, 220 direct HTTPS requests, two owner cache reads and zero SQL. Reserve 12 CLI calls, 28 HTTPS requests and one cache read for cleanup. Internal SDK retries, authentication and persistent cache updates may occur. The earlier credential evidence only covers qualification through 9:13:03. A separately authorized operator would request 3,570 seconds of owner validity once, discard helper output, and check that the owner token matches the cache and expires strictly beyond 10:17:03. Independent cleanup checks again without refreshing. Actual coverage is UNKNOWN.

Before changes, verify debynyhan@signmons.com, the active Signmons project, service account ID, exact quota role, service state, policy explanation, resources, retention, absence of conflicts and unique source and tag. Recheck 21 owner permissions across the project, bucket, repository and identity. Verify the bucket fingerprint and enough time to submit. The following proposed memberships all target signmons-build@signmons.iam.gserviceaccount.com.

| Resource | Proposed membership | Residual risk |
| --- | --- | --- |
| signmons_cloudbuild | Storage Object Viewer across the bucket | Reads beyond a single object. No automatic expiry. |
| us-east5/signmons | Artifact Registry Writer | No automatic expiry. |
| signmons project | Logs Writer and existing SignmonsBuildQuotaUse together | Logs Writer has no automatic expiry. Quota use would run from 9:19:03 to before 10:17:03 and can enable other eligible activity. Expiry leaves the row. |

Preserve unrelated members, conditions and audit settings. Require matching etags, acknowledgements, fingerprints and authoritative readback. After propagation, verify identity, role and policy again. One 600-second cloud-platform token for the Build identity must prove repository upload and download, logging and quota use before upload. Require create-only storage, exact generation and byte verification under both identities before one submission. No speculative rollback. Reconcile lost responses without retry. Cancel only an identified owned Build, at most once.

After primary exit the independent worker must use the same journal. Verify terminal status, source, request, exact images, registry digest, all four memberships absent and zero residuals. Preserve ambiguous evidence for separate reconciliation if ownership or cleanup cannot be proven. Keep the global lock file and persistent SDK cache. No deployment, adoption, API activation, role creation, secrets, database, billing, payment or customer change.

**Cost remains unresolved.** The proposed USD 1 allowance is a review value and cannot cap the invoice. The request uses E2_STANDARD_2, a 120-second queue limit and a 1,200-second runtime limit. The bucket reports seven days of soft deletion and no lifecycle rules. The repository reports no cleanup policies. Retained source, images, logs, scanning, storage and transfer can incur continuing costs even after failure. No deletion assumed. No new pricing lookup.

## Local results

All 18 scenarios behaved as expected. Simulated success, final-poll completion and interruption recovery verified cleanup. Missing owner access in any of four resources or a 450-second permission delay produced zero grants. Absent quota access and a short Build token prevented upload. Lost submission yielded one attempt. A lost project acknowledgement or concurrent writer left the simulated project grant uncertain, preventing an unsafe removal. Those two cases require reconciliation in any real incident.

The initial summary combined 164 forward polls with the primary cleanup poll. The validator now reports 164 forward polls and two cleanup polls across both phases for the final-poll case. The corrected comparison reproduced with unchanged outcomes, candidate and request. The two runs of eight credential cases matched. Entry, timing, ownership, lock, count, replay and residual checks passed. The [owner replay](APP013_P08_SA1_COORDINATED_20261219/owner_results.json) and [session comparison](APP013_P08_SA1_COORDINATED_20261219/session_results.json) reproduced. All 133 SA1 tests and 25 governance safeguards passed. Python compilation, tabnanny, frozen baseline, documentation consistency, architecture and whitespace checks passed. No app, UI or schema changes required application lint, build, database or browser QA.

Release DISABLED. AUTH_OUTCOME_UNKNOWN. 3A OPEN. Walkthrough 4/8 accepted. R1 newly closed 0/27. No scope deviation or new overall estimate.
