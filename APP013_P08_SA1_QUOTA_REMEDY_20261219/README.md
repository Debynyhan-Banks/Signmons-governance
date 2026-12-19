# Signmons Build quota correction · Local review

**APP-013 / 3A / P08 / SA1 · December 19, 2026.** [Owner-approved scope](CARD.md) completed offline. The [Safari observation](../APP013_P08_SA1_POLICY_EXPLANATION_20261219/CONSOLE_REVIEW.md) remains the latest access evidence. The Build identity lacked an allow. This work made zero cloud requests and changed no permissions.

## Decision for Debynyhan Banks

First check which project custom roles already exist and where a matching role is bound. The next narrow decision is a separate read-only Signmons role and binding review. No scheduled window, write, impersonation, Build or additional spending is approved. The proposed name and time limit below are engineering choices for review.

| Proposed field | Exact scope |
| --- | --- |
| Project | `projects/signmons` |
| Subject | `serviceAccount:signmons-build@signmons.iam.gserviceaccount.com` |
| Candidate custom role | `projects/signmons/roles/SignmonsBuildQuotaUse`, title Signmons Build Quota Use, stage GA |
| Entire permission list | `serviceusage.services.use` |
| One temporary binding | Unique operation title, UTC start inclusive and end exclusive. Use the shortest reviewed window covering verification and cleanup. Two hours is a fixture ceiling only. No real start or end selected |

The existing SA1 project grant is [Logs Writer](https://docs.cloud.google.com/iam/docs/roles-permissions/logging), which covers logging. [Service Usage Consumer](https://docs.cloud.google.com/iam/docs/roles-permissions/serviceusage) includes other permissions such as monitoring reads. [Custom roles support this quota permission](https://docs.cloud.google.com/iam/docs/custom-roles-permissions-support). The earlier [P06 proposal](../APP013_P06_R06_REVIEW_PACKET.md) concerns the runtime identity. The existing SignmonsBuildAccessToken role concerns operator impersonation. Leave both alone. A search of saved governance role references found no verified equivalent for Build. Live inventory, reviewer coverage, current identities and role availability remain unknown.

## Proposed order and stop conditions

1. Verify caller, active project number and enabled account unique ID against the historical fingerprints. Review complete applicable role inventory, disabled or [deleted roles](https://docs.cloud.google.com/iam/docs/creating-custom-roles), bindings and current access. Missing visibility, an equivalent under another name, a conflicting or reserved ID, an existing target binding, a deny or an already effective grant stops this proposal for reconciliation. Do not infer absence from an error. Check for stale references at other applicable resources before any role creation.
2. Reuse an exact reviewed definition if present. If confirmed absent, creation of one unbound role needs its own decision. Compare its acknowledgement and fresh read with the approved definition and confirm project policy unchanged. Stop there. An unbound role definition can persist beyond a grant. No automatic role deletion, modification, undelete or fallback to broad roles.
3. Only after separate approval of access and cleanup, compare two fresh [version 3 policy reads with etags](https://docs.cloud.google.com/iam/docs/reference/rest/v1/Policy). Append one [time condition](https://docs.cloud.google.com/iam/docs/conditions-attribute-reference) for this subject and role. Preserve other bindings, conditions and audit settings. Require the exact acknowledged change, a new etag and independent readback. Binding expiry limits the grant. It does not remove the policy row. This permission can allow the account to consume quota on the project during the window. It does not restrict use to one Build. Review cost exposure separately.
4. Require separately authorized effective evidence for the exact Build principal and project before upload. An omitted field or ambiguous response is unconfirmed. [QP3](../APP013_P08_SA1_QP3_COMPLETION_20261219.md) is consumed and stays UNKNOWN. No old credentials or windows carry over. The current backend checks permissions after upload. The [earlier ordering experiment](../APP013_P08_LOCAL_RECOVERY_20261219/README.md) was local only. No Build workflow or existing permission gate changed. The existing combined logging and quota check still applies.
5. For removal, recheck role, principal, full policy and etag against the owned grant. Use the fresh policy to remove only the exact temporary binding and verify by independent read. Never restore an old policy. A lost acknowledgement can mean a write took effect. Any intervening edit, including a separate Logs Writer binding, requires reconciliation before removal. Keep other policy writers out of this rehearsal's interval. Stop on uncertainty, preserve the hold and obtain a separate read-only reconciliation decision. No blind retry or automatic rollback.

## Review offline

From the focused governance root with the adjacent focused backend at f4df7fc, inspect [the model](remedy.py), [tests](test_remedy.py) and [recorded outcomes](results.json). Compare the proposed role and exact condition against the independent fixture. Run these commands locally.

```sh
set -eo pipefail
cd APP013_P08_SA1_QUOTA_REMEDY_20261219
python3 -I -B test_remedy.py | cmp - results.json
python3 -I -B -m tabnanny remedy.py test_remedy.py
```

All 97 synthetic cases passed. Three binding round trips preserved other access, one unbound definition matched and one independent permission response matched. Other cases exercise refusals, unknown outcomes, conflicting evidence and concurrent use. The fixtures use invented IDs and expired times. No raw provider response or credential is retained. The offline model consumes synthetic snapshots. Visibility, role inventory, response origin and timestamps are simulated. The in-memory lock covers one grant rehearsal instance only. There is no live client, durable reservation, crash recovery or executable authorization here.

The [card](CARD.md) checklist is complete. Withdraw the proposal by reverting its governance change. Live verification, any IAM decision, the diagnostic Build and the customer payment journey remain open. Release DISABLED, automated qualification UNKNOWN, AUTH_OUTCOME_UNKNOWN. Accepted walkthrough 4/8 (50%), 3A OPEN, R1 newly closed 0/27. No whole-product estimate follows from this review. No scope deviation.
