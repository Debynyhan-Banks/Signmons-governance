# CallDesk 3A · Parallel engineering and diagnostic proposal

December 26, 2026 · APP-013 / 3A / P08 / SA1 · Local work complete for review · External hold · Release disabled

**Recommendation.** Use the parallel workflow now. Keep the diagnostic unscheduled. The designated Mac passed the offline installation check, but the previous operational package rejects the changed backend. Simulated time budgets are sensitive to message delivery and review time. Nothing here grants access or creates a session.

## Scope and ownership

Debynyhan Banks approved the two local phases together in the [payment card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md). The single active ticket and the same-job acceptance criterion remain fixed. One lead integrates disjoint work, checks the combined result, updates handoffs and publishes authorized commits. This run assigned the instruction edits, timing analysis and independent Stripe test review to three workers. The lead handled the Mac verification, input comparison, combined timing checks, automation and evidence. Workers finished before publication.

Both repositories now have matching AGENTS.md and AI_WORKFLOW_RULES.md delegation instructions. The [starter](../UNIVERSAL_AGENT_EXECUTION_GUIDE.md) carries the same rules. Routine local work proceeds within one approved card. Use isolated data and outputs, the relevant Stripe skills for payment tasks, and explicit comparisons with origin even if Git has no upstream. The lead consolidates reporting and reruns relevant gates. Required approval, outcome and cleanup records stay separate. No concurrent live workers.

The scheduled task service did not list the project-local task. The saved Codex task `signmons-app-008-trial` was updated directly and parsed again. Only prompt and update timestamp changed. The prompt digest is `87dbd74032e7444625fe08237e1f2f3e2a8173a5bc364804c7d4faf716924f4a`. Weekday 05:00 schedule, active status, model, local environment and saved project stayed unchanged. Its next scheduled execution has not been observed. The automation cannot launch a session.

## Proposed diagnostic inputs

The [detached record](operational_proposal.json) compares governance review `465bae3`, backend review `9fb796f` and application source `572bb3b`. [Generation and verification](operational_proposal.py) rerun the [independent December 25 review](DIAGNOSTIC_REVIEW.md) and check the designated Mac before producing a result.

- Python 3.14.2 matched the reviewed installation. All 20 runtime files and 1,330 SDK files matched. No SDK command or credential access was needed.
- The 417-file archive contains 616,203 bytes. Its SHA-256 is `8bd131b753c55bb6d10b202ffa08a6d906ca987c9f4f468c60bd96bdab0b5518`. This identifies source only. There is no qualified upload or image.
- The record gives the before and proposed hashes of four affected renewal inputs among 31 and both Build dependencies. It binds the 13-file projection, entire resulting maps, historical authority checks, cleanup budgets and proposed manifest. No proposed replacement was written over a historical input. All 11 pending fields remain empty. The older TR78 suite refused the revised source during an exploratory test discovery. That guard remains intact.
- The local workflow makes no change to owner approval requirements for connected diagnostics. No permission, secret, provider configuration, SQL, customer operation, payment, cloud build, deployment, spend or retry was requested or executed by the package.

## Decide whether enough time exists before starting

The [timing comparison](decision_timing.py) tests late and early decisions using the historical bounds only. The older slow example missed a full Build entry by **15m 01s**. Requesting an approval too early can also leave it stale by entry. Prepare costs, risks and exact changes before requesting decisions. Present current evidence as it becomes available. Model a Build decision request only after qualification purge and separate policy and cleanup-access review, and no earlier than minute 50 from credential start. That timing rule is a proposal and starts nothing.

| Assumed time to each qualification and Build decision | Complete policy review | Full entry windows after renewal |
| --- | --- | --- |
| 2 minutes | 2 minutes | 6 of 6 |
| 2 minutes | 5 minutes | 5 of 6 |
| 5 minutes | 5 minutes | 3 of 6 |

Each case includes 60 seconds to record each of those decisions. The six combinations use renewal cleanup at 909, 1,235 or 1,559 seconds and qualification duration of 61 or 1,079 seconds. A partial minute fails. None of these values measures current availability.

**Earlier gate.** The additional credential-through-cleanup calculation assumes credential entry in second 59, purge in second 239, 90 seconds of renewal prechecks, 10 for the write response, 420 for propagation, 60 for verification and 45 for independent purge. With a minute to record the decision, at most 181 seconds remain to receive the renewal decision for a full entry window. A five-minute response fails here even when the later stages might fit. In the two-minute case the estimated renewal purge is second 1,223. The final Build entry second is 3,479. The 1,000-second submission reserve ends at 4,479 before cutoff 4,620. Cleanup and purge must finish before the grant expires at 6,960 seconds and attendance ends at 7,200. Actual provider completion and cleanup remain unverified.

**Stop rule.** Do not schedule from assumptions. Require a newly reviewed operational binding with fresh identifiers, the revised input map, realistic measured durations including the owner decision and publication delays, and enough time for each decision and independent cleanup. Recheck the installation and authority at use. If the full window cannot fit, present the blocking interval before recording anything. Preserve separate decisions for credentials, renewal, qualification, policy and cleanup-access verification, Build and subsequent connected work. Never reuse TR78 or historical targets.

## Local evidence and review

1. Check the proposed hashes, zero spend, empty decisions and unverified cleanup authority in [the record](operational_proposal.json). Compare the two timing sections. The first six-case matrix begins after renewal and cannot establish renewal feasibility.
2. From the focused governance root on the designated Mac, set the backend to the sibling focused checkout and run these read-only comparisons.

```sh
set -eu
backend="$(cd ../signmons-backend-r08-recovery && pwd)"
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B test_decision_timing.py
python3 -I -B test_operational_proposal.py
/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -B operational_proposal.py "$backend" --check
```

3. Expect 12 new checks and a byte-for-byte match of the offline proposal. Review the [timing tests](test_decision_timing.py) and [input and workflow tests](test_operational_proposal.py) for the rejected cases. No operator command is part of review.

Local checks also passed 16 backend diagnostic tests, 10 governance diagnostic checks, 4 existing timing tests, 15 protected-read checks, 109 payment tests and 29 governance checks. Lint, an isolated offline Prisma and Nest build, architecture, frozen baseline, cross-repository consistency and whitespace checks passed. This change touches instructions, documentation and local Python review tools. No browser or database behavior changed. No browser or connected database test ran.

## Remaining proof

Engineering needs one separately authorized protected read with the same request marker, revision, guard result, elapsed time and cleanup. Missing correlation remains inconclusive. A later separately approved Stripe Sandbox check must verify a signed paid event for the same connected account, Checkout resource, payment request, tenant, job, amount and currency. It must clear the persisted gate once. Redirects, forged events, duplicate delivery and wrong resources cannot establish payment. Owner acceptance remains separate.

Walkthrough 4/8 accepted. Section 3A open. AUTH_OUTCOME_UNKNOWN. Overall completion and date unverified. No scope deviation.
