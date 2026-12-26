# APP-013 / 3A / P08 / SA1 · Disabled operator and independent closeout

**December 26, 2026 · Ready for offline review.** The operator now checks the [committed candidate](CANDIDATE_REVIEW.md) at five points in the same synthetic run. Inputs are governance `66a6f81612b46ba4608938a9a5b88c8bd4771bee` and backend `566de6765a5a1735cd2ada3293ab40e347a46863` on `codex/app013-stripe-recovery-20261225`. Release DISABLED, external actions HOLD, AUTH_OUTCOME_UNKNOWN.

## What changed

The [review](bound_review.py) verifies the committed files and rebuilds a disposable mirror. The [source checker](bound_sources.py) verifies the candidate record, all 33 source locations, the 14 replacement files and the 146 mirror hashes before and after each call. The [operator](bound_operator.py) uses the existing synthetic timeline and launcher. The source identity stays separate from the application's source commit. The historical operators and release paths are unchanged.

| Boundary | Synthetic seconds | Required evidence |
| --- | ---: | --- |
| Qualification | 1,837–2,677 | Source, target, attempt, journal and saved receipt agree |
| Qualification purge | 2,857 | Same private directory, plan and records, followed by removal |
| Build | 3,479–6,053 | Original target and qualified inputs, one simulated submission, 135 polls |
| Independent closeout | 6,053–6,149 | Original records preserved, separate attempt and readback |
| Build purge | 6,209 | Unchanged records and successful independent result before removal |

The [closeout checker](bound_closeout.py) compares both saved results, the journal, attempt records, grant ownership and absence markers, and cumulative call counts. It checks all nine independent readback calls in order. The three simulated grants must be absent. Pending files, uncertain results, late entry, changed plans and replay fail closed. The operator keeps cleanup outstanding after a failure. The test harness removes its temporary directory on exit. It cannot establish provider cleanup.

The [saved result](bound_results.json) contains deterministic summaries only. Inspect `candidateCommit`, `sourceLocationsSha256`, `operator.steps`, `operator.closeout`, `run.timing.status` and `privateRootPurged`. The operator and closeout source identities must match. The proof uses fresh synthetic identifiers and a separate in-memory operator for each invocation. No historical decision is reusable.

## Reproduce offline

From the focused governance root with the paired backend available run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB -m unittest discover -s . -p 'test_bound*.py'
"$PY" -IB bound_review.py --check
```

Expect 13 tests including 52 refusal probes inside the existing synthetic run. The second command compares the full record byte for byte. The simulation digest is `3567d5b8f0e1faf38d4b67d980a3bebbdea1114a5ed8b67548042900ec586e13`.

Two implementers owned source verification and independent evidence checking with their tests. The lead integrated dispatch, replay, timing and purge checks. Independent review led to retaining every primary record through closeout and explicitly tracking outstanding cleanup. Independent retesting passed the 13 tests and exact replay and verified 142 refusals. No fallback.

Earlier candidate, timeline, disabled operator, diagnostic, advance, polling and integration tests passed. Backend candidate and projection checks, 28 Node tests, 29 governance tests, lint, disposable backend build, architecture, paired consistency, frozen baseline and whitespace passed. No browser or database path changed.

## Remaining work

Engineering should next verify elapsed-time enforcement during pending work and across interruptions through cleanup, including rejection of stale evidence on restart. The current proof checks synthetic boundary times. It provides no live measurements, authenticated session evidence, durable cross-process reservation or installed operator. This qualification and Build rehearsal leaves earlier credential and renewal decisions synthetic. No live session, credential, IAM, cloud Build, payment, deployment or spending occurred. Withdraw the standalone binding and its evidence to roll back.

Debynyhan Banks retains connected decisions and acceptance. Walkthrough 4/8 accepted, 3A open. A verified Build and separately approved deployment still precede the protected read of the admitted job and separate signed Sandbox proof on that job. No scope deviation.
