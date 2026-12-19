# TR66 one-use credential review for Friday, December 18, 2026

APP-013 / 3A / P08 / SA1 — December 18 TR66 prepared and verified offline. HOLD for Debynyhan Banks to decide the single credential check and cleanup separately. Record an exact decision at or after 7:50 and before 7:59 p.m. Eastern for one 8:00 p.m. dispatch with no overlap and verified removal before 8:04. Stop on expiry or uncertainty. No live calls, IAM changes, qualification, Build or spending. TR65, IT1-R3 and BQ18 cannot be reused. Live credential coverage and serviceusage.services.use remain UNKNOWN. IT1-R4 has no live plan and QP3 remains unbound. See APP013_P08_TR66_EXACT_REVIEW_20261218.md. Release DISABLED, AUTH_OUTCOME_UNKNOWN, accepted 4/8, 3A OPEN, R1 newly closed 0/27. No scope deviation.

## Owner decision

The [card](APP013_P08_TR66_CARD_20261218.md) records approval to prepare this check locally against governance `06f53768122abde78974cce11167c3e451bc5066`. The owner confirmed availability from 8 to 10 p.m. Eastern with no other Signmons operator. Attendance is required through cleanup. No live authority or automatic launch is attached.

If separately approved, the check would invoke the [exact command](APP013_P08_TR66_SCOPE_20261218.json) once for `debynyhan@signmons.com` using the existing gcloud configuration and a 55-minute minimum expiry. Discard standard input, output and error via the operating system. The SDK may authenticate, refresh, retry internally, read credential and configuration metadata, check regional access boundaries and maintain its persistent cache. Its internal request count is unknown. Allow one conditional, read-only local cache check after a clean CLI exit to verify coverage **strictly beyond 8:50 p.m.** Discard the in-memory token immediately. Keep only sanitized status, timing, counts, identifiers and cleanup evidence.

| Eastern on December 18 | Requirement |
| --- | --- |
| 7:50 to before 7:59 p.m. | Obtain and record the specific one-use decision. Check scope, commit, availability and no overlap. |
| 8:00 to before 8:01 | Admit the exact operation once. Verify source, SDK and actual configuration. Stop on drift or an existing reservation. |
| Before 8:03 | Close the process and confirm the group is absent and configuration unchanged. Record the coverage result. |
| 8:01 to before 8:04 | After worker exit and the dispatch cutoff, independently verify the lock, owned files and result. Remove only the operation directory and verify absence. Preserve the SDK cache. |

UTC dates roll to December 19. Stop on a missed window, uncertainty, inadequate coverage or incomplete cleanup. No retry, direct HTTPS, remote SQL, provider resource calls, IAM action, qualification, Build, deployment, payment, customer action or additional spending. A successful result would establish only credential coverage through the cutoff and local cleanup. Any IT1-R4 plan and approval remain separate. The 3A payment and matching signed event on the accepted job remain outstanding.

## Review and reproduce

1. Compare the [pending template](APP013_P08_TR66_OPERATOR_TEMPLATE_20261218.py.txt) with TR65. It checks the operation ID, fixed time bounds, recording deadline and owner against the new scope. The [closeout](APP013_P08_TR66_CLOSEOUT_20261218.py.txt) keeps the reservation until the launch window closes to prevent early removal and replay. Only the `signmons-tr66-` prefix with the exact operation ID is eligible.
2. Inspect the [sanitized evidence](APP013_P08_TR66_VALIDATION_20261218.json) and reproduce it from the focused governance worktree using only this offline validator.

```sh
set -eo pipefail
python3 -I -B APP013_P08_TR66_VALIDATION_20261218.py.txt | cmp - APP013_P08_TR66_VALIDATION_20261218.json
```

The validator checks the scope against TR65 and the IT1-R4 timing fixture. It uses synthetic receipts, configuration, clocks, process and cache outcomes. All 15 cases passed, including stale decisions, missed timing, CLI failure, insufficient coverage and success. The three simulated dispatch cases also refused replay, early and late purge and an occupied lock, then verified removal. All 1,326 scope SDK files matched and the connected preflight verified its 51 SDK pins. No actual credential store or provider was accessed.

Six renewal tests, 96 adjacent SA1 tests and 25 governance tests passed. R3 and R4 validation output reproduced. Both consistency checks, the frozen baseline, architecture, Python compilation and indentation, JSON parsing and whitespace checks passed. No application, database or browser behavior changed. Application lint, build and browser QA were inapplicable.

| Reviewed artifact | Identifier |
| --- | --- |
| Backend | `f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed` |
| Operation | `bfb2f624-7b00-4b61-96e2-f2605f1c8d20` |
| Canonical scope SHA-256 | `9c7e6a9061a752ceaa3c1964bc9967d8769debb2e2f366761af1fba78b9338c5` |
| Template SHA-256 | `5811dee480aabf104167d0139b56a9b4e8ae3518fe44958023c59646880e96be` |
| Independent closeout SHA-256 | `24946407c97b2a41a40c9058f8d5beec2a244a995862af0d0de1bfe46e48f52b` |
