# TR68 · One credential check proposed for Saturday, December 19, 2026

**Local preparation only. No dispatch authorized or scheduled.** The owner confirmed 11 a.m.–1 p.m. Eastern without overlap and approved [local preparation](APP013_P08_SA1_IT1_R5_LOCAL_DECISION_20261219.json) of this pair at governance 737272577d0407b87dba54ae63790ecb87d0187f. See the [card](APP013_P08_TR68_CARD_20261219.md) and [current backend](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/commit/4736bd99b1c19811c71fba9f7c9ef09b345df0b4). Previous credentials, grants and decisions cannot establish current readiness.

## First decision only

One [TR68 operation](APP013_P08_TR68_SCOPE_20261219.json) on the existing account `debynyhan@signmons.com`. The [pending template](APP013_P08_TR68_OPERATOR_TEMPLATE_20261219.py.txt) permits one gcloud config-helper invocation with a 55-minute minimum. The SDK may refresh the credential, authenticate, retry internally, inspect configuration and credential metadata, check regional access boundaries and maintain its persistent cache. Internal traffic count is unknown. All three streams go to the null device. After successful exit and configuration checks, permit one conditional cache read for coverage strictly past **11:51 a.m. Eastern**. Discard the token in memory. Retain sanitized status, identifiers, counters, timestamps and cleanup evidence.

| Eastern | UTC | Required boundary |
| --- | --- | --- |
| 10:50 until before 10:59 a.m. | 15:50–15:59 | Obtain and record exact separate authority including attendance, no overlap and cleanup. Verify committed decision, reservation, source and scope. |
| 11:00 until before 11:01 | 16:00–16:01 | Admit and dispatch once. The 60-second process limit cannot extend admission. |
| Before 11:03 | Before 16:03 | Confirm exit, group absence, configuration stability, time and coverage. |
| 11:01 until before 11:04 | 16:01–16:04 | After worker exit, [independently verify](APP013_P08_TR68_CLOSEOUT_20261219.py.txt) lock, receipts, owned files and root absence. Preserve SDK cache. |

Stop on missing, late, ambiguous or mismatched evidence. No extra command, direct HTTPS, resource query, SQL, IAM action, charge, qualification, upload, Build, deployment or payment. USD 0 authorized. A confirmed result plus cleanup permits review of [IT1-R5](APP013_P08_SA1_IT1_R5_EXACT_REVIEW_20261219.md) only. The owner can decline or stop. No automatic chaining, retry, change of start or fallback.

## Verify offline

TR68 uses operation `cdaf003e-5192-4b2e-8192-40af12aa525a`, reservation `owner-renewal-20261219-tr68-1100` and canonical scope SHA-256 `dfd3b92d2fecd3b9cab2faef060d8063e1ab431abdcff17825bc39ccf038717f`. Compare the scope and pending template with TR67. The required coverage changed from 3,000 to 3,060 seconds because the [coordinated plan](APP013_P08_SA1_COORDINATED_20261219/README.md) completes qualification at +51. The admission, exit and purge limits remain 60, 180 and 240 seconds. Inspect the [combined proof](APP013_P08_TR68_VALIDATION_20261219.json) for no credential proof, no external authority and the R5 result.

From focused governance, run only the offline validator with the sibling backend at 4736bd9. Do not run either pending operator.

```sh
set -eo pipefail
python3 -I -B APP013_P08_TR68_VALIDATION_20261219.py.txt | cmp - APP013_P08_TR68_VALIDATION_20261219.json
```

Two identical runs passed. The [validator](APP013_P08_TR68_VALIDATION_20261219.py.txt) uses temporary synthetic configuration, decisions, process and cache responses, local source comparisons and SDK file hashes. It blocks network traffic, credential files and SDK execution. The 19 TR68 cases include old and short horizons, failed CLI, insufficient coverage, success, authority, deadline and overlap failures. Replay, lock contention and premature and late cleanup were refused. Actual credential coverage, live account state, configuration and later access remain UNKNOWN. Release DISABLED, AUTH_OUTCOME_UNKNOWN. No scope deviation.
