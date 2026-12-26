# APP-013 / 3A / P08 / SA1 · Cleanup-only recovery

**December 26, 2026 · Ready for local review.** The [interruption review](INTERRUPTION_REVIEW.md) left four simulated cases with cleanup outstanding. Each case was reproduced with a fresh identity. A separate process completed only the outstanding cleanup of that same attempt. External actions HOLD, release DISABLED, AUTH_OUTCOME_UNKNOWN.

The inputs are governance `6fe060eb605304be8345cb519a9d690b09ce76b3` and backend `566de6765a5a1735cd2ada3293ab40e347a46863` on `codex/app013-stripe-recovery-20261225`. The [saved results](recovery_results.json) show zero new forward calls, no second submission and no adoption in any case.

| Simulated stop | Cumulative calls | New removals | Start → purge in virtual seconds | Build evidence |
| --- | --- | ---: | --- | --- |
| Observation interrupted | 44 → 61 | 3 | 4,489 → 4,777 | Unconfirmed |
| Observation expired | 44 → 61 | 3 | 5,869 → 6,157 | Unconfirmed |
| Independent cleanup interrupted | 195 → 203 | 0 | 6,059 → 6,209 | Prior source and registry verification retained |
| Independent cleanup expired | 195 → 203 | 0 | 6,149 → 6,299 | Prior source and registry verification retained |

## Recovery boundary

The [worker](recovery_worker.py) captures the exact synthetic plan, simulated policy state, revisions, timing record and operation evidence before the forced exit. For independent cleanup, it records owner verification only after the expected response returns. A reservation alone cannot confirm the owner. The offline supervisor retains this handoff in memory and checks its identity in a separate process. No private state is printed in the review record.

The [one-use cleanup claim](recovery_claim.py) requires the original consumed forward claim and exact interrupted ledger. The original claim stays consumed. The separate cleanup record reaches RECOVERED only after successful verification and local purge. Both a second cleanup and another forward start were refused in fresh processes in every case. Competing cleanup processes produced one admission.

The [evidence checks](recovery_evidence.py) verify the original prefix, the precise remaining calls, their cumulative limits and the three grant absence records. An observation stop requires 17 cleanup calls including three verified removals. Its terminal success response cannot establish the missing source and registry checks, so the outcome remains BUILD_UNCONFIRMED. An independent cleanup stop continues after the verified owner response with eight reads. The simulated BUILT result is not a cloud Build or release approval.

The original synthetic expiry stops forward progress. The cleanup check uses the remaining independent cleanup and purge budgets. No clock is reset. The two paths consume 228 or 90 simulated seconds plus 60 seconds for purge, before the original deadlines of 6,840 and 6,900. The consumed timing record is verified and retained through both replay checks. The supervisor then removes the private fixture.

## Reproduce offline

From the focused governance root with the paired backend available run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB -m unittest discover -s . -p 'test_recovery*.py'
"$PY" -IB recovery_review.py --check
```

Expect 14 tests and a byte-identical four-case replay. Compare `packageSha256` with `d14e9e6c47442af412e8a89ee92f625a4deffdf66fc6a5b240e8c3cf6ca8edf4`. In each case inspect `evidence.status`, `evidence.newForwardCalls`, `evidence.newRemovals`, `state`, `forwardRestart` and `cleanupReplay`.

Two implementers owned the exclusive claim and evidence checks with their tests. The lead integrated process handoff, recovery, replay and purge. Independent review identified numeric values that could pass equality checks for timestamps, revisions and membership flags. The final code enforces their types. Independent retesting passed all 14 tests, four-case replay and 1,400 additional negative checks including 64 type and field mutations. No fallback.

Earlier interruption, operator, candidate, timing, closeout, diagnostic, polling, integration and advance regressions passed. Backend candidate and projection tests, 28 Node tests, 29 governance tests, lint, disposable backend build, architecture, frozen baseline, paired consistency and whitespace passed. Browser and database QA were inapplicable to this offline tooling change.

## Remaining work

The proof requires a surviving supervisor and private attempt directory. It does not recover an arbitrary crash, lost handoff or interrupted recovery. No connected execution, live credential or IAM access, deployment, customer data, payment or spend occurred. Provider cleanup remains unverified. Engineering still needs durable ownership and authenticated recovery evidence across loss of the supervisor, plus real timing enforcement before a connected session. Withdraw the standalone review to roll back.

Debynyhan Banks retains separate connected decisions and acceptance. Walkthrough 4/8 accepted, 3A open. A verified Build and separately approved deployment still precede the admitted job's protected read and separate signed Sandbox proof on the same job. No scope deviation.
