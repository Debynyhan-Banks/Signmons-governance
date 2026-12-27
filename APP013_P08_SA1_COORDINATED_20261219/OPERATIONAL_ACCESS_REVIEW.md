# APP-013 / 3A / P08 / SA1 · Operational access source review

**December 27, 2026 · LOCAL_ONLY · HOLD · Release DISABLED · AUTH_OUTCOME_UNKNOWN**

Debynyhan Banks replied “proceed” to the [paired correction decision](ACCESS_CORRECTION_REVIEW.md). The [section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md) records the limited resolution of the escalation. Prepare both operational worker entry points and independent cleanup for source review only. Starting heads were governance `b1df1ea` and backend `2cb4b39`. The staged tool checkout stays pinned to `0a1e626`. No scope deviation.

## Decision for Debynyhan Banks

**Stop here.** Governance `3dc423f`, `b1df1ea` and this checkpoint each added zero connected observations. The replacement worker sources now refer to the staged helpers. The unconditional dispatch refusal remains in place. Neither a record nor a command line option can enable these sources. Owner acceptance is pending.

Choose whether to pause or accept this source review and authorize preparation of one attended activation package for separate review. Before any session, the lead must show how the exact reviewed code and decisions would be admitted once, verify timing through independent cleanup, and identify how an interrupted attempt will be reconciled. Keep the five live decisions separate for credentials, temporary renewal, qualification, policy verification and Build. No automatic start, additional stand-alone rehearsal, reused decision or attendance request.

## What the source does when read

| Source and owner | Review boundary |
| --- | --- |
| [Credential worker](operational_credential.py) · first implementer | One owner CLI invocation with output discarded. Confirm exit and group absence before the single conditional cache check. Require coverage strictly beyond the cutoff. SDK internal request count stays unknown. |
| [Temporary renewal worker](operational_renewal.py) · second implementer | Up to two owner CLI calls and nine direct HTTPS requests. Check project, identity, role, permissions, exact expired predecessor and fresh policy before one conditional policy write. No role change or service account token. Require acknowledgment, at least 420 seconds of settling, exact readback and final permissions. No retry or rollback. |
| [Supervisor and cleanup](operational_access.py) · integration lead | Check the committed decision chain, stage, source hashes, UTC and monotonic deadlines. Require the same credential completion and private claims before renewal. Reserve before action. Supervise a separate child for cleanup after exit and the close of entry. Check directory identity, locks, exact file inventory and digests before removal. Preserve consumed claims and the SDK cache. No chaining. |

An incomplete result, uncertain worker exit, mismatched inventory or expired cleanup deadline can leave private state requiring separate reconciliation. The credential exit check requires both a reaped leader and an absent group. The staged renewal transport does not independently measure group absence. Its closeout failure cannot advance. An uncertain IAM write could take effect. Verified local removal alone cannot prove provider success. A consumed purge interrupted during removal cannot be replayed. Withdraw these sources to abandon the proposal. No provider rollback is needed for this review.

## Reproduce the local review

On the designated Mac, start in the focused governance worktree with its pinned detached backend source present.

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB operational_access.py --check
"$PY" -IB -m unittest discover -s . -p 'test_operational_*.py'
shasum -a 256 operational_access_results.json
```

Expect dispatch disabled, no session, HOLD and 26 passing tests. Compare the [manifest](operational_access_results.json) SHA-256 with `e3dd12d1d05b486fa45ad403c7b777c801e7c1f9553841d575cfde007f3f8b4b`. Its two inventory hashes cover 1,326 and 882 published file references. No installed SDK file was opened. Inspect [supervisor tests](test_operational_access.py), [credential tests](test_operational_credential.py) and [renewal tests](test_operational_renewal.py).

The independent tester reran the manifest check and 26 tests, checked the credential prefix against the renewal packet, compared staged pins and inspected the refusal paths. No fallback. The guarded action bodies and cleanup did not run. Runtime latency, actual installed SDK compatibility, real worker exit, cloud state and cleanup remain unverified.

The 26 include six existing proposal tests. The 20 new tests join 23 corrected, 28 integrated, 25 attended, 18 operation, 15 operator, 11 planner, 10 staging, six proposal, nine backend candidate, 13 Node diagnostic and 29 governance tests for 207 distinct passing tests. Saved checks, lint, disposable offline Prisma and Nest build, architecture, frozen baseline, paired documentation consistency and whitespace checks passed. No UI or schema changed. Browser and database QA were inapplicable.

## Remaining acceptance

Zero live sessions or provider calls. No credential access, IAM change, SQL, deployment, billing, payment, customer data or appointment activity. Approved spend remains $0. The next connected engineering objective remains a diagnostic Build with verified registry digest and cleanup. Separate staging deployment, a correlated protected GET and signed Sandbox evidence for the same admitted job remain open. Walkthrough 1A, 1B, 2A and 2B accepted (4/8). Section 3A remains open. Overall CallDesk MVP percentage and ETA remain unverified.
