# APP-013 / 3A / P08 / SA1 · Policy response and independent Build timing

**December 28, 2026 · Offline verification complete · Ready for owner review · External HOLD · Release DISABLED**

Debynyhan Banks accepted [the implementation](ATTENDED_ACTIVATION_RESULT.md) for an operator-led readiness assessment and then approved the two local corrections on the [section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md). The focused branch is `codex/app013-stripe-recovery-20261225`. Starting pair is governance `45c9eff2675ef93f8dc694a90a0f2d675dc3cfe4` and backend `adf8502b0f5ccdd78c7c198731acd7f45065a574`. Tool checkout `0a1e626` and application source `572bb3b` remain unchanged.

## Two corrections

- The decision writer updated [the prompt and parser](connected_decision.py), [choice tests](test_connected_decision.py) and [terminal integration](test_connected_operator.py). All five observations remain mandatory. A fresh 16-character challenge, one space and five digits replace the 81-character answer. The display shows the four resource groups, 21 required owner permissions, labeled choices and time remaining. Unknown, stale, malformed, conflicting, duplicate or preloaded answers stop. The question binds to the current decision and qualification. No default, retry or authority change. Recording starts the 60-second clock and 15 seconds remain reserved for publication. The fresh human observation still requires an operator and owner.
- The lead added [earlier deadlines](build_reserve.py) with [virtual-clock and staged proof-port tests](test_build_reserve.py). [The native worker](supervised_native.py) builds the pinned Build operation under the existing guard, source checks, native transport and canonical root, then checks both clocks after transport setup and ledger loading. Only its primary in-memory deadlines narrow. Signed plan, retained grant scope, call ceilings, delivery clocks and stored receipts remain unchanged. [The supervisor](supervised_entry.py) rejects a late primary after independent cleanup and verified purge. [Final readback](connected_operator.py) repeats the test. A late primary does not trigger an early process kill that could preempt cleanup.

| Deadline in seconds relative to credential entry | Original | Local limit |
| --- | ---: | ---: |
| Submit | 4620 | 4530 |
| End forward work | 6120 | 6030 |
| End primary cleanup | 6480 | 6390 |
| Enter independent cleanup | 6480 | 6480 |
| End independent cleanup | 6840 | 6840 |
| Purge and finish readback | 6900 | 6900 |

Limits are exclusive. The change reserves 90 seconds for the transition and retains two 360-second cleanup budgets plus the final 60 seconds. The last whole-second entry at +3479 permits 1,000 seconds for submission with 50 extra whole seconds. The 1,500 seconds for observation include 104 seconds beyond the prior [mixed-duration example](POLLING_REVIEW.md). The assessment measured 7.030 seconds for just the public source portion of a child resolution. Full process startup, transport, personal review, provider latency and actual cleanup remain unmeasured. Late or interrupted execution can still leave an unknown result and require separate reconciliation. No automatic retry or recovery.

## Source verification

Automatic approval review initially blocked a change to the trusted ancestry. The restored files failed the prior verifier with `SOURCE_SET` and `ACTIVATION_HASH`. Debynyhan Banks then explicitly approved extending verification to the exact existing revision and one corrected successor, with all verification safeguards preserved. The scope includes verification, commit and push on the focused branch only.

- The second writer updated [the verifier](reviewed_sources.py) and [disposable history tests](test_reviewed_sources.py). The only allowed path to a new review is `8a12c7221ed5f00b6f54e6de106f15a10d623a0a` → `45c9eff2675ef93f8dc694a90a0f2d675dc3cfe4` → one direct, single-parent correction. Both parent relationships and the original changed files are checked. The focused branch, exact tracking revision, clean tree, full source comparison and existing rules for the eleven subsequent receipt groups remain required. A skipped parent, merge, extra engineering commit, altered source or invalid receipt group stops verification.
- [The original manifest](activation_sources.json) is unchanged. Its SHA-256 is `d1a8277291bc48fa0c1e9ff097b02afa0e369dd878ec0f0f474d76b8bdbd83c7`. [The correction manifest](handoff_sources.json) covers exactly 11 modules including tests. Its SHA-256 is `1c639e05f3afd77a4f2043f2a753dc3e5d3746f52affaf05ba36892911070fc1`. The lead integrated historical comparisons in the supervisor and the [local](local_operator.py) and [connected](connected_operator.py) operators. Both layers and all 15 distinct current modules matched. The original supervisor evidence reproduced byte for byte.
- The correction and paired backend documentation are the direct children of the starting pair above. Use the commands below to identify both full commit IDs. The governance pointer, execution board, handoff, APP-013 ticket, execution contract and section card record the same scope. Only the board and handoff changed in the backend. No previously issued receipt changed.

## Offline results

- The simulated terminal displayed the fresh challenge and all choices. With a real 29-second delay, the lead measured 31.840 seconds through final policy readback. The independent tester measured 31.841 seconds. All 243 combinations of five findings were exercised. 211 contained unknowns, 31 conflicted with the required observation and only one passed. These are test inputs. They give no evidence about the current cloud policy.
- The proof-only Build used disposable records, virtual clocks and simulated calls. It submitted once, verified independent cleanup and completed readback. In a separate timeout case, it removed temporary fixture grants and reported `BUILD_UNCONFIRMED`. Primary completion at +6389 passed. Completion at +6390 and +6479 failed. Independent entry at +6479 passed and +6480 failed. Both clocks are checked after setup. No live access was used.
- The lead ran 233 passing tests in 28 relevant Python modules with the pinned Python 3.14.2 interpreter and `-IB`. These cover Build timing, connected decisions, activation, source history, supervised operation, integrated records, access, recovery, clocks and the local operator. The independent tester repeated 68 passing cases in six modules against the combined change and checked both source layers separately. The earlier `SOURCE_SET` and `ACTIVATION_HASH` failures are resolved. No admission check was disabled.
- Backend offline build and lint passed. Jest passed 2,746 tests across 134 suites. Three opt-in database tests in one suite were skipped. Diagnostic tests passed 21/21 and governance tests passed 29/29. Frozen baseline, paired consistency, architecture and whitespace passed. No browser or database QA applied to these terminal controls and documentation. Application code, schema and UI are unchanged.

## Review without starting a session

1. In each focused worktree, run `git fetch origin`, `git show --stat --format='%H %P %s' HEAD`, `git branch --show-current` and `git rev-list --left-right --count HEAD...origin/codex/app013-stripe-recovery-20261225`. Confirm the branch, matching parent above and zero divergence. Review the policy question, deadlines, manifests and refusal tests with `git diff HEAD^ HEAD`.
2. On the focused review commit run the following read-only check and disposable tests. Expect the source and history check to report HOLD, 68 passing tests and no working changes.

```sh
cd "/Users/debynyhanbanks/Web Projects/signmons-governance-r08-recovery/APP013_P08_SA1_COORDINATED_20261219" || exit 1
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
export GIT_ALLOW_PROTOCOL='' GIT_NO_LAZY_FETCH=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
"$PY" -IB connected_operator.py --check || exit 1
for area in build_reserve attended_activation reviewed_sources connected_decision connected_operator local_operator
do
  "$PY" -IB -m unittest discover -s . -p "test_${area}.py" || exit 1
done
git status --short
```

3. Review whether the owner can make a fresh observation in the time remaining after recording and whether the operator can complete the handoff within the reserve. Do not start a session or enter any real answers during this review.

## Stop for owner review

The last two engineering checkpoints `8a12c72` and `45c9eff` and this correction added no connected result. Stop local engineering here. Debynyhan Banks owns review of the corrected implementation and remaining timing risk. There is no active session, automatic start, authority reuse or request for attendance. Each live stage still needs its own decision. No credential access, IAM changes, cloud operations, deployment, payment, spending or customer data changes occurred.

The first missing result is a diagnostic Build with matching source and registry digest, verified grant removal and confirmed local cleanup. Staging, a correlated protected GET and signed Sandbox evidence for the same admitted job remain separate. `AUTH_OUTCOME_UNKNOWN`. No Stripe failure has been established. Walkthrough milestones 1A, 1B, 2A and 2B remain accepted, **4/8 (50%)**. Section 3A is open. Overall MVP percentage and delivery date remain unknown. No scope deviation.
