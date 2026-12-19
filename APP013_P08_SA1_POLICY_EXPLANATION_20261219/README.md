# One policy explanation for the Signmons Build account

**APP-013 / 3A / P08 / SA1 · Local review complete · No live authority**

The next useful evidence is one explanation of the Build account's project quota permission. A repeat of the empty [QP3 result](../APP013_P08_SA1_QP3_RESULT_20261219.json) cannot distinguish a missing allow from an explicit deny. Keep the Build on hold. **Use an existing authorized reviewer if available.** This avoids requesting temporary impersonation of the Build account just to ask about policy.

## Review request for an existing administrator

This draft has not been sent. Any new live check requires its own approval.

> Please check whether an existing Policy Troubleshooter v3 explanation is available for the following Signmons access question. The subject is signmons-build@signmons.iam.gserviceaccount.com, the resource is project signmons identified by its verified project number, and the permission is serviceusage.services.use. Please confirm the subject and project still match the recorded unique ID and project number fingerprints and whether you have visibility into the applicable policies. If the service is disabled or visibility is incomplete, report that and stop. Do not enable services, change access or grant roles.
>
> Return only the reviewed subject, project reference, permission, UTC evaluation time, overall result, allow result, deny result, whether the permission is deniable and any visibility limitation. State whether principal access boundaries remain unexamined. Omit credentials, raw policies, membership lists, logs, unique IDs and unrelated resources.

An administrator summary is evidence for review. It does not automatically satisfy a new qualification or permit Build. No administrator has been contacted. If no suitable existing evidence is available, the owner must decide on a separately reviewed, attended read. No operator, scheduled window or approval is embedded here.

## What each result would mean

| Matched evidence | Local label | Next action |
| --- | --- | --- |
| Overall can access, granted, no deny | V3_ALLOW | Reconcile the exact principal, quota header, project and evaluation time with QP3. Check for unexamined boundaries before inferring usable access |
| Overall cannot access, not granted, no deny | V3_NO_ALLOW | Review whether the required project permission is missing. Any remedy needs a separate least-privilege decision |
| Overall cannot access, explicit deny | V3_DENY | Have the policy owner identify the restriction. Adding an allow alone cannot resolve a deny |
| Incomplete caller visibility or caller mismatch | ADMIN_REVIEW | Stop before dispatch. Use an already authorized reviewer |
| Missing, inconsistent, conditional, malformed, oversized or failed result | UNKNOWN | Stop and preserve the uncertainty. No automatic retry |

The [v3 contract](https://docs.cloud.google.com/policy-intelligence/docs/reference/policytroubleshooter/rest/v3/iam/troubleshoot) explains allow and deny outcomes. [Google's troubleshooting guidance](https://docs.cloud.google.com/policy-intelligence/docs/troubleshoot-access) distinguishes v3 from v3beta for principal access boundaries. This review stays on v3. A principal access boundary remains unevaluated. The [deny permission reference](https://docs.cloud.google.com/iam/docs/deny-permissions-support) lists serviceusage.googleapis.com/services.use. The model therefore requires affirmative permissionDeniable and consistent aggregate states. It never consumes raw bindings or infers a missing policy from an omitted list.

## Evidence and constraints

The [card](CARD.md) records the exact local scope. [October Stage A](../APP013_P08_STAGE_A_RESULT_20261028.md) retained an enabled service then. Its four other tuples and service enable path are excluded. [BQ19](../APP013_P08_SA1_BQ19_QUALIFICATION_RECEIPT_20261219.json) identified the project at 07:12:12 Eastern on December 19. Its owner checks left the Build principal pending. [QP3](../APP013_P08_SA1_QP3_COMPLETION_20261219.md) observed an empty HTTP 200 response at 07:33. The [independent cleanup](../APP013_P08_SA1_QP3_LOCAL_CLOSEOUT_20261219.json) confirmed worker exit and root removal at 07:37:06. Neither the prior token grant nor a prior approval or window is reused.

[policy.py](policy.py) verifies file digests for the QP3 scope, result and cleanup, their shared operation and scope hash, and the referenced BQ19 receipt. It uses the pinned backend SA1 strict JSON parser, canonical string hashing and Stage A request serializer. The reviewed SA1 transport explicitly supplies the quota project and tests serviceusage.services.use. The real number and unique ID are not stored here. Compare SHA-256 of each canonical JSON string against the [reviewed pins](results.json). The rehearsal substitutes synthetic IDs and proves they fail the real pins.

## Proposed request inventory for engineering review

No live client exists in this package. The synthetic fixture models the company caller debynyhan@signmons.com, separate from the service account under review. Caller authorization, organization-level allow and deny visibility, relevant group/domain or principal-set visibility, access to project, service and account metadata, service availability and current credentials are **UNKNOWN**. The fixture accepts visibility as an independent input. It cannot verify it. Require a qualified reviewer before an investigation. No IAM changes to obtain this visibility.

| Order | Modeled request | Required observation |
| --- | --- | --- |
| 1 | [Project GET](https://docs.cloud.google.com/resource-manager/reference/rest/v1/projects/get) for signmons | ACTIVE, exact project ID, numeric string and matching fingerprint |
| 2 | [Service account GET](https://docs.cloud.google.com/iam/docs/reference/rest/v1/projects.serviceAccounts/get) under signmons | Exact email, project and resource, matching unique ID fingerprint and enabled state. Absent disabled accepted as in QP3, null refused |
| 3 | [Service Usage GET](https://docs.cloud.google.com/service-usage/docs/reference/rest/v1/services/get) under the verified number | Exact policytroubleshooter.googleapis.com service name and ENABLED |
| 4 | One POST to the read-only v3 iam:troubleshoot method | One tuple only. Require an exact returned principal, numeric project resource, permission and evaluation time. No impersonation or token mint for the subject |

The request uses the full project resource `//cloudresourcemanager.googleapis.com/projects/<verified number>` and conditionContext.request.receiveTime in UTC seconds. Use the [fields parameter](https://docs.cloud.google.com/apis/docs/system-parameters) shown in the descriptors to minimize responses. The method's OAuth cloud-platform scope can permit broader access. A future operator must restrict destinations and actions explicitly, use the Signmons quota project, and verify the mask and tuple echo. Project-ID normalization, altered timestamp, ignored mask or unexpected policy content cannot qualify as a matching explanation.

The local model exercises four bounded descriptors at most, eight seconds each, no redirect, one in-memory attempt, HTTP 200, strict UTF-8 JSON objects up to 65,536 bytes, bounded depth and duplicate-key refusal. A failed or interrupted attempt cannot continue or repeat on that instance. These fixtures have no native dispatch, disk lock, real clock enforcement or crash recovery. A future automated read needs separately bound credentials, source, caller, current evidence, attendance without overlap, approval, SDK and request ceilings, deadlines, durable one-use reservation, worker exit, safe projection and independent cleanup. No SQL, payments, API activation, IAM mutations, customer data, deployment, Build, or spending. Confirm any provider and logging costs first. Authorized additional spend is USD 0.

## Reproduce offline

From the focused governance root with the adjacent focused backend at f4df7fc, run the following commands. They need no cloud sign-in.

```sh
set -eo pipefail
cd APP013_P08_SA1_POLICY_EXPLANATION_20261219
python3 -I -B test_policy.py | cmp - results.json
python3 -I -B -m tabnanny policy.py test_policy.py
cd ..
python3 -I -B APP013_P08_SA1_QP3_VALIDATION_20261219.py.txt | cmp - APP013_P08_SA1_QP3_VALIDATION_20261219.json
```

At 13:22:59 UTC on December 19, all 66 synthetic cases passed and the saved JSON reproduced byte for byte. Three allow, two deny, one missing allow, three administrator review and 57 unknown outcomes were expected. The tests cover simultaneous attempts, interruption, timeout, clock rollback, mask violations and source identity drift. QP3 offline fixtures also matched. No application runtime or UI changed.

**Handoff** — Engineering completed the local checklist. Owner review of the existing-administrator route remains. Effective permission UNKNOWN, release DISABLED, AUTH_OUTCOME_UNKNOWN, 3A OPEN, 4/8 walkthrough milestones accepted, R1 newly closed 0/27. No scope deviation.
