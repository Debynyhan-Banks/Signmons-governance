# APP-013 / 3A / P08 / SA1 · Attended operator review

**December 27, 2026 · LOCAL_ONLY · External HOLD · Release DISABLED**

Debynyhan Banks authorized the [preparation described on the section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md) by replying “proceed” to the [previous review](OPERATION_REVIEW.md). The starting commits on `codex/app013-stripe-recovery-20261225` were governance `08ec972` and backend `c390175`. The prior engineering checkpoints `bc94c24` and `08ec972` and this preparation added no connected evidence. Stop and escalate to Debynyhan Banks. No scope deviation.

## Decision needed

Keep the hold, or accept these controls as the review baseline and authorize engineering to connect the owner record writer, supervised workers and independent cleanup to the reviewed actions for inspection. **No live start is available here.** Each of the five actions still needs its own fresh decision. No automatic follow-up rehearsal or attendance request. Withdrawing the three new modules leaves release disabled.

The immediate blocker is the missing trusted handoff between the person reviewing a response and the processes performing and recording an action. A hash can verify the recorded text. A reviewer still has to establish who gave the response, what they approved and whether they remain available without overlap. The supervisor must confirm process exit, retain the recovery key independently and surface any incomplete action for reconciliation. No real session, approval, credential, SDK cache, provider access, policy change, upload, cloud Build, payment, deployment, customer data or spending was involved.

## Implemented and locally tested

The integration lead implemented [decision and evidence checks](attended_operator.py) and the committed-record tests. Two parallel implementers delivered [deadline checks](attended_clock.py) and [recovery](attended_recovery.py) with their tests. A separate tester reviewed and retested the integrated package. No fallback.

1. The reader verifies exact committed bytes on the focused first-parent history against the [manifest](attended_results.json), the previous operation proof and the [staged tools](STAGING_REVIEW.md) at `0a1e626`. Application source remains `572bb3b` with 417 checked files. Native qualification and Build inputs use the committed SDK inventory only.
2. A new session review must follow the reviewed commit and bind distinct operation IDs to one Build target. Each stage requires its own new decision, affirmative response and approval metadata in one commit. The compact sorted JSON decision has no trailing newline. Its hash binds the native decision to the approved scope. The approval links the exact response text, request, session, prior evidence, timing, no overlap, one use and allowance. Only Build can request the separately reviewed $1 limit. Current authorization is $0.
3. Credential → renewal → qualification → policy and cleanup access → Build. Each prior result must follow its decision in a new commit, including the matching purge where required and the qualification receipt for that stage. Recorded contradictions, an unknown outcome or missing cleanup block progress. A later deletion of a result cannot reopen its decision on the same reachable history.
4. UTC and monotonic time must agree within two seconds. The first start is 120 seconds after recording. Entry lasts 60 seconds. Each stage recomputes its bounds from the prior completion. Build reserves at least 360 seconds for closeout and 60 for purge, before temporary access expires. Real provider latency and end-to-end timing remain unmeasured.
5. The library control interface takes a caller-held key and private operation directory. It claims forward entry once. After confirmed exit it seals a complete matching ledger. Recovery consumes an authenticated handoff exclusively for cleanup, with separate Build closeout before purge. It never resubmits. Lost keys, missing handoffs, ambiguous attempts and expired windows require reconciliation. These controls neither perform cleanup nor prove it occurred.

The command `--inspect REVIEW_SHA MODE PACKET_SHA` only checks canonical packet bytes from standard input for forward, closeout or purge. It returns a binding digest and HOLD. No command accepts a live dispatch. The EXTERNAL label in test records exercises the native schema using disposable synthetic inputs.

## Reproduce on the designated Mac

From the focused governance root with the existing staged checkout in place, run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB attended_operator.py --check
"$PY" -IB -m unittest discover -s . -p 'test_attended_*.py'
shasum -a 256 attended_results.json
```

Expect HOLD, 25 passing tests and SHA-256 `2d3a70b8dbebca84b7dfa001f493a13173292c106c248bd6cb890fd05e65632a`. The manifest records source hashes and disabled status. The [operator](test_attended_operator.py), [clock](test_attended_clock.py) and [recovery](test_attended_recovery.py) tests cover all five stages, a disposable Git history with controlled clocks, entry boundaries, concurrent claims and interrupted coordination. Independent testing found contradictory completion fields and incomplete identity checks. After correction the tester verified rejection of 11 malformed completion cases and 16 identity changes, then confirmed all 25 tests and the deleted-result guard on the final package.

Other checks passed across 18 operation, 15 operator, 11 planner, 10 staging, six workflow, nine backend candidate, 13 Node diagnostic and 29 governance tests. Saved entry checks, lint, disposable offline Prisma and Nest build, architecture, frozen baseline, paired documentation consistency and whitespace also passed. UI and database behavior did not change, so browser and database QA were inapplicable.

## Connected evidence still required

The next observable result is a diagnostic cloud Build with verified registry digest and cleanup. Separate staging deployment approval, a correlated protected GET and signed Sandbox proof on the same admitted job still precede acceptance. Authentication remains `AUTH_OUTCOME_UNKNOWN`. Walkthrough milestones 1A, 1B, 2A and 2B are accepted (4/8), 3A remains open. Overall MVP percentage and completion date remain unverified.
