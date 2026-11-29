# RL2: exact historical application-warning qualification

APP-013/3A/P08. **Prepared, locally validated, not externally authorized.** Backend `371fa859cd0d022732e6aa491b6810e66b74ddc0` remains unchanged. The preceding local 401-path review is `bfdb246`; R72/RL1 are consumed. Owner “proceed” authorizes this preparation and inert validation, not another provider call. This supports diagnosis of the existing protected same-job prerequisite; no additional milestone or subsystem.

Exact scope SHA-256: `01172ff9dfd59f40fd94e834e3ab86e448691b5270fb71f673087053d91aaa10`. Operation ID: `116cd884-c544-43bb-b2d5-b6d5821e945c`. Template SHA-256: `f1029e009e602d9a56e5b61a601ac24849b49021a4bc640efe7fbe549315c849`. The companion WARNING_READ_SCOPE JSON contains the complete argv, 75 SDK/interpreter file hashes, six application/logger source hashes, resource pins, fixed message map and limits. Its execution flag remains false; an exact separately committed owner decision is required by the template.

## Proposed read and bounds

One existing-company-owner `/opt/homebrew/bin/gcloud logging read` invocation, project `signmons`, resource `cloud_run_revision`, region `us-east5`, service `signmons-calldesk-staging`, revision `signmons-calldesk-staging-p07key7e45dc512e17`. Only application stdout (`projects/signmons/logs/run.googleapis.com%2Fstdout`) within **November 29, 2026, 6:17:00 a.m. inclusive to 6:18:00 a.m. exclusive Eastern**, requiring textPayload to contain both `[SanitizedExceptionFilter]` and the full marker:

`HTTP exception diagnostic (GET /jobs/dispatch-board/9180bef4-561d-47a0-869f-925e6a3dfd96): `

The installed application uses ordinary Nest text logging; actual warning serialization was exercised locally. The query deliberately has no provider severity constraint because the inspected plain-text WARN does not establish that field. It does not query stderr stacks, structured payload alternatives or unrelated application logs. Google documents the `:` operator as substring matching; the local classifier separately checks exact case, context, route and JSON message shape. [Logging query language](https://docs.cloud.google.com/logging/docs/view/logging-query-language).

Maximum **one CLI invocation, 20 entries, 65,536 stdout bytes, 30-second process bound** including the existing cleanup reserve. Ascending order. No caller retry, automatic widening or later polling. One-time S at dispatch within ten minutes after exact approval; reads end S+120 seconds, independent local closeout ends S+240. Owner confirms no concurrent Signmons operation and four-minute reachability. No Chrome/Terminal input or hidden credential is needed. Expired/unusable credentials cause refusal/unknown; no sign-in renewal is authorized.

**Explicit SDK exception:** existing-owner authentication refresh, internal retries/cache maintenance and log-read pagination. Provider request count remains UNKNOWN within the time-bounded invocation. No direct cache/token export, direct HTTPS, SQL, resource mutation, native setup, authentication replay, payment, webhook enabling, booking or customer messages. $0 additional allowance is not a hard billing cap; existing liabilities remain.

## Output and retention contract

Full matching entries transiently pass through the SDK. Its projection includes only timestamp, log name, four resource labels and warning text; unlike RL1's platform metadata, this proposal explicitly permits transient processing of the matched application-warning text. SDK file logging, usage reporting and prompts are disabled by the reused environment. No raw stdout/stderr, payload or stack file is written by the live procedure.

The classifier validates exact timestamp window/resource/log name, strips only ANSI SGR styling, requires the inspected Nest WARN/context/route envelope, then accepts only exact Unauthorized/401 JSON shape and these fixed messages:

| Message | Retained category |
| --- | --- |
| Missing bearer token. | MISSING_BEARER |
| Invalid bearer token. | INVALID_BEARER |
| Missing tenant identity. | MISSING_TENANT_IDENTITY |
| Missing role claim. | MISSING_ROLE |
| Tenant context is missing. | MISSING_TENANT_CONTEXT |
| Operator context is missing. | MISSING_OPERATOR_CONTEXT |

Only timestamp and category survive projection, with finite counts and custody metadata. Missing/null/unknown/non-401/malformed payloads become UNCLASSIFIED_WARNING without retaining their contents. Outer shape/resource/time drift refuses the observation. Twenty records means completeness UNKNOWN. Empty output does not prove absence of a request or diagnostic. Logs with another serialization remain unobserved/unclassified; there is no fallback read.

Even a recognized category does not prove exact R72 correlation, successful authentication or payment. INVALID_BEARER cannot distinguish the underlying SDK error because the application catch discarded it. Permission, current API availability, warning existence/retention and deployed serialization are UNKNOWN. RL1's successful historical metadata read is not current authorization or proof that application warnings exist.

## Local validation and execution procedure

Reused RL1 committed-decision/source/configuration and bounded transport interfaces; no backend/public CLI allowlist change. The new operation verifies its exact argv and authority before using the existing lower-level transport. All 75 SDK hashes and six review files pass local guards. Eleven boundary tests passed, including 14 actual application-filter/logger cases across colored/plain warnings, six known categories and an unknown fictional private message. Actual SDK protobuf projection, fake-client filter/pagination, privacy, null/malformed/foreign-scope, approval binding/expiry/consumption, process success/refusal/overflow/timeout, interruption and single-attempt cleanup passed. Twenty-five governance tests and baseline/consistency/architecture/whitespace gates passed; final results are retained in WARNING_READ_READINESS JSON. Tests made no provider/credential/real-SQL calls and created no actual operation reservation. Public documentation lookup was separate from private provider access.

After exact approval, implementer records the decision, rechecks pinned bytes/source/environment/noncredential configuration and unused root, then instantiates the exact executor `/private/tmp/rl2-exec-116cd884-c544-43bb-b2d5-b6d5821e945c.py`. The exclusive root `/private/tmp/p08-rl2-116cd884-c544-43bb-b2d5-b6d5821e945c` is consumed on creation and never reused. Normal closeout reaps the owned process/group and checks configuration unchanged. Independent closeout verifies the recorded PID/group and executor process absent, removes only the exact executor, validates expected noncredential configuration and the three safe receipt files, retains sanitized evidence and confirms no raw files by S+240. The consumed marker remains. Host failure or incomplete proof stays UNKNOWN; bounded cleanup is not guaranteed under all failures.

Completed: exact disabled scope/template, actual serialization and projection checks, inert boundary tests, source/SDK pins and governance review. Remaining: owner's exact read/SDK/transient-warning/no-overlap/reachability decision, one bounded observation and independent local closeout. Implementer owns dispatch/supervision/evidence; owner owns external authority and acceptance. Next observable result is a fixed warning category or finite refusal/unknown. Accepted **4/8**; **3A OPEN**; R1 newly closed **0/27**. No new scope deviation.
