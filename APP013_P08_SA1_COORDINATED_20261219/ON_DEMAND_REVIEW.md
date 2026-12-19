# APP-013 / 3A / P08 / SA1 · Start on demand

**December 19, 2026 · Ready for local review only.** No session has started. No live approval, credential, grant, expense or reservation exists from this work. The owner agreed to [local implementation and synthetic testing](ON_DEMAND_CARD.md). The [TR71 cutoff](../APP013_P08_TR71_EXPIRED_UNEXECUTED_20261219.md) and every earlier approval remain closed.

## What changes for the owner

Review the next credential check whenever ready. There is no preset appointment or countdown while reading. The proposed first decision covers that credential check and its cleanup only. It must identify the untimed review and confirm continuous availability with no other Signmons operator from recording until the end of the session. Allow **122 minutes from recording**. The two-minute preparation buffer is an engineering choice. The rest is the existing [coordinated sequence](SESSION_REVIEW.md).

After recording, the timeline cannot slide. Let T be the recording time in UTC plus two minutes. Approval still has to be fresh at T, at most ten minutes old. If recording is delayed more than eight minutes after approval, stop. If source, access, timing, owner availability, decision, cost evidence or cleanup becomes uncertain, stop further work. No automatic scheduling, retry, extension or handoff to another action.

| Relative to T | Boundary |
| --- | --- |
| 0 to before +1 min | One credential admission. Require coverage strictly beyond +51 min. Verify worker exit and cleanup before +4 min. |
| +5 min | R6 requires successful credential evidence, independent purge and separate IAM approval before +5. The first minute is the entry interval. Verify the exact expired R5 grant and preserve the original token-only role. Finish independent purge before +27. |
| +33 min | Separate read-only qualification, bound to one new Build ID. Entry in the first minute. Purge before +51. |
| +57 min | Separate Build decision, fresh credential coverage, policy, cleanup and cost checks still required. Retain the reviewed first-minute operator entry and the native work limits. End forward work by +102, normal cleanup by +108, independent verification by +114 and purge before +115. |
| +116 and +120 min | Proposed grant expiry and end of attendance. An expired condition can leave a policy row. |

The time between credential cleanup and the IAM decision may be as short as one minute. Review the proposed IAM scope in advance. A separate decision remains necessary after evidence is verified. The lead time and decision turnaround have only been tested with simulated clocks.

## Engineering review

1. Inspect [on_demand.py](on_demand.py). The review function generates fresh IDs and pins an untimed scope, source and planner digest. Before any live decision, compare both Git tips and the full source, SDK, identity and configuration checks with the readiness record. Preserve an exact reviewed copy and its digest. Review changes require fresh agreement. No old ID, approval, start or qualification may be substituted.
2. The record function expects an independently verified decision for this review, attendance and no overlap. It uses the current clock and a single exclusive TR72 schedule file. A partial or conflicting record must be reconciled. Retain the original plan, review, approval and seal together under version control in any future authorized run. The seal alone cannot reconstruct a lost plan. Do not delete it to start again. The planner validates supplied facts. It cannot authenticate the speaker or measure other operators.
3. The credential files function derives pending TR72 source, scope and purge from the pinned worker. The date suffix identifies the reviewed revision. The old calendar date never sets dispatch time. A separate committed credential decision must match the owner, source, exact scope, reservation, review digest, approval and recording timestamps, start and attendance. The planner cannot create that live decision or invoke a worker.
4. Review candidate functions against [R6](../APP013_P08_SA1_IT1_R6_REVIEW_20261219.md) and the [Build review](SESSION_REVIEW.md). Engineering must authenticate committed result and cleanup receipts before supplying them. The planner checks evidence consistency and the Build qualification reference. Native authority checks still control execution. No role repair, quota assignment or fallback is automatic. Reconstruct the Build archive from pinned blobs using the new target and freshly qualified image inputs. Existing proposed Build allowance is a review ceiling only. Current approved spending is USD 0.
5. Reproduce offline from the focused governance root with backend 6f77aee3afcfe03180ffff0c72667a548a9e9d85. Compare [the test](test_on_demand.py) with [the sanitized evidence](on_demand_results.json). Use isolated Python with assertions. No live shell command is included.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B -m tabnanny on_demand.py test_on_demand.py
python3 -I -B test_on_demand.py | cmp - on_demand_results.json
python3 -I -B session_review.py | cmp - session_results.json
```

## Limits and next observable result

The local suite exercises the credential worker and actual purge with synthetic I/O, R6 schedule validation, simulated renewal evidence, native qualification and Build authorization validators and independent closeout validation. It never performs provider work. The prior [policy check](../APP013_P08_SA1_BQ20_POLICY_VERIFICATION_20261219.md) reported missing serviceusage.services.use for the Build account. Current access, credential horizons, propagation, cleanup, costs and authentication are UNKNOWN. No job, payment, database or browser state changed. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted walkthrough 4/8, 3A OPEN, R1 newly closed 0/27. No overall ETA inferred.

Next engineering output is one fresh untimed credential review and a current readiness comparison. No fixed availability appointment is needed. The owner controls the decision and attendance. Stop here. No scope deviation.
