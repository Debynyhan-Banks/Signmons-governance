# BR1 proposed bucket object-read correction

Status: owner approved BR1 proposal and local implementation at review aa3872b with “i approve proceed” on December 3, 2026. External execution is not approved. The prior preparation request was “proceed.” No IAM change has occurred. APP-013 / 3A / P08 / SA1 remains the section; this is a prerequisite correction, not another acceptance section.

## Evidence and intended outcome

Backend source e01ef47a39204acd8c232053b97d0a5e73fc2710; governance starting checkpoint 5eb3cc0865a910f17f9e52e7004b99d6a6acdc2a. BP2 RESULT, LOCAL_CLOSEOUT and COMPLETION dated 20261203 establish HTTP 200 on December 3 at 2:34:49 p.m. Eastern: company account lacks storage.objects.get on signmons_cloudbuild, while storage.buckets.get/getIamPolicy/setIamPolicy and storage.objects.create returned true. BP2 is consumed and its owned root was removed. Historical BQ7 cause and current underlying binding/condition/deny/ACL cause remain unproved.

Existing transport.py PERMISSIONS['bucket'] requires those five permissions. Existing build.py reads back the uploaded source to verify its hash and length. Restoring operator object-read access can unblock that prerequisite; it does not establish complete qualification, authentication, payment, deployment or customer acceptance.

## Exact proposed access delta and alternatives

Add user:debynyhan@signmons.com to the unconditional roles/storage.legacyObjectReader binding on bucket signmons_cloudbuild only. The published role contains exactly storage.objects.get. This is persistent access to all existing and future objects and object metadata in that bucket until separately revoked. It adds no listing, write or delete permission. Do not alter debynyhan@gmail.com or the separate build service account. Never infer that both human accounts need matching roles.

Alternatives considered: roles/storage.objectViewer includes listing and other read permissions; a custom get-only role adds an unnecessary role-management prerequisite; a source-prefix/object condition could narrow data scope but needs a separately reviewed change to the existing bucket-level qualification contract. None is silently substituted. Existing policy and actual role definition must be checked before any write. A matching binding with ineffective permission is a stop for investigation, not authority to broaden access.

## Proposed bounded behavior

Reuse BP2 project/account binding, explicit company token, bounded subprocess/HTTP reading, source/SDK integrity checks, fixed output categories, one-use admission and owned-root cleanup. Implement a small pure policy transformer with synthetic tests; do not modify the backend qualifier or its permission set.

Proposed ceiling: two CLI calls (pinned project describe and explicit company token), seven direct HTTPS calls (role definition; bucket metadata/ownership; version-3 bucket policy; five-permission precheck; at most one policy PUT; policy readback; five-permission postcheck). Zero SQL, direct cache queries, object downloads or additional child operators. No redirects, direct HTTP retries or automatic resubmission. SDK credential refresh/internal retries/cache handling must be audited and disclosed separately; internal count remains UNKNOWN. These are design ceilings, not execution authority; source-bound review must verify them before dispatch.

1. Revalidate pinned project and company account; require bucket ownership match and the role's exact permission set. Fail closed on resource drift or unsupported policy shapes.
2. Read complete bucket policy requesting version 3. Preserve existing bindings, members, conditions and policy version; require nonempty etag. Policy and token stay transient. Bucket policy alone does not describe inherited access.
3. If all five required permissions already pass, return ALREADY_SUFFICIENT with no write. Otherwise require only storage.objects.get missing, the exact unconditional target absent, and no ambiguous duplicate/conditional target relationship. Never remove a condition or replace a conditional binding with an unconditional one.
4. Construct exactly one member addition, or exactly one new binding if necessary. Preserve every other semantic field. Send at most one setIamPolicy PUT carrying the original etag. Conflict/precondition rejection ends the attempt without retry.
5. Read back policy and verify the intended delta; independently verify all five required permissions. Both predicates must pass to report REPAIR_VERIFIED. Propagation delay, timeout, conflicting policy or denied access is not success. A timed-out write may have committed: retain MUTATION_OUTCOME_UNKNOWN and use only the already-budgeted readback, never blindly replay.
6. Persist only fixed outcomes, counts, permission booleans, timestamps and non-sensitive integrity digests. No raw policy, object data, unrelated principals, token or provider error text in receipts. Normal and independent local purge remove only proven-owned artifacts; persistent SDK cache handling is disclosed. Hard termination may leave cleanup UNKNOWN.

No automatic rollback: the proposed grant is intended to persist. If a later removal is required, freshly read current policy, prove ownership of the exact added membership, preserve concurrent changes and obtain separate exact authority. Never restore a whole stale policy. Write uncertainty must be resolved before considering removal or another grant.

## Implementation card and finite review checklist

Proposed local files: this proposal, APP013_P08_SA1_BR1_OPERATOR_TEMPLATE_20261203.py, APP013_P08_SA1_BR1_TEST_20261203.py, APP013_P08_SA1_BR1_VALIDATION_20261203.json, and updates to the five canonical governance documents. No backend source, dependency, schema or manifest changes. Complete implementation only after the owner accepts this material prerequisite proposal. Any additional executable file/interface or higher call ceiling needs explicit disclosure before expansion.

- Implement the minimal transformer and bounded coordinator using existing BP2 seams; no generalized IAM administration subsystem.
- Synthetic positive tests: exact new binding/member addition, unchanged unrelated policy and conditions, exact account/resource/role, already-sufficient no-op, verified repair.
- Synthetic negative tests: wrong account/project/bucket/role permissions, malformed/missing etag, duplicate or conflicting target, unexpected permission gap, policy/output over bound, expired approval, absent readiness, drift, redirects and non-success responses.
- Concurrency/recovery tests: etag conflict, concurrent post-write delta, timeout before/after possible PUT, exhausted deadline, single write, interrupted process and ownership-safe purge. Assert no retries and no secret/raw-policy output. Browser tests are not applicable; browser use is excluded.
- Run the new test file using pinned Homebrew Python 3.14 with -I -B, plus applicable reused BP2 regression cases. Run governance frozen baseline, documentation consistency and its three required Node test suites; backend baseline/architecture and both whitespace checks. Do not reuse historical test counts as new proof.
- Produce a hashed review package with actual source/SDK pins, exact limits, one-use operation binding, decision lead time, deadlines and cleanup responsibilities. Local approval does not authorize provider calls.

Owner decides the persistent bucket-wide access proposal and local implementation. Implementer owns tests and complete exact review. Only after preparation is finished request fresh readiness/no-overlap and exact external permission; the December 3 availability through 2:41:26 p.m. is not reusable. A later fresh qualification requires its own scope; do not replay BQ7 or BP2.

Observable finish for local implementation: tested review package, no provider action. Observable finish for the separately authorized repair: exact policy delta plus all five permissions verified and local cleanup recorded. Release stays DISABLED; AUTH_OUTCOME_UNKNOWN; accepted 4/8; 3A OPEN; R1 newly closed 0/27. No customer capability is accepted by this proposal. Explicit scope-deviation proposal: one persistent bucket-level human read grant, pending owner decision; no baseline/count/dependency acceptance changes.

## Proposal validation

Documentation-only preparation passed the governance frozen baseline and documentation consistency checks, all 25 tests in the three required governance suites, backend governance baseline/architecture checks, and whitespace checks in both worktrees. No runtime repair tests or provider reads/writes were performed. Existing unrelated backend changes were preserved.

## References checked December 3, 2026

- https://docs.cloud.google.com/storage/docs/access-control/iam-roles — legacyObjectReader permission and broader objectViewer comparison.
- https://docs.cloud.google.com/storage/docs/json_api/v1/buckets/setIamPolicy — full-policy replacement, etag and conditions/version fields.
- https://docs.cloud.google.com/storage/docs/access-control/using-iam-permissions — read-modify-write preserving the etag.
- https://docs.cloud.google.com/iam/docs/allow-policies — optimistic concurrency; our bounded proposal deliberately stops rather than following general retry guidance.
- https://docs.cloud.google.com/storage/docs/access-control/iam — bucket policy inspection omits inherited project policy.

AGENTS.md: “Planning/implementation approval does not imply external action approval.” This proposal is not approval of a live IAM operation.

## Approved local implementation admission

Owner decision recorded before coding: “i approve proceed” answers the BR1 aa3872b local implementation request. Implementer will use the existing BP2 source/SDK closure and bounded transport. Proposed relative limits: launch before S+60, all request dispatch before S+300, all requests finish by S+330, independent local purge after worker exit and S+330, cleanup by S+420 and purge by S+480. The owned root prevents concurrent/repeated entry until admission has ended; cleanup cannot enable a retry. Exact external decision and fresh readiness remain absent. No additional executable files or higher call ceilings are authorized.

## Completed local implementation and exact external review

Owner-approved local implementation is complete. The template, test file and validation package are the three new implementation artifacts named in the approved card. Backend e01ef47 is unchanged. All 39 Python tests pass (37 BR1 and two reused process/HTTP deadline tests), including actual source-bound admission with inert provider adapters, one-write checks, timeout reconciliation, full entry and independent purge. Current and committed 31 source pins plus 882 SDK pins pass. The full-entry fixture caught the default local JSON parser size limit; the fix explicitly uses the existing 1 MiB package bound. Provider bodies and combined CLI output remain limited to 65,536 bytes. Initial inert adapter fixture wiring was also corrected. No actual private configuration, token/cache or provider access occurred.

The retained diagnostic now identifies fixed stage/reason/outcome labels so a refusal can be distinguished without retaining a raw policy. Tests prohibit network, private credential paths and real SDK subprocesses. Policy conditions and all other members remain preserved; any conflicting target condition stops before a write. An already-effective permission stops with no mutation. A successful PUT alone is insufficient: exact semantic policy readback and all five permissions must pass. A write timeout can be reconciled only by the budgeted readback; write acknowledgment remains UNKNOWN in that case even if the target state is verified.

Scope SHA256: b8b3334e197651e8a1b0a0d9c0a2539fb8358e8b1aa5cfb96c796268f9c9dfd4. The complete source/SDK pins, exact vectors, limits, fixed categories and limitations are in APP013_P08_SA1_BR1_VALIDATION_20261203.json. This package has no active external decision or schedule.

Exact external action proposed: as debynyhan@signmons.com, at most two CLI invocations and seven direct HTTPS requests, including at most one etag-protected bucket IAM PUT adding only user:debynyhan@signmons.com to roles/storage.legacyObjectReader on signmons_cloudbuild. The grant is persistent and covers all existing/future objects in that bucket. Other human/service accounts, bindings and conditions are preserved. Preflight reads include role definition, project and bucket ownership/configuration, version-3 bucket policy and the exact effective permissions; postchecks read the policy and exact permissions. No object download, SQL, direct cache query, forced sign-in, browser, upload/build/deploy, application authentication, payment or messages.

SDK refresh, SDK internal authentication/API retries, configuration checks and persistent cache maintenance are included as reviewed for BP2's identical CLI commands, with 882 pinned files. SDK internal request count is UNKNOWN. Direct HTTPS has no redirects or retries. Each process/request is bounded to 30 seconds and 65,536 output/body bytes. $0 additional spending allowance is not a hard billing cap; existing liabilities remain. No automatic rollback or expanded grant.

After exact owner approval and fresh no-overlap/readiness confirmation, bind S once within ten minutes of approval. Launch and both CLI dispatches before S+60; all HTTPS dispatch before S+300 and requests finish by S+330; independently purge only after observed worker exit and S+330, with cleanup by S+420 and purge before S+480. Owner must remain reachable through S+480. No old attendance or approval is reused. A failed/consumed attempt cannot be restarted. Missing results, uncertain ownership, source drift during cleanup or hard termination may leave cleanup UNKNOWN; independent descendant absence is NOT_MEASURED. The intended grant and SDK cache persist after local purge.

Dispatch admission requires a committed exact decision with owner, scope/package hashes, operation UUID, approval/start/latest-start/readiness timestamps and external/no-overlap booleans. As in BP2, an auditable bound copy of the reviewed operator template changes only its two approval commit/hash literals. That non-secret operation record is retained in governance; temporary owned execution artifacts are purged. It introduces no new implementation behavior. Normal run uses the bound template's main(); a separate local invocation after confirmed worker exit calls preflight(closeout=True) then purge(scope, decision, worker_exited=True). No cleanup provider calls occur. Independent cleanup refuses unexpected files, wrong ownership, binding mismatches and held locks.

This is the final decision boundary for the proposed live repair. AGENTS.md requires separate external authority: “Planning/implementation approval does not imply external action approval.” Owner approval of local implementation is recorded; no live IAM authority is inferred. Fresh qualification follows only after verified repair and its own reviewed approval. Release DISABLED; AUTH_OUTCOME_UNKNOWN; accepted 4/8; 3A OPEN; R1 newly closed 0/27. No deviation from the approved BR1 implementation scope.
