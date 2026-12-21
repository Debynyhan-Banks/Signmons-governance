# APP-013 / 3A / P08 / SA1 · Coordinated Build review

**December 21, 2026 · Prepared locally. Live execution stays on hold.** The owner reviewed the [preflight correction](PREFLIGHT_REVIEW.md) and continued to the [local package](PACKAGE_CARD.md). [Review the proposed inputs and limits](build_package.json) and [inspect the synthetic results](package_results.json). Nothing is scheduled. No live target, decision, spending permission or usable credential was created.

## What has to change before the next session

The [last verified renewal](../APP013_P08_SA1_IT1_R9_COMPLETION_20261221.md) installed an IT1-R9 condition expiring December 21 at 9:41:57 a.m. Eastern. The [last reservation](TR76_PLAN.json) ends at 9:45:57 a.m. Eastern. The [archived renewal operator](../APP013_P08_SA1_IT1_R9_OPERATOR_TEMPLATE_20261220.py.txt) expects IT1-R6. Its policy transformation rejected a simulated R9 row after expiry with R9_POLICY_TARGET. Five of 31 pinned source files changed. The [previous Build](../APP013_P08_SA1_BQ22_BUILD_HELD_UNEXECUTED_20261221.md) was retired without dispatch. None of these stages can be reused.

**Next bounded decision** is whether to prepare and test the next credential and renewal plan together locally before requesting attendance. Engineering would bind the new source and the exact previous R9 condition for the same owner and Build account, after expiry, with the existing single permission, no role change and no other policy changes. The policy may have changed or the expired condition may be absent. Stop on any mismatch. This review neither updates the renewal operator nor creates an approval. No live IAM read or write.

## What this package covers

The [planner](build_package.py) verifies the last sealed session, credential and cleanup records, renewal result and cleanup, qualification, retired target, identity pins and current backend. It regenerates both command inventories and checks the installed SDK files without launching the SDK. The package records requirements. Policy visibility, cleanup review, current credentials, fresh qualification, exact target, image inputs, generation, cost decision and owner authority remain pending.

The [test](test_build_package.py) collects a new simulated qualification. It binds its target, inventory, resource digest and horizon to a synthetic Build, reconstructs the 416-file application archive in memory and derives the request with generation unresolved. It uses the same resolved inputs for the simulated upload, one submission and final source and registry verification. The native decision checks run separately on in-memory copies with the pinned project and billing hashes and mock receipt reads. No provider transport is constructed. The execution tests use fixture project and account IDs, disposable roots and clocks. Their hashes cannot be used for live approval.

| Simulated case | Outcome |
| --- | --- |
| Success | One submission, verified source and registry, independent verification of grant absence. 24 CLI calls, 43 direct HTTPS requests and two cache reads simulated. |
| Short credential coverage, unclear policy or incomplete owner rights | Each stopped before any grant, Build token, upload or submission. |
| Only serviceusage.services.use missing from Build project permissions | Repository access passed. Project access failed before upload. All owned grants verified absent. |
| Primary interrupted after grant changes | Independent worker removed the verified changes. No submission. Outcome stayed unconfirmed. |
| Incomplete qualification or stale BQ22 receipt | No usable qualification. Altering the old execution label also failed. |
| Timing, replay and concurrency | 40 negative checks passed. Simultaneous requests yielded one reservation and one admission. All six Build scenarios rejected replay and passed local purge. |

## Terms for a future review

All times are relative to an unassigned start T, two minutes after a future credential decision is recorded. A future session needs 122 uninterrupted minutes from recording. No prior availability carries forward. A separate decision is needed for each live stage.

| Relative time | Required evidence |
| --- | --- |
| Before T + 33 minutes | New credential proof through minute 51, verified purge, separately approved renewal, verified policy, permissions and cleanup. |
| T + 33 to 51 | Fresh read-only qualification for a new target. Limits of 20 CLI calls, 40 HTTPS requests, one cache read and zero SQL. Require complete exit and purge. |
| After qualification cleanup | Separately authorized policy verification for the exact principal and permission. Engineering checks visibility of allow, deny and principal access boundaries, missing allow with no conflict, independent cleanup rights, cost acceptance and continued attendance. Require a new source-bound Build decision. |
| T + 57 | Original entry minute only. A decision recorded 120 seconds before start allows the full minute if otherwise fresh. At 61 seconds before start one second remains. At 60 seconds before start entry is closed. Approval age must stay within 600 seconds. The proof cannot extend a live operator. |
| Before minutes 77, 102, 108, 114 and 115 | Submit, finish forward work, exit primary, finish independent closeout, then purge respectively. Preserve strictly more than 1,000 seconds to submission at entry. The proposed grant would expire at minute 116. Attendance through minute 120. |

The corrected decision requires **REQUIRE_VERIFICATION_BEFORE_GRANTS** and separately supported cleanup authority. One owner refresh may request 3,570 seconds of validity. The runner compares actual token and cache coverage strictly beyond purge, checks 21 permissions on four resources and persists proof in the locked attempt before any grant intent. No earlier credential or policy observation substitutes for these checks.

The proposed service account is signmons-build@signmons.iam.gserviceaccount.com. Four memberships across three policy writes would cover Storage Object Viewer across signmons_cloudbuild, Artifact Registry Writer on us-east5/signmons, Logs Writer and conditional SignmonsBuildQuotaUse on the project. Three memberships have no automatic expiry. Preserve unrelated bindings and require ownership and matching readback before removal. After propagation, verify effective permissions under the Build identity before create-only upload. Use an owned generation and one submission. Never retry uncertain writes. Unknown ownership or residual access requires separate reconciliation.

Shared Build limits stay at 40 CLI calls, 220 HTTPS requests, two cache reads and zero SQL, including a cleanup reserve of 12 CLI, 28 HTTPS and one cache read. Internal SDK retries, authentication and cache updates may occur in a future live session. The USD 1 proposal cannot cap an invoice. Retained source, images, logs, scanning, storage and transfer can create continuing costs. **USD 0 authorized.** Actual policy, visibility, credentials, SDK behavior, retention, access, costs and cleanup are unknown.

## Reproduce offline

Use the paired focused worktrees on codex/p06-r08-recovery-20260918 with backend [3acf9ae](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/commit/3acf9aeded35a8bf49d26bb547a38c2114140e69) and the reviewed SDK files. From the governance root run

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B build_package.py | cmp - build_package.json
python3 -I -B test_build_package.py | cmp - package_results.json
python3 -I -B preflight_review.py | cmp - preflight_results.json
```

All three comparisons should exit successfully without differences. Inspect the pending fields, timing boundaries and cleanup outcomes. No cloud service, database or customer workflow was exercised. Release DISABLED. AUTH_OUTCOME_UNKNOWN. Walkthrough 4/8 accepted. 3A OPEN. R1 newly closed 0/27. No scope deviation.
