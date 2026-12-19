# IT1-R4 local renewal review

APP-013 / 3A / P08 / SA1 — December 18 IT1-R4 local preparation and synthetic tests complete. HOLD for review. Only the exact expired IT1-R3 condition matched in simulation. No live plan, credential use, IAM change, qualification, Build or spending. Debynyhan Banks confirmed 8–10 p.m. Eastern without overlap for planning only. Next decision is whether to prepare a fresh one-use credential check locally for that window. Each live step needs separate timely approval. IT1-R3 and BQ18 expired. QP3 remains unbound and serviceusage.services.use is UNKNOWN. See APP013_P08_SA1_IT1_R4_OPERATOR_READINESS_20261218.md. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted 4/8, 3A OPEN, R1 newly closed 0/27. No scope deviation.

## Scope and decision

The [card](APP013_P08_SA1_IT1_R4_CARD_20261218.md) and [local decision](APP013_P08_SA1_IT1_R4_LOCAL_DECISION_20261218.json) record the owner response to the [QP3 review](APP013_P08_SA1_QP3_REVIEW_20261218.md) at `6e576ecf692b9f3cdabb88244c8015cbc5afa627`. The [proposal](APP013_P08_SA1_IT1_R4_RENEWAL_PROPOSAL_20261218.json) pins 23 historical files. Its canonical SHA-256 is `201949a6b12b9b749e0207fde5c178b91875bb4cf396120d1b396cf01fd49e18`. The implementer verified those files against that commit and checked the prior decision against the commit recorded in the [December 18 result](APP013_P08_SA1_IT1_R3_RESULT_20261218.json). That result recorded one acknowledged policy write, no role write, matching role, policy and effective permissions. [Cleanup](APP013_P08_SA1_IT1_R3_LOCAL_CLOSEOUT_20261218.json) confirmed worker exit and root absence. The grant expired at 10:45 a.m. Eastern. Current policy and effective permissions remain unknown.

## Review the change

1. Compare the [prior operator](APP013_P08_SA1_IT1_R3_OPERATOR_TEMPLATE_20261218.py.txt) with the [pending template](APP013_P08_SA1_IT1_R4_OPERATOR_TEMPLATE_20261218.py.txt). Check `verify_history`, `policy_change` and `observed_repair`. Keep the original IT1-R1 role description and its sole permission `iam.serviceAccounts.getAccessToken`. The target is the exact binding for `user:debynyhan@signmons.com` on `signmons-build@signmons.iam.gserviceaccount.com`, role `projects/signmons/roles/SignmonsBuildAccessToken`, title `IT1-R3-1210587e-a0de-49d4-86c5-a82547b33041`, expression `request.time < timestamp('2026-12-18T15:45:00Z')`.
2. Require matching version 3 policy content and etag across both reads. Refuse an active, partial, additional or different target, colliding titles and all three past operation IDs. Replace only the condition, preserve unrelated bindings and audit settings, then verify role, policy delta and effective permissions after the 420-second wait. Compare the [independent closeout](APP013_P08_SA1_IT1_R4_CLOSEOUT_20261218.py.txt) with the matching R4 temporary path.
3. In the focused governance worktree, run only the offline validator below. Silence and exit 0 mean the new output matches the [saved record](APP013_P08_SA1_IT1_R4_OPERATOR_VALIDATION_20261218.json). The validator blocks network and credential paths, uses simulated CLI, HTTP, clocks and authority, and tests independent removal of temporary test directories.

```sh
set -eo pipefail
python3 -I -B APP013_P08_SA1_IT1_R4_OPERATOR_VALIDATION_20261218.py.txt | cmp - APP013_P08_SA1_IT1_R4_OPERATOR_VALIDATION_20261218.json
```

All 31 transactions and four entry cases passed, including the R1 → R2 → R3 → R4 transition, the old R3 refusal, drift, interrupted or ambiguous write, stale or absent readiness, replay and lock contention. All 24 tamper checks refused changes. The validator matched 31 backend sources against disk and commit `f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed` and checked 882 SDK file pins. Zero provider calls, real credential reads or IAM writes.

The 96 adjacent SA1 tests and 25 governance tests passed. R3, QP2, classifier and QP3 offline evidence reproduced. Frozen baseline, consistency checks in both directions, architecture, Python compilation and indentation, JSON parsing and whitespace checks passed. No application changes. Application lint, build, database and browser QA were outside this local card.

## Limits and next observable result

The [package](APP013_P08_SA1_IT1_R4_EXECUTION_PACKAGE_20261218.json) SHA-256 is `2f34b6573ecc72412a7d63b7ad4c014a5431f6132f1539f773452543455f59bc`. The [timing fixture](APP013_P08_SA1_IT1_R4_TIMING_FIXTURE_20261218.json) has canonical SHA-256 `2504bd3b09047978d2fb4fca431aaa1b4b817cf09dfbbfa069eed94afc4c4f67`. It models Friday December 18 at 8:04 p.m. Eastern, write cutoff 8:14, propagation checks by 8:24, closeout by 8:25, purge by 8:26 and expiry at 10. The 8:32 qualification and 9:01 Build timestamps exercise spacing checks only. No live plan, bound operator, decision or scheduled action exists. Do not launch this fixture or shift its times automatically.

The implementer would first prepare a new credential review if approved. For this timing, require separate authority and proof of coverage strictly beyond 8:50 p.m. with verified cleanup by 8:04. Recheck time, attendance without overlap, eligibility, exact scope and fresh operation identity before any renewal decision. Expired evidence cannot be reused. A future renewal would allow at most two company CLI calls, nine direct HTTPS requests and one etag-protected policy change. SDK authentication, internal retries and cache maintenance may occur. No role write, service-account token minting, direct cache read, SQL, added spending, automatic retry or rollback. An uncertain write may have taken effect. Stop on uncertainty and verify cleanup.

Fresh qualification and a newly bound, separately reviewed QP3 would still be required. QP3's 9:05 candidate is unscheduled. No Build, deployment or payment is authorized. The same-job Sandbox payment, matching signed event and durable gate remain open. No new walkthrough acceptance.
