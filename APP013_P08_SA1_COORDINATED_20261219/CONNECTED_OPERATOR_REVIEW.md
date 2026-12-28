# APP-013 / 3A / P08 / SA1 · Attended connection review

**December 28, 2026 · LOCAL_ONLY · HOLD · release DISABLED · AUTH_OUTCOME_UNKNOWN**

Debynyhan Banks replied “i agree lets continue” to connecting the tested operator to the execution workflow under separate approval. The [section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md) covers one local implementation and independent verification. This supersedes the connection decision in the [local report](LOCAL_OPERATOR_REVIEW.md). No live approval, activation, availability statement or acceptance inferred. No scope deviation.

## Decision for Debynyhan

**The local connection is ready for review.** The exact [dispatch gate](operational_access.py#L24-L26) still refuses before setup. The last two engineering checkpoints, 8fd482d and this change, added no connected evidence. Stop here. Do not repeat the rehearsal, schedule attendance or use any prior decision.

The smallest decision is whether to authorize **a reviewed activation of this connection** with Debynyhan present as owner and policy reviewer and one designated operator retaining the handoff key, or keep the hold. Activation would require an explicit source change and matching provenance checks for the pinned supervisor and access workers. A guard edit alone breaks the source comparisons. The operator must independently verify identity, presence and exclusive availability. An activation decision grants no authority to run a stage. The proposed five separate scopes are credential check, temporary IAM renewal, read-only qualification, policy and cleanup-access observation, and one coordinated diagnostic Build with a separately approved USD 1 ceiling. Current authority is USD 0.

The first connected result remains **one diagnostic Build with matching source and registry digest, verified grant removal and local cleanup**. Then staging deployment, the correlated protected GET and signed Sandbox payment evidence for the same admitted job require separate decisions. No observation here diagnoses a Stripe or authentication failure. 1A, 1B, 2A and 2B remain accepted. Walkthrough progress is 4/8 (50%). Section 3A remains open. Overall MVP percentage and ETA are unknown.

## Changes and evidence

Starting pair on `codex/app013-stripe-recovery-20261225` was governance `8fd482dcaded2bf749048aba233fd03d13652aca` and backend `7d3cef28e5d7f7e5c0706fabe53f54a79267cf4f`. The backend change updates board and handoff only. Staged tool commit `0a1e6261b257cd28288d006642678f87eb693a1f`, app source `572bb3bc1f813c4428f68cda0534e260ca8eb3ef` and all prior issued records remain unchanged.

- The lead integrated [connected_operator.py](connected_operator.py) and [combined tests](test_connected_operator.py). Exact reviewed HEAD and local tracking ref, pinned sources, exclusive operator lock, single-process key custody, five independent choices, clock bounds, Git verification and the authenticated outbox are joined. Four stages call the existing [supervisor](supervised_entry.py#L232-L252) behind its original hold. The human policy stage uses the same committed resolver, claim, observation inspection, completion rules and private publication. It checks the decision again with fresh inputs before publication. The final Build group is independently reread, including primary, independent result and purge. No successor is needed.
- The history writer implemented [focused_history.py](focused_history.py) and [nine tests](test_focused_history.py). Publication requires a clean focused branch, new session paths, immutable exact additions in one commit per group, confirmed ancestry and matching object and file bytes. A separate disposable repository with no remotes is allowed for tests. Focused writes are blocked. Git identity is read by the operator only after the gate for publication. No identity data is included in the report.
- In parallel the decision writer implemented [connected_decision.py](connected_decision.py) and [ten tests](test_connected_decision.py). The operator shows the action, identities, predecessor and scope hashes, relative schedule, attendance, allowance and challenge. Only the matching explicit reply can bind the current UTC second and monotonic sample. Future starts follow the existing rules. The policy reviewer receives the exact target and qualification only after the one-use claim. Fifteen seconds are reserved for publication and verification. The prompt rejects queued, incomplete, late and conflicting input.
- The independent tester repeated all 29 new cases. The tester found that an in-memory Build plan edit escaped final verification. The lead added full completed-history comparison and moved Git authorship checks out of read-only inspection. The tester confirmed the altered plan now stops with HISTORY_DRIFT and further entry is refused. The tester also checked terminal replies, preloaded and extra lines, and the first-stage refusal. No live workers or testing fallback.

| Offline measurement | Result |
| --- | --- |
| Prior policy implementation, component sample | 22.1502 s before prompt and 11.6841 s after response |
| New disposable policy, 29 s actual delayed reply | Lead 32.265 s and independent 31.938 s including readback |
| Time left against 60 s in those tests | 27.735 s and 28.062 s |
| Five synthetic stages, accelerated clock | 27 records, 11 publication commits after review, 616 history Git calls, terminal readback passed |

The earlier component sample included the pinned manifest and repeated public source reads, 160 packet probes and 101 immutable reads. At that rate adding a 29-second answer would exceed a minute before outer work. The new policy path reuses the committed decision within the stage and revalidates after the observation. It uses a real elapsed delay with both clocks offset to fixture time. These measurements are **different workloads**. The disposable tests used a temporary branch, synthetic supervisor responses, authenticated test claims and a simulated reviewer. Focused publication overhead, actual human review, provider latency and the full 122-minute attended sequence remain unmeasured. Failure or interruption consumes the attempt. Keep any existing claims and reconcile separately. No automatic resume, rollback, key restoration or retry.

## Review steps

From the focused worktrees after fetching the exact review commits, run only the read-only check and disposable tests below. The check requires a clean focused branch at its local tracking ref. It reads the published SDK inventory only.

```sh
cd "/Users/debynyhanbanks/Web Projects/signmons-governance-r08-recovery/APP013_P08_SA1_COORDINATED_20261219"
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB connected_operator.py --check
export GIT_ALLOW_PROTOCOL='' GIT_NO_LAZY_FETCH=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
for area in connected_operator connected_decision focused_history
do
  "$PY" -IB -m unittest discover -s . -p "test_${area}.py" || exit 1
done
git status --short
```

Expect the focused verification message, disabled dispatch and HOLD, 29 passing cases including the delayed test, and no changes. Verify the code diff and parent commits using `git show --stat HEAD` in each focused worktree.

The wider offline suite passed 197 Python cases including the 29 new ones, 21 diagnostic Node tests and 29 governance checks. The isolated backend build, lint and Jest passed 2,746 tests across 134 suites. Three opt-in database tests stayed skipped. Frozen baseline, paired consistency, backend wrapper, architecture and whitespace passed. No UI or schema change, so browser and database QA did not apply. No real session, installed SDK inspection, cloud action, credentials, IAM, SQL, payment, deployment, customer data or spend. To withdraw this addition revert the two focused commits. Original dispatch and release holds remain intact.
