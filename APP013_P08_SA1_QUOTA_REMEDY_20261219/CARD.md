# APP-013 / 3A / P08 / SA1 · Single-permission correction review

December 19, 2026. Owner replied “I approve” to local preparation and testing of the single-permission correction only. Governance d7c40db69dc351fc5e9cede463b3052a97103a11, focused backend f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed. No scope deviation.

## Criterion and gap

Preserve the admitted 2B job, approved payment policy, one authentic matching Sandbox event, persisted unlocked gate, replay protection and owner acceptance. The diagnostic Build is blocked before authentication and payment proof. [Console evidence](../APP013_P08_SA1_POLICY_EXPLANATION_20261219/CONSOLE_REVIEW.md) reports no allow for the custom Build account's project quota permission. The project grant in SA1 transport.py is Logs Writer. The project check in build.py also requires serviceusage.services.use. QP3 omitted the field. Do not rerun it or reinterpret its receipt.

## Finite local checklist

1. Review documented roles, compare the existing project check and prepare a project-only role definition plus an expiring binding for one service account. Separate missing role, exact role and conflict. Refuse broadening or editing an existing role.
2. Implement an offline rehearsal in remedy.py. Reuse the pinned policy explanation, SA1 contract, typed policy parser and historical identity fingerprints. Synthetic observations only. Preserve unrelated grants, conditions and audit settings with version 3 policy semantics and fresh etags. Test exact readback and conditional removal against the owned change. Never restore an old policy over a concurrent change.
3. In test_remedy.py exercise success, wrong target, expiry, missing coverage, role drift, policy drift, concurrency, interrupted writes, failed readback, cleanup and duplicate use. Record only fixed categories, counts and source hashes in results.json. Add README.md with review steps, options, risks, rollback and decision. Update the five governance entry points. No runtime, schema, UI or release changes.

Run python3 -I -B test_remedy.py and compare results, Python compile and tabnanny, previous policy and QP3 synthetic checks, both AGENTS.md baseline, consistency, safeguards, architecture and whitespace checks. No application lint/build, database or browser QA applies to an isolated Python review. Do not revisit the live console. Engineering owns offline validation. The owner controls any future live review, role creation, binding, removal, verification or spending. No provider client, credential use, command generation, IAM changes, Build, customer data or secrets. Revert these governance files to withdraw the local proposal. Finish at a reproducible review, zero live authority, release DISABLED.

## December 19 · Separate read-only Safari follow-up

At d4ce190 the owner approved Safari inspection of Signmons project custom roles and IAM assignments. [Observed definitions and assignments](SAFARI_INVENTORY.md) and the five execution references record the result. No reusable quota role was visible. Keep the existing acceptance criterion and the synthetic evidence unchanged. This closes the inspection only. No role creation, assignment or subsequent live check authorized. Documentation and offline regression checks apply. No scope deviation.

## December 19 · Separate creation decision

After 6091a92, the owner approved exactly one persistent, unassigned Signmons Build Quota Use role following preflight. [Creation and readback](ROLE_CREATED.md) record that result. The earlier local and inventory scopes remain historical. Documentation and offline regression checks apply. The creation authorization is consumed. No assignment, repeat operation or change to the customer criterion. No scope deviation.
