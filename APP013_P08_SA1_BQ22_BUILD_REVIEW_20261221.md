# BQ22 · Coordinated diagnostic Build review · December 21, 2026

**Hold live execution.** The [approved local work](APP013_P08_SA1_BQ22_BUILD_CARD_20261221.md) is complete. The [candidate](APP013_P08_SA1_BQ22_BUILD_PLAN_CANDIDATE_20261221.json) has a null decision and the [request](APP013_P08_SA1_BQ22_BUILD_REQUEST_TEMPLATE_20261221.json) has no source generation. No cloud action was performed in this section. USD 0 approved. No action is scheduled.

## Smallest remaining decision

Authorize only a current read-only policy and cleanup-access review if continuing. Engineering needs to check whether the exact Build principal lacks an allow for `serviceusage.services.use` on Signmons, whether any deny or principal access boundary conflicts, and whether policy visibility is complete. Reconcile the result with the BQ22 owner tests and evidence of cleanup authority. Preserve uncertainty if visibility is incomplete or access has changed. Do not ask the owner to attest technical facts. No new access lookup was performed.

The [December 20 observation](APP013_P08_SA1_BQ21_POLICY_VERIFICATION_20261220.md) reported a missing allow and no deny or boundary. [BQ22](APP013_P08_SA1_BQ22_COMPLETION_20261221.md) verified owner permissions at 8:19:10 a.m. Eastern today and independent cleanup at 8:19:58. Its receipt leaves the Build principal at PENDING_POST_GRANT. The native policy check compares the exact principal, permission, project and time, missing allow and no deny. The requested fields in transport.py do not independently demonstrate the reviewer’s visibility of all applicable boundaries. An owner role label or successful simulation cannot establish that fact.

A later live decision also requires evidence supporting cleanup through purge, the specific changes and cost exposure below, and continuous attendance without another operator. Require the fresh credential gate and four effective owner permission tests before any edit. The decision fields for visibility and cleanup were simulated only. Never transfer those assertions into a live receipt. Stop if unsupported, ambiguous or late. If the operator window closes, retire the target without dispatch.

## How to verify the package

1. Compare the [qualification receipt](APP013_P08_SA1_BQ22_QUALIFICATION_RECEIPT_20261221.json) and [cleanup](APP013_P08_SA1_BQ22_LOCAL_CLOSEOUT_20261221.json) at governance `5e85b4faef7969d79f369fd0aef8eeb7d2804209` with the [sealed plan](APP013_P08_SA1_COORDINATED_20261219/TR76_PLAN.json). The qualification file SHA-256 is `e9ad49e7a428cb8dc91d4dd9d9bba48fef965ec919cc59de7af7f27786166229`. The Build target is `e63ce141-ebea-555b-9d38-235c9dec5139`. Backend tool `6f77aee3afcfe03180ffff0c72667a548a9e9d85` uses application `a33d0bedcc3b1386f5c0cbed438daa6bccadc716`.
2. Match the candidate against the [local evidence](APP013_P08_SA1_BQ22_BUILD_LOCAL_VALIDATION_20261221.json) and [planner](APP013_P08_SA1_COORDINATED_20261219/on_demand_76.py). Engineering used the TR76 seal and shared [stage constructor](APP013_P08_SA1_COORDINATED_20261219/on_demand_74.py) and compared the result with a separate reconstruction. Candidate file SHA-256 is `db3a879a2861130f460cf2b0f8e068642ff8aff46f656cb48f2ab85a1f9a0c3b`. Canonical scope SHA-256 excluding decision is `d287dda4b67c7e75e66b33901f1b9685afc81cf2d5dd0e716f678d7985ff2ebf`. The current image digests came from BQ22. The in-memory 416-file archive changed only the two Node base references in Dockerfile. Resulting archive size 610,578 bytes, SHA-256 `14c3d37d4e96aea8fe980b00d0f5250612f75a435ddca951ba4985751f010956`. No archive or token was saved.
3. Reproduce the offline checks below from the focused governance root before any live decision. Compare the [entry and cleanup evidence](APP013_P08_SA1_BQ22_BUILD_CREDENTIAL_TIMING_20261221.json) and inspect the [inert operator](APP013_P08_SA1_BQ22_BUILD_OPERATOR_TEMPLATE_20261221.py.txt) and [local purge](APP013_P08_SA1_BQ22_BUILD_LOCAL_CLOSEOUT_TEMPLATE_20261221.py.txt). Never invoke the operator for review.

```sh
set -eo pipefail
python3 -I -B APP013_P08_SA1_BQ22_BUILD_LOCAL_VALIDATION_20261221.py.txt > /dev/null
python3 -I -B APP013_P08_SA1_BQ22_BUILD_CREDENTIAL_TIMING_20261221.py.txt | cmp - APP013_P08_SA1_BQ22_BUILD_CREDENTIAL_TIMING_20261221.json
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B session_review.py | cmp - session_results.json
python3 -I -B owner_review.py | cmp - owner_results.json
python3 -I -B test_build_timing.py | cmp - build_timing_results.json
```

## Admission timing

The [sealed timing proof](APP013_P08_SA1_COORDINATED_20261219/BUILD_TIMING_REVIEW.md) needs a current policy result, cleanup and cost review, explicit attendance and no overlap. It permits no live dispatch. Engineering must separately verify and bind all evidence and the exact decision before any dispatch. The proof requires 120 seconds from recording to entry, a decision age of at most 600 seconds and strictly more than 1,000 seconds left for submission. The reviewed operator only admits the first minute. Use the intersection of these limits. No later synthetic interval extends the operator.

| Hypothetical recording, Eastern | Usable entry time if all other checks pass |
| --- | --- |
| 8:40:57 a.m. | 60 seconds |
| 8:41:56 a.m. | One second in simulation only |
| 8:41:57 a.m. or later | None |

These fixtures used synthetic decisions, full review flags and a hypothetical policy timestamp. No policy result or Build decision is implied. For the full minute the review and decision must be ready by 8:40:57 and remain fresh. Retire the unused proposal if time is insufficient. No retry.

## Proposed clock and access

Eastern time on December 21. The original TR76 attendance plan runs through 9:45:57 a.m. The BQ22-specific confirmation concerned qualification through 8:36:57. Confirm continued availability separately before any live operation.

| Time | Bound |
| --- | --- |
| 8:42:57 to before 8:43:57 a.m. | Initial operator admission only. Check both tips, candidate and decision hashes, 36 descriptors, 1,330 SDK files, source, environment, private directory and exclusive ownership. |
| Before 9:02:57 | End submission phase including initial checks, any separately approved edits, 420-second wait, access checks and single submission. No automatic submission. |
| Before 9:27:57 | End forward work. At most 164 forward polls spread over 1,336 seconds. |
| Before 9:33:57 | Normal cleanup and worker exit. Start recovery as soon as needed. |
| Before 9:39:57 | Independent reconciliation and exit, only after confirming primary exit. |
| After 9:02:57 and before 9:40:57 | Require both exits and sanitized evidence before local purge. Qualification and proposed quota condition end at 9:40:57. R9 expires at 9:41:57. |

The shared ceilings are 40 CLI calls, 220 direct HTTPS requests, two owner cache reads and zero SQL. Reserve 12 CLI calls, 28 HTTPS requests and one cache read for cleanup. Internal SDK retries, authentication and persistent cache updates may occur. The earlier credential evidence only covers qualification through 8:36:57. A separately authorized operator would request 3,570 seconds of owner validity once, discard helper output, and check that the owner token matches the cache and expires strictly beyond 9:40:57. Independent cleanup checks again without refreshing. Actual coverage is UNKNOWN.

Before changes, verify debynyhan@signmons.com, the active Signmons project, service account ID, exact quota role, service state, policy explanation, resources, retention, absence of conflicts and unique source and tag. Recheck 21 owner permissions across the project, bucket, repository and identity. Verify the bucket fingerprint and enough time to submit. The following proposed memberships all target signmons-build@signmons.iam.gserviceaccount.com.

| Resource | Proposed membership | Residual risk |
| --- | --- | --- |
| signmons_cloudbuild | Storage Object Viewer across the bucket | Reads beyond a single object. No automatic expiry. |
| us-east5/signmons | Artifact Registry Writer | No automatic expiry. |
| signmons project | Logs Writer and existing SignmonsBuildQuotaUse together | Logs Writer has no automatic expiry. Quota use would run from 8:42:57 to before 9:40:57 and can enable other eligible activity. Expiry leaves the row. |

Preserve unrelated members, conditions and audit settings. Require matching etags, acknowledgements, fingerprints and authoritative readback. After propagation, verify identity, role and policy again. One 600-second cloud-platform token for the Build identity must prove repository upload and download, logging and quota use before upload. Require create-only storage, exact generation and byte verification under both identities before one submission. No speculative rollback. Reconcile lost responses without retry. Cancel only an identified owned Build, at most once.

After primary exit the independent worker must use the same journal. Verify terminal status, source, request, exact images, registry digest, all four memberships absent and zero residuals. Preserve ambiguous evidence for separate reconciliation if ownership or cleanup cannot be proven. Keep the global lock file and persistent SDK cache. No deployment, adoption, API activation, role creation, secrets, database, billing, payment or customer change.

**Cost remains unresolved.** The proposed USD 1 allowance is a review value and cannot cap the invoice. The request uses E2_STANDARD_2, a 120-second queue limit and a 1,200-second runtime limit. The bucket reports seven days of soft deletion and no lifecycle rules. The repository reports no cleanup policies. Retained source, images, logs, scanning, storage and transfer can incur continuing costs even after failure. No deletion assumed. No new pricing lookup.

## Local results

All 18 scenarios behaved as expected. Simulated success, final-poll completion and interruption recovery verified cleanup. Missing owner access in any of four resources or a 450-second permission delay produced zero grants. Absent quota access and a short Build token prevented upload. Lost submission yielded one attempt. A lost project acknowledgement or concurrent writer left the simulated project grant uncertain, preventing an unsafe removal. Those two cases require reconciliation in any real incident.

The final-poll fixture used 164 forward polls and two cleanup polls. The eight credential checks across the primary and independent phases matched on repeat. Missing policy visibility, cleanup verification, cost review or attendance without overlap each stopped the timing proof. The simulated offset tests above matched the actual template boundary. The first local timing probe hit the small JSON reader limit on the sealed TR76 plan. The test now uses the same 1 MiB plan limit as the original validation and verifies the complete file digest. No change to the native runner.

The candidate, request, validation and timing evidence reproduced byte for byte. The [owner replay](APP013_P08_SA1_COORDINATED_20261219/owner_results.json), [session comparison](APP013_P08_SA1_COORDINATED_20261219/session_results.json) and [timing regression](APP013_P08_SA1_COORDINATED_20261219/build_timing_results.json) matched. All 133 SA1 tests, 25 governance checks, lint, disposable offline build with Prisma generation, Python compilation, tabnanny, architecture, baseline, consistency and whitespace checks passed. No application, UI, database or schema changes. Browser QA and migration checks are inapplicable.

Release DISABLED. AUTH_OUTCOME_UNKNOWN. 3A OPEN. Walkthrough 4/8 accepted. R1 newly closed 0/27. No scope deviation or new overall estimate.
