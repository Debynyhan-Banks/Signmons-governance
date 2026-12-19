# QP3 one-use permission check and independent cleanup

APP-013 / 3A / P08 / SA1 — December 19 QP3 consumed once at 7:33 a.m. Eastern under 7b500cf and 16c86c8. HTTP 200 with an empty object. serviceusage.services.use remains UNKNOWN / OMITTED_FIELD. Independent local purge verified at 7:37:06. HOLD before grants, upload and Build. No retry, IAM change, Build or added spending. Do not use the 7:41 Build candidate. BQ19 expires 8:39 and IT1-R4 expires 8:40. Next decision for Debynyhan Banks is whether to review existing access evidence and least-privilege options locally. No live action authorized. See APP013_P08_SA1_QP3_COMPLETION_20261219.md. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted 4/8, 3A OPEN, R1 newly closed 0/27. No scope deviation.

## What happened

Debynyhan Banks approved the [December 19 scope](APP013_P08_SA1_QP3_SCOPE_20261219.json) once at 7:33 a.m. Eastern under [review 7b500cf](APP013_P08_SA1_QP3_REVIEW_20261219.md). Approval was observed at 7:30:44 and the [decision](APP013_P08_SA1_QP3_DECISION_20261219.json) recorded at 7:31:10 in `16c86c8`. The previously confirmed 6:40–8:40 availability without another operator covered cleanup. The operator used its own company authentication. The earlier TR67 horizon was not used as QP3 proof.

| Eastern | Verified evidence |
| --- | --- |
| 7:33:00 | One reviewed worker began. The reviewed code was bound only to the committed decision and its file hash. |
| 7:33:02 | Worker exited with code zero and its temporary binding was removed. The [result](APP013_P08_SA1_QP3_RESULT_20261219.json) shows five reservations, three HTTP 200 responses, on-time completion and unchanged configuration. |
| 7:37:06 | The [independent verifier](APP013_P08_SA1_QP3_LOCAL_CLOSEOUT_20261219.json) confirmed worker exit, verified the lock, ownership, inventory, decision and result, removed the owned files and confirmed root absence. The verifier binding was removed. |

The two CLI calls verified the active project and obtained the company token. Three direct HTTPS requests verified the Build account identity, obtained a token requested for 120 seconds with project-read-only scope and tested only `serviceusage.services.use` on `signmons` as `signmons-build@signmons.iam.gserviceaccount.com`. The token passed the lifetime checks. No operation retry, direct cache query, IAM policy change, SQL, upload, Build, deployment, payment, customer action or added spending. No raw response or credential was retained in the evidence. Internal SDK request count and cache maintenance are unknown. The SDK cache was preserved. Independent process-group absence was not measured. Local removal does not establish provider revocation.

## Interpretation and stop

The [classifier](APP013_P08_SA1_QP3_OPERATOR_TEMPLATE_20261219.py.txt) emits OMITTED_FIELD only for a parsed empty object. The final request reached the service, but the permission was never affirmatively returned. The [API response](https://docs.cloud.google.com/resource-manager/reference/rest/Shared.Types/TestIamPermissionsResponse) lists the allowed subset. [ProtoJSON](https://protobuf.dev/programming-guides/json/) allows an empty repeated field to be omitted. This observation is consistent with no permission returned. Preserve the reviewed UNKNOWN classification. It does not establish which policy caused this result. The earlier QP2 response cannot be reconstructed.

Do not start the 7:41 Build. The quota prerequisite lacks positive proof and the credential handoff remains unproven. BQ19 covers only its original target and IT1-R4 concerns token issuance. Neither grants Build authority. Retain all post-grant checks. Do not shift windows, grant roles or repeat this operation. The proposed next local review would compare the existing evidence with the exact permission needed and identify the narrowest options and remaining uncertainty before any new owner decision. Any later live check or change needs separate approval and current prerequisites. Authentication, the same-job Sandbox payment, matching signed event and durable gate remain open.

## Review offline

1. Compare the scope, decision and result for operation `500d2a6f-ac66-4f85-8c50-30ab330fdc46` and canonical scope SHA-256 `db0d50b4a3c7e676d331f270f4ea43dc24a72503ccc1b13f102fc30781f211e9`. Verify the five reservations, HTTP statuses, reason and outcome against the [omitted fixture](APP013_P08_SA1_QP3_VALIDATION_20261219.json).
2. Match the closeout to the same decision and verify exit, both temporary binding removals, root absence, no retry and completion after 7:37:05 and before 7:38.
3. From focused governance, reproduce only the synthetic evidence with the command below. All 47 cases reproduced. The six committed references and 31 source and 882 SDK pins matched. All 96 adjacent backend tests passed. No runtime, UI or database change required application lint, build, browser or database QA.

```sh
set -eo pipefail
python3 -I -B APP013_P08_SA1_QP3_VALIDATION_20261219.py.txt | cmp - APP013_P08_SA1_QP3_VALIDATION_20261219.json
```
