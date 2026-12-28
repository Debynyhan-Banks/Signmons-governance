# APP-013 / 3A / P08 / SA1 · Local operator results

**December 28, 2026 · Review ready, LOCAL_ONLY, HOLD, release DISABLED.** Debynyhan Banks agreed to the consolidated correction with “i agree lets proceed” following the local assessment. This closes the local implementation request in the [section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md). Owner acceptance remains open. No scope deviation.

## What changes the decision

The approved local path now finishes with a delayed observation, real disposable commits and independently verified cleanup. The first unproven step remains a **connected diagnostic Build** with source, image and registry digest agreement and verified removal of temporary grants and work roots. No connected observation was added by the preceding supervisor (a9eb2dd) or this implementation. The instruction change in 8c1a000 was administrative. The escalation stays with Debynyhan. Do not request another window or repeat local preparation.

**Owner decision** — choose whether to pursue a separately reviewed, attended connection of this path to the operational workers, or leave the hold in place. I recommend connection only if the operator can preserve the five decisions and demonstrate a usable entry through cleanup. A guard change alone cannot do that. The current CLI creates test identities and a temporary repository, and uses proof-only workers. It cannot publish real decisions, identify a real reviewer or operate the provider. A connected implementation must use the actual focused history, the reviewed operator and key custody, enforce actual clock and cleanup deadlines, and preserve consumed claims across interruption. That work and each external action require their own authority. No standing approval or retry exists.

After the Build, staging deployment requires a separate decision. Then one protected GET for the admitted job must correlate request, guard and cleanup. A signed same-job Sandbox payment event remains separate. There is no new Stripe failure diagnosis. Authentication remains **AUTH_OUTCOME_UNKNOWN**. Milestones 1A, 1B, 2A and 2B remain accepted, 4 of 8 (50%). Section 3A is open. Overall MVP percentage and ETA are unknown.

## Measured local result

See [aggregate measurements and source hashes](local_operator_results.json). The delayed run took 60.420 seconds for all five stages together including 9.040 seconds of setup. Only the policy row below has a shared one-minute response and publication deadline. The independent tester used a pseudo-terminal to enter all five choices and a generated response after the claim. That run took 32.106 seconds with a 756 ms reply. Both produced 27 verified records in five decision and five completion commits plus setup, one simulated submission, terminal readback and verified removal of all disposable roots. No external access, deployment, payment, customer data, IAM, secret, SQL, installed SDK inspection or spending.

| Local stage | Elapsed | Evidence |
| --- | ---: | --- |
| Credential | 2.186 s | Synthetic primary and purge hashes verified |
| Renewal | 2.313 s | Prior claim and key rechecked |
| Qualification | 2.269 s | Receipt and purge read back, proof inputs carried into Build |
| Policy | 30.833 s | 29.004 s simulated delay, 0.269 s publication and verification, **29.167 s remaining** |
| Build | 13.604 s | 9.715 s archive reconstruction, 0.312 s independent closeout, 0.314 s purge |

The 29-second delay uses the historical interval in [timing evidence](TIMING_MARGINS.md) as a test load. The local five-second publication reserve is conservative and keeps the existing exclusive deadline. Source manifest validation occurs at setup. The operator checks the pinned files and detached stage around each step and reloads reviewed inputs once per step. Policy used 33 disposable-history Git calls including writes and readbacks. All stages together used 196. Those counts exclude source and archive Git operations. Earlier samples of 21.078 s for 17 input reads and 19.182 s for 784 equivalent Git probes were component measurements. They do not establish a prior end-to-end time or a live speedup.

The operator uses both elapsed clocks for the policy stage, including the decision, delayed input and verified publication. Other stages use the original simulated worker clocks with a local pre-entry limit. Real approval delays, credential lifetime, network, service execution, cleanup time and operator availability remain unmeasured. No prediction of a live two-hour session follows.

## Implementation and independent checks

- The lead integrated [local_operator.py](local_operator.py) and [operator tests](test_local_operator.py) with the unchanged supervised entry and evidence controls. Each choice is consumed once. Missing, interrupted, malformed, partial, stale, conflicting, late or uncertain evidence stops progression. A fresh terminal challenge follows the exclusive policy claim. Previous groups and the terminal independent Build result are rechecked against authenticated evidence.
- The history writer implemented [operator_history.py](operator_history.py), [history tests](test_operator_history.py) and the [native proof bridge](local_native.py). Six Git calls construct a snapshot with batched object verification. Each subsequent verification checks commits, trees and blobs again. Child workers retain their numbered proof IDs. Only synthetic schema fixtures in the disposable repository use the attended fields, including the EXTERNAL label. The parent keeps the actual proof hashes distinct. The final result exports aggregates only.
- In parallel the backend writer implemented `evidence/APP-013/p08-auth-diagnostic-20261226/timing-review.mjs` and `timing-review.test.mjs`. For new local exercises the capture pairs each emitter clock sample with its synchronous marker, then consumes the pair once. Tests used the existing TypeScript emitter with differing logger delays. A one-millisecond discrepancy in supplied evidence is reported separately and remains inconclusive. Missing, late or inconsistent evidence never upgrades an outcome. No runtime logging, app pin, prior receipt, provider integration or Stripe API changed.
- Independent review found missing Git objects could escape final verification, unconfirmed timing results shared mutable state, partial terminal lines were accepted and the Git initializer lacked its own fresh-directory check. All four were fixed and retested. The lead corrected the Build decision scope calculation after the first integration run stopped at the unchanged verifier. The independent tester repeated the combined terminal path and checked 216 timing cases, 45 invalid choices, four invalid roots and removed objects. No fallback or live worker was used.
- Pinned Python passed **142** tests across local operator (12), history (9), supervised (24), corrected (23), integrated (28), attended (25) and activation (21). Offline diagnostic tests passed 21/21. Backend focused Jest passed 218/218. Full isolated Jest passed 2,746 tests in 134 suites with three gated database tests skipped. Lint, isolated build, architecture, frozen baseline, paired consistency, governance regression tests (29) and whitespace passed. No UI or schema change. Browser QA and database execution were outside this section.

## Reproduce and review

Use the focused `codex/app013-stripe-recovery-20261225` worktrees. Check the two source parents in the aggregate against the branch commits introducing this file and the backend timing reviewer. The detached tool checkout stays at `0a1e6261b257cd28288d006642678f87eb693a1f` and app archive source at `572bb3bc1f813c4428f68cda0534e260ca8eb3ef`.

```sh
cd "/Users/debynyhanbanks/Web Projects/signmons-governance-r08-recovery/APP013_P08_SA1_COORDINATED_20261219"
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB local_operator.py --synthetic
export GIT_ALLOW_PROTOCOL='' GIT_NO_LAZY_FETCH=1 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
for area in local_operator operator_history supervised corrected integrated attended activation
do
  "$PY" -IB -m unittest discover -s . -p "test_${area}*.py" || exit 1
done
cd "/Users/debynyhanbanks/Web Projects/signmons-backend-r08-recovery"
node --test evidence/APP-013/p08-auth-diagnostic-20261226/*.test.mjs
```

Expect `SYNTHETIC_ONLY`, five groups, 27 records, positive policy time left, terminal readback, disposable roots absent, zero provider calls and release disabled. Timings vary. For a manual fixture check use `--interactive` in a terminal. Type each prompted simulation separately. At the policy prompt type the displayed challenge, a space and `MISSING PERMITS PERMITS COMPLETE_ALLOW_DENY_NO_CONFLICT VERIFIED`. Use no real data or credentials. The challenge binds a local test response only. To withdraw this change, revert the paired additions and handoffs on the focused branch. Original reviewed artifacts and the release hold remain intact.
