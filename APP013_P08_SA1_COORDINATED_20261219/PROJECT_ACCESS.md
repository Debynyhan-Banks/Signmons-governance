# APP-013 / 3A / P08 / SA1 · Project access after role creation

**Cannot access.** At approximately 10:07 a.m. Eastern on December 19, 2026 (15:07 UTC), Google Cloud Policy Troubleshooter showed that the Signmons Build account lacked an allow grant for the selected project permission. The time is the local observation time. The console did not display an exact evaluation timestamp.

## Approved scope and browser evidence

The owner approved one read-only Safari evaluation following the [standalone project result](VISIBILITY.md) at governance 2c80937923a7b9949956426ba46b0712199e1716 and backend 847799f6e1a5e2d60abeb1cdc91d8fcae17d0073. The active signed-in company account and Signmons project were verified before submitting. One manual resource and permission pair, one Check access click. Inspected Evaluation 1 and expanded the allow details on the same result. No refresh or retry. The one-use approval is consumed.

| Field | Observed result |
| --- | --- |
| Operator | debynyhan@signmons.com |
| Principal | signmons-build@signmons.iam.gserviceaccount.com |
| Resource | `//cloudresourcemanager.googleapis.com/projects/signmons` in the form, `.../projects/signmons` in the summary |
| Permission | `serviceusage.services.use` |
| Principal Access Boundary | Permits access. No principal access boundary policies reported |
| Deny | Permits access. No deny policies reported |
| Allow | Prohibits access. No allow grant for the permission |
| Expanded project details | Project Signmons, Not granted |
| Overall | Cannot access |

No unknown or incomplete visibility warning was visible in the reviewed result. [Google's visibility guidance](https://docs.cloud.google.com/policy-intelligence/docs/troubleshoot-access) describes unknown results when policy visibility is insufficient. This observation applies to this principal, project and permission at review time. It does not certify all organization, group or policy permissions of the operator. The standalone project has no parent to investigate. No raw bindings, unrelated principals, screenshots or credentials retained in this record. Console-internal requests and authentication were not counted.

## Decision and remaining work

The earlier [console finding](../APP013_P08_SA1_POLICY_EXPLANATION_20261219/CONSOLE_REVIEW.md) preceded [creation of the single-permission role](../APP013_P08_SA1_QUOTA_REMEDY_20261219/ROLE_CREATED.md). The new result confirms the effective permission was still missing after creation. This was not a role inventory or an independent verification of the current role definition. [An IAM role binding](https://docs.cloud.google.com/iam/docs/policies) is what grants a role to a principal. Do not create another role, seek organization privileges or use the isolated assignment plan.

Engineering can now review the existing [coordinated runner and cleanup requirements](IMPLEMENTATION.md) against this evidence. The intended remedy is temporary use of the existing quota role for the custom Build account within the joint project change, with the exact inverse and independent cleanup. Before any mutation, require current identity and role pins, policy visibility, matching policy reads, a fresh automated access explanation and reviewed cleanup coverage. Afterward require affirmative effective permission tests before upload. Loss of acknowledgement or drift may leave access needing separate reconciliation. No permission was granted in this section.

The Safari verdict does not supply the runner's timestamped numeric resource, pinned account ID, v3 response or a successful Build-principal permission test. It does not change QP3 or renew old approvals. The owner chose a [relative two-hour plan](README.md). No start is scheduled. Attendance, separate fresh one-use decisions and cost review remain outstanding. No SDK operation, IAM edit, API activation, cloud Build, deployment, customer action, payment or additional spending. Automated qualification UNKNOWN, release DISABLED, AUTH_OUTCOME_UNKNOWN. 3A remains open. Accepted walkthrough 4/8, R1 newly closed 0/27. No scope deviation.

## Review without a second request

1. In the existing Safari results tab, compare Evaluation 1 with the three target fields above. Do not refresh or submit again.
2. Compare the three policy summaries and the expanded Project Signmons row. If the tab is gone, review the recorded table alongside the linked project and role records.
3. Check the [section card](CARD.md) and the current session handoff. Application code and data contracts are unchanged. Reverting the evidence commit would withdraw the documentation only and would not restore the one-use authorization.
