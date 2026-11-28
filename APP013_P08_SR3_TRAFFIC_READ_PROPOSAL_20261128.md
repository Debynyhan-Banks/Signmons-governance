# SR3 — corrected, fresh service traffic read review

**Prepared; not approved.** APP-013 / 3A / P08. Source remains `4412f8025de1e105b205ad9de23eb826ef6ab532`. No backend change or live retry has been made.

SR2 consumed three calls: account/configuration passed, then the temporary invocation returned PROJECT_MISMATCH before the service read. The invocation incorrectly hashed raw UTF-8 project-number text; existing source uses canonical JSON via model.digest. This is an implementer error and a deviation from the reviewed source contract, not evidence of actual project drift. Original raw data was discarded, so the individual project predicates cannot be reconstructed. Original receipts remain immutable. All three child PIDs/groups and the executor are independently absent, the hash-matched invocation was removed, configuration was unchanged, and cleanup completed within the original four-minute deadline. No mutations, direct HTTPS, SQL, direct cache reads, authentication or payment occurred.

This proposes the same four calls as SR2, under a **fresh operation ID and exact approval**. The service/tag state is still UNKNOWN. Reuse the original SR2 review's 3A acceptance trace, source/SDK/environment pins, commands, safe projections, one-use reservations, timing, cleanup and exclusions. The new exact scope is APP013_P08_SR3_TRAFFIC_READ_SCOPE_20261128.json; a fresh exclusive `/private/tmp/p08-sr3-<operationId>` root replaces the consumed SR2 root.

The sole invocation correction is to call the existing source validator directly:

```python
q.validate_recovery_project(
    types.SimpleNamespace(e={"projectNumberSha256": scope["pins"]["projectNumberSha256"]}),
    value,
)
```

It enforces the exact project shape, identity, ACTIVE lifecycle, numeric-string format and canonical fingerprint. No predicate is weakened, rewritten or rebaselined. The actual validator passed one fictional positive and five negatives (raw-byte hash mismatch, wrong project, inactive lifecycle, numeric type, extra field), recorded in APP013_P08_SR3_VALIDATOR_REVIEW_20261128.json. No runtime-source edits or provider calls were needed for that review. The earlier SR2 six transport/config/traffic tests and 51 SDK/source/configuration preflight checks are reused, not claimed as rerun. Final source/configuration/descriptor guards must run again before a fresh invocation.

Maximum four CLI calls once: owner, configuration, project, service. Require the existing single company account and all prerequisite checks before the service read. Use existing-owner SDK refresh/internal authentication retries/cache maintenance only; internal authentication request count is UNKNOWN. No direct token/cache read or export, sign-in, password prompt, SQL, direct HTTPS, mutation, payment or caller retry. Additional allowance USD0 is not a hard billing cap. Owner confirms no overlap and reachability; no Terminal attendance is needed.

Bind S immediately before the first call, within ten minutes of fresh approval. Reads end at S+180 seconds and local cleanup/raw disposal at S+240. Existing per-call maximum30seconds and65,536-byte output bound remain. Reserve each source descriptor once; stop on the first refusal; do not retry the original or new operation. Always close the existing NativeIO transport and independently verify executor/owned-child absence and safe receipt inventory. Temporary invocation code is only a direct call of existing interfaces; no reusable runner or backend subsystem is added.

Before launch, inspect the **actual temporary invocation's project-validation line** against the code above, hash it and bind it in the entry receipt. This explicitly closes the preparation gap: SR2 tested command transport and source pins, but did not validate its later handwritten project-response predicate. Exact approval/source comparison and independent cleanup remain operator controls, not a new automated gate.

Observable finish: current traffic/tag classification or a named safe refusal, with independent local closure. Even a clean traffic observation does not establish R69's historical outcome, other resource containment, application authentication, payment readiness or owner acceptance. Normal-payment timing still requires separate readiness review. Implementer owns the invocation defect, its corrected review and final evidence; owner retains fresh external authority and acceptance.

**Decision requested:** approve SR3's four read-only CLI calls once, existing SDK exception, USD0 additional allowance and independent cleanup; confirm no overlap and reachability through its four-minute closeout. This new approval is necessary because SR2 was one-use and explicitly prohibited retries. No approval is inferred from the previous attempt.

Accepted1A/1B/2A/2B remain4/8;3A OPEN;R1newlyclosed0/27. **Disclosed execution deviation: SR2's invocation used the wrong fingerprint serialization; it stopped and closed. SR3 is a proposed return to the existing source validator, not a runtime scope expansion.**
