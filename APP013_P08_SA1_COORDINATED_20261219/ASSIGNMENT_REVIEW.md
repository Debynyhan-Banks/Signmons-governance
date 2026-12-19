# Temporary Build access and cleanup review

**APP-013 / 3A / P08 / SA1 · Hold live work.** The scope of the quota change is clear. The runner can remove another writer's bucket membership. Do not schedule an attended session, grant access or start a Build on this revision. The narrow next decision is local implementation and synthetic testing of bucket ownership checks only.

The owner approved this local review after governance 12bfa1ad2f7c5e80e72d545789a81d8117b7f01b. The [standalone project check](VISIBILITY.md), [Safari evaluation](PROJECT_ACCESS.md) and [role record](../APP013_P08_SA1_QUOTA_REMEDY_20261219/ROLE_CREATED.md) are historical evidence. The project had no parent and no allow granted the quota permission to the custom Build account at observation. No deny or principal access boundary was reported. The role was last verified as enabled with one permission. These facts explain the proposed grant. They do not certify a current role, policy, caller or credential. No repeat lookup or isolated assignment.

## Proposed changes for review only

Operator `debynyhan@signmons.com`. The only proposed recipient of the four memberships below is `serviceAccount:signmons-build@signmons.iam.gserviceaccount.com`. Never substitute the default Cloud Build account, service agent or runtime identity. T remains an unspecified future start. No operation ID, credential, date, launch decision or charge is bound by this review.

| Write order | Resource and membership | Duration and removal |
| --- | --- | --- |
| 1 | `gs://signmons_cloudbuild` · `roles/storage.objectViewer` | Unconditional. The [bucket role](https://docs.cloud.google.com/storage/docs/access-control/iam-roles) allows reading and listing beyond a single uploaded object. Cleanup must remove only the member this operation added. Current proof is insufficient. |
| 2 | `projects/signmons/locations/us-east5/repositories/signmons` · `roles/artifactregistry.writer` | Unconditional. Version 3 policy, etag and verified readback fingerprint. Remove the one new member only while the saved grant still matches. |
| 3a | Project `signmons` · `roles/logging.logWriter` | Unconditional. Preserve existing members. Delete a newly empty unconditional row only as part of the exact inverse. |
| 3b | Same project write as 3a · `projects/signmons/roles/SignmonsBuildQuotaUse` granting only `serviceusage.services.use` | Separate condition titled `SA1-quota-<fresh Build UUID>`. Inclusive T+57 to exclusive T+115 minutes. Remove the entire exact new row together with 3a. Expiry leaves the row in place. |

Only the quota membership expires automatically. The other three need verified removal even on failure. The earlier, separately controlled token issuance renewal would authorize the company operator to impersonate the pinned Build identity until T+116. It is not one of these four grants. No prior renewal, qualification or decision is reusable.

## What the current runner would do

1. Follow the [relative sequence](README.md) only after resolving the hold, obtaining fresh attendance without overlap and completing separate one-use reviews. Credential admission, token issuance renewal and read-only qualification precede any Build stage. Require exact configuration, SDK and source pins, current owner permissions, eligible storage and registry, approved cost and cleanup coverage. Spending authority remains USD 0.
2. At the proposed T+57 stage, require a matching owner token and cache valid beyond purge. Check the active project, enabled account and unique ID, exact current role, service and v3 missing-allow/no-deny response. Require complete visibility and no boundary conflict. Require intended memberships absent and no quota role or title collision. The runner reads the project policy before granting and rechecks its fingerprint immediately before the joint write, after the bucket and repository steps. A changed project at that point can therefore require earlier cleanup.
3. Require saved, matching acknowledgements and readbacks. Preserve unrelated conditions, members and project audits. After 420 seconds recheck role and project. Only a separately authorized 600-second Build token with both repository permissions and both project permissions can pass the pre-upload checks. Create the source once, verify its hash and generation and check the Build identity can read that generation before one submission. Missing permission means no upload. Stop forward work at the approved deadlines.
4. Reconcile only the owned submission. Start cleanup on failure or completion. The runner visits bucket, repository and project separately in that order. Preserve other resources' cleanup even if one fails. Normal cleanup ends at T+108, independent closeout at T+114 and private purge at T+115. Recheck ownership and all four absences with the fresh worker. Require confirmed exit, no residuals and no later policy drift. Never repeat an uncertain write. Reconcile any residual separately. Stored source, images and logs are outside this inverse and may persist.

## Reproduced failure

Source [build.py at 847799f](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/847799f6e1a5e2d60abeb1cdc91d8fcae17d0073/evidence/APP-013/p08-sa1-release-local-20261129/build.py#L236-L269) saves intent before requesting the bucket membership. It checks membership afterward but does not save a verified bucket policy fingerprint. [Cleanup lines 377–414](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/847799f6e1a5e2d60abeb1cdc91d8fcae17d0073/evidence/APP-013/p08-sa1-release-local-20261129/build.py#L377-L414) protect a repository removal with a saved fingerprint and handle the joint project inverse separately. For the bucket, an intent, a first cleanup attempt and a matching unconditional member can lead to removal even when the add was uncertain. An absence marker protects later reads only after initial cleanup. The [existing CLI removal](https://docs.cloud.google.com/sdk/gcloud/reference/storage/buckets/remove-iam-policy-binding) targets the member and role with no condition. It has no input tying the selected grant to this operation's acknowledged policy version.

[15 synthetic outcomes](assignment_results.json) reproduced identically in two runs of the [local review](assignment_review.py). Three cases violate the ownership requirement.

| Scenario | What was simulated | Observed behavior |
| --- | --- | --- |
| `lost_bucket_ack` | The operation added the member but lost the response | Removed without confirmed ownership. Returned unconfirmed. |
| `rejected_then_other_grant` | The operation did not add the member. Another writer added it before cleanup. | Removed the other writer's grant. Recorded uncertainty only after removal. |
| `bucket_replaced` | Before a fresh closeout worker, another writer replaced the acknowledged member with the same membership and a new etag | Removed the replacement and returned synthetic BUILT with no residuals. This is a false success. |

The two expected successes were normal completion and resuming from a saved journal. Pre-existing membership and incomplete visibility prevented grants. Missing quota prevented upload. An interrupted submission preserved cleanup. Later access after recorded absence was left intact. Repository and project acknowledgement loss or policy replacement prevented removal of the ambiguous grants. A lost project inverse acknowledgement stayed unresolved without replay.

These cases use the actual Build driver, ledger, temporary journal and a newly constructed closeout driver with the existing proof ports. The replacement test changes the bucket etag between workers. It models another writer and skips normal cleanup to isolate recovery. No actual process crash, provider transaction or race was performed. A matching replay file confirms reproducibility of the defect, not readiness.

## Proposed correction for separate approval

Limit the change to the SA1 bucket path, its durable evidence, tests, request accounting and affected source manifests. Preserve the other grants, qualification, customer criterion and cost ceiling. No generalized IAM client or new ticket.

- Bind a fresh pre-write bucket policy, resource and etag to the operation. Require the exact intended addition, a changed etag, matching acknowledgement and independent readback. Persist only verified fingerprints before moving on. A lost response or journal failure must never turn intent into ownership.
- Compare the current full policy and etag to the committed grant proof after restart and immediately before removal. Apply only the saved inverse with that etag enforced by the write. A read followed by an independent CLI edit can race. Review a fixed [Storage policy GET](https://docs.cloud.google.com/storage/docs/json_api/v1/buckets/getIamPolicy) requesting version 3 and [policy PUT](https://docs.cloud.google.com/storage/docs/json_api/v1/buckets/setIamPolicy) with concurrency control. Verify Storage-specific kind, resourceId, conditions, version and member preservation. Prove stale writes fail closed. Do not assume a generic parser accepts the Storage response.
- On missing proof, disagreement or uncertain response, issue no speculative removal or retry. Return UNKNOWN, retain a sanitized residual and continue independent cleanup of proven grants. Verify the inverse and the restored fingerprint at closeout. Never report BUILT on ambiguous ownership.
- Reproduce the three failures as negative tests. Require zero removal attempts in all three, preserve the other writer's grants and refuse success. Also cover concurrent edits after the final read, late responses, termination before proof persistence, duplicate closeout, stale etags, ordinary completion and malformed policy fields. Keep within 40 CLI calls, 220 direct HTTPS requests and two cache reads including cleanup. Recalculate reserves and minimum packet limits before any new review. Reuse no old source decision.

## Offline verification

From focused governance with the sibling backend at 847799f6e1a5e2d60abeb1cdc91d8fcae17d0073, run the following. The script rejects another revision. Compare the three named cases, including the removal targets and the false success, against the code paths above.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B -m tabnanny assignment_review.py
python3 -I -B assignment_review.py | cmp - assignment_results.json
cd "../../signmons-backend-r08-recovery/evidence/APP-013/p08-sa1-release-local-20261129"
python3 -B -m unittest test_release test_qualification test_integration test_lifecycle
```

The 123 existing tests passed. They do not rule out the three new cases. See [readiness and checks](CARD.md). No live access or implementation authority. Release DISABLED, automated qualification UNKNOWN, AUTH_OUTCOME_UNKNOWN, 3A open, accepted walkthrough 4/8, R1 newly closed 0/27. No scope deviation.
