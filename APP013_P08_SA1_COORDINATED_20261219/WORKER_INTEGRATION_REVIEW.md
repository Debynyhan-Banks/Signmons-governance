# APP-013 / 3A / P08 / SA1 · Worker integration review

**December 27, 2026 · LOCAL_ONLY · External HOLD · Release DISABLED**

Debynyhan Banks replied “proceed” to [the integration decision](ATTENDED_REVIEW.md). This resolved escalation only for integrating the attended controls for review. See the [section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md). Both focused branches began at governance `c49829d` and backend `8917cb6`. The prior two engineering checkpoints `08ec972` and `c49829d` and this inspection added no connected evidence. Stop and escalate to Debynyhan Banks. No scope deviation.

## Decision before another attended session

**The old access procedures cannot be launched unchanged.** The historical credential and renewal templates bind different decision files, work directories and source commits. The credential procedure also writes spaced JSON reservations while the current recovery reader requires compact bytes. Renewal pins an older approval and schedule. See [credential reservation](../APP013_P08_TR75_OPERATOR_TEMPLATE_20261220.py.txt), [renewal preflight](../APP013_P08_SA1_IT1_R11_OPERATOR_TEMPLATE_20261221.py.txt) and [current recovery reader](attended_recovery.py). These are confirmed local incompatibilities. They do not establish the cause of the earlier authentication outcome.

**Recommendation for Debynyhan** — Keep the live hold. Authorize engineering to adapt both access procedures and their cleanup together to the current staged paths, reviewed decisions, schedule and compact reservation format. Require a single review of the exact worker entry and exit paths before any request for attendance. Alternatively pause this work. No further standalone rehearsal, new ticket or automatic start. The five owner decisions and existing limits remain separate.

## What the team verified

- One implementer built [the record writer](integrated_records.py). It accepts explicit reviewed session or decision inputs, reconstructs prior evidence from Git, validates the response, approval and decision together and returns canonical filename and byte pairs in memory. It never commits or infers approval. A human still has to verify the response and attendance.
- A second implementer built [access adapters](integrated_access.py) that bind the precise historical action inputs and check current result, policy and cleanup evidence. They surface the incompatibilities above. The policy review requires a new human observation. A prior policy answer is unusable.
- The lead connected [the supervisor](integrated_dispatch.py) and [isolated inspection worker](integrated_worker.py). Each inspection checks stage, session, time, plan, decision, process exit, process group absence and returned digest. A timeout or uncertain result stops progression. The staged native qualification and Build routes bind the exact launch.execute and launch.purge arguments, including separate Build closeout. No transport is constructed. Inspection cannot reserve a real operation, invoke the action or delete an operation directory.
- Completion uses a separate interface. It checks the authenticated claim history and clocks, requires the matching sealed ledger for cleanup, compares private results to the proposed records and checks that the work root is absent. Policy requires a one-use forward claim. Access to an inspection output alone cannot establish a successful action. The caller must preserve the key independently and supervise the actual action and cleanup workers. Real process exit, recovery and latency remain unverified.
- An independent tester found that the record writer could encode final evidence directly and that policy completion skipped the forward claim. The lead corrected both. Retest passed all ten inspection routes, 70 altered inputs and five direct completion refusals. No fallback.

| Stage | Inspected routes | Remaining condition |
| --- | --- | --- |
| Credential | Forward, purge | Current worker and closeout bindings |
| Renewal | Forward, purge | Current worker and closeout bindings |
| Qualification | Forward, purge | Separate fresh authority and qualified execution |
| Policy | Forward | Fresh owner decision and reviewed observation |
| Build | Forward, independent closeout, purge | Exact Build and cost decision with prior evidence |

## Review steps

From the focused governance checkout on the designated Mac, keep the existing [staged backend](STAGING_REVIEW.md) at `0a1e626` and run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB integrated_dispatch.py --check
"$PY" -IB -m unittest discover -s . -p 'test_integrated_*.py'
shasum -a 256 integration_results.json
```

Expect HOLD, release DISABLED, 28 tests passing and [manifest](integration_results.json) SHA-256 `fd933474232ebf8ef973982bb8ce640bc0b475b445f2abd574c0f77be4b3e893`. Review the [record](test_integrated_records.py), [access](test_integrated_access.py) and [supervisor](test_integrated_dispatch.py) tests. The 28 include 17 new tests and 11 prior review checks. The supervisor tests use synthetic records, a disposable Git history and real local child processes. The review command verifies hashes and the disabled configuration. It never runs a live diagnostic.

Another 136 tests passed across attended controls (25), one-use operation (18), operator (15), planning (11), staging (10), workflow (6), backend candidate (9), Node diagnostic (13) and governance (29). Saved entry checks, lint, disposable offline Prisma and Nest build, architecture, frozen baseline, paired consistency and whitespace passed. No application UI or schema behavior changed. Browser and database QA were inapplicable.

## Release and acceptance

No real approval, session, credential, SDK cache, IAM, provider change, cloud Build, payment, deployment, customer data or spending. Current authorized spend is $0. Withdraw the four integration modules to roll back. The preceding controls remain disabled.

Authentication remains `AUTH_OUTCOME_UNKNOWN`. The next connected evidence is a diagnostic cloud Build with verified registry digest and cleanup, followed by separately authorized staging deployment, correlated protected GET and signed Sandbox proof on the same admitted job. Walkthrough 1A, 1B, 2A and 2B accepted (4/8). Section 3A remains open. Overall MVP percentage and ETA remain unverified.
