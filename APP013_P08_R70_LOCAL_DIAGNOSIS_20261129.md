# R70 runtime-authentication timeout: local diagnosis

APP-013 / 3A / P08. Completed November 29, 2026, under the owner's “proceed” after the proposed bounded local diagnosis. Source `331df03632caf45178260ce29fb6955609ca7a3d`; immutable R70 closeout `8fa1afe`. No runtime changes or external actions.

## Finding

R70 reached the exact protected `GET /jobs/dispatch-board/:jobId`. The child retained `AUTH_RUNTIME_READ`, `TIMEOUT`, `AUTHENTICATION_REFUSED`, `RUNTIME_AUTH_INTENT`, and `httpStatus:null`. Identity lookup, identity qualification, token decoding, claim checks and token-time checks precede this stage in the actual client. They do not prove runtime authentication. The failure is not evidenced as a 401/403 or a malformed job response.

The retained fields cannot distinguish a timeout waiting for headers, a stalled response body, or stalled response disposal. The native transport knows an internal phase, but the authentication diagnostic copies only category/validation and discards phase. Disposal currently shares `RESPONSE_READ`. Status reaches the caller only after body handling; null therefore does not prove that no HTTP response arrived.

## Exact timing and path

- `p08-authentication-local-20261026/source/reuse/operator-bridge.mjs:701` creates the one-use authenticated job reader with an eight-second outer AbortSignal and exact job/tenant/origin checks.
- `p08-native-entry-local-20261101/source/transports.mjs:10` imposes one five-second absolute response deadline across fetch, body reads and normal disposal. `createPorts.fetcher` replaces the outer signal with its own at line 118. This is the effective native response bound, subject also to the original phase deadline.
- `responseDeadline.dispose` gives disposal at most one second and preserves the original phase deadline. Following a primary read failure, disposal cannot replace that primary error. A disposal timeout after otherwise completed reads still prevents success.
- `p08-coordinator-auth-local-20261031/source/client.mjs:30` drops the native transport phase. Lines 66–90 produce the retained R70-style diagnostic. `authority.mjs` owns the corresponding checked extraction transformation.
- `p08-real-client-binding-local-20261031/source/recovery-sequence.mjs:86` writes the runtime intent and retains the fixed diagnostic on failure; `bound_handoff.py` validates the permitted diagnostic shape before parent adoption.
- The registered application route calls Firebase token verification with revocation checking, then tenant/role guards and dispatch-board database work. The local route tests cover contract behavior, not live request latency, deployed registration, network reachability or current provider state.

## Fresh local evidence

The attached witness uses the unchanged actual native child, real transport/client/sequence logic, synthetic credentials, and injected owner/database/HTTPS ports. Global fetch is disabled. Each case makes exactly one synthetic runtime request and completes session cleanup. Temporary fixture roots are removed. All fixture proof flags remain non-live.

| Injected scenario | Headers supplied | Body completed | Approximate duration | Retained failure |
| --- | --- | --- | --- | --- |
| Normal response | yes | yes | 0.1 seconds | none; synthetic authentication succeeds |
| Headers never return | no | no | 5.1 seconds | identical to R70 diagnostic |
| Body never finishes | yes, status 200 | no | 5.1 seconds | identical to R70 diagnostic |
| Disposal never finishes | yes, status 200 | yes | 1.1 seconds | identical to R70 diagnostic |

Additional existing checks passed: 32 native transport tests, the actual AQ1 child/parent/cleanup failure-matrix test (14 scenarios), and 14 application-contract tests. Logs and exact witness are retained beside this report. These are new local results, not live R70 causation or authentication proof.

## Boundary and next useful change

Complete: reconcile current governance and source; trace the failure and effective deadlines; reproduce ambiguity through actual child code; run focused regressions; preserve evidence and handoff. No consumed attempt, credential cache, provider, database, browser or payment was accessed.

R70's exact stalled subphase, elapsed request duration, server receipt, response-header status and server-side cause remain UNKNOWN. DNS/TLS, connection, cold startup, Firebase verification, database work and body/disposal delays are possible explanations, not findings. Existing receipts cannot select among them. Increasing timeouts, adding warm-up requests or replaying R70 is not justified by this local evidence.

Recommended next bounded local amendment: preserve a fixed transport subphase (`REQUEST`, `RESPONSE_READ`, `RESPONSE_DISPOSE`) for authentic native transport failures through the existing client/journal/parent validation chain. Introduce an explicit disposal phase and restore the primary phase when disposal follows a primary failure. Keep raw errors, headers, URLs, bodies, tokens and provider values excluded. Keep all request counts, timeout values, retry prohibitions, cleanup and success predicates unchanged. Tests should carry each distinct timeout through actual child and parent cleanup, reject forged phases/getters and verify no new request. This recommendation is not implemented or external authority; exact source/derived-manifest impact and the retention-contract amendment need a review before implementation. It cannot retroactively identify R70's cause.

The implementer owns that local review and proof; the owner retains material diagnostic-contract changes, fresh external authority and acceptance. No attendance is scheduled. R70 remains consumed with `AUTH_OUTCOME_UNKNOWN`; its November 28 resource cleanup/private purge receipts remain unchanged, and current live state was not refreshed. Accepted 4/8; 3A OPEN; R1 newly closed 0/27. No scope deviation.
