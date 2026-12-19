# APP-013 / 3A / P08 / SA1 · Revised request and access review

**Hold the attended session.** The revised request limits cover the reviewed branches. The qualification check can pass without testing a permission that the owner needs after a potentially chargeable Build. No evidence here establishes whether the live owner has that permission.

The owner approved the local review following [the bucket correction](BUCKET_CORRECTION.md) at governance 5c993559fa4d98f547b533b1b20c82f93c8b0d5d. Source is [backend 4af20dc](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/tree/4af20dc23903a3bf9aaf93c53e5c9f4b1cf31ae4/evidence/APP-013/p08-sa1-release-local-20261129). Review only. No runner change, execution packet, real credential, policy read, grant, submission, launch time or cost approval.

## What the qualification misses

The repository [permission test](https://docs.cloud.google.com/artifact-registry/docs/reference/rest/v1/projects.locations.repositories/testIamPermissions) returns a subset of the requested permissions. The [single-tag read](https://docs.cloud.google.com/artifact-registry/docs/reference/rest/v1/projects.locations.repositories.packages.tags/get) requires `artifactregistry.tags.get`. Listing tags earlier and reading a Docker image are different checks.

1. In transport.py lines 41–47 and 520–548, the owner's repository query requests repository metadata, policy read and write, Docker image read and tag listing. It omits the single-tag read. qualification.py lines 200–207 and 268 validate only the requested set.
2. The [offline probe](request_review.py) intercepted the actual repository POST and returned every requested permission except the single-tag read, which the request never named. The proof collector marked ownerEffectiveAccess true and issued synthetic BUILD_PREREQUISITES_QUALIFIED.
3. In a separate proof run using the same access assumption, build.py lines 355–369 required the operation-specific tag after a successful terminal result. The real serializer selected the owner's GET. A simulated HTTP 403 left one upload, one submission, no verified registry digest and BUILD_UNCONFIRMED even though both cleanup checks completed. A real 403 could have other causes. The proof fixtures do not share a live receipt.

**Smallest next decision.** Approve local implementation and synthetic testing of the missing owner check in the existing repository query. Keep the five existing checks and the same request limits. Test the serialized request, the complete response, omission, null, duplicates, refusal and the late-denial safeguard. Missing permission must stop qualification with no usable receipt. Check related source pins and reject stale evidence before reuse. No additional request, access grant or role expansion is proposed. Engineering owns that correction if approved.

## What fits

The [saved results](request_results.json) include per-phase counts and the full last-success inventory. Counts are reserved application calls. SDK authentication, cache maintenance and internal retries are separate. No SQL is allowed.

| Stage | CLI | Direct HTTPS | Cache |
| --- | ---: | ---: | ---: |
| Qualification fixture | 10 | 15 | 1 |
| Qualification upper bound on current path | 10 | 24 | 1 |
| Qualification packet minimum / maximum | 12 / 20 | 24 / 40 | 1 / 1 |
| Build forward maximum | 16 | 192 | 1 |
| Both cleanup workers reserved together | 12 | 28 | 1 |
| Build packet minimum / maximum | 28 / 40 | 220 / 220 | 2 / 2 |

- Qualification checks seven services, repository policy, object absence and four owner permission sets, plus at most six Node and five builder registry exchanges. Bucket and project policy reads here still use CLI. Qualification does not mint the Build token.
- Build uses owner identity, refresh, token, account, resource, role and tag CLI reads. Direct calls before and after polling cover object absence (1), bucket policy (4), repository policy (3), project policy (5), service and explanation (2), token (1), permission checks (2), upload (1), source reads (3), submission (1) and registry (1). Add at most 168 forward polls. Each add, inverse, upload, submission and cancellation is single-attempt.
- Both workers share the persisted ledger. Up to 14 provider calls allow 12 polls, one early reconciliation and one cancellation. Later discovery permits fewer polls. Bucket uses up to four calls, repository five including possible absence rechecks and project four. This conservative sum leaves one of 28 direct calls spare. No capacity increase proposed.

| Proof scenario | CLI / HTTPS / cache | Normal / independent cleanup seconds | Final result |
| --- | --- | --- | --- |
| Ordinary success | 24 / 39 / 2 | 184 / 96 | BUILT |
| Success on forward poll 168 | 24 / 206 / 2 | 184 / 96 | BUILT |
| Still working through 180 total polls | 24 / 215 / 2 | 254 / 156 | Unconfirmed, one cancellation |
| Lost submission reply, discovered on first lookup | 24 / 48 / 2 | 264 / 156 | Unconfirmed, one cancellation |
| Lost reply, normal cleanup skipped, second independent lookup finds Build | 22 / 40 / 2 | skipped / 318 | Unconfirmed, one cancellation |
| Reply at second 1,199 then slow polling | 24 / 205 / 2 | 254 / 156 | Work stopped at second 2,700 |
| Successful terminal status, registry read refused | 24 / 39 / 2 | 184 / 96 | Unconfirmed, digest unverified |

These are simulated times. The fixture charges each cleanup call its full nominal timeout and includes explicit waits. It reopens the journal in the same process at Build second 3,060. The 318-second case allocates 44 seconds for identity, token and cache, 100 for provider reconciliation, polls, cancel and waits, 50 each for bucket and repository, and 74 for project and role checks. **42 seconds** remain before the independent deadline. Startup, source validation, disk, exit and scheduling latency are unmeasured. All seven fixtures confirmed grant absence and private purge. A lost or replaced grant can still remain active as shown by [the separate 15 cases](bucket_results.json).

## Temporary access and deadlines

Keep [T relative](README.md). Credential admission must cover past T+51. A separate renewal would replace only expired IT1-R4 for the owner to request a Build account token until T+116. Qualification at +33 must cover the new target through +115. Its cached credential evidence ends with qualification at +51. The contract's minimum receipt horizon is cleanup end (+114). Review the stronger proposed +115 horizon explicitly. Prior operations are consumed or expired.

At +57 the Build owner `debynyhan@signmons.com` needs one fresh refresh request (3,570 seconds minimum), a matching token and cache expiry strictly past +115. Closeout checks these independently without another explicit refresh. The CLI environment strips inherited PG, CLOUDSDK_, GOOGLE_ and GCLOUD_ prefixes and DATABASE_URL, pins owner, project and Python, and disables prompts, HTTP and file logging. The actual SDK closure, local configuration, account, proxy settings, current effective rights and cleanup coverage are UNKNOWN. Native authorization requires fresh source, decision, dependency and SDK pins. A signed-off cleanup assertion alone cannot prove effective rights.

The recipient is `signmons-build@signmons.iam.gserviceaccount.com` only. Verify project and account digests, role contents, service availability, effective policy visibility and the missing allow with no deny before editing. The [prior console result](PROJECT_ACCESS.md) is historical. The custom role's existence is separate from assignment.

| Target | Proposed access | Cleanup requirement |
| --- | --- | --- |
| signmons_cloudbuild | Unconditional Object Viewer | Owner needs [policy GET](https://docs.cloud.google.com/storage/docs/json_api/v1/buckets/getIamPolicy) and [PUT](https://docs.cloud.google.com/storage/docs/json_api/v1/buckets/setIamPolicy). Both permissions are queried. Request version 3, verify kind, resource, version, etag and bindings. Use the current [etag](https://docs.cloud.google.com/iam/docs/allow-policies#etag) for both writes and verify the exact inverse and restored fingerprint. |
| us-east5 / signmons repository | Unconditional Artifact Registry Writer | Require acknowledged policy fingerprint, matching current policy and verified absence. Owner needs the separate final tag read. |
| signmons project | Unconditional Logs Writer and conditioned SignmonsBuildQuotaUse with serviceusage.services.use from +57 to before +115 | One joint edit and one joint inverse, matched account, role, policy and readbacks. Condition expiry leaves a policy row. |

The three unconditional grants have no automatic expiry. Missing proof, etag drift, malformed output, timeout or ambiguous cleanup blocks acceptance. Keep a sanitized residual for separate reconciliation. Never retry the write or delete another writer's membership. Cloud source, images and logs can persist after local purge.

The sum of nominal forward call caps through submit plus the 420-second settle is 960 seconds out of 1,200 if admitted immediately. The 600-second Build token follows settling. Require both repository permissions, logging and quota before upload and verify the precise source generation under both identities before submitting. Allow 120 seconds queued and 1,200 running. Polls target eight-second intervals. A late submit leaves 1,500 seconds to work end, so 168 slow polls plus verification are not guaranteed. Respect +77 submission, +102 work, +108 normal, +114 independent and +115 purge cutoffs. The remaining five minutes do not extend authority.

## Reproduce offline

Use the focused governance root with the sibling backend pinned to 4af20dc23903a3bf9aaf93c53e5c9f4b1cf31ae4. The script uses proof ports, blocks native initialization, CLI and outgoing HTTP, and retains aggregate observations only.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B -m tabnanny request_review.py
python3 -I -B request_review.py | cmp - request_results.json
python3 -I -B bucket_review.py | cmp - bucket_results.json
cd "../../signmons-backend-r08-recovery/evidence/APP-013/p08-sa1-release-local-20261129"
python3 -B -m unittest test_release test_qualification test_integration test_lifecycle
```

Inspect qualification.tested, cases.tag_denied, cases.last_success.forwardInventory and cases.interrupted_lost_submit. See the [card](CARD.md) for verification and owners. USD 0 authorized. Release DISABLED. Automated qualification UNKNOWN. AUTH_OUTCOME_UNKNOWN. 3A open, walkthrough 4/8, R1 newly closed 0/27. No scope deviation.
