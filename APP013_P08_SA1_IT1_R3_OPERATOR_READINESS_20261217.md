# IT1-R3 local renewal preparation

APP-013 / 3A / P08 / SA1 · December 17, 2026 · Local review only

The owner approved local preparation and synthetic tests (4bf9cb6) against review 5c3333b. Backend f4df7fcf5d1e05561931c2fe270cdcfdc6a84aed is unchanged. Section 3A still requires Sandbox payment and a matching signed event on the accepted 2B job.

## What changed

The original operator refuses the December 13 grant it created. The new template verifies the IT1-R1 role description independently of the exact expired IT1-R2 condition. The proposal digest binds 12 historical inputs including the two successful results and independent cleanup records. Only that one expired condition qualifies for replacement. Both previous operation IDs are refused. The template checks version 3, unchanged policy content and etag across two reads, retains unrelated bindings and audit settings, and checks the role, policy delta and effective permissions after propagation. The independent closeout uses the same R3 path as the operator.

## Reproduce the local evidence

From the focused governance worktree with the pinned local Python and SDK files available, run the validation file only.

```sh
python3 -B APP013_P08_SA1_IT1_R3_OPERATOR_VALIDATION_20261217.py.txt
```

Compare the JSON output with `APP013_P08_SA1_IT1_R3_OPERATOR_VALIDATION_20261217.json`. The package SHA-256 is `cc47d58e0e36fdebd34eb6a6f2bfb2983515771da609a1c626034c0e71cf1a7a`. The harness blocks network calls and credential paths. It uses synthetic decisions, clock values, CLI responses and policy data. It exercises the operator's request construction and parser, source and SDK checks, reservations, readback logic and separate cleanup. Its test-only decisions are discarded. Never invoke the operator as a test.

- All 22 synthetic transactions passed. These include the historical R1 to R2 output as input to R3, wrong role or account, malformed or active grant, stale R1, competing change, timeout with matching and mismatching readback, and permission propagation failure.
- Four entry cases passed. Missing attendance and stale approval stopped before dispatch. Successful and interrupted runs each rejected replay and refused purge while locked. Both owned test directories were independently verified absent after cleanup.
- The harness checked 31 source files against both disk and committed bytes, 882 SDK files, the original refusal, a simulated 420-second wait, the write cutoff, changed history, operation reuse and the two-hour limit. The validation JSON records zero provider calls, actual credential reads and IAM writes.
- The 40 existing backend qualification tests passed independently. They do not establish live readiness. No application, database, browser or UI behavior changed.

## Remaining decisions

The owner confirmed tentative availability on Thursday December 17, 7–9 p.m. Eastern with no overlapping operator. No session or operation is scheduled by this record. The implementer must prepare a new one-use credential review and verify current prerequisites. The owner separately decides exact credential coverage, any timed renewal and read-only qualification in order. Require timely authority at each gate. Do not reuse TR63, IT1-R2, BQ16 or expired timing. No live plan or decision is attached.

Any later renewal is limited to the reviewed two CLI calls, nine HTTPS requests including at most one policy write, zero role writes, direct cache reads or SQL, and no automatic retry or rollback. A timeout may leave a write applied. Stop on uncertainty and verify cleanup. No additional spending, Build, deployment, authentication, payment or customer action. Current live state UNKNOWN. Release DISABLED, AUTH_OUTCOME_UNKNOWN, 3A OPEN, accepted walkthrough 4/8, R1 newly closed 0/27. No scope deviation.
