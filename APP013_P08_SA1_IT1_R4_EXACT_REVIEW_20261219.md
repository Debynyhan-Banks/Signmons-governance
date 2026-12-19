# IT1-R4 conditional renewal review for December 19

APP-013 / 3A / P08 / SA1 — December 18 local review for Saturday, December 19. IT1-R4 plan prepared and tested offline. HOLD. Debynyhan Banks confirmed 9–11 a.m. Eastern without overlap for availability only. The proposed 9:04 a.m. renewal needs fresh credential coverage strictly beyond 9:50, independent credential cleanup and separate exact IAM approval before 9:04. Friday’s timing no longer fits and TR66 is consumed. Next decision is whether to prepare a fresh one-use credential check locally for Saturday. No live action scheduled, credential access, IAM change, qualification, Build or spending. Current IAM and serviceusage.services.use UNKNOWN. QP3 remains unbound. See APP013_P08_SA1_IT1_R4_EXACT_REVIEW_20261219.md. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted 4/8, 3A OPEN, R1 newly closed 0/27. No scope deviation.

## Decision and timing

The [planning card](APP013_P08_SA1_IT1_R4_PLAN_CARD_20261219.md) records approval for local preparation at governance `c6617c7c366cdb1e7b249c58f2230f4379880a80`. This review uses the new Saturday availability. All times below are Eastern. The implementer must verify the prerequisite receipts and remaining time before requesting a live decision. The template has no live authority. Never invoke it for validation.

At 8:24:37 p.m. Friday the 8:04 p.m. fixture had already missed its one-minute launch window. [TR66](APP013_P08_TR66_RESULT_20261218.json) proved coverage strictly beyond 8:50 p.m. and [cleanup](APP013_P08_TR66_LOCAL_CLOSEOUT_20261218.json) succeeded. Actual expiry remains unknown. The earliest qualification finish is 46 minutes after renewal starts, from 22 minutes to purge, six minutes of separation and 18 minutes of qualification. That makes 8:04 the latest Friday start supported by the receipt. The schedule also requires more than 109 minutes before expiry, including five further minutes of separation and a 58-minute timing bound. Both constraints ruled out a later start in the 8–10 p.m. window. No renewal was attempted.

| Saturday milestone | Proposed time | Required evidence or limit |
| --- | --- | --- |
| Credential prerequisite | 9:00 a.m. | Separate review and decision needed. Prove coverage strictly beyond 9:50 a.m. and independent cleanup before the renewal. |
| Renewal admission | 9:04 to before 9:05 | Require fresh prerequisite evidence, continued attendance without overlap, matching plan and separate exact approval after cleanup and before 9:04. |
| Last policy dispatch | Before 9:14 | One etag-protected update at most. No retry. |
| Verification | Before 9:24 | Wait 420 seconds after dispatch. Verify role, policy delta and effective access. |
| Closeout and purge | Before 9:25 and 9:26 respectively | Confirm worker exit, preserve the SDK cache and independently verify absence of the owned temporary directory. |
| Qualification timing bound | 9:32–9:50 | Used for spacing and credential coverage only. |
| Build timing bound | 10:01 | Used for the 58-minute timing check only. |
| Conditional grant expiry | 11:00 | Fixed end of availability. |

The four-minute interval before the renewal also needs to accommodate evidence review and a separate timely owner decision. Missed deadlines, evidence gaps, drift or uncertain outcomes require a stop. Do not shift the times, reuse a receipt or treat Saturday attendance as live approval.

## Exact scope

Only the [previously verified](APP013_P08_SA1_IT1_R3_RESULT_20261218.json) expired binding titled `IT1-R3-1210587e-a0de-49d4-86c5-a82547b33041` with expression `request.time < timestamp('2026-12-18T15:45:00Z')` is eligible. Keep the original IT1-R1 role `projects/signmons/roles/SignmonsBuildAccessToken`, its single permission `iam.serviceAccounts.getAccessToken`, the sole member `user:debynyhan@signmons.com` and target `signmons-build@signmons.iam.gserviceaccount.com`. After matching version 3 policy and etag reads, the sole proposed change would replace the condition with title `IT1-R4-04b3ec17-a1ba-4c19-bbef-51e84a8d1edd` and expression `request.time < timestamp('2026-12-19T16:00:00Z')`. Preserve unrelated bindings and audit settings.

A separately approved attempt would allow at most two CLI calls and nine direct HTTPS requests including one policy write. SDK authentication, internal retries and cache maintenance may occur. No role writes, service-account token minting, direct cache reads, SQL, automatic retry, rollback, qualification, Build, payments, deployment, customer action or added spending. An uncertain write may have taken effect. Stop and retain sanitized evidence. The same-job Sandbox payment, matching signed event and durable gate remain open.

## Review and reproduce

1. Inspect the [plan](APP013_P08_SA1_IT1_R4_PLAN_20261219.json) for operation `04b3ec17-a1ba-4c19-bbef-51e84a8d1edd` and its UTC times. Compare the [pending template](APP013_P08_SA1_IT1_R4_OPERATOR_TEMPLATE_20261219.py.txt) to [December 18](APP013_P08_SA1_IT1_R4_OPERATOR_TEMPLATE_20261218.py.txt). Only the date-specific file references changed. The [package](APP013_P08_SA1_IT1_R4_EXECUTION_PACKAGE_20261219.json) differs only in the template hash. The historical proposal, local decision and [closeout](APP013_P08_SA1_IT1_R4_CLOSEOUT_20261218.py.txt) are unchanged.
2. From the focused governance worktree run the offline validator below. Exit 0 indicates a byte-for-byte match with the [sanitized results](APP013_P08_SA1_IT1_R4_PLAN_VALIDATION_20261219.json). It verifies Friday’s shortfall and Saturday’s plan, then redirects only artifact lookup in the pinned offline suite. All entry tests use synthetic calls, receipts, clocks and temporary IDs.

```sh
set -eo pipefail
python3 -I -B APP013_P08_SA1_IT1_R4_PLAN_VALIDATION_20261219.py.txt | cmp - APP013_P08_SA1_IT1_R4_PLAN_VALIDATION_20261219.json
```

| Artifact | SHA-256 |
| --- | --- |
| Canonical plan | `7eed756199bde473a7147db2b266fcb8aebd5885dcea7d00457f892fdad7f7f9` |
| Package | `01b6dc9c06e8f95376d4b39b409adabcc7affa8e56d2a8cb82c49c8f60f569f0` |
| Template | `996405cdfbc90fc6c638d960fca9593e595243e28699d78bc84212028ef4b510` |
| Closeout | `169776a2d2e71e5f58b0f8fd31e4e2d4730fd757d26d2ed79b45c20934e1f91d` |

All 31 policy cases, four entry cases, 24 tamper checks and four additional timing boundary refusals passed. The validator checked 31 backend source files against `f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed` and 882 SDK files. Six renewal tests, 96 adjacent SA1 tests and 25 governance tests passed. TR66, IT1-R3 and the prior IT1-R4 offline results reproduced. Frozen baseline, both consistency checks, architecture, compilation, indentation, JSON and whitespace checks passed. No application or database behavior changed. Application lint, build and browser QA were inapplicable. No new live or owner acceptance evidence.
