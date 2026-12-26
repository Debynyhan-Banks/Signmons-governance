# APP-013 / 3A / P08 / SA1 · Interruption and restart review

**December 26, 2026 · Ready for local review.** The [bound operator](BOUND_REVIEW.md) now has a separate offline rehearsal for pending work and process interruption. Starting points are governance `519369478de31a414ca34316f26aa499273b4a09` and backend `566de6765a5a1735cd2ada3293ab40e347a46863` on `codex/app013-stripe-recovery-20261225`. External actions HOLD, release DISABLED, AUTH_OUTCOME_UNKNOWN.

## Observed results

Each scenario started with a new private fixture and one attempt. A fresh second process used the same admission code, inputs and directory. All five restarts stopped before dispatch and left the claim and Build records unchanged.

| Scenario | Saved state | Cleanup outstanding | Second admission |
| --- | --- | --- | --- |
| Verified completion and purge | COMPLETE | No | Refused |
| Process exit during observation | CLAIMED | Yes | Refused |
| Process exit during independent cleanup | CLAIMED | Yes | Refused |
| Observation still pending at its deadline | CLAIMED | Yes | Refused |
| Independent cleanup still pending at its deadline | CLAIMED | Yes | Refused |

The [clock check](pending_clock.py) applies the existing two-second skew and reversal checks. Pending work must remain strictly inside both the reviewed interval and the field limit. Verified completion may land exactly at the end. The two injected expiries use the earlier fixture endpoints at seconds 5,869 and 6,149. The corresponding maximum budget endpoints are 5,979 and 6,413. These offsets are synthetic.

The [worker](interruption_worker.py) took 249 clock samples across 25 fields in the completed case. Of these, 229 occurred just before simulated calls, including 137 during observation and nine during independent cleanup. The other 20 were midpoint samples for fields modeled only as intervals. Elapsed checks run when sampled. A blocked process has no independent live watchdog here.

The [one-use claim](restart_claim.py) is created before qualification. Only the owning process can finish after checking the same operator summary, timing transcript and absence of both operation roots. Missing, damaged, unrelated and partial records never confer permission to restart. The [review](interruption_review.py) distinguishes each deliberate exit from arbitrary process failure. It checks the actual journal and ordered call records, the single simulated submission, and the expected last call. A stopped process never reports a completed independent cleanup.

These tests use private disposable directories. Protection applies while the attempt directory is retained. The harness removes each directory after inspection. That removal cannot prove provider cleanup and does not clear an interrupted case's outstanding obligations. No production storage, recovery service or live clock was installed.

## Reproduce offline

From the paired focused governance root run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB test_pending_clock.py
"$PY" -IB test_restart_claim.py
"$PY" -IB test_interruption_review.py
"$PY" -IB interruption_review.py --check
```

Expect 14 tests and five refused synthetic restarts. In [the saved results](interruption_results.json), compare `packageSha256` with `56f164b27a207f68445a4276834ea89e53a3090d2940d8de7354891f8f8f90e9`. Inspect each case's `state.cleanupStillRequired`, `state.forwardRetryAllowed` and `restart`. Random identifiers and private file contents are excluded.

Two implementers owned the pending clock and the one-use claim with their tests. The lead integrated the pinned worker, separate processes and evidence checks. Independent testing found that an empty attempt and sparse calls could pass the initial interruption check. The fix requires exact attempt identifiers, consecutive calls and matching operation, plan and phase. Independent retesting passed all 14 tests, the five-case replay and 203 additional negative checks. No fallback.

Earlier operator, candidate, timeline, closeout, polling, advance, integration and diagnostic regressions passed. Backend projection and candidate checks, 28 Node tests, 29 governance tests, lint, disposable backend build, architecture, paired consistency, frozen baseline and whitespace passed. Browser and database QA were inapplicable because no UI, application or database path changed.

## Remaining work

Engineering still needs a way to reconcile interrupted cleanup without permitting another forward submission. A useful next local check would be to recover the same disposable attempt, verify its outstanding obligations and permit only independently verified cleanup. Connected use also requires authenticated session evidence, persistent ownership outside disposable storage and real timing enforcement. No live operator, attendance request, credential check, IAM action, provider call, payment, deployment or spending occurred. Withdraw the standalone rehearsal to roll back.

Debynyhan Banks retains separate connected decisions and acceptance. Walkthrough 4/8 accepted, 3A open. A verified Build and separately approved deployment still precede a protected read of the admitted job and separate signed Sandbox proof on that same job. No scope deviation.
