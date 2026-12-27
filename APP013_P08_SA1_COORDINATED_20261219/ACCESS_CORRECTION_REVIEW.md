# APP-013 / 3A / P08 / SA1 · Paired access correction

**December 27, 2026 · Local compatibility verified · External HOLD · Release DISABLED**

Debynyhan Banks replied “proceed” to the [paired correction decision](WORKER_INTEGRATION_REVIEW.md). This resolved escalation for both local access corrections and their cleanup tests only. The [section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md) starts at governance `3dc423f` and backend `046b181`. The last two engineering checkpoints `c49829d` and `3dc423f` and this one added no connected evidence. Stop and escalate to Debynyhan Banks. No scope deviation.

## Finding and decision

The two replacement procedures now agree locally with the current decision references, staged tool commit `0a1e626`, operation directories, timing and compact reservation format. The original dated templates remain frozen and ineligible. This resolves the identified local record incompatibilities. The original authentication outcome remains unknown.

**Do not schedule an attended session yet.** The corrected entry points consume only synthetic observations. No live SDK refresh, cached coverage observation or IAM transaction is wired into this package. The old worker inspection remains disabled. A transcript cannot establish the state of Google Cloud.

The smallest decision for Debynyhan is whether to pause or authorize engineering to prepare the actual credential and renewal worker entry points and independent cleanup together for source review, with dispatch still disabled. Require the same reviewed inputs, exact staged source, deadline checks and one-use recovery records at the action boundary. Keep the five external approvals separate. No new standalone simulation, automatic continuation, attendance request or new ticket.

## Implementation and evidence

Two implementers delivered the [credential procedure](corrected_credential.py) and [renewal procedure](corrected_renewal.py) in parallel. The integration lead delivered [entry, supervision and independent cleanup](corrected_access.py). An independent tester reviewed the combined path. No fallback.

| Check | Observed locally |
| --- | --- |
| Credential | One synthetic refresh result, verified exit and group absence, one conditional coverage observation. Coverage must extend strictly past the required deadline. Four files checked. |
| Renewal | Two synthetic CLI observations and nine ordered HTTP observations. Only the expected predecessor changes in the fixture. Readback waits at least 420 seconds after acknowledgment. No role write or service-account token. Thirteen files checked. |
| Handoff | The supervisor replays the independently supplied packet and compares both credential result and purge digests. It also checks the original private directory identity, same key, consumed claims, completed projection and absence of the credential work directory. |
| Cleanup | A separate process consumes each cleanup claim after verified worker exit. It verifies ownership, lock, compact file contents and the exact sealed inventory before removing disposable files. Both successful result and purge hashes match the existing attended fixture. |

The canonical paths are checked before substituting the same directory names inside a private temporary test directory. The evidence check uses that actual disposable path. All clock observations and decisions are synthetic. The child processes, file operations, lock acquisition, exit checks and ledger verification run locally. A late purge can remove validated files while keeping progression blocked. Missing, changed or uncertain evidence cannot produce success. Temporary test teardown is separate from verified cleanup.

Independent testing initially reproduced acceptance of copied public hashes without prior claims, a different recovery key and a changed all-zero decision revision. The fixes require the same authenticated completion, fresh decision comparison and nonempty revision. Regression tests also exercise a modified reservation, failed worker, expired and late cleanup, mismatched scopes, timing drift, retired IDs and repeated entry.

## Review steps

From the focused governance checkout on the designated Mac with the existing [staged checkout](STAGING_REVIEW.md), run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB corrected_access.py --check
"$PY" -IB -m unittest discover -s . -p 'test_corrected_*.py'
shasum -a 256 corrected_results.json
```

Expect synthetic only, HOLD, release DISABLED, 23 passing tests and [manifest](corrected_results.json) SHA-256 `b7f3792ddfc8068eb12113a5fce40b793599874afa1c54cae1094f6a60836cd4`. The manifest pins source hashes and disabled status. Inspect the [paired supervisor tests](test_corrected_access.py), [credential tests](test_corrected_credential.py) and [renewal tests](test_corrected_renewal.py). No credential material or actual owner decision is required.

All 187 tests passed. The 23 focused tests accompany 28 integration, 25 attended, 18 one-use operation, 15 operator, 11 planner, 10 staging, six workflow, nine backend candidate, 13 Node diagnostic and 29 governance tests. Saved checks, lint, disposable offline Prisma and Nest build, architecture, frozen baseline, paired consistency and whitespace passed. Browser and database QA were inapplicable to unchanged UI and schema behavior.

## Acceptance

No real session, credentials, SDK cache, IAM, provider, Build, deployment, billing, payment, customer data or appointment action. Approved spend remains $0. Withdrawing the three corrected modules leaves the prior external hold intact. Authentication remains `AUTH_OUTCOME_UNKNOWN`. A diagnostic Build with verified registry digest and cleanup is still required before separate staging deployment, a correlated protected GET and signed Sandbox proof on the same admitted job. Walkthrough 1A, 1B, 2A and 2B accepted (4/8). Section 3A remains open. Overall MVP percentage and ETA remain unverified.
