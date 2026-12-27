# APP-013 / 3A / P08 / SA1 · Attended activation decision

**December 27, 2026 · LOCAL_ONLY · HOLD · Release DISABLED · AUTH_OUTCOME_UNKNOWN**

**Do not start the clock.** The first two actions refuse dispatch. Qualification and Build have staged native code, but the attended worker only inspects their signatures. There is no supervised native call, independent closeout or purge in that worker. A fresh human policy observation is required. The last permissible timestamps leave no dependable margin for two handoffs.

Debynyhan Banks accepted the [disabled worker review](OPERATIONAL_ACCESS_REVIEW.md) as the baseline by replying “proceed” to preparation of this package. [Section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md) at governance `6e276b3` and backend `679be3a`. Governance `b1df1ea`, `6e276b3` and this package each added zero connected observations. Escalate to Debynyhan and stop here. No scope deviation.

## Owner decision

Pause, or authorize **one local implementation of the missing supervised execution path** under the current limits. The engineering finish should be a single reviewed entry for one stage at a time, with separate process exit, evidence publication and independent cleanup for qualification and Build, and the verified human observation for policy. Include credential and renewal admission in that same review. Demonstrate that the handoffs fit before requesting attendance. Keep live dispatch closed until separately approved. Do not add another standalone rehearsal or move to a new ticket.

## Review the package

From the focused governance worktree on the designated Mac, with the [detached tool checkout](STAGING_REVIEW.md) present, run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB activation_package.py --check
"$PY" -IB -m unittest discover -s . -p 'test_activation_*.py'
shasum -a 256 activation_results.json
```

Expect five gates, HOLD, no session or dispatch, 21 tests and [review file](activation_results.json) SHA-256 `124a16ae579f9092f6b990af3e0dd20d9d103a8a3bc81dd810fe27d520628cac`. Inspect `stages`, `timing`, `handoffSensitivity`, `policyReview` and `interruption`. The [checker](activation_package.py) compares the committed controls, original review, 52 staged source files and 20 restoration dependencies. Four published SDK inventories agree across 1,330 distinct paths. The installed SDK was not inspected.

## Admission and evidence

The following describes proposed conditions only. This package cannot accept an approval, start a session, reserve an attempt or dispatch. Current allowance is $0.

1. Require explicit acceptance of the exact reviewed revision on the focused first-parent history. Check staged tools `0a1e626`, application `572bb3b`, review hash, request hashes and the actual source at admission. Any future change requires a matching reviewed revision. Verify fresh attendance and no other operator for 122 minutes. End all parallel work before any attended operation.
2. A new [session record](attended_operator.py) binds a unique session and five distinct operation IDs to one Build target. The setup grants no authority. A human verifies the owner, exact response, scope, prior evidence, one use, no overlap and available time for **each** decision. The [writer](integrated_records.py) prepares a new DECISION, APPROVAL and RESPONSE together. It publishes nothing. Require a new commit of those exact bytes before action. Check decision order, exact source and HEAD again in the worker. A Git author, elapsed time or a previous response cannot stand in for approval.
3. Require a single exclusive claim and the same private binding and key through exit and cleanup. Verify the separate completion group in the table below and publish it together after the decision. No later stage inherits permission. No retry, automatic rollback or release adoption.

| Stage | Proposed boundary | Completion group and required finding |
| --- | --- | --- |
| Credential | One owner CLI refresh with possible internal SDK retries, one conditional cache read | RESULT + PURGE. Confirm exit, group absence and coverage strictly past +3060. Preserve SDK cache. |
| Renewal | Two owner CLI calls, up to nine direct requests, at most one temporary predecessor replacement, no role change or service-account token | RESULT + PURGE. Acknowledgment, 420-second settlement, exact policy and effective permissions read back. |
| Qualification | Read only. Up to 20 CLI, 40 HTTPS, one cache read, zero SQL | RESULT + PURGE + RECEIPT for the exact Build target. Coverage applies only to qualification. |
| Policy | Fresh read-only human review of the Build principal and serviceusage.services.use on Signmons | RESULT linked to the qualification receipt. Require complete visibility, missing allow, permissive deny and boundary, and verified cleanup access. [Historical procedure](../APP013_P08_SA1_BQ22_POLICY_VERIFICATION_20261221.md) supplies no current answer. |
| Build | Separate $1 decision, owner refresh and coverage check, reviewed temporary permissions, upload and one diagnostic Build. Up to 40 CLI, 220 HTTPS and two cache reads including closeout. Zero SQL. | RESULT + INDEPENDENT + PURGE. Require matching source and registry digest, verified grant absence and local purge. Existing cloud retention applies. |

## Time remaining at each boundary

All numbers are whole seconds relative to credential entry at zero. These are mathematical limits. They do not schedule work. Both UTC and monotonic time must fit, with at most two seconds of divergence. Each entry lasts 60 seconds. Policy recording starts its own minute. Earlier starts can move the applicable deadlines earlier.

| Stage | Latest recording | Latest start | Last successful completion including required purge |
| --- | ---: | ---: | ---: |
| Credential | −120 | 0 | 179 |
| Renewal | 480 | 600 | 1559 |
| Qualification | 1860 | 1980 | 3059 |
| Policy | 3240 | 3240 | 3299 |
| Build | 3300 | 3420 | 6899 |

The [timing calculation](activation_timing.py) separates successful completion from later cleanup. Credential and renewal removal can still be possible before +240 and +1620, respectively, after the success deadlines have passed. Qualification must finish its full window by +3060. Its latest purge leaves 241 seconds until the Build recording deadline, including policy review and a separate owner decision.

- Policy finishing at +3299 leaves only one second to record Build. With an illustrative 120-second handoff, policy must finish by +3180. That is 60 seconds before its latest possible start. The operator would need to enter earlier.
- Both primary Build exit and independent entry must precede +6480. A 60-second handoff would require primary completion by +6419. Preserve 360 seconds for closeout, then 60 for purge. Temporary permission ends at +6960 and attendance at +7200. No measured runtime evidence supports waiting until the edge.

## Interruption and verification

The [recovery review](activation_recovery.py) covers 16 named interruptions. Preserve the consumed claim and nonsecret evidence. Stop on overlap, missing exit, incomplete ledger, expired clock or changed binding. Only an authenticated and unconsumed PURGE.ready handoff for an exited credential or renewal worker can qualify for local cleanup review. No cleanup is enabled here. A consumed purge, partial deletion or uncertain write needs separate reconciliation. An IAM change could have taken effect even after successful local removal. Native closeout and purge require the missing supervised path. Never infer success from a lock, receipt or absent folder alone.

Two implementers delivered timing and recovery in parallel. The lead integrated the source and policy checks. The independent tester checked 40 timing boundaries, 10,240 recovery input combinations, source hashes and the combined package. No fallback. See [package tests](test_activation_package.py), [deadline tests](test_activation_timing.py) and [recovery tests](test_activation_recovery.py).

228 distinct tests passed. This includes 21 activation, 26 operational including proposal, 25 attended, 28 integrated, 23 corrected, 18 operation, 15 operator, 11 planner, 10 staging, nine backend candidate, 13 Node diagnostic and 29 governance tests. The saved checks, lint, disposable offline Prisma and Nest build, architecture, frozen baseline, paired consistency and whitespace checks passed. Browser and database QA were inapplicable to unchanged UI and schema.

No live session, credentials, IAM, provider access, SQL, spending, deployment, payments or customer actions. Withdraw this review to roll back. Section 3A remains open. The next connected objective is a diagnostic Build with verified digest and cleanup, followed by separately authorized staging, protected GET and signed Sandbox proof for the same admitted job. Walkthrough 1A, 1B, 2A and 2B remain accepted (4/8). Overall MVP percentage and ETA remain unverified.
