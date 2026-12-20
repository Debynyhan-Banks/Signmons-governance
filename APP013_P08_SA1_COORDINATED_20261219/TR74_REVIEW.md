# APP-013 / 3A / P08 / SA1 · TR74 untimed review · December 20, 2026

**Local preparation complete. Hold all live work.** The [card](TR74_CARD.md) implements the approved earlier review in [the planner](on_demand_74.py). No appointment, schedule, decision, grant, reservation, credential read, SDK launch, database, customer activity or cloud Build. USD 0 authorized. This review cannot establish current Google Cloud access, billing, credential lifetime, cleanup rights, propagation or real costs.

## First decision only

The prior [TR73 reservation](TR73_PLAN.json) ends at 10:22:03 a.m. Eastern on December 20. TR74 accepts a new decision no earlier than that time. Nothing starts then. The [untimed review](TR74_REVIEW.json) names four new operations. Only one TR74 credential check and independent cleanup are proposed for the first decision. The owner would need to be available with no other Signmons operator for 122 minutes from recording. Approval may be at most eight minutes old at recording. Any uncertainty about timing or ownership stops the sequence.

TR74 would run gcloud config-helper once as debynyhan@signmons.com requesting 55 minutes of validity. Internal SDK authentication, refresh, retries, metadata access and persistent cache maintenance may occur. Internal request counts are unknown. Discard process output. After success and unchanged configuration, allow one conditional cache read to check expiry strictly beyond qualification cleanup. Discard the token. Verify worker and process group exit, lock, inventory and temporary root removal. Preserve the SDK cache. No direct HTTPS, project read, IAM, qualification, spending, SQL, upload, Build, deployment or retry in TR74.

## Later stages require separate decisions

T is two minutes after recording, fixed once. Review terms in advance. No automatic launch, deadline movement or carryover.

| Minutes from T | Evidence and boundary |
| --- | --- |
| 0 to 4 | Admit TR74 during the first minute. Require coverage beyond +51, exit by +3 and independent purge before +4. The next decision may have only one minute. |
| 5 to 27 | Only after credential proof and cleanup, the proposed [IT1-R7](../APP013_P08_SA1_IT1_R7_RENEWAL_PROPOSAL_20261220.json) requires separate approval before +5. Enter before +6. Require the exact expired R6 condition, policy version and etag, original R1 token-only role, expected account and sole member. At most two CLI and nine direct HTTPS calls, one conditional replacement before +15, 420-second propagation, verification by +25, closeout by +26 and independent purge before +27. No role change or service account token minting. Expiry +116 can leave a policy row. An uncertain write may take effect. No automatic rollback. |
| 33 to 51 | Separate read-only qualification binds a new Build target and fresh resources. Reconcile exit and verified purge immediately. Begin preparing the exact Build and seek the separate policy and cleanup-access review then. |
| Before +57 | Verify policy visibility, cleanup authority and cost evidence before seeking an exact Build decision. Aim to record two to nine minutes before +57. Credential coverage for qualification alone cannot establish Build coverage. |
| 57 to 115 | Only the local [timing proof](BUILD_TIMING_REVIEW.md) was exercised. A fresh reviewed native operator and explicit decision remain necessary. Preserve the submission cutoff +77, forward cutoff +102, normal cleanup +108, independent verification +114 and purge +115. Require matching credentials strictly beyond purge, all owner permissions and preflight checks before any edit. |
| 116 to 120 | Proposed token permission expires. Attendance ends at +120. No extension. |

The [R6 readback](../APP013_P08_SA1_IT1_R6_TR73_COMPLETION_20261220.md) records operation `b43d519c-ecee-5538-864e-509524e4b283` and expiry 10:18:03 a.m. Eastern on December 20. R7 targets only that exact condition for debynyhan@signmons.com on signmons-build@signmons.iam.gserviceaccount.com. A missing or changed condition stops the proposal. The separate [last policy observation](../APP013_P08_SA1_BQ21_POLICY_VERIFICATION_20261220.md) found missing quota access. R7 cannot correct it. A later Build could leave three grants without automatic expiry. The proposed USD 1 allowance cannot cap retained source, image and log costs. [BQ21](../APP013_P08_SA1_BQ21_BUILD_EXPIRED_UNEXECUTED_20261220.md) remains retired.

## Evidence and review steps

1. Match the [untimed object](TR74_REVIEW.json) to [readiness](TR74_READINESS.json). Credential operation `895fb2b9-a752-59e6-b8f0-15dcf9e4b065`. Review SHA-256 `9776216fcfbcf93a9f7dfb95bb6d8750d43faabdd888b1b8aece2449f2975051`. The check compares planner commit `22f9324900c91ee25b141ed5d0dcf271fd74f137`, backend `6f77aee3afcfe03180ffff0c72667a548a9e9d85`, the disabled binding, 1,326 credential SDK files and 1,330 across the coordinated package. The planner accepts an exact recorded review only. The checker expects no TR74 reservation or timed files. Confirm branch tips and evidence again before recording.
2. Inspect [TR74 tests](test_tr74.py) and [results](tr74_results.json). The 77 cases cover a fake credential worker, simulated cache data, independent cleanup, eligibility, incomplete evidence, replay, concurrency and late decisions. A stale fixture reference in the initial test was corrected to use the original TR69 result. Two complete outputs matched SHA-256 `73ed915360a485fb17e518d64ac63ea687ee38757c7f3f75e0094a3c6f612ab8`.
3. Compare the [R7 pending operator](../APP013_P08_SA1_IT1_R7_OPERATOR_TEMPLATE_20261220.py.txt), [package](../APP013_P08_SA1_IT1_R7_EXECUTION_PACKAGE_20261220.json) and [validator results](../APP013_P08_SA1_IT1_R7_LOCAL_VALIDATION_20261220.json). Both runs matched. 38 policy cases, seven entry cases and 80 history tamper checks passed, with 31 source and 882 SDK pins. The old operator refused the R6 condition. All six past grant IDs were rejected.
4. Reproduce from the focused governance root before use. These commands are offline. Never execute a pending operator for review.

```sh
set -eo pipefail
python3 -I -B APP013_P08_SA1_IT1_R7_OPERATOR_VALIDATION_20261220.py.txt | cmp - APP013_P08_SA1_IT1_R7_LOCAL_VALIDATION_20261220.json
cd APP013_P08_SA1_COORDINATED_20261219
shasum -a 256 TR74_REVIEW.json
python3 -I -B check_tr74.py | cmp - TR74_READINESS.json
python3 -I -B test_tr74.py | cmp - tr74_results.json
python3 -I -B test_build_timing.py | cmp - build_timing_results.json
python3 -I -B session_review.py | cmp - session_results.json
python3 -I -B owner_review.py | cmp - owner_results.json
```

The rehearsal placed qualification purge at +35 and policy evidence at +35:40 (minutes and seconds from T). Recording 1,190 seconds later at +55:30 left a full entry minute from +57:30 to before +58:30. These are synthetic timings. The original late arrival failed. Slower preparation may still exhaust the available time. The local timing gate uses inert copies after validating scope and closeout. It cannot sign or dispatch a live Build. Engineering must compare any future live operator to the reviewed limits and stop on unsupported facts.

Engineering completed the four local items. Timing, owner and session comparisons, 133 SA1 tests, Python compilation, indentation checks, lint, offline Nest build with disposable client generation, architecture, baseline, consistency, 25 safeguards and whitespace passed. No UI or schema change required browser or database QA. Next observable result requires a separate timely attended TR74 decision and verified one-use coverage and purge. Withdraw the unused package on drift. Release DISABLED. AUTH_OUTCOME_UNKNOWN. Walkthrough 4/8 accepted. 3A OPEN. R1 newly closed 0/27. No overall percentage or ETA validated. No scope deviation.
