# APP-013 / 3A / P08 / SA1 · Build decision timing review

**Local proof complete. Live Build on hold.** The [card](BUILD_TIMING_CARD.md) covers timing only. BQ21 [expired without execution](../APP013_P08_SA1_BQ21_BUILD_EXPIRED_UNEXECUTED_20261220.md). No schedule, real decision, new target, provider call, credential read, IAM edit, upload, cloud Build, deployment, SQL, customer action or charge. The live operator is unchanged. USD 0 authorized.

## What changes in a fresh proposal

Use the actual verified qualification exit and purge to begin review. Prepare the exact changes, costs and cleanup terms early. Seek a separate read-only policy decision as soon as the evidence is ready. After that check, engineering must verify policy visibility and cleanup authority. Seek a separate exact Build decision only while fresh. Aim to record it **two to ten minutes before the fixed Build start**. To keep the entire entry minute fresh, aim for two to nine minutes before start. No review or approval automatically triggers another action.

The [local implementation](build_timing.py) validates the qualification receipt and scope, target, owner, inventory, horizons, attendance, policy, cleanup and cost evidence. It accepts proof plans only. Relative to the fixed Build start S, in whole seconds, it applies these rules.

| Bound | Rule |
| --- | --- |
| Earliest decision | After the policy result and no earlier than S minus 600 seconds. The decision must remain at most 600 seconds old at entry. |
| Earliest entry | Later of S and the decision recording time plus 120 seconds. This leaves time to record and verify evidence. |
| Exclusive stop | Earliest of first entry plus 60 seconds, approval plus 601 seconds and S plus 200 seconds. The last bound reserves strictly more than 1,000 seconds before submission closes at S plus 1,200. |
| Latest record | S plus 79 seconds leaves one second. S plus 80 fails. A full minute fits through S plus 20 if the decision stays fresh. Treat the last second as a test boundary only. |
| Hard limits | Observation ends at S plus 45 minutes, normal cleanup by 51, independent closeout by 57 and purge before 58. Qualification through purge, grant expiry at 59 and attendance through 63 remain fixed. The runner checks matching credentials strictly past purge and rechecks owner permissions before edits. |

The planner binds the original inputs, source and decision to one exclusive reservation. Arrival cannot shift it. Two simultaneous reservations and then two simultaneous admissions each produced one winner. Truncated records, replay, drift and clock discrepancies stop progress. A consumed entry stays consumed after interruption. The proof uses disposable roots and integer clocks. Engineering must authenticate all evidence and decisions, secure durable record ownership and apply the time checks immediately before any future native dispatch. This implementation never emits native authority.

## Replaying the missed interval

[Policy detail](../APP013_P08_SA1_BQ21_POLICY_VERIFICATION_20261220.md) was visible 410 seconds before S. The next clock check was 780 seconds after S. The simulation uses the 1,190-second gap as a hypothetical turnaround, with no claim about when the owner replied or approved. The original case stops. Only 420 seconds remained, below the 758 seconds required even from the first edit.

With that same gap, policy evidence would have to be ready **at least 18 minutes 31 seconds before S**, 11 minutes 41 seconds earlier than observed, to fit even one second. In the earlier example, cleanup is verified 23 minutes before S, the policy result arrives 22 minutes before S, and recording occurs 130 seconds before S. This leaves the full entry minute. A full minute needs a result at least 19 minutes 30 seconds before S for this gap. If qualification uses all its time, only six minutes remain before S. In that case the observed delay cannot fit. Neither faster checks nor future access are guaranteed.

## Reproduce offline

From focused governance with backend `6f77aee3afcfe03180ffff0c72667a548a9e9d85` and governance base `b04463787099e419d4bcae76ff10fe455ce1a4fe`, review the [tests](test_build_timing.py) and [sanitized results](build_timing_results.json).

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B -m tabnanny build_timing.py test_build_timing.py
python3 -I -B test_build_timing.py | cmp - build_timing_results.json
python3 -I -B session_review.py | cmp - session_results.json
python3 -I -B owner_review.py | cmp - owner_results.json
cd ../../signmons-backend-r08-recovery/evidence/APP-013/p08-sa1-release-local-20261129
python3 -B -m unittest test_release test_qualification test_lifecycle test_integration
```

Two runs matched SHA-256 `c166f6050c82f63639e3ef618c8432e35a47431cd6957c5768d6ce13a59e1b36`. All 41 refusal cases passed. A decision recorded at S plus 20 admitted one simulated run at S plus 199. Nominal call limits including propagation reached submission at S plus 1,199. Independent verification found all memberships absent. A one-second delay before the first edit, interrupted permission checks and inadequate credentials each stopped with zero grant intents, uploads or submissions. All four proof roots were purged. The first test incorrectly expected verified grant removal when the runner had acquired nothing. The corrected checks require NOT_OWNED and zero simulated memberships for those stops, and VERIFIED_ABSENT for success.

Prior session and owner comparisons matched. All 133 SA1 tests, Python compilation, tabnanny and backend lint passed. A disposable build initially failed TypeScript declaration resolution across a dependency symlink. Repeating the offline Nest build with copied dependencies and local Prisma client generation passed. No app, UI, data contract or schema change. Browser and migration checks inapplicable.

## Decision and remaining risk

All four card items complete locally. Engineering recommends the earlier review sequence for a fresh, separately reviewed session. The owner decides whether to adopt the timing for local preparation. No live step is ready. The prior renewal template targets an older condition, the previous one-use approvals are closed and the last policy observation showed missing quota access. Verify new source, exact prior grant history, scope and availability before proposing fresh stages. Do not extend any deadline. Real rights, credential coverage, propagation and cost remain unresolved. Three proposed memberships have no automatic expiry. The USD 1 proposal cannot cap charges. Withdraw this proof to roll back. Release DISABLED. AUTH_OUTCOME_UNKNOWN. 3A OPEN. Walkthrough 4/8 accepted. R1 newly closed 0/27. Overall completion and ETA unvalidated. No scope deviation.
