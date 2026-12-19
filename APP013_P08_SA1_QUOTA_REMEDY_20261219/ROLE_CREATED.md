# Signmons Build Quota Use · Created and unassigned

**APP-013 / 3A / P08 / SA1 · December 19, 2026 · One persistent custom role created. No assignment made.**

The owner replied “yes i approve” to creating the reviewed single-permission role without assigning it, conditional on the prerequisite review at [6091a92](SAFARI_INVENTORY.md). Governance source 6091a92a87dfbb0de31fa960db156479ac8719e1 and focused backend f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed. Observations in the existing company Safari session between approximately 08:57 and 09:05 Eastern, local time. No precise provider write timestamp captured.

## Preflight

- Confirmed debynyhan@signmons.com on Signmons with a visible project Owner (Legacy) row. Settings showed project ID signmons. The displayed project number and enabled signmons-build@signmons.iam.gserviceaccount.com unique ID both matched the saved SHA-256 fingerprints of canonical JSON strings from [the reviewed sources](remedy.py). No numeric IDs retained here.
- Compared the custom-role table with the [prior inspection](SAFARI_INVENTORY.md). The same three enabled and one disabled roles were present. No visible candidate, deleted row or single-permission equivalent. The 22 project principals including Google-provided grants and 24 indexed resource IAM rows matched the earlier review. No reference to the proposed ID or title. Earlier [access observation](../APP013_P08_SA1_POLICY_EXPLANATION_20261219/CONSOLE_REVIEW.md) still applies as historical evidence. No repeat quota probe.
- Checked project Admin Activity history from November 1, 2026 UTC through the review, covering the [documented deletion interval](https://docs.cloud.google.com/iam/docs/creating-custom-roles). The combined console filter was truncated and rejected. Discarded its result. Separate completed [IAM audit](https://docs.cloud.google.com/iam/docs/audit-logging) searches showed zero DeleteRole results and one CreateRole result, the known SignmonsBuildAccessToken. The form displayed no ID conflict. Those observations supported proceeding. The successful creation confirmed ID availability.
- Verified project and caller again in the draft. Selected the single supported permission, General Availability and the exact reviewed title and ID. Retained the console's default creation-date description.

## Result and review

One Create click. Google displayed “Role created”. The Custom list then showed five roles, with only this enabled row added. Opened its details and reloaded the detail page independently. Both reads agreed.

| Field | Verified result |
| --- | --- |
| Resource | `projects/signmons/roles/SignmonsBuildQuotaUse` |
| Title | Signmons Build Quota Use |
| Stage | General Availability |
| Permission count | 1 |
| Entire permission list | `serviceusage.services.use` |

1. In Signmons → IAM & Admin → Roles → Custom, open Signmons Build Quota Use. Compare the ID, stage and sole permission above. **Do not recreate it.**
2. In IAM → View by principals, compare direct assignments. Six default rows and all 22 including Google-provided grants matched before and after. No direct custom Build recipient or new role entry. Restored the original display switch.
3. In Asset Inventory → IAM Policy, all 24 indexed rows matched before and after. No assignment of the new role was visible. Table comparisons used in-memory normalized visible cells. No raw policies, logs, screenshots or unrelated principal lists were saved.

These are console observations. They cannot establish full policy etag equality, real-time index completeness, group membership or effective permission. No automated receipt was issued. No CLI credential operation, service-account impersonation, permission grant, Build, API activation, deployment, SQL, customer data, payment or billing action. No additional spending authorized. Browser-internal requests were not counted.

## Stop and next decision

This approval is consumed. The role definition persists. Reverting these documents will not remove it. Do not retry, delete, edit or bind it under this approval. The account still needs an effective quota grant. The [local model and review](README.md) remain unchanged. The owner can next consider a specific time-limited assignment to only the verified custom Build account on signmons, with UTC bounds, fresh checks, independent verification and exact cleanup. No window selected. Keep the upload and Build hold, including the previously documented upload-order risk. QP3 remains consumed, automated qualification UNKNOWN, release DISABLED, AUTH_OUTCOME_UNKNOWN, 3A OPEN. Accepted walkthrough 4/8 (50%), R1 newly closed 0/27. No scope deviation.
