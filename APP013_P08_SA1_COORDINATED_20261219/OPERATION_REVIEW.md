# APP-013 / 3A / P08 / SA1 · One-use operation and cleanup

**December 27, 2026 · Successful local execution. Stop for owner review.** Debynyhan Banks approved the consolidated local implementation described in the [prior review](OPERATOR_REVIEW.md) and [section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md). Starting commits on `codex/app013-stripe-recovery-20261225` were governance `bc94c24` and backend `e9a2230`. Governance `659c315`, `bc94c24` and this checkpoint added no connected evidence. Escalate to Debynyhan. External HOLD. Release DISABLED. No scope deviation.

## Successful path

The [entry](operation_entry.py) uses the verified planner inputs from the previous operator, staged backend tools `0a1e626` and the checked 417-file application archive from `572bb3b`. The historical operators and the refusal checks remain intact. The designated Mac needs the [existing detached checkout and restoration files](STAGING_REVIEW.md).

Five separate synthetic decisions were committed to a disposable private Git repository. Each [decision](operation_state.py) ties the session, operation, Build target, review, prior result, execution mode and virtual schedule together. A new exclusive claim precedes each [worker](operation_worker.py). Cleanup starts in a separate process after the first exits and the coordinator checks the decision, owned directory, complete ledger and result. The coordinator keeps the claims through purge. The final [aggregate result](operation_results.json) contains no usable decision or operation identifiers.

| Local stage | Observed outcome | Finish / purge in virtual seconds |
| --- | --- | --- |
| Credential | Simulated refresh and conditional coverage check | 72 / 150 |
| Renewal | One in-memory policy replacement with readback and no role change | 1,001 / 1,418 |
| Qualification | Staged collector returned a proof receipt for the same Build target | 2,017 / 2,857 |
| Policy | Fixture visibility and cleanup requirements passed | 2,951 / no operation directory |
| Build | One simulated submission, independent verification and purge | 4,655 / 6,365 |

The [access handlers](operation_access.py) use synthetic observations for credentials, permissions and policies. The [Build handlers](operation_build.py) call the staged qualification, Build, independent closeout and purge functions using proof ports. The separate closeout reads back the simulated result, verifies source and registry digest and confirms grant absence. All four owned work directories and the temporary repository were removed. The run used nine isolated worker processes. No credentials, real SDK cache, providers, IAM, cloud Build, payments, customer data, appointments, deployments or spending were involved.

## Review on the designated Mac

From the focused governance root run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB operation_entry.py --check
"$PY" -IB -m unittest discover -s . -p 'test_operation_*.py'
shasum -a 256 operation_results.json
```

Expect five decisions, one simulated submission, four independent purges, HOLD, 18 passing tests and SHA-256 `1ffe47bdc6dddcb2ebcabd6434056bac9422a2b9eb30328342e8e533d7e886ba`. In the result, verify `execution` is `PROOF_ONLY`, all three proof readbacks are true, the temporary state was removed and provider calls are zero.

The two implementers delivered access and Build handlers and tests in parallel. The lead integrated decision storage, worker ownership, checkout and archive checks and evidence. The independent tester found that changing the session or Build target after renewal could reach simulated success, and the reviewed digest could change before entry. The fix binds all identifiers, summary, root identity and schedule at session creation, checks the reviewed summary against the saved hash and rechecks prior commits. The lead reproduced both identity refusals before qualification. The independent tester reran all 18 tests and the final result check. No fallback.

Other passing checks include 15 operator, 11 planner, 10 staging, six workflow, nine backend candidate, 13 Node diagnostic and 29 governance tests, saved operator, planner and stage checks, lint, disposable offline Prisma and Nest build, architecture, frozen baseline, paired consistency and whitespace. Browser and database QA were inapplicable because the application UI and database behavior were unchanged.

## Remaining decision

**Local success does not establish live readiness.** Only internally generated proof decisions, fixture clocks and synthetic ports are accepted. A failed worker consumes its attempt and blocks progression. Recovery after losing the coordinator and real timing under provider latency remain unverified. Withdrawal of the new proof entry leaves the existing hold in place.

Debynyhan can accept this local result and keep the hold, or authorize engineering to prepare the real attended operator for review. That work must bind actual owner decisions, clock and recovery evidence to the existing staged tools while retaining the five separate approval gates. No additional standalone rehearsal, automatic continuation, attendance request or live start. Historical decisions are unusable.

The next connected evidence remains a diagnostic Build with verified image digest and cleanup, then separately authorized staging deployment, a correlated protected read and signed Sandbox payment proof on the same admitted job. Authentication remains `AUTH_OUTCOME_UNKNOWN`. Walkthrough 1A, 1B, 2A and 2B accepted (4/8), 3A open. Overall MVP percentage and ETA remain unverified.
