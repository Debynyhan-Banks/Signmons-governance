# BQ18 Build review for December 18, 2026

APP-013 / 3A / P08 / SA1 — December 18 BQ18 Build review prepared locally. HOLD. The 9:46 a.m. Eastern target is unscheduled. No new live check, IAM change, upload, Build or spending approved or performed. BQ18 qualified the owner prerequisites through 10:44 for one target only. TR65 proved coverage beyond 9:35 only. IT1-R3 expires at 10:45. The Build account's project quota permission is UNKNOWN and checked after grants and upload. Next decision for Debynyhan Banks is whether to prepare a separate, minimal permission check before risking those changes. Verify credential handoff and independent cleanup, confirm cost and attendance, refresh expired prerequisites, and obtain distinct one-use decisions before live work. See APP013_P08_SA1_BQ18_BUILD_REVIEW_20261218.md. Release DISABLED, AUTH_OUTCOME_UNKNOWN, 3A OPEN, accepted 4/8, R1 newly closed 0/27. No scope deviation.

## Decision and evidence

The owner directed preparation after [BQ18 closeout](APP013_P08_SA1_BQ18_COMPLETION_20261218.md) at governance commit `7d8da18`. This checkpoint covers the Build candidate and its offline tests only. The diagnostic image would support a later investigation of application authentication. The 3A acceptance criterion still requires a Sandbox payment on the accepted job and its matching signed event with the durable payment gate.

The [candidate](APP013_P08_SA1_BQ18_BUILD_PLAN_CANDIDATE_20261218.json) has no decision. Its external-stage schema allows checking the exact native inputs. Native authorization rejected the missing receipt. Only synthetic decisions in memory and injected proof transports were used. The [request template](APP013_P08_SA1_BQ18_BUILD_REQUEST_TEMPLATE_20261218.json) requires a verified upload generation. There is no final plan, active operator, new access request or implicit follow-on action.

| Binding | Reviewed value |
| --- | --- |
| Tool commit | `f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed` |
| Application commit | `a33d0bedcc3b1386f5c0cbed438daa6bccadc716` |
| Qualification | [One target](APP013_P08_SA1_BQ18_QUALIFICATION_RECEIPT_20261218.json), checked at 9:17:32 a.m. Eastern, local cleanup confirmed at 9:18:04 |
| Build operation | `9a4613dd-6aef-4c2c-9df4-4129d2743443` |
| Canonical SHA-256 excluding decision | `d739dff088380625064538ebabec49e98b4e251c33888ca38d6e18505bd9cae5` |
| Source | 416 entries, 610,516 bytes. Only the two Node FROM references in Dockerfile changed to the resolved digest. |
| Prepared archive | 610,578 bytes in memory, SHA-256 `1a8889696093b0abad2981ac51ef35f7280101d061e1c579daf147957da29a89` |

## What could stop this Build

BQ18 verified the company user's required access. The Build service account is a separate principal. The runner sends a project quota header, then requires both `logging.logEntries.create` and `serviceusage.services.use` for that account. [Logs Writer](https://docs.cloud.google.com/iam/docs/roles-permissions/logging) supplies the first. [Quota project access](https://docs.cloud.google.com/docs/quotas/set-quota-project) may come from another binding. No retained receipt establishes the latter permission for the Build account. An absent permission and an inconclusive response would both stop submission. The existing order checks this only after three grants and source upload.

**Recommendation for owner review** — prepare a separate bounded check of that single permission for the Build identity on project `signmons` before risking the grants and upload. First look for a current independently verifiable result. A direct effective check would require separately reviewed token issuance, permission query and cleanup. A refusal or inconclusive response leaves access unknown. No token issuance, role addition, qualification extension or change to the three-grant scope is authorized here. Keep the existing post-grant checks intact.

## Proposed clock and credential limits

All times below are Eastern on December 18. These are fixed review inputs. Do not slide the times or reuse consumed operations.

| Time | Condition |
| --- | --- |
| Before 9:44:30 a.m. | Independently review exact execution and closeout, cost, retention, attendance with no overlap through purge, and separate credential and Build decisions. |
| 9:44:30–9:44:35 | Proposed credential admission, strictly before the upper bound. One conditional owner SDK check at 3,570 seconds with standard streams discarded. |
| 9:45:30 / 9:45:45 / 9:45:55 | SDK deadline, worker closeout, independent purge. Allow one conditional immutable cache read only after clean exit. Require verified expiry strictly beyond 10:44. |
| 9:46 / 10:06 | Proposed start and exclusive submission cutoff. Require confirmed credential cleanup and the separately approved Build before dispatch. |
| 10:31 / 10:37 / 10:43 | End forward work, normal cleanup, independent closeout. |
| Before 10:44 | Confirm owned process exits, preserve bounded results and verify private root removal after admission has closed. Qualification ends at 10:44. |
| 10:45 | IT1-R3 minting grant expires and the original availability window ends. This does not remove Build role bindings. |

The [timing review](APP013_P08_SA1_BUILD_CREDENTIAL_TIMING_REVIEW_20261204.md) leaves five seconds after proposed independent purge. A one-hour token issued at 9:44:30 would have only 30 seconds to spare. Actual lifetime, SDK latency, retries and cache state are unknown. The fixture adapts the consumed TR65 template in isolation, checks 1,326 pins and replaces SDK execution with inert Python. It simulates worker exit and the purge clock. It does not prove a separate process can verify the live handoff on time. The original four-minute closeout cannot be reused. A reviewed deadline-enforcing handoff is still needed. Both native phases recheck current owner token equality and expiry. Stop if any check or deadline fails. If a bounded handoff cannot fit, separately review the existing timing card's in-Build refresh alternative. No automatic fallback.

## External effects if separately approved later

- The company operator would grant `signmons-build@signmons.iam.gserviceaccount.com` Storage Object Viewer on `gs://signmons_cloudbuild`, Artifact Registry Writer on `us-east5/signmons` and Logs Writer on project `signmons`. Require absence before addition. These bindings have no automatic expiration. A failed cleanup can leave access behind.
- After 420 seconds, upload once with a create-only precondition and verify the returned generation and bytes. Mint at most one 600-second service-account token with cloud-platform scope for repository and project permission tests and exact source readback. Require the resolved builder and Node digests. Submit at most once with 120 seconds queue lifetime and 1,200 seconds runtime. The template includes a Docker push and declares the same image as an output.
- Shared ceilings are 40 CLI invocations, 220 direct HTTPS requests, two cache reads and zero SQL. SDK authentication, cache maintenance and internal retries have unknown request counts. At most 180 polls including cleanup, three reconciliation lists and one cancellation of a verified owned Build. No resubmission after uncertainty.
- Reconcile provider state, remove only owned grants, and independently verify terminal success, source generation, step and registry digests, and all three grant absences. Uncertain ownership, missing proof or cleanup failure blocks adoption. Keep safe results and consumed identifiers, preserve the SDK cache and shared lock, and report residuals. A private purge does not remove cloud artifacts. No deployment, release activation, payment, customer data, billing change or production action.

**Cost** — USD 0 newly authorized. The candidate illustrates the contract maximum of USD 1. This amount has no approval and cannot cap provider charges. At [Cloud Build's published rate](https://cloud.google.com/build/pricing) of USD 0.006 per default-pool e2-standard-2 minute, 20 minutes would cost USD 0.12 for compute alone before credits. Free-tier availability, currency, usage, transfer and total exposure remain unknown. BQ18 observed seven days of bucket soft deletion, zero bucket lifecycle rules and zero repository cleanup policies. Under existing retention, [source storage](https://cloud.google.com/storage/pricing), [image storage](https://cloud.google.com/artifact-registry/pricing), scanning and [logs](https://cloud.google.com/stackdriver/pricing) may incur continuing charges. Even an unconfirmed upload may leave an object.

## Reproduce the offline review

From the focused governance checkout with the existing pinned backend and SDK, run these two scripts only for local review.

```sh
python3 -B APP013_P08_SA1_BQ18_BUILD_LOCAL_VALIDATION_20261218.py.txt
python3 -B APP013_P08_SA1_BQ18_BUILD_CREDENTIAL_TIMING_20261218.py.txt
```

1. Compare [Build evidence](APP013_P08_SA1_BQ18_BUILD_LOCAL_VALIDATION_20261218.json) with the candidate, request and receipt. The validator checks file bytes, all 891 SDK pins, installed policy transformations against inert clients, six refusal paths and the actual purge boundaries in disposable fixtures. The modeled success goes through independent closeout. Insufficient coverage stops before grants. Missing quota permission and uncertain upload each stop before submission. All four synthetic roots were removed.
2. Compare [credential evidence](APP013_P08_SA1_BQ18_BUILD_CREDENTIAL_TIMING_20261218.json) by outcome. Elapsed times vary. Expiry one second beyond purge passed. Equality failed. Nonzero exit and simulated late return skipped the cache. Admission at cutoff, early purge, unconfirmed worker exit and purge at deadline were refused.
3. In the focused backend's `evidence/APP-013/p08-sa1-release-local-20261129`, `python3 -B -m unittest test_release test_qualification test_integration` passed 96 tests, including contention, interruption and cleanup. No application, dependency, UI or database change. Application lint, compilation, browser and database gates are outside this evidence-only change.

Stop here. Reconcile the latest pointer and receipts before any continuation. If the window is missed, obtain fresh attendance, refresh the expired evidence and bind a new timed review. Do not retry these operations.
