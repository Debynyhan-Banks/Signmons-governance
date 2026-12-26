# APP-013 / 3A / P08 / SA1 · Disabled operator integration

**December 26, 2026 · Ready for local review. HOLD before scheduling.** The [first-run rule](FIRST_RUN_TIMING.md) now runs inside a disabled, in-memory operator. It checks synthetic work in progress as well as completed intervals. This is a local integration decision only. No connected operator, session, credential, approval or spend was created. The existing live measurement gate remains closed. AUTH_OUTCOME_UNKNOWN.

## What changed

The [source checks](disabled_bindings.py) verify 38 governance and 62 backend files at `cc49474` and `b127e25`. They recompute the 14 proposed files separately in memory. All 31 renewal sources and both Build dependencies must match the proposed combination. The new review uses the current focused commits instead of asking the historical credential fixture to accept a changed tree. The earlier fixture's refusal remains in force. None of the projected files are installed at release paths.

The [operator](disabled_operator.py) permits one pending field per instance and verifies the package, synthetic case, ordered transcript, elapsed counters and required fixture assertions. Concurrent attempts cause a stop. Uncharged gaps, reversal, excessive clock disagreement, late completion, missing checks and replay freeze forward progress. A completion exactly at its limit can pass. Work still pending at that limit must stop. A stop preserves cleanup obligations. The operator has no live adapter. Restarting a new simulation cannot create or consume live authority.

The [package](disabled_package.py) models absolute entry windows and the fixed waits separately from active elapsed time. It checks the schedule against the reviewed deadline model and rechecks the remaining path at each completion. Synthetic events and interval forecasts do not authenticate provider results. The [saved record](disabled_package.json) identifies the code, source files and proof used. Operational source and tool commits are still null. The only accepted commands regenerate the offline report or check it.

## Evidence

| Synthetic case | Build entry | Verification finished | Final purge finished |
| --- | ---: | ---: | ---: |
| Each interval at its proposed limit | 3,479 | 6,079 | 6,859 |
| Four durations from the projected Build rehearsal | 3,479 | 5,869 | 6,209 |

Offsets are whole seconds from a hypothetical credential start. Both cases completed 25 fields. At the proposed limits the model leaves one extra whole second at renewal recording, 23 at Build recording and 40 shared across the five Build deadlines. These margins do not extend the proposed stop limits.

The checker repeats the [prior integrated proof](INTEGRATED_REVIEW.md), including six Build cases and six native authentication fixture tests. Its Build worker uses the latest qualification start at 1,980. The first-run calculation uses 1,778 and the minimum-gap qualification rule. Only submission, observation, normal cleanup and independent cleanup durations from the projected worker are reused in the second timing simulation. Purge is still budgeted. The two proofs do not establish a single connected timeline.

Nine pending timeouts and five missing-evidence cases stopped with cleanup still required. The independent tester also exercised exact completions and 125 invalid transitions across all 25 fields. The lead corrected two issues found in that review. The wrapper now requires the full package identity in fixture names and refuses unknown timeout targets. A regression test still expected old delegation wording and was updated to enforce parallel implementation, exclusive file ownership, independent testing and fallback reporting across all five instruction files.

## Reproduce

From the focused governance root on `codex/app013-stripe-recovery-20261225` run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB -m unittest discover -s . -p 'test_disabled_*.py'
"$PY" -IB disabled_package.py --check
"$PY" -IB test_operational_proposal.py
```

Expect 19 package tests, an offline HOLD with unknown authentication and six proposal regressions. In the saved record compare `packageSha256` with `173aee59c1604e9be112226d766871d6379a64f425b6e7f6c3d333348e944ab6`. Review `simulations`, `projectedBuildFields`, `refused` and the empty operational fields. The checker also compares the rebuilt proof byte for byte.

The two implementers owned source binding and operator timing with their respective tests. The lead owned package integration, schedule checks, evidence and the delegation regression. Independent testing covered both implementations together. Additional checks passed for the existing first-run, integrated, polling, advance and diagnostic suites, backend projection tests, 28 Node checks, 29 governance tests, lint, disposable backend build, architecture, frozen baseline, paired consistency and whitespace. No application, UI or database change required browser or database QA.

## Remaining decision

Engineering should next connect the minimum-gap qualification handoff to the projected Build worker in a single isolated rehearsal and verify the actual operator source paths before requesting attendance. Preserve the current disabled state. Any future connected implementation also needs durable one-use ownership, authenticated same-session evidence and real elapsed-time enforcement through independent cleanup. The simulated scheduler has no background watchdog. No test here creates an operational credential, IAM or Build decision. Debynyhan Banks retains review, separate connected decisions and acceptance. Withdraw this isolated package to roll back.

Walkthrough 4/8 accepted, 3A open. The admitted job still needs a protected read after a verified Build and separately approved deployment, followed by separate signed Sandbox proof on that job. No scope deviation.
