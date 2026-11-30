# SI2 local diagnostic correction proposal

Status: proposed, not implemented; owner decision pending. Section APP-013 / 3A / P08. Backend source a46a25f9cb98051fc13bd4890886f747a00c4b11; governance inspection 9ad08cb. SI1 is consumed. This proposal addresses the demonstrated missing service-agent error observation, not a new customer acceptance section. It advances the existing qualification prerequisite for the connected workflow; it does not establish authentication, payment or release readiness.

## Demonstrated gap and alternatives

SI1 completion c9dc68f and ERROR_INTERFACE_REVIEW show that the process runner discards stderr, normal SDK errors are suppressed by --verbosity=none, and the existing billing/SQL classifiers are restricted to other vectors. Repeating SI1 would preserve that blind spot. Changing the shared backend transport would affect unrelated paths and source manifests. Broad provider logs, account listings, IAM repair and direct HTTP alternatives widen the observation unnecessarily. Proposed alternative: one operation-specific governance diagnostic operator, based on SI1's existing authority, configuration, project derivation, lock, deadline and cleanup seams, with a narrowly bounded process/error observation for its second command only. No backend source or manifest changes.

## Exact local implementation scope

Approval would permit these eight new governance artifacts, all prefixed APP013_P08_SA1_SI2_ and dated 20261130:

- OPERATOR_TEMPLATE_20261130.py.txt: unbound operator with non-executable pending authority placeholders; never a live approval.
- CLOSEOUT_20261130.py.txt: SI1 exact-owned-root cleanup adapted only for new identifiers and finite result schema.
- VALIDATION_20261130.py.txt: inert process/SDK/full-entry fixtures and negative tests.
- VALIDATION_20261130.json: finite local results, failure disclosures, command list and explicit zero external calls.
- SCOPE_20261130.json: exact source/SDK hashes, vectors, allowed result categories and proposed finite limits; no bound time or approval.
- READINESS_20261130.json: prerequisite-to-source/evidence/owner matrix, unresolved facts, no external readiness claim.
- SDK_PROJECTION_20261130.json: synthetic installed-SDK formatting observations and hashes only.
- LOCAL_COMPLETION_20261130.md: actual local completion or limitation and next boundary.

The five existing current pointers may be updated, and a separate exact owner decision recorded. Preserve this proposal, SI1 artifacts, historical receipts and unrelated backend files. Temporary fixtures under /private/tmp may be created and removed by exact ownership. Do not expand this list, backend dependencies or classifier grammar without a recorded decision. No generic reusable diagnostics framework.

## Proposed observation behavior

Reuse SI1's first project-describe vector unchanged, successful project/ACTIVE/numeric/canonical-number-hash checks, clean explicit SDK environment, configuration snapshots, source pin verification, one-attempt lock, strict parser and finite-result persistence. The service-account vector is unchanged except --verbosity=error instead of --verbosity=none; only the exact derived Cloud Build service-agent may reach the new path. Validate its complete vector against the hash-checked project number at that boundary. All unrelated vectors fail before spawning.

Reuse the structure of existing owned_process in the operation-specific template, preserving its 30-second total deadline with up to two seconds reserved for closeout and 65,536-byte combined stdout/stderr ceiling. No generic callback or arbitrary-command API. Capture stderr transiently only for this exact second command. Separate nonzero process exit, timeout, output overflow and cleanup failure; never export raw stderr, stdout, account identifiers, exit prose or numeric exit status. Success uses the existing strict email/disabled projection. Cleanup uncertainty overrides successful classification. Retain process-group ownership constraints; do not claim independent descendant absence unless measured.

For nonzero exit only, accept strict UTF-8 and a single whole SDK error record beginning exactly `ERROR: (gcloud.iam.service-accounts.describe) `. Permit only these suffix forms (one optional terminal LF or CRLF; no embedded newline, additional ERROR record or control characters):

1. `HTTPError NNN` optionally followed by `: ` and uninterpreted printable text, where NNN is exactly 401, 403, 404, 408, 429, 500, 503 or 504. Retain only SDK_HTTP_401, SDK_HTTP_403, SDK_HTTP_404, SDK_HTTP_408, SDK_HTTP_429, SDK_HTTP_500, SDK_HTTP_503 or SDK_HTTP_504.
2. `PERMISSION_DENIED: ` followed by nonempty uninterpreted printable text. Retain only SDK_PERMISSION_DENIED_TEXT.

Everything else is SDK_ERROR_UNKNOWN. Numeric categories describe an observed SDK label, not independently verified provider status. HTTP403 and PERMISSION_DENIED do not distinguish absent from inaccessible. HTTP404 does not authorize creating an account. No message-body inference, resource-name matching, account export, dynamic categories, broad regex search or classifier widening. If installed-SDK synthetic fixtures do not produce a supported category, report that limitation and do not propose live execution merely to obtain another UNKNOWN.

## Data, identity and retention boundaries

No real SDK CLI invocation, provider access, credential/cache reads or SDK refresh during local implementation. Installed SDK modules may be exercised only with synthetic messages, isolated temporary configuration and mocked credential/configuration/network/process interfaces that fail closed on accidental external access. The real environment's private configuration is never a fixture. Spawn only pinned local Python fixture children with inert controlled output. No HTTP, SQL, browser, build, deploy, authentication, payment, IAM/API/account changes or messages.

Project number, derived account and raw command streams would be transient in a future separately authorized operation. Local fixtures use synthetic values only. Retained outputs are fixed categories, binding hashes, timestamps, counts and configuration/cleanup booleans; no new retention sink. SDK file logging/HTTP logging/usage reporting remain disabled. Cache maintenance is excluded from this local approval. A future external review must separately disclose SDK refresh/retries/cache behavior and unknown internal request counts.

## Finite checklist and required local proof

1. Verify source/SDK hashes and unchanged backend; adapt the exact SI1 operator/cleanup template with pending authority and no live dispatch.
2. Exercise installed SDK formatter/logger with synthetic service-account HTTP errors at none versus error verbosity; verify actual emitted bytes, not hand-authored strings alone. Unknown formats remain unknown. Isolate and prohibit credentials/network/config side effects.
3. Through the actual proposed process boundary, cover success; supported labels; SDK-generated formats; unknown/multiline/invalid UTF-8/control text; duplicate/spoofed command labels; zero-exit error-looking stderr; nonzero without stderr; stdout/stderr combined limit and boundary; timeouts; interruption; cleanup failure and lingering owned child. Prove no raw text appears in persisted results or captured operator output.
4. Full entry: exact vector, foreign project hash prevents second call, wrong account/vector refuses before spawn, source/SDK drift, config override/refusal/change, pending/missing/expired authority, one-attempt replay, concurrent lock, clock/admission cutoff and parser size. Use synthetic receipts only, never a real decision.
5. Cleanup: exact inventory/owner/mode/binding; foreign-file refusal; worker-not-exited refusal; normal/interrupted/partial result states; root absence readback; no guessed PID or recursive deletion. Do not convert unknown process cleanup to verified absence.
6. Run governing frozen-baseline and docs-consistency before/after; 25 governance tests; backend governance wrapper, architecture and whitespace checks. Run the new inert validation with pinned Python 3.14.2 -I -B and retain its exact command/results. No unrelated runtime suite required for governance-only changes.
7. Record limitations and finite results. On failed readiness, stop/report; do not silently broaden grammar, vector, deadline, output limit, cleanup or files. On success, prepare a separate external review only; no automatic launch.

Browser/database tests are inapplicable: no browser/SQL behavior changes. Negative/concurrency/recovery tests above are mandatory because this adds a process-observation boundary. Tests are local proof only, not provider truth or owner acceptance.

## Prospective external envelope, not authority

At most two read-only CLI calls, zero direct HTTPS/SQL/cache queries, one attempt. Bind S once within ten minutes of a future explicit approval; both dispatch before S+60, closeout S+120, purge S+240. Each child is bounded 30 seconds/65,536 combined bytes. Approval must separately cover error verbosity/transient stderr processing, SDK refresh/internal retries/cache maintenance, no overlap and four-minute reachability. Current credential coverage and provider state remain UNKNOWN for a future window. No timing or attendance is requested now.

## Owners, impact, rollback and finish

Implementer owns the bounded template, inert proof and exact external review. Owner decides this local prerequisite amendment, any subsequent external action and customer acceptance. Adds eight governance artifacts and five pointer updates; no backend files/manifests, acceptance sections, dependencies or acceptance count change. Effort is one finite local implementation/validation pass; no live success or duration guarantee. Rollback is abandoning the new unbound proposal/template; existing release remains DISABLED.

Observable local finish: all listed artifacts/checks complete with inert validation, or a precise unsupported-format/cleanup limitation and no live review. Remaining qualification/authentication/payment/owner acceptance are not closed. AUTH_OUTCOME_UNKNOWN; accepted 4/8; 3A OPEN; R1 newly closed 0/27. Explicit prospective prerequisite amendment; no implementation or external scope deviation has occurred.

Decision requested: Approve SI2 local diagnostic correction and inert validation only, within this exact scope. AGENTS.md requires explicit approval before substantial prerequisite implementation; planning approval does not imply external action approval.
