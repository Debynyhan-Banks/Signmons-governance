# APP-013 / 3A / P08 / SA1 · IT1-R10 closeout · December 21, 2026

All times are Eastern. Debynyhan Banks approved the exact reviewed renewal once with no overlap. Engineering first observed the message at 9:59:31 a.m., after [TR77 cleanup](APP013_P08_TR77_LOCAL_CLOSEOUT_20261221.json) at 9:57:54. The [decision](APP013_P08_SA1_IT1_R10_DECISION_20261221.json) was recorded at 10:00:28 in fb059dc7e204c8c61503009c0ff36785bb253521. The [plan](APP013_P08_SA1_IT1_R10_PLAN_20261221.json) at 4c624284c3b86b631c66b019ce0b53c67e4a4fc6 and [package](APP013_P08_SA1_IT1_R10_EXECUTION_PACKAGE_20261221.json) at 5a06cfc7047d1c1cb09077e5defe1268b2b98727 matched backend 3acf9aeded35a8bf49d26bb547a38c2114140e69. The first local receipt check printed the verified prerequisite and then encountered a shell terminator error. The isolated local check passed on repeat before recording. No live step was repeated.

## Outcome

Entered once at 10:02:28 for operation 25538e4f-b83e-5962-840b-182db5e99a93, inside the frozen interval ending at 10:03:28. Google acknowledged one conditional policy replacement for debynyhan@signmons.com on signmons-build@signmons.iam.gserviceaccount.com. The operator replaced the expired IT1-R9 binding with IT1-R10-25538e4f-b83e-5962-840b-182db5e99a93. The new condition expires at **11:52:54 a.m. Eastern**. The policy row can persist beyond expiry. The existing SignmonsBuildAccessToken role was unchanged.

The initial permission check lacked iam.serviceAccounts.getAccessToken. Both pre-write policy reads matched. After the 420-second propagation wait, Google returned the expected policy and role. The final test at 10:09:33 verified get, actAs and getAccessToken on the service account. **REPAIR_VERIFIED.** Two owner CLI reservations, nine direct HTTPS requests with HTTP 200, one policy write, zero role writes, zero direct cache reads and zero SQL. Internal SDK request count is unknown. These results describe the owner's access. Effective Build principal permissions remain unknown.

The worker exited normally and the temporary script was removed. At 10:09:43 the independent verifier confirmed private workspace removal and preserved the SDK cache. The configuration was unchanged. No provider cleanup or retry. Independent process group absence was not measured. Local cleanup leaves the approved conditional access in place.

## Review without execution

1. Compare the [sealed session](APP013_P08_SA1_COORDINATED_20261219/TR77_PLAN.json) and [reviewed limits](APP013_P08_SA1_COORDINATED_20261219/TR77_REVIEW.md) with the decision and plan. The credential evidence is scoped to the qualification deadline. It gives no evidence of credential coverage for Build.
2. Match the operation ID, scope and decision digests against the [result](APP013_P08_SA1_IT1_R10_RESULT_20261221.json) and [independent closeout](APP013_P08_SA1_IT1_R10_LOCAL_CLOSEOUT_20261221.json). Inspect the request ledger, write status, role and policy readback, effective permissions and cleanup flags. Do not replay this operation.
3. Engineering rechecked 31 backend files and 882 SDK pins, the credential evidence, prior reviewed bindings, current branch tips, runtime, timing and authority. The governance baseline, consistency, 25 safeguards, architecture, links and whitespace checks cover this evidence-only change. The [preparation card](APP013_P08_SA1_COORDINATED_20261219/TR77_CARD.md) records the separate synthetic tests, lint and offline application build. No runtime, schema or UI changes. Database and browser checks are inapplicable.

## Remaining decision

Hold for an owner decision on local preparation and synthetic testing of the next read-only qualification, BQ23. The sealed TR77 timeline proposes 10:29:54 a.m. through cleanup before 10:47:54 a.m., with attendance through 11:56:54 a.m. Engineering must bind qualification to the fresh target, current sources and verified R10 evidence. A live qualification requires a separate timely decision and continued absence of overlap. BQ22 stays retired. No subsequent stage starts automatically.

No service account tokens minted by this operation, no automatic rollback, qualification, Build, SQL, deployment, billing, payment or customer action. No new spending authorized. Release DISABLED. AUTH_OUTCOME_UNKNOWN. Walkthrough 4/8 accepted, 3A OPEN, R1 newly closed 0/27. Overall completion and ETA unverified. No scope deviation.
