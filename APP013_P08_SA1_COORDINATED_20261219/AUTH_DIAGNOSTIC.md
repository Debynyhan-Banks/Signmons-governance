# APP-013 / 3A / P08 / SA1 authentication diagnostic

See the [updated timing review](TIMING_MARGINS.md) for the December 21 observations and revised recording and cleanup limits. The original local review follows.

**December 26, 2026 · Local review ready · External actions on hold · Release disabled**

The [section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md) keeps the same job and payment gate. Three local workers prepared the guard exercise, event correlation and timing checks. The lead verified the combined result in the paired worktrees on `codex/app013-stripe-recovery-20261225`. No live session, provider traffic, Stripe operation, charge, configuration change or deployment. No scope deviation.

## Reproduce the evidence

On the designated Mac, from the governance worktree, run the following. The first command verifies the [stored result](auth_diagnostic_results.json) byte for byte. It runs the rehearsal again. Success verifies the local record only.

```sh
cd APP013_P08_SA1_COORDINATED_20261219
/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -B auth_diagnostic.py --check
python3 -I -B test_auth_diagnostic.py
python3 -I -B test_diagnostic_timing.py
```

Expect `Offline diagnostic verified. HOLD. AUTH_OUTCOME_UNKNOWN.` and 6 plus 11 passing tests. Use `--rehearse` in place of `--check` to print a fresh anonymous record to stdout. There is no launch option. Review backend commit `a7e49284f603c2feddf81751df8c18d01ec43735` under `evidence/APP-013/p08-auth-diagnostic-20261226`. From the backend root run `node --test evidence/APP-013/p08-auth-diagnostic-20261226/*.test.mjs`.

The [command](auth_diagnostic.py) checks its backend files, guard inputs and previous [proposal](OPERATIONAL_PROPOSAL.md) against fixed commits. It repeats the checks of 20 runtime and 1,330 SDK files by content. It never invokes the SDK. The backend mirror reconstructs the 417-file archive and projected manifests from source `572bb3b`. Both installed policy modules must match the prior review. The native manifest in the result is distinct from the SA1 release manifest. Existing input maps, release, operator and receipts remain untouched.

## What the local result establishes

- The disposable mirror runs the original native entry tests with synthetic ports and a fake database client. It loads the installed pg type parser. The successful path asserts one protected job read, zero payment writes, no presentation, replay refusal and independent closeout. Five recovery tests cover exact approval, receipt freshness, locking, interruption, expiry and contradictory evidence. A separate binding exercise rejects a different job or revision and a bad receipt digest.
- A second exercise runs the real guard, request context, diagnostic emitter and eight-second deadline with fake Firebase. It simulates the response after the guard. The two exercises use independent fixtures. Neither establishes a connected request. Each of five workers exited and its private directory was removed. The disposable mirror and outer directory were removed too.
- The simulated guard took 6,740 ms. A 200 produced `GUARD_ACCEPTED`, a revoked token with 401 produced `GUARD_REFUSED`, and a 500 following acceptance produced `POST_GUARD_FAILURE`. An eight-second timeout or missing end marker remained `AUTH_OUTCOME_UNKNOWN`. None explains the historical failure by itself.

## Review a captured pair offline

The backend `diagnostic.mjs --correlate` accepts only two newline-terminated compact JSON lines on stdin, at most 8 KiB in total. Use JSON.stringify encoding. A future approved collector must independently verify the release receipts, keep the expected scope before dispatch, enforce one-use execution and verify cleanup. Supply only the minimal decoded fields below in memory. Never paste credentials, customer data, raw logs, URLs or response bodies. The tests exercise this interface entirely with synthetic pairs.

1. Supply the expected scope with version 1, operationId, jobId, revision, notBefore and expiresAt. Use UTC seconds for scope bounds and integer epoch milliseconds for observations.
2. Supply an object with that scope, request, events and cleanup. The GET request includes method, operationId, jobId, revision, startedAt, completedAt and httpStatus. Supply exactly two events with revision, at and the emitted record containing version, event, operationId, attemptId, stage, category and elapsedMs. Supply cleanup with operationId, completedAt, workerExited and rootAbsent.

Times must agree exactly and fall inside the scope. Do not infer an event time from the reported duration. Ingestion timestamps or clock skew can leave the result inconclusive. Reject extra or duplicate fields, wrong identifiers, later cleanup, unsupported status combinations or missing events. Expect exit 2 for invalid or inconclusive inputs. A review consumes its in-memory reviewer once. A new process can recheck a record. It cannot authenticate the source or prevent reuse across processes. Even a consistent pair leaves provider authenticity unverified and confers no authority.

## Two separate timing decisions

1. The [timing preflight](diagnostic_timing.py) covers the path from credential preparation through Build cleanup. Run `python3 -I -B diagnostic_timing.py` to see all 25 required duration fields and bounds. Exit 2 and `MEASUREMENTS_MISSING` are expected today. For a separately reviewed set of observations, add `--measurements` followed by an absolute path to a regular JSON file without symlinks or hard links containing only those positive whole-second durations rounded up. Use the definitions at the top of the script. It checks recording and publication delays, decision ages, whole entry windows, settlement, submission reserve and both cleanups. An exit of zero means only that the supplied durations fit. Their provenance still needs review.
2. Prepare the exact review materials early. Request a Build decision only after qualification purge and the separate policy and cleanup-access check, at or after minute 50 from credential start. In the synthetic example purge finishes at second 6,899 and must finish before 6,900. One additional second fails. A late renewal or a partial Build entry also fails. Never schedule from that example.
3. Authentication has its own later window after separately reviewed Build and deployment receipts. Its scope begins at least 900 seconds after deployment purge and spans at most 75 minutes. In the one-hour synthetic model, the native start is second 480. Admission at 659 passes and 660 fails. Preserve 780 seconds for setup, 420 for settlement, 600 for subsequent work, 660 for cleanup and 120 for purge. Recovery and qualification must actually finish before admission. Opening is unverified. The fixture provides no credential coverage or live availability.

Engineering still needs measured margins, reviewed operational bindings with fresh IDs and current cleanup evidence. Debynyhan retains each separate connected decision, attendance and acceptance. Never reuse TR78, an earlier approval or an expired window. Stop if an observation is missing or a full window cannot fit. Withdrawing these offline commands leaves the disabled release unchanged.

## Validation and remaining acceptance

Passed 13 backend diagnostic tests, 6 mirrored native checks, 16 projection tests, 15 protected-read checks, 82 auth tests, 109 mocked payment tests, 15 governance diagnostic and timing tests for this change, 26 prior review and timing checks, and 29 governance checks. Lint, isolated Prisma and Nest build, architecture, frozen baseline, paired documentation consistency and whitespace passed. No browser or connected database QA ran because there is no UI, schema or database change.

Walkthrough milestones 1A, 1B, 2A and 2B remain accepted (4/8). 3A remains open. First obtain a correlated protected read of the admitted job under separate authority. Then independently demonstrate that one matching signed Sandbox event clears that same job's gate exactly once. No overall MVP percentage or date follows from these local checks.
