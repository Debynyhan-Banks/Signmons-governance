# Local permission classification review

APP-013 / 3A / P08 / SA1 — December 18 local permission response classification implemented and tested on disposable copies. All 47 synthetic cases passed, preserving 35 prior outcomes. The consumed QP2 permission result remains UNKNOWN. No new live operation, credential, IAM, upload, Build or spending. HOLD. Next owner decision is whether to prepare a fresh one-permission qualification using the reviewed classifier after reconciling current prerequisites and attendance. Separate live approval required. Do not reuse any previous operation or window. See APP013_P08_SA1_QP_RESPONSE_REVIEW_20261218.md. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted 4/8, 3A OPEN, R1 newly closed 0/27. No scope deviation.

## What changed

The [approved card](APP013_P08_SA1_QP_RESPONSE_CARD_20261218.md) follows [QP2 closeout](APP013_P08_SA1_QP2_COMPLETION_20261218.md) at governance `26bc71a`. The [patch](APP013_P08_SA1_QP_RESPONSE_CLASSIFIER_20261218.patch) changes the final permission parser, worker result and independent verifier together. This is a local implementation for the next review. The validator applies it only to a temporary copy. The consumed operator and receipt hashes remain intact. The original live result has no reason field and cannot be reconstructed from HTTP 200.

The worker records one fixed reason alongside the outcome. It preserves the strict JSON parser, project, Build principal, exact permission, quota header, time limits, token guard and reservation order. The verifier checks that reason, outcome, response codes, reservations, timeliness and configuration flags agree before removing the fixture. Neither a credential nor a provider message, response body, arbitrary field name or permission value is copied into the diagnostic field.

| Final response or control | Outcome | Reason |
| --- | --- | --- |
| HTTP 200, only the exact requested permission, all guards passed | PRESENT | EXACT_PERMISSION |
| HTTP 200, only an explicit empty permission list, all guards passed | NOT_RETURNED | EMPTY_LIST |
| Empty object | UNKNOWN | OMITTED_FIELD |
| Explicit null permission list | UNKNOWN | NULL_FIELD |
| Wrong type, extra fields, repeated or unrelated permissions | UNKNOWN | WRONG_TYPE, UNEXPECTED_FIELDS or UNEXPECTED_LIST |
| Invalid bytes, malformed JSON, duplicate keys or excessive nesting | UNKNOWN | INVALID_JSON |
| Non-200 status or unconfirmed transport | UNKNOWN | HTTP_REFUSED or TRANSPORT_UNCONFIRMED |
| Expired token at final check, clock or deadline failure, interruption | UNKNOWN | TOKEN_EXPIRED, CLOCK_OR_DEADLINE or INTERRUPTED |
| Configuration check failed or earlier prerequisite unconfirmed | UNKNOWN | CONFIG_UNCONFIRMED or CHECK_UNCONFIRMED |

A late worker overrides any earlier reason. Otherwise a failed configuration comparison takes precedence. Only EXACT_PERMISSION can yield PRESENT. An omitted field is inconclusive. No classification grants permission to change IAM. The code does not infer the cause of the earlier live result.

## Review and reproduction

From the focused governance worktree with backend `f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed` and the pinned SDK, run the following offline checks. Do not apply the patch to the historical checkout.

```sh
set -eo pipefail
git apply --check --whitespace=error APP013_P08_SA1_QP_RESPONSE_CLASSIFIER_20261218.patch
python3 -I -B APP013_P08_SA1_QP_RESPONSE_VALIDATION_20261218.py.txt | cmp - APP013_P08_SA1_QP_RESPONSE_VALIDATION_20261218.json
python3 -I -B APP013_P08_SA1_QP2_VALIDATION_20261218.py.txt | cmp - APP013_P08_SA1_QP2_VALIDATION_20261218.json
```

1. Inspect [the new evidence](APP013_P08_SA1_QP_RESPONSE_VALIDATION_20261218.json) for the empty, omitted, malformed, expired, interrupted and successful cases. All 15 reason codes were exercised. Nine inconsistent verifier inputs were refused, including a fabricated positive, unrecognized reason, extra body, changed configuration and non-200 success. Lock, symlink, replay, foreign marker and inventory checks remained effective.
2. The [test harness](APP013_P08_SA1_QP_RESPONSE_VALIDATION_20261218.py.txt) checks the original operator and saved evidence against governance `26bc71a`, verifies the patch and resulting operator digests, and tests the real strict parser, bounded transport and closeout with synthetic identities, inert children, substituted HTTP and simulated clocks. Original and patched evidence reproduced byte for byte. No real SDK, credential or provider access.
3. From the focused backend's `evidence/APP-013/p08-sa1-release-local-20261129`, `python3 -B -m unittest test_release test_qualification test_integration` passed 96 tests. Application lint, build, database and browser QA are outside this governance-only change. The release binding and backend are unchanged.

## Stop and remaining decision

The owner may authorize preparation of a fresh qualification for the same single permission. The implementer must recheck eligibility, incorporate the patch in a newly pinned operator and verifier, rerun the synthetic checks and bind fresh timing with owner attendance and no overlap. No new operator, approval, access grant or appointment is prepared here. The prior grant's recorded expiry is December 18 at 10:45 a.m. Eastern. No current access is assumed. A new live decision would still be required. The next useful observation is a verified reason paired with its outcome and independent cleanup. Build, application authentication and the same-job Sandbox payment and signed event remain open.
