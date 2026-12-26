# APP-013 / 3A / P08 / SA1 · Advance review and timed rehearsal

**December 26, 2026 · Hold before scheduling.** The prepared materials are reusable for review. All five decisions remain empty. No cost, credential, policy, Build, deployment or other external action is authorized. The last second of the proposed entry window fails under the slowest tested polling case.

## What to decide before attendance

**Resolve the forward deadline first.** The current Build starts at second 3,420 relative to credential start. Work must finish strictly before second 6,120. The last whole second of the original entry minute is 3,479. Only 2,640 whole seconds of work fit from there. The simulated full call budgets require 2,680 seconds. This leaves a **40-second deficit** before local overhead. At second 3,420 the same nominal path leaves only 19 additional whole seconds. Earlier paperwork cannot move the Build anchor.

Engineering should review a bounded way to recover more than 40 seconds on the forward path while preserving the full entry minute, provenance verification, independent cleanup, credential coverage and all decision requirements. Rehearse again at the last permitted entry. No window, polling limit, transport, access control or charge allowance changed here. The earlier minute-55 recording estimate used 1,640 seconds of observation and cannot establish a safe start for this case. [Previous timing analysis](TIMING_MARGINS.md).

The [static packet](advance_review.json) pins governance `22f3bf5de35324d73e66e15a91ea9940ebdd7f2e` and backend `a7e49284f603c2feddf81751df8c18d01ec43735` on `codex/app013-stripe-recovery-20261225`. It records the exact application source `572bb3b`, 417 files, 616,203 bytes, 13 projected changes, four renewal source replacements and two Build dependency replacements. The source archive is distinct from an upload or an image. The source proposal remains detached. The Build service account in the request is a fixed review term. Session identity, operations, target, live inputs, fresh evidence and all decisions remain unbound.

## Five separate review forms

Use the named entries in [forms](advance_review.json) to assemble each review. Never edit this record to authorize work. A future operator needs new reviewed bindings and fresh committed decisions. For each decision verify scope, owner, evidence, start and end, operation identity, independent cleanup time, and continued availability without overlap. Stop on ambiguity. An earlier result never authorizes the next step.

| Form | Prepared scope | Evidence required before considering the step |
| --- | --- | --- |
| Credential | One owner SDK command, one conditional cache read, output discarded. Authentication retries, refresh and cache changes are possible. | New revision and operation, correct owner account, no prior reservation conflict and 122 minutes of exclusive availability from recording. Start two minutes after recording. Require coverage through minute 51, exit and local purge before minute 4. |
| Renewal | Only the expired R10 condition for access-token permission on the Signmons Build service account. Two owner CLI calls, nine direct HTTPS calls, one conditional write, no role write or service account token issuance. | Verified credential result and purge, exact predecessor and policy delta. Preserve unrelated bindings. Allow 420 seconds for settlement, verify effective access and purge. An uncertain write may persist. No automatic rollback or retry. Proposed expiry at minute 116. |
| Qualification | One read-only inventory of project, billing status, services, storage, policies and registry metadata. Up to 20 CLI, 40 direct HTTPS, one cache read, zero SQL. | Verified renewal and purge, fresh scoped target, credential horizon and exact matching inventory. Record by second 1,860. Keep the 360-second minimum gap on each side and verify independent purge. |
| Policy | Separate read-only review of the proposed Build principal and serviceusage.services.use on Signmons. | Fresh qualification and purge. Verify complete visibility of allow, deny and principal boundaries. Require missing allow with no conflict and independent evidence for owner cleanup rights. Historical policy observations cannot establish current state. |
| Build | One coordinated attempt, one owner refresh, temporary access, create-only upload, one owned generation and one submission. Proposed USD 1 allowance. **USD 0 approved.** | Current qualification, policy evidence, target, resolved images, template, cost and retention review, remaining time and cleanup authority. Recheck the full window before requesting a decision. Never start from the fixture. |

### Risk and cleanup checklist

- Before any grant, verify matching owner token and cache coverage strictly beyond purge and all 21 effective permissions across four resources. Persist the preflight proof in the locked attempt. Recheck identity, grant absence, etags and policy state. Stop on drift.
- The proposed four memberships require three policy writes. Storage Object Viewer covers the whole source bucket. Artifact Registry Writer covers the repository. Logs Writer and conditional SignmonsBuildQuotaUse apply on the project. Only the quota membership expires automatically. Verify effective Build permissions after propagation and before upload.
- Preserve 40 CLI, 220 direct HTTPS, two cache checks and zero SQL in total, including 12 CLI, 28 HTTPS and one cache check reserved for cleanup. SDK internal requests are not measured. Keep the 120-second queue lifetime, 1,200-second Build timeout and 164 forward polls. No duplicate submission. Require verified source and registry digest.
- Reconcile only a uniquely owned submission. Cancel only a verified owned active Build if required. Remove only verified owned changes and read back absence. Independent closeout checks credentials again without another refresh. Uncertain ownership, changed policy or residuals require separate reconciliation. Local purge does not remove retained cloud objects, images or logs. Storage, scanning, logging and transfers may incur continuing costs. The proposed allowance cannot cap an invoice.
- Preserve the original exclusive submission, forward, normal cleanup, independent cleanup and purge deadlines at minutes 77, 102, 108, 114 and 115. The static entry limits describe the reviewed ceilings only. No attendance has been reserved.

## Timed results

The [driver](advance_review.py) verifies both source reviews, 20 runtime and 1,330 SDK files by content, historical margins and empty forms. The [isolated worker](handoff_worker.py) uses the projected qualification collector, Build logic, timing and receipt checks with synthetic identities, fixture ports, simulated decisions and disposable journals. Its audit hook blocks network, SQL connections and subprocesses. The worker does not invoke the SDK. Credential, renewal and separate policy review are represented by forms and fixture prerequisites. They were not performed.

Three sequential passes each exercised six independent cases. Monotonic local durations include Python, local validation and disk work. [Raw samples in nanoseconds](handoff_samples.json).

| Local operation | Observed range |
| --- | ---: |
| Verify static inputs and packet | 291–492 ms |
| Validate, write, fsync and read back all five blank forms | 0.62–0.97 ms |
| Prepare the private mirror and source archive | 497–611 ms |
| Bind one synthetic qualification and render the upload and request | 120–159 ms |
| Complete pass including all six cases and disposal | 1.99–2.35 s |

| Synthetic case | Expected and observed outcome |
| --- | --- |
| First poll and final poll with immediate fixture responses | One submission each, source and registry verified, independent closeout successful |
| Missing owner permissions | Stopped before any grant or submission |
| Interrupted after simulated grants | Independent closeout removed the owned changes, no submission |
| Full call budgets, first second | Verified after 164 forward polls |
| Full call budgets, last second | Stopped during final verification. Build unconfirmed. Cleanup and local purge verified. |

The stress cases advance a virtual clock by each call's nominal limit, including the 420-second settlement. The exercised route budgets 1,000 seconds through submission. At ten seconds per poll, 164 sequential polls consume 1,640 seconds, which already exceeds the 1,336-second poll spacing horizon. Source and registry verification add 30 and 10 seconds. Do not add the spacing horizon twice. The exercised successful cleanup paths budget 184 and 96 seconds. Other failure branches may differ. A real request could fail earlier. This calculation measures no provider latency and guarantees no worst case.

The samples exclude owner review, actual delivery and publication, remote calls and actual resource cleanup. They cannot populate the 25 required live timing fields, establish savings against the earlier 1,238-second handoff or prove authentication. Historical approvals remain retired. The protected read requires its own later window after separately authorized Build and deployment receipts.

## Reproduce without dispatch

From the focused governance checkout run the following on the designated Mac.

```sh
cd APP013_P08_SA1_COORDINATED_20261219
/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -B advance_review.py --check
/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -B test_advance_review.py
/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -B auth_diagnostic.py --check
```

Expect a repeat of the six local outcomes, ten passing tests and HOLD. Use `--packet` to print the unbound packet or `--rehearse` for three new local passes to stdout. The checker validates the saved samples and repeats the outcomes without requiring identical stopwatch readings. The original stored values remain unchanged.

Three read-only agents reviewed stage limits, risks and measurement boundaries. The lead prepared the packet, ran the proof and verified 58 Python checks, 28 backend proof and deadline checks, six mirrored native checks and 29 governance tests. Architecture, frozen baseline, paired consistency and whitespace passed. No application, UI or schema change. Application lint, build and browser or database QA were outside this governance-only change.

Debynyhan retains connected decisions and acceptance. AUTH_OUTCOME_UNKNOWN. Release disabled. Walkthrough 4/8 accepted. Section 3A remains open pending the admitted job read and separate signed Sandbox proof on the same job. No scope deviation.
