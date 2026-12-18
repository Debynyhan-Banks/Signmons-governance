# QP2 single-permission qualification closeout

APP-013 / 3A / P08 / SA1 — December 18 QP2 consumed once at 10:20 a.m. Eastern. Build account identity and short-lived token checks passed. The permission query returned HTTP 200 but serviceusage.services.use remains UNKNOWN. Independent local purge verified at 10:24:06. No retry, IAM change, upload, Build or spending. HOLD. Next decision for Debynyhan Banks is whether to authorize local review of a sanitized response classification before any fresh qualification. Keep existing permission gates. Do not reuse QP2 or the 9:46 Build window. See APP013_P08_SA1_QP2_COMPLETION_20261218.md. Release DISABLED, AUTH_OUTCOME_UNKNOWN, 3A OPEN, accepted 4/8, R1 newly closed 0/27. No scope deviation.

## Live evidence

The [review](APP013_P08_SA1_QP2_REVIEW_20261218.md) at `f87ecba` and [owner decision](APP013_P08_SA1_QP2_DECISION_20261218.json) at `c8094b1` bound only operation `432c4f67-9b77-4615-832b-0395c794615f`. The operator observed approval at 10:18:20 a.m. Eastern and recorded it at 10:18:47. Backend `f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed` and its release binding were unchanged.

| Eastern time | Observation |
| --- | --- |
| 10:20:00 | One reviewed worker started. The project number, company configuration and account checks passed. |
| By 10:20:02 | Two company CLI commands and three direct HTTPS requests completed. Service-account lookup, token issuance and project permission query each returned HTTP 200. The worker exited with code 0 and its temporary binding was removed. |
| 10:24:06 | A separate process verified worker exit, the decision and source bindings, owned lock and records, then removed the owned root and confirmed absence. The verifier binding was removed. The SDK cache was preserved. |

The [result](APP013_P08_SA1_QP2_RESULT_20261218.json) and [local closeout](APP013_P08_SA1_QP2_LOCAL_CLOSEOUT_20261218.json) preserve the sanitized evidence. The final request used the Build identity after the unique ID matched and the returned token passed the lifetime guard for the 120-second project-read-only request. Only `serviceusage.services.use` on `signmons` was queried. Configuration matched afterward. No token or raw response was retained in governance. Independent process-group absence was not measured. SDK internal requests, refresh and cache effects are unknown. Local cleanup does not establish provider revocation. No direct cache query, SQL, role change, policy write, customer action or follow-on operation.

## Why the result is unknown

The [operator](APP013_P08_SA1_QP2_OPERATOR_TEMPLATE_20261218.py.txt) records the status before parsing the body. It returns PRESENT for the exact requested permission and NOT_RETURNED for an explicit empty list. The final status was recorded, the worker finished on time and the configuration matched, but neither classification survived. The current exception handling combines parse, shape, timing and interruption failures into UNKNOWN. The retained evidence cannot distinguish them.

Google's [permission result](https://docs.cloud.google.com/resource-manager/reference/rest/Shared.Types/TestIamPermissionsResponse) contains the allowed subset. [ProtoJSON](https://protobuf.dev/programming-guides/json/) allows an empty repeated field to be omitted. An omitted field is one plausible explanation. The synthetic omitted-field case produces UNKNOWN, but the live response shape is unavailable. Do not infer either presence or absence or change IAM from this evidence.

## Review and remaining work

1. Match the operation ID and scope SHA-256 in the [scope](APP013_P08_SA1_QP2_SCOPE_20261218.json), decision and result. Verify the five reservations, three status codes, UNKNOWN outcome and unchanged configuration.
2. Check worker exit, root absence, the closeout timestamp inside the approved interval and no retry. The isolated QP2 validator reproduced its 35 synthetic cases and 14 guard checks. No runtime, browser, database or UI changes were made.
3. Stop. The smallest proposed next step is local testing of bounded categories for omitted, explicit empty, malformed or unexpected responses and clock or interruption failures, without retaining raw content or weakening the success rule. Implementation and a new live operation require distinct decisions. Refresh expired prerequisites before any future live check. The earlier BQ18 receipt covered a different operation through 10:44 and the IT1-R3 condition expires at 10:45 Eastern. Neither authorizes further work.

The Build and later authentication diagnostic remain on hold. The same-job Sandbox payment and matching signed event remain open. No new walkthrough milestone was accepted.
