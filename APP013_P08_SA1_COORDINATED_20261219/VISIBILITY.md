# APP-013 / 3A / P08 / SA1 · Project visibility

## Completed lookup · December 19, 2026

**STANDALONE at 10:04 a.m. Eastern.** The complete unfiltered project response passed the Signmons identity, active state and project number fingerprint checks. There was no parent key. Under [Google's project association check](https://docs.cloud.google.com/resource-manager/docs/handle-special-cases?hl=en), this resolves the earlier selector ambiguity. There is no parent folder or organization to investigate for this project at the time of the read.

[Decision](PARENT_DECISION.json) committed as e6a72d7148bcd7a0aed4bc094dd039e26b8abf15 against the [review at 445823f](https://github.com/Debynyhan-Banks/Signmons-governance/blob/445823f573340c49cf1e53a764de243d1c3f734c/APP013_P08_SA1_COORDINATED_20261219/VISIBILITY.md) and backend 847799f6e1a5e2d60abeb1cdc91d8fcae17d0073. The owner's approval covered this lookup with attendance and no overlap. The one-use decision is consumed.

| [Sanitized result](PARENT_RESULT.json) | Observation |
| --- | --- |
| Window in UTC | Confirmation 15:03:03, admission before 15:05:03, closeout before 15:08:03 |
| Dispatch and exit | One invocation at 15:04:00. Successful exit and final checks at 15:04:01 |
| Source and configuration | Local SA1 validation and 882 SDK file hashes matched. Existing configuration snapshot and override guards passed. The checked files were unchanged at closeout |
| Retention | Private processing in memory. No raw document, numeric project or parent identifiers, CLI errors or credentials retained in evidence. No operation scratch directory. The process released its local decision lock on exit |

The CLI could maintain its authentication cache and retry internally. Those actions were not measured. There was no second invocation, direct token or cache read, IAM query or change, Troubleshooter submission, Build, deploy or spending action.

**Remaining evidence.** A standalone project does not establish the Build identity's effective access. The [earlier console observation](../APP013_P08_SA1_POLICY_EXPLANATION_20261219/CONSOLE_REVIEW.md) reported no allow before [role creation](../APP013_P08_SA1_QUOTA_REMEDY_20261219/ROLE_CREATED.md). The role was last seen unassigned. This lookup did not recheck either fact. Engineering should evaluate current project allow, deny and applicable principal boundary results for the single custom Build identity and serviceusage.services.use. A separately approved read-only [Policy Troubleshooter](https://docs.cloud.google.com/policy-intelligence/docs/troubleshoot-access) check should stop on missing visibility, conflicting results, unknowns or any request to enable services. No further action is authorized. The coordinated runner's complete-visibility requirement stays in force.

**Review without replay.** Compare the decision's operation ID, source pair and limits to the result's operation ID, decision commit, times and two closeout flags. Confirm count one and status STANDALONE. The sanitized record supports checking the recorded outcome and scope. The private response cannot be reconstructed from it. The proposed procedure below is retained as history only.

## Original pre-dispatch review

**Project parent UNKNOWN.** The prior [console review](../APP013_P08_SA1_POLICY_EXPLANATION_20261219/CONSOLE_REVIEW.md) reported a missing allow for the Build account's quota permission. The [inventory](../APP013_P08_SA1_QUOTA_REMEDY_20261219/SAFARI_INVENTORY.md) also showed “No organization”. Google documents [two possible explanations](https://docs.cloud.google.com/resource-manager/docs/organization-resource-management) for this display. A project can have no parent or its parent can be hidden from the viewer. Repeating the selector check cannot resolve this.

## Evidence checked

The [BQ19 plan](../APP013_P08_SA1_BQ19_FINAL_PLAN_20261219.json), [QP3 scope](../APP013_P08_SA1_QP3_SCOPE_20261219.json) and [current SA1 project descriptor](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/847799f6e1a5e2d60abeb1cdc91d8fcae17d0073/evidence/APP-013/p08-sa1-release-local-20261129/transport.py#L89) selected only projectId, projectNumber and lifecycleState. The absence of parent from that projection is inconclusive. The parent fields in R70 and R72 refer to processes. No saved authoritative project ancestry result was found in the two focused repositories. The [November account review](../APP013_P08_ACCOUNT_RECONCILIATION_20261130.json) established project Owner then. [Policy Troubleshooter visibility](https://docs.cloud.google.com/policy-intelligence/docs/troubleshoot-access) depends on access to applicable policies and roles. Do not assert complete visibility in the [coordinated runner](IMPLEMENTATION.md).

## One proposed qualification read

Google's [project association procedure](https://docs.cloud.google.com/resource-manager/docs/handle-special-cases?hl=en) uses projects describe. Request one unfiltered JSON document so a field projection cannot silently discard parent. No live command has run. This review is limited to the following argv.

```text
/opt/homebrew/bin/gcloud projects describe signmons --account=debynyhan@signmons.com --project=signmons --format=json --quiet --verbosity=none
```

- Require explicit one-use approval and availability with no overlapping operator. Engineering chose an immediate five-minute window relative to fresh confirmation. Reserve the attempt once before dispatch, admit within the first two minutes, bound the command to 30 seconds and finish exit and configuration checks by minute five. Do not wait for a scheduled time, shift a missed window or retry. Use a new operation ID and committed decision bound to this review, source pair and exact scope.
- Recheck focused heads and the [card](CARD.md). Revalidate the [earlier SDK file list](../APP013_P08_SA1_IT1_R4_0644_EXECUTION_PACKAGE_20261219.json) solely as a file inventory. Its file SHA-256 is `710f593bd087bee94e8b8ae77b783e1ab7fbc9aa27725c13e5185b4a0bea2778`. All 882 files matched at review. SDK 583.0.0 surface/projects/describe.py calls projects_api.Get using projects_util default v1. The v1 Project schema contains parent as ResourceId. API enablement prompt defaults to false. Never confirm enablement.
- Use the exact allowlisted environment from QP3 scope, including its pinned Python, company home, fixed path and locale, disabled prompts, usage reporting, file and HTTP logging and bytecode. Use the existing access_check.config_snapshot before and after, restore.local_environment_gate and transport.owned_process with null input, 65,536-byte combined output ceiling and an absolute monotonic deadline. Require the active company account, project signmons, standard universe and no overrides or proxies. Local environment and SDK verification do not grant authority. Reject drift or competing work.
- The CLI can authenticate, refresh, retry internally and maintain its cache. No direct token or cache read, separate HTTP request, service account impersonation, IAM lookup or change, Policy Troubleshooter submission, service activation, billing action, upload, Build, SQL or spending. USD 0. Retain only the reviewed operation reference, source, times, count, status and exit/configuration confirmation. Process the response privately in memory. Never print or retain the raw document, labels, numeric identifiers or stderr. Do not modify or purge any SDK-managed state.
- Require a successful timely exit and complete strict JSON object, projectId signmons, lifecycleState ACTIVE and the canonical string projectNumber matching transport.PROJECT_PIN. Treat a missing or invalid required field, explicit null parent, incomplete parent, unexpected shape, refused call, interruption, deadline or unverified exit/configuration as UNKNOWN. No inference from error text.

| Validated result | What follows |
| --- | --- |
| No parent key in the complete unfiltered v1 project | Standalone project. Evaluate applicable project policies and principal boundaries without presuming an organization reviewer is needed. |
| Parent with type organization or folder and valid numeric string id | Hierarchy exists. Establish reviewer visibility at the applicable levels. Do not discover further resources or request roles in this read. |
| UNKNOWN | Stop and review the sanitized reason. No second call. |

None of these outcomes alone grants visibility, proves effective quota access or authorizes a write. No date for the two-hour session. No previous renewal, qualification or approval is reused. Release DISABLED, automated access UNKNOWN, AUTH_OUTCOME_UNKNOWN. Accepted walkthrough 4/8, R1 newly closed 0/27. No scope deviation.

## Review offline

Compare the three project selections linked above with the unfiltered format, then review the decision table and [readiness record](CARD.md). From focused governance run the following local checks. No provider interaction is required.

```sh
set -eo pipefail
export SIGNMONS_BACKEND_REPO="$(cd ../signmons-backend-r08-recovery && pwd)"
node scripts/frozen-baseline-check.mjs
node scripts/docs-consistency-check.mjs
node --test scripts/frozen-baseline-check.test.mjs scripts/execution-placement.test.mjs scripts/intelligence-alignment-check.test.mjs
git diff --check
```

These checks passed alongside the backend governance wrapper, architecture, source and whitespace checks. No runtime or browser QA for documentation only.
