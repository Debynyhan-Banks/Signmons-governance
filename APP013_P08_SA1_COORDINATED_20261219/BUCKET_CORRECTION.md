# APP-013 / 3A / P08 / SA1 · Bucket cleanup correction

**Ready for local review. Live work remains on hold.** Owner approved the [bounded correction](ASSIGNMENT_REVIEW.md) at governance d881b3c0baccfa07c225a0edfdc51c7cdca5d1f1. [Backend 4af20dc](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/commit/4af20dc23903a3bf9aaf93c53e5c9f4b1cf31ae4) supersedes 847799f for this review. No operation, schedule, live receipt or spending decision was created.

## What changed

In `evidence/APP-013/p08-sa1-release-local-20261129`, only the Build path for the existing Object Viewer member on `gs://signmons_cloudbuild` changed. The target remains `serviceAccount:signmons-build@signmons.iam.gserviceaccount.com`. Read-only qualification retains its existing command inventory. Project, repository and deployment grants are unchanged. No customer interface, schema or application source changed.

- **transport.py** replaces the Build bucket binding commands with a fixed [Storage policy GET](https://docs.cloud.google.com/storage/docs/json_api/v1/buckets/getIamPolicy) using optionsRequestedPolicyVersion=3 and a [policy PUT](https://docs.cloud.google.com/storage/docs/json_api/v1/buckets/setIamPolicy) carrying the last read etag, policy version and complete intended bindings. The response must identify the exact Storage resource and kind. Versions 1 and 3 are accepted, with conditions requiring 3. The comparison sorts members and rows while retaining condition contents and all unrelated memberships. Missing metadata, duplicate or malformed bindings and unexpected fields stop the operation.
- **build.py** compares initial and fresh snapshots, then requires a changed etag, the exact intended addition and matching independent readback. Before the next grant, it persists the prior full fingerprint, original content fingerprint and post-grant fingerprint in the operation journal and a separate exclusive proof record bound to the operation ID and plan digest. Neither record contains the policy. Intent alone is insufficient.
- **Cleanup** checks both proof records against the current policy including its etag, reconstructs only the verified inverse and checks the original contents. A later writer between the last read and PUT must be rejected by the provider's etag check. A timeout, refusal, missing proof, changed version or uncertain inverse cannot produce success. A fresh worker checks the exact restored fingerprint, including etag, or performs an owned inverse once if normal cleanup never began. Proven repository and project cleanup can continue when the bucket is unresolved.
- **launch.py** accounts for the new requests and allows the private proof file in the existing owned purge. **test_release.py** adds six regression tests with multiple cases. Ten source and test manifests were refreshed by dependency path. This includes older stale nested references in the native test and connected packet manifests. No historical receipt or prior test output was rewritten. New SA1 manifest SHA-256 `06d22029043bb530bc719e99f1603c1556cd58ea666299b3e252058381a70515`.

## Results

The [new comparison](bucket_review.py) reuses the [original cases](assignment_review.py) with updated revision and source pins, Storage kind and resource fields in the mock responses, and before-and-after assertions. [Two matching runs](bucket_results.json) checked the pinned [original results](assignment_results.json).

| Scenario | Before | After |
| --- | --- | --- |
| Lost acknowledgement of the bucket addition | Removed without proof | Zero removals. Bucket UNKNOWN. No upload |
| Failed add followed by another writer's identical grant | Removed the other grant | Zero removals. Other grant left intact. No upload |
| Another writer replaced the member between workers | Removed the replacement and reported BUILT | Zero bucket removals. Replacement retained. Repository and project clean. BUILD_UNCONFIRMED |
| Other 12 cases | Includes ordinary success, recovery, pre-existing access, lost responses and permission refusal | All 12 recorded outcomes exactly unchanged |

The tests cover a simulated HTTP 412 after a concurrent edit at either PUT, preservation of pre-existing members and conditions, invalid fields, interrupted proof persistence, duplicate closeout, a late response, restored policy drift, last-poll success and purge. The native transport test intercepts the HTTP request locally. The two-worker scenarios reopen the journal with a fresh driver in the same test process. Neither proves actual provider enforcement or a live process restart.

## Revised request accounting

These bounds replace the previous Build budget calculations for this revision only. Old packets and decisions cannot authorize the new inventory.

| Stage | CLI | Direct HTTPS | Cache reads |
| --- | ---: | ---: | ---: |
| Forward maximum, successful 168th poll | 16 | 192 | 1 |
| Reserved for both cleanup phases | 12 | 28 | 1 |
| Minimum accepted Build limits | 28 | 220 | 2 |
| Unchanged hard caps | 40 | 220 | 2 |

The forward count includes four bucket calls, two reads before addition, one PUT and a confirmation read. There are up to 24 non-poll direct requests plus 168 polls. The last-poll test exercised the full forward budget and both cleanup phases. At cleanup the provider can use up to 14 direct calls including cancellation and early reconciliation. Late reconciliation leaves fewer polls. The bucket can use four calls, repository five and project four, leaving one reserved request. Limits do not extend deadlines or permit retries. SDK-internal traffic is separate. The owner configuration, credential horizon, current SDK behavior, timing, service availability and real request counts remain unverified.

## Review locally

1. Compare the [backend change](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/commit/4af20dc23903a3bf9aaf93c53e5c9f4b1cf31ae4) at transport.bucket_iam, Build.change_bucket and Build.close_bucket. Inspect the saved grant proof, conditional PUT and independent restored fingerprint. The [card](CARD.md) records the verification results.
2. From focused governance with the adjacent backend at 4af20dc, run the following offline comparison and test suite. The original assignment_review.py remains pinned to the historical revision.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B -m tabnanny bucket_review.py
python3 -I -B bucket_review.py | cmp - bucket_results.json
cd "../../signmons-backend-r08-recovery/evidence/APP-013/p08-sa1-release-local-20261129"
python3 -B -m unittest test_release test_qualification test_integration test_lifecycle
```

3. Confirm an empty bucketOwnershipFailures list, no bucket_remove in the three affected cases, the retained bucket and the expected UNKNOWN status. Only normal and owned restart cases should return synthetic BUILT. Review the request ceiling and the unresolved live requirements below before considering attendance.

**Limits and next step.** Even a grant this operation actually created may remain active after an uncertain response. This unconditional bucket role has no automatic expiry. Treat any ambiguity as a residual for separately approved reconciliation. Never retry, delete on assumption or accept a Build with uncertain cleanup. The prior [Safari finding](PROJECT_ACCESS.md) is historical. Engineering must recheck current identity, grants, configuration, cost, permission evidence and cleanup rights for a new review. The owner controls scheduling and each live step. No new cloud call, credential use, grant, Build, deployment, payment or customer action occurred. USD 0 authorized. Release DISABLED, automated qualification UNKNOWN, AUTH_OUTCOME_UNKNOWN. 3A open, walkthrough 4/8, R1 newly closed 0/27. No scope deviation.
