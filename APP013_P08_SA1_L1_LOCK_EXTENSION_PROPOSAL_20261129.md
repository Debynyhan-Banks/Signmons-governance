# SA1-L1: three-file local source-lock extension

APP-013/3A/P08. **Proposal only, not applied.** Backend 920c391b1ca255ca44090ba46a7cb25ed17adc98. SA1 owner approval covered 25 named files; those files are now committed. Implementation and local tests do not imply acceptance or external authority.

## Demonstrated gap and decision

The SA1 card missed a transitive source-lock dependency. Native fixture admission calls entry.py -> adapter.load_sources -> coordinator.sources -> restore.check_sources. The last function checks the active backend against auth/reuse/backend-lock.json in the restoration source bundle. SA1 changed the guard; the approved local build changed its compiled file. Both differ from that lock. It is a related SA1 validation blocker, not an unrelated baseline failure. Existing equality checks correctly refuse BACKEND_SOURCE_DRIFT. 28 native Node cases fail and Python bound/entry modules stop before collection. 104 application/config tests, 111 other Node cases, lint, local build and25governance safeguards pass. No full local completion is claimed.

Recommend extending SA1's finite local scope by exactly three current dependency files below. Update the two guard pins and add six pins for the new helper and changed configuration, including their compiled forms. Refresh two enclosing lock/manifest hashes. This strengthens coverage of the changed runtime dependency; no equality check, native behavior, timeout, retry, proof, SDK or provider setting changes. Original executable source, other historical bundle copies, prior approval/closeout receipts, candidate/image/resource pins stay unchanged. Git retains the previous locks. Old receipts remain consumed.

Alternatives: retain the implemented checkpoint with native validation blocked; roll back the approved SA1 application change and lose its diagnostics; weaken/bypass source admission (rejected). This proposal does not pretend that the deployed old image contains SA1. Build/deploy/provenance/current qualification remain separate later decisions.

## Complete local section card

Existing criterion is unchanged3A: authentic matching Sandbox event on the admitted job and durable payment gate; authentication is its prerequisite. SA1 adds diagnostic visibility to that existing prerequisite only. Accepted4/8;3A OPEN;R1newlyclosed0/27. This is an explicit proposed scope extension, not a new customer section or accepted capability.

Source: 920c391b1ca255ca44090ba46a7cb25ed17adc98; approved implementation evidence APP013_P08_SA1_LOCAL_RESULT_20261129.json. Reuse the existing restore.check_sources, authority.verify_sources, coordinator verifySources, Node client/bound/transports and Python bound/entry suites, source hashes, local build and governance checks. The exact diff is APP013_P08_SA1_L1_PROPOSED_LOCK_DIFF_20261129.patch (SHA256 e046c79bb2c66cb0a069f2fdc6d3eff75348ae3a1ef8b2482b287d043ce360c7); before/after pins and source/compiled entries are in APP013_P08_SA1_L1_READINESS_20261129.json.

Only these paths may change:
- `evidence/APP-013/p08-restoration-local-20261028/source/auth/reuse/backend-lock.json`: replace the two guard hashes; add src/dist pins for auth-diagnostic, app.config and env.validation (six entries). Preserve every existing key and all unrelated values.
- `evidence/APP-013/p08-restoration-local-20261028/source/auth/source-lock.json`: replace only reuse/backend-lock.json hash.
- `evidence/APP-013/p08-restoration-local-20261028/source/source-manifest.json`: replace only auth/reuse/backend-lock.json and auth/source-lock.json hashes. Preserve original status, decision metadata and all other values; this new decision supersedes hash binding only.

The computed proposal passes an in-memory check of all referenced files in both enclosing manifests and all backend entries. The actual source guards have **not** been run against proposed changes, because no patch is applied. This is readiness evidence, not a test substitute. Any further out-of-scope dependency remains a stop; do not blanket-refresh hashes or change historical copies/results.

Finite tasks after owner decision: verify this source/diff and local build artifact hashes; apply exactly the proposed three-file patch; run actual current source guards; rerun existing Node client/bound/transports and pinned Python3.14 -I -B bound/entry suites with their existing import paths; confirm normal/independent closeout, failure/no-retry/privacy/source-tamper tests; run baseline/consistency/25safeguards, backend wrapper/architecture/whitespace; commit only these files; verify committed source guards and unchanged R72/RL1/RL2/RL3; record real results and update handoff. No test/assertion weakening. Application tests104 and local build need repetition only if application or compiled output changes. No browser or SQL test applies to this hash-only correction.

Boundaries: local source/compiled artifact hashes and synthetic fixtures only. Existing test temporary files clean up through their own fixture teardown. No credentials/private data, native provider calls, real SQL, Firebase client construction, image submission, deployment, IAM, payments, customer messages or attendance. No dependency installation/network fallback. Exact resource pins remain old and not SA1-ready. No approval receipt/window is revived.

Implementer owns patch/proof/cleanup and truthful completion; owner approves the three-file scope extension and any later external work/acceptance. Observable finish is actual source admission plus all required blocked local regressions passing, with immutable source/receipt checks. Rollback restores these three files from 920c391b1ca255ca44090ba46a7cb25ed17adc98 and restores the explicit source-lock stop; it does not authorize restoring old operation authority. Remaining unknowns include further suite failures, future new-image/deployment feasibility, live diagnostic delivery and historical R72 cause.

Owner decision requested: **approve SA1-L1 exact three-file local source-lock extension and inert regression rerun**, or retain the current blocked checkpoint. No external action or additional live window is included.
