# Signmons project custom roles and IAM assignments

**APP-013 / 3A / P08 / SA1 · December 19, 2026 · Read-only review complete**

None of the four visible custom roles includes `serviceusage.services.use`. The earlier [missing allow](../APP013_P08_SA1_POLICY_EXPLANATION_20261219/CONSOLE_REVIEW.md) remains unresolved. There is no visible single-permission role to reuse.

## Scope and observations

The owner approved inspection of Signmons custom roles and IAM assignments in Safari following [the local proposal](README.md) at governance d4ce190357e712a5d489546a6532ac6b77d9923c, focused backend f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed. Observed approximately 08:53–08:56 Eastern, local time. All findings below are from project signmons under debynyhan@signmons.com. The selector showed No organization. No account switch, new sign-in or repeat Troubleshooter query.

| Project custom role ID | Status | Entire permission list shown |
| --- | --- | --- |
| SignmonsBuildAccessToken | Enabled | iam.serviceAccounts.getAccessToken |
| signmonsP08FirebaseUserLookup | Enabled | firebaseauth.users.get |
| signmonsP08ServiceAccountSignBlob | Enabled | iam.serviceAccounts.signBlob |
| stagingPhoneTokenSigner | Disabled | iam.serviceAccounts.signBlob |

**Project IAM.** In View by principals, six rows were visible initially. Including Google-provided grants showed 1–22 of 22. No row matched `signmons-build@signmons.iam.gserviceaccount.com`. Legacy Cloud Build and the Cloud Build service agent are different identities. Service Usage Consumer appeared for another principal. No visible project assignment used any of the four custom role titles or the proposed quota role. Restored the original display switch.

**Resource assignments.** Under Asset Inventory → IAM Policy, the unfiltered Signmons table displayed 1–24 of 24. All rows were inspected. The custom Build account appeared once in the Resource column with Signmons Build Access Token. It never appeared in the Principal column. This [distinction between a service account as a resource and as a principal](https://docs.cloud.google.com/iam/docs/service-account-overview) matters. The row does not grant quota use to Build or prove current impersonation access. No indexed row referenced the proposed role by ID or title. No export was used.

**Coverage.** No deleted role was shown. The console cannot establish whether an unseen ID remains reserved during [permanent deletion](https://docs.cloud.google.com/iam/docs/creating-custom-roles). The current review found no prior reference outside the proposal in the tracked governance tree or focused backend APP-013 evidence at the source commits. [Indexed allow policies](https://docs.cloud.google.com/asset-inventory/docs/search-allow-policies) and the project list do not establish exhaustive coverage, group membership, organization visibility, numeric identity fingerprints or fresh etags. Do not set the offline model's visibility, absence or reservation inputs from these observations alone.

## Review and next decision

1. In Safari, compare the open Signmons Asset Inventory IAM Policy table with the Resource and Principal observations above. For the definitions, choose IAM & Admin → Roles → Custom and inspect each title without editing. Compare the role table with [the proposed permission](README.md).
2. Leave the existing four roles intact. The candidate for separate owner approval is one persistent, **unbound** project custom role, `projects/signmons/roles/SignmonsBuildQuotaUse`, title Signmons Build Quota Use, stage GA, only `serviceusage.services.use`. Creation alone gives the Build account no assignment. No member or access window is proposed in this step.
3. Before any write, reconcile the proposal's project and account fingerprints, caller visibility, complete current inventory, role ID availability, stale bindings and fresh policy evidence. Stop on conflict or uncertainty. If a later authorized creation is performed, check the exact definition and unchanged policy independently. Do not retry an uncertain write, change the ID, grant access or remove another role. A time-limited assignment, cleanup and effective verification require separate review.

This review consumed only the owner's read-only Safari authorization. No provider configuration, service activation, IAM writes, CLI credentials, impersonation, Build, deploy, SQL, payment, new spending authority or customer data. Browser-internal requests and session activity were not measured. No raw policies, exports, screenshots, unique numeric IDs or unrelated principal lists retained. Withdraw this record by reverting its governance change.

The [card](CARD.md) still governs the same customer criterion. QP3 is consumed, automated qualification UNKNOWN, release DISABLED, AUTH_OUTCOME_UNKNOWN, 3A OPEN. Accepted walkthrough 4/8 (50%), R1 newly closed 0/27. No scope deviation.
