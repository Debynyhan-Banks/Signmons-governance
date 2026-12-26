# APP-013 / 3A / P08 / SA1 · First-run timing proposal

**December 26, 2026 · Local review only. HOLD before scheduling.** A first Build has no prior live duration. The [proposed calculator](first_run_timing.py) can now test remaining capacity from independently budgeted work and a sequence of synthetic elapsed intervals. The [existing review](INTEGRATED_REVIEW.md) still reports all 25 current measurements missing. Nothing installs a runner, adopts this rule, books attendance or grants authority.

## Decision for Debynyhan Banks

Review the proposed stop limits below for local integration with the disabled operator package. Before any connected request, engineering must bind the actual source and operator commits, authenticate evidence from the same session and enforce the checks at each dispatch. The static proposal accepts no live inputs. A separate owner decision is still required for every connected scope. USD 0 approved.

The all-limits example leaves **one whole second** before the last full-minute renewal recording point and **23 seconds** before the last full-minute Build recording point. These are narrow margins. Do not use the edge as a target. Finish static review before attendance and stop when the remaining time cannot cover the next review and cleanup. The historical [qualification delays](TIMING_MARGINS.md) exceeded the proposed response budget. No answer time or provider response is guaranteed.

## How the proposal works

- [Evidence](first_run_results.json) binds governance `ddedb68`, backend `0bc9327`, the integrated review digest and the rule source. Elapsed intervals stay separate from budgeted work. Only a contiguous, same-fixture sequence in explicit stage order is accepted. Every interval rounds up from positive integer milliseconds. Each completed interval triggers another check through final purge. A prefix missing a required result fails. History and missing results cannot stand in for success.
- The fixture checks are assertions supplied by tests. They do not authenticate a real result. An operational version would need verified same-session receipts, separate approvals, monotonic and wall-clock checks, durable one-use ownership, measured elapsed time including delivery and processing gaps, and current no-overlap, cost, access and cleanup evidence. A live timer would also have to stop work still pending at its limit. The replay checks completed intervals only.
- A stop blocks forward activity. Independently required cleanup, reconciliation and retained evidence remain necessary even when an overrun or unknown outcome occurs. Never infer that a timed-out write failed, or retry, resubmit, expand a role or extend a clock. A successful simulation still returns HOLD.
- The projected schedule keeps the last second of each entry minute. A faster credential purge cannot reduce the forecast below second 131, just after the last-entry credential work budget. The 420-second renewal settlement and earliest purge barriers are accounted for separately. Publication overlaps the lead period. The submission reserve stays at least 1,000 seconds. No spare time is counted twice.

## Proposed stop budgets

Times are whole seconds. The response and publication limits are engineering choices for review. They cap waiting and local work without claiming a measured speed. Worker budgets include local overhead. Every earlier operator cutoff, cleanup deadline and independent evidence requirement still applies.

| Stage | Proposed limits | Basis |
| --- | --- | --- |
| Credential | Record 120, publish 119, purge by offset 239 | [Credential planner](on_demand_78.py) and [timing checks](diagnostic_timing.py). A 120-second lead, last entry at 59, work forecast through 130, closeout before 180 and purge before 240. |
| Renewal | Response 120, record 120, publish 119, prechecks 150, write 10, verification 60, purge 60 | [Template](../APP013_P08_SA1_IT1_R11_OPERATOR_TEMPLATE_20261221.py.txt). Two 8-second checks, two 30-second calls and five 10-second reads total 126 seconds. The old 90-second example was insufficient. The final three reads and configuration check allow 38 seconds before local overhead. Settlement is separate. |
| Qualification | Response 180, record 120, publish 119, work 840, cleanup 120, purge 60 | [Qualification terms](qualification_terms.json). Respect the later of 360 seconds after verified renewal purge and 120 seconds after recording. Work, cleanup and purge must finish before offsets 900, 1,020 and 1,080 from qualification start. |
| Policy | Review 180 | Includes delivery, separate decision and verification of visibility and cleanup access. Stop on uncertainty. |
| Build decision | Response 120, record 120, publish 119 | [Packaged admission](build_package.py). Prompt at or after 3,000 and after policy review. Record by 3,300 for the fixed entry minute beginning at 3,420. |
| Build and cleanup | Submission 1,100, observation 1,500, normal cleanup 360, independent cleanup 360, purge 60 | [Polling review](POLLING_REVIEW.md). Add 100 seconds to the submission reserve and 104 to the 1,396-second mixed observation model. Preserve both full cleanup allocations and the purge tail. The simulated success costs of 184 and 96 cannot cover every failure path. Keep the joint cleanup call reserve unchanged. |

### All-limits example

Offsets start at a hypothetical credential start. Publication must finish before entry. These durations are proposed limits.

| Boundary | Forecast | Latest whole second |
| --- | ---: | ---: |
| Renewal recording | 479 | 480 |
| Qualification recording | 1,658 | 1,860 |
| Qualification purge | 2,857 | 2,857 for this start |
| Build recording | 3,277 | 3,300 |
| Build submission | 4,579 | 4,619 |
| Verification | 6,079 | 6,119 |
| Normal cleanup | 6,439 | 6,479 |
| Independent cleanup | 6,799 | 6,839 |
| Purge | 6,859 | 6,899 |

The qualification-to-recording interval is 443 seconds here. The tighter budgets supersede the earlier illustrative 638 seconds for this example only. The 40 seconds on the final five rows are shared headroom. A 20-second delay in submission plus 21 in observation misses the work cutoff. No lateness is permitted by the proposed individual stop limits even if a later deadline has room. The grant and attendance endpoints stay fixed at 6,960 and 7,200.

## Reproduce and review

From the focused governance root on `codex/app013-stripe-recovery-20261225` run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB test_first_run_timing.py
"$PY" -IB first_run_timing.py --check
"$PY" -IB integrated_review.py --check
```

Expect 12 tests, the offline proposal on HOLD and the original missing-measurements stop. Inspect `allCapsForecast`, `syntheticPartialExample` and `oneMillisecondOver` in the [results](first_run_results.json). The checker compares the regenerated record byte for byte. All 26 prefix lengths fit at the proposed limits. Each of 25 one-millisecond overruns stopped. Negative tests covered stale or incomplete evidence, wrong order, concurrent fixture isolation, elapsed rounding, residuals, missing coverage, source drift and cumulative limits.

The current integration, prior diagnostic, timing, advance and polling checks passed, as did the backend projection tests, 28 Node checks, 29 governance tests, lint, disposable build, architecture, paired consistency, frozen baseline and whitespace checks. No application, schema or UI change required browser or database QA.

An additional historical end-to-end replay at governance `37788af` stopped at `RENEWAL_COMMITTED_TREE_DRIFT`. Its credential fixture checks the fixed backend path against historical `3acf9ae`. That checkout now contains `0bc9327`. No guard or worktree was changed to force a pass. Separate historical qualification and Build suites at `d4d60f6` and `8a6ae0d` in disposable clones with `3acf9ae` reproduced 90 refusals and six Build scenarios including single-winner concurrency. Those historical checks do not prove an installed operator. An earlier qualification requires the [minimum-gap handoff](qualification_integration.py). The old exact-gap Build reviewer would refuse it.

Three read-only reviews covered cleanup, non-Build limits and evidence integrity. The lead integrated and tested the proposal. Roll back by withdrawing the standalone review. AUTH_OUTCOME_UNKNOWN. Walkthrough 4/8 accepted, 3A open. A correlated protected read of the admitted job and separate signed Sandbox proof on that same job remain outstanding. No scope deviation.
