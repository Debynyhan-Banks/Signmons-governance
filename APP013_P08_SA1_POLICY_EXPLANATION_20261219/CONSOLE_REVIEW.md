# APP-013 / 3A / P08 / SA1 · Signmons quota permission in Safari

**Cannot access.** Google Policy Troubleshooter reported that no IAM allow policy granted the requested permission. This identifies a missing grant for the custom Build identity at review time. The project Owner's own access does not answer this question.

## Review evidence

December 19, 2026, approximately 08:42 Eastern (13:42 UTC), local observation time. The console did not display a precise evaluation timestamp. The owner asked for inspection in Safari and replied “proceed” to the proposed single read-only check. Source checkpoint a75d4110819cff66e15d25c7f862354f8be8386d, focused backend f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed.

| Field | Observed in the console |
| --- | --- |
| Signed-in operator | debynyhan@signmons.com |
| Principal checked | signmons-build@signmons.iam.gserviceaccount.com |
| Single project resource | `//cloudresourcemanager.googleapis.com/projects/signmons` in the form, `.../projects/signmons` in the result |
| Permission | `serviceusage.services.use` |
| Principal Access Boundary | Permits access. No principal access boundary policies reported |
| Deny | Permits access. No deny policies reported |
| Allow | Prohibits access. No allow policy grants this permission |
| Outcome | Cannot access |

One **Check access** submission with one pair. No retry or refresh. Console-internal traffic and authentication activity were not measured. No visible partial-result warning. The selector showed “No organization”. Organization-wide reviewer privileges and policy visibility remain unverified. No raw policy, screenshot, credentials, numeric identifiers or unrelated principals retained here.

## Meaning for 3A

[Google's quota project guide](https://docs.cloud.google.com/docs/quotas/set-quota-project) requires this permission to use the project for quota. The present policy result explains a blocker before the diagnostic Build. It cannot establish the reason for the earlier [QP3 empty response](../APP013_P08_SA1_QP3_COMPLETION_20261219.md). QP3 remains consumed with OMITTED_FIELD. IT1-R4 and BQ19 have expired.

This is a separate console observation. The [offline model](README.md) requires numeric project and account identity pins, verified visibility, a timed response and specific v3 fields. Those checks were not performed. No V3_NO_ALLOW receipt was issued. The UI reported boundary information independently of the model. No credential, release, authentication, payment or owner acceptance gate passed as a result.

## Review and decision

1. In the existing Safari result compare Evaluation 1 to the principal, project and permission above. Read Access state and the allow policy summary. No new submission is needed.
2. Compare the missing allow with the decision table in [the local review](README.md). Keep the automated qualification UNKNOWN and release DISABLED.
3. The next owner decision is whether to prepare a local least-privilege proposal for only this account, project and permission. [Google lists the permission as supported in custom roles](https://docs.cloud.google.com/iam/docs/custom-roles-permissions-support). Review existing roles first, exact identity pins, duration, rollback and a separate effective-access check. Any IAM write or fresh check requires its own approval. Do not grant broad roles or repeat QP3.

No CLI authentication, impersonation, provider configuration, API enablement, Build, upload, SQL, payment, customer data or deployment. No new spending authorized. Documentation only. A governance revert withdraws the note without changing cloud state. APP-013 / 3A remains OPEN, AUTH_OUTCOME_UNKNOWN, accepted walkthrough 4/8, R1 newly closed 0/27. No scope deviation.
