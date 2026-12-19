# TR67 one-use credential review for Saturday, December 19

APP-013 / 3A / P08 / SA1 — December 19 TR67 and matching 6:44 IT1-R4 plan prepared locally. HOLD. Debynyhan Banks confirmed 6:40–8:40 a.m. Eastern without overlap, superseding 9–11 a.m. The 9:04 plan is inactive. Next decision is exact TR67 approval recorded from 6:30 until before 6:39 a.m. Eastern for one 6:40 credential check and independent purge before 6:44. Require coverage strictly beyond 7:30, verified cleanup and a separate timely decision before any IAM action. No live steps scheduled or executed. Current coverage, IAM and serviceusage.services.use UNKNOWN. QP3 unbound. No qualification, Build or spending. See APP013_P08_TR67_EXACT_REVIEW_20261219.md. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted 4/8, 3A OPEN, R1 newly closed 0/27. No scope deviation.

## Decision and limits

The [card](APP013_P08_TR67_CARD_20261219.md) records approval to prepare this check locally and move the paired timing earlier at governance `f243d00375f558055759285cdaf1271c0e15493e`. Only the 6:40–8:40 window remains active for planning. Friday's TR66 was consumed. No approval or proof carries over. The owner must be present without overlap through cleanup.

| Eastern time | Requirement |
| --- | --- |
| From 6:30 until before 6:39 a.m. | Obtain and record a separate decision for the exact operation and scope. |
| 6:40 to before 6:41 | Verify the decision, configuration and source pins. Reserve and dispatch once. |
| Before 6:43 | Verify worker and process group exit, stable configuration and the outcome. |
| From 6:41 until before 6:44 | Following worker exit, independently check lock and receipts, remove only the owned operation directory and verify absence. Preserve the persistent SDK cache. |

If approved, use the [exact scope](APP013_P08_TR67_SCOPE_20261219.json) for one gcloud config-helper invocation on `debynyhan@signmons.com` with a 55-minute minimum expiry. Redirect input, output and error to the operating system's null device. The SDK may authenticate, refresh credentials, retry internally, inspect configuration and credential metadata, check regional access boundaries and maintain its cache. Internal request count is unknown. Allow one conditional read of the local cache after successful exit to verify coverage strictly beyond **7:30 a.m. Eastern**. Discard the token immediately. Retain sanitized status, counters, timestamps, identifiers and cleanup evidence.

No separate retry, direct HTTPS, provider resource calls, remote SQL, IAM action, qualification, Build, payment, deployment or additional spending. Stop on drift, missed timing, insufficient or unknown coverage, or incomplete cleanup. Success would allow consideration of the [separate IT1-R4 review](APP013_P08_SA1_IT1_R4_0644_EXACT_REVIEW_20261219.md). Do not automatically launch either step, move its timing or revert to the later plan.

## Verify the local evidence

1. Compare the [template](APP013_P08_TR67_OPERATOR_TEMPLATE_20261219.py.txt) and [independent closeout](APP013_P08_TR67_CLOSEOUT_20261219.py.txt) to TR66. Only the operation labels, paths and date references changed. Verify the matching early plan starts at 11:44 UTC and its qualification timing ends at 12:30 UTC.
2. From the focused governance worktree, run only the offline validator below. Exit 0 verifies that the results match the [sanitized record](APP013_P08_TR67_VALIDATION_20261219.json). The validator blocks network and real credential access and uses synthetic decisions, configurations, calls and clocks.

```sh
set -eo pipefail
python3 -I -B APP013_P08_TR67_VALIDATION_20261219.py.txt | cmp - APP013_P08_TR67_VALIDATION_20261219.json
```

All 18 TR67 cases passed, including rejection of the later start, wrong reservation, changed purge time, stale scope and insufficient authority. The simulations checked CLI failure, inadequate coverage and success, replay refusal, lock contention, early and late cleanup refusal and independent purge. All 1,326 scope SDK files and 51 connected preflight pins matched. The paired renewal checks passed all 31 policy cases, four entry cases and 24 history tamper checks against 31 backend sources and 882 SDK pins.

Six renewal, 96 adjacent SA1 and 25 governance tests passed. Prior TR66 and R3/R4 results reproduced. Frozen baseline, both consistency checks, architecture, Python compilation and indentation, JSON parsing and whitespace checks passed. No application surface changed. Application lint, build, database and browser checks were inapplicable.

| Artifact | Identifier |
| --- | --- |
| Backend | `f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed` |
| TR67 operation | `f46d5915-2443-4e55-91ca-056be63f1403` |
| Canonical scope SHA-256 | `0a6624d9b4b8e75472f5e258f0f477665640551b24da887f36e4d4070d5eead1` |
| Template SHA-256 | `bfc506e623cdbcc27eafaeb4ab4205b71207896fd4630948064e43129b43833d` |
| Independent closeout SHA-256 | `f5895aa432b5216cbc1a952f094cb9f39518e4aefc27a0d21447d3c5c9963ff4` |
