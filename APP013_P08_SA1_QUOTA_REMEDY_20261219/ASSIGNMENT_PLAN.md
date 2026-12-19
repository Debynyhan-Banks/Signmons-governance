# Signmons Build quota assignment and verification plan

**APP-013 / 3A / P08 / SA1 · December 19, 2026 · Review only.** Debynyhan Banks approved local planning and confirmed availability without another operator from 10:00 to 10:45 a.m. Eastern. The [role](ROLE_CREATED.md) was created and observed unassigned at 47dd46b. No live decision, scheduled action or credential operation is attached to [this proposal](assignment.json).

**Recommendation.** Use this window only if the owner wants evidence of a temporary policy change and its removal. Otherwise keep the role unassigned until a coordinated Build plan is ready. This test leaves no access for a later Build. The existing [Build candidate](../APP013_P08_SA1_BQ19_BUILD_REVIEW_20261219.md) needs 58 minutes including cleanup and purge, 13 minutes beyond availability. It would also change the project policy for Logs Writer, breaking the unchanged-policy check for safe removal. The [upload-order risk](../APP013_P08_LOCAL_RECOVERY_20261219/README.md) remains. No Build or impersonation is in this plan.

## Proposed change

| Item | Exact value |
| --- | --- |
| Operator | debynyhan@signmons.com |
| Project | `projects/signmons` |
| Sole member | `serviceAccount:signmons-build@signmons.iam.gserviceaccount.com` |
| Existing role | `projects/signmons/roles/SignmonsBuildQuotaUse`, enabled, GA, only `serviceusage.services.use` |
| Condition title | `SA1-quota-01827c7f-f8c3-490d-b8fc-d954ac3951e7` |
| Condition | `request.time >= timestamp('2026-12-19T15:10:00Z') && request.time < timestamp('2026-12-19T15:35:00Z')` |

The [time condition](https://docs.cloud.google.com/iam/docs/conditions-attribute-reference) has a 25-minute ceiling, with planned removal well before expiry. An expired row still needs removal. The permission lets the account use [project quota](https://docs.cloud.google.com/docs/quotas/set-quota-project) for other eligible requests while effective. The condition does not restrict use to a particular job or cap charges. Additional spend authorized is USD 0. Stop if provider costs or other account use cannot be reconciled.

## Proposed schedule on December 19

Eastern is EST (UTC−5). Starts are inclusive and cutoffs exclusive. The owner selected the attendance window. Engineering proposed the internal times and reserves.

| Eastern | UTC | Observation or action, only if later approved |
| --- | --- | --- |
| 10:00–10:10 | 15:00–15:10 | Confirm attendance and no concurrent policy writers through closeout. Check identity, role, inventory, coverage and cleanup readiness. Evaluate the exact tuple once for a missing allow. Any other baseline stops the grant. |
| 10:10–10:12 | 15:10–15:12 | Take two fresh policy and role readings. Append only the exact binding once if both match. Require an acknowledgement and independent readback before 10:13 Eastern (15:13 UTC). |
| 10:21–10:24 | 15:21–15:24 | Evaluate the same tuple once inside the condition. Record access and deny outcomes separately. No retries. An inconclusive or failed check must not prevent cleanup of a verified owned grant. |
| 10:24–10:27 | 15:24–15:27 | Recheck ownership. Remove that exact binding once and independently verify its absence and preservation of unrelated policy data by the cutoff. Leave the role intact. |
| 10:35 | 15:35 | Condition ends even if cleanup was interrupted. Expiry alone cannot prove removal. |
| 10:36–10:40 | 15:36–15:40 | Independently inspect the policy again. Evaluate once after expiry and require the original missing-allow result. Report any remaining row or other access separately. |
| 10:40–10:45 | 15:40–15:45 | Close out, retain only safe evidence and report unresolved outcomes. No new action, rollover or automatic rescheduling. |

The plan allows eight minutes from the latest grant readback to evaluation and nine from the latest removal to final evaluation. [IAM changes may take longer](https://docs.cloud.google.com/iam/docs/access-change-propagation). A missed check is inconclusive. Time passing cannot supply evidence.

## Preconditions and limits

- The next decision is whether to pursue this isolated policy test. Before starting, obtain the owner's exact one-use authorization for live inspection and the bounded grant, verification and removal steps. Secure cleanup authority before the grant. Require an attended, tested method with time limits, durable single-use control and access through closeout. This package contains no live client. Safari table comparisons alone cannot prove the full policy, etag or identity of a write. No credential retrieval, API activation, QP3 reuse, token grant renewal, new role, upload or Build is included. If a different access method or credentials are needed, stop for separate review.
- Verify the caller, active project and enabled Build account against both pinned hashes in assignment.json. Verify role name, full permissions, stage, unchanged role etag, current authorization, policy visibility and absence of competing grants, equivalent roles or title collisions. Missing identity, overlapping operators, incomplete visibility or insufficient time stops the change.
- Request [policy version 3](https://docs.cloud.google.com/iam/docs/reference/rest/v1/Policy) and require matching policy content and etags on both pre-write reads. Preserve every unrelated binding, condition and audit setting. Use the fresh etag and version 3 for each [policy edit](https://docs.cloud.google.com/resource-manager/reference/rest/v1/projects/setIamPolicy). One append and one exact removal maximum. Compare each acknowledgement to an independent read with the expected full content and new etag. Never restore a stale snapshot.
- For each of the three [Policy Troubleshooter evaluations](https://docs.cloud.google.com/policy-intelligence/docs/troubleshoot-access), use the exact Build email, verified numeric project resource and sole permission. Require the matching current UTC request time inside its stage, complete visibility and no conflicting deny. Require missing allow → allow → missing allow. Record any unexamined principal access boundary. No simulated timestamp can stand in for current access. The proposed sequence tests policy only. A [caller permission check](https://docs.cloud.google.com/resource-manager/reference/rest/v1/projects/testIamPermissions) as the owner cannot prove Build access. A Build-authenticated check and release qualification remain separate.
- If the grant receipt is missing, the write might have succeeded. Record UNKNOWN, stop writes and require independent reconciliation. Remove only when the current principal, role, complete policy and etag match the verified owned change. A concurrent edit, lost removal response or residue requires owner review. Never retry or delete unrelated access. A failed middle evaluation with intact ownership still proceeds to the separately authorized removal. Do not claim success on an expired condition, a missing row alone or an empty response.
- Retain only operation ID, approved scope digest, timestamps, counts, identity matches, policy and role fingerprints, fixed results and closeout status. No raw policies, tokens, screenshots, customer records, database, payment or deployment work. Do not schedule on the basis of availability.

## Reproduce and review

1. Compare the [creation record](ROLE_CREATED.md) and [assignment](assignment.json). Confirm one member, one permission, the UTC bounds, null decision and disabled release. Assignment file SHA-256 `e000d5abf21ec24d17ce225742f31b7a9d0c800ef43670afa80c68748bf82ee1`.
2. From focused governance with the adjacent focused backend at f4df7fc, reproduce [the results](assignment_results.json) using [the local checker](check_assignment.py).

```sh
set -eo pipefail
cd APP013_P08_SA1_QUOTA_REMEDY_20261219
python3 -I -B check_assignment.py | cmp - assignment_results.json
python3 -I -B -m tabnanny check_assignment.py
```

3. Inspect the 39 synthetic cases, especially missing intermediate evidence, the intervening Logs Writer change, late removal and residual access. The checker reuses the 97 prior synthetic cases and pinned evaluator. It checks examples and timing boundaries offline. It cannot establish a live result or enforce provider deadlines.

**Handoff.** Engineering completed the [planning checklist](CARD.md). No cloud access during preparation. The next owner decision concerns a policy-only test versus deferring to a coordinated Build review. No change to customer acceptance, eligibility or authorization. QP3 consumed, earlier windows expired, automated qualification UNKNOWN, release DISABLED, AUTH_OUTCOME_UNKNOWN, 3A OPEN, walkthrough 4/8 accepted, R1 newly closed 0/27. No scope deviation.
