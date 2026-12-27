# APP-013 / 3A / P08 / SA1 · Local operator entry and cleanup

**December 27, 2026 · Review ready. External HOLD. Release DISABLED.** Debynyhan Banks approved the local integration in the [planner handoff](PLANNER_REVIEW.md). The [card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md) records that resolution. Inputs on `codex/app013-stripe-recovery-20261225` were governance `659c315` and backend `77658ef`. Prior engineering checkpoints `8f53ae2`, `659c315` and this step produced no connected observation. Stop and escalate to Debynyhan. No scope deviation.

## What reached the operator

The [entry point](operator_entry.py) reconstructs the eight requests from the verified [planner result](planner_results.json), compares their full review chain and verifies the forward and cleanup pair together. Each selected route runs in a fresh, isolated Python process with local source access only. Single-route preflight invokes only that route. No cleanup request repeats a forward operation. Both handlers accept only the exact unbound pair hashes. Tools remain at detached backend `0a1e626`, application source at `572bb3b`. Keep the local checkout and its [restoration dependencies](STAGING_REVIEW.md) intact.

| Route | Forward entry | Independent cleanup entry |
| --- | --- | --- |
| Credential | Staged authority.committed rejected the absent committed reference | Same missing reference and no confirmed worker exit |
| IAM renewal | Missing decision binding and staged contract.read_receipt rejected the absent reference | Same two refusals and no confirmed worker exit |
| Build qualification | Native launch.execute stopped at STAGE_IDENTITY | Native launch.purge stopped at STAGE_IDENTITY |
| Build | Native launch.execute stopped at STAGE_IDENTITY | Separate BUILD_CLOSEOUT and purge checks each stopped at STAGE_IDENTITY |

The [access handlers](operator_access.py) call the native authority readers. Local binding and worker-exit conditions match four checked historical templates. No historical operator or cleanup procedure ran. The [Build handlers](operator_build.py) call the staged launch functions with empty execution mode, operation ID and decision. Identity fails before native authorization, policy, SDK, worker, directory ownership or removal. These are 13 observed refusals across eight routes. None is a Google Cloud denial. No cleanup was due or performed.

The [record](operator_results.json) preserves the exact refusal labels and source hashes. No session, credential or SDK access, provider request, IAM change, upload, cloud Build, deployment, customer action, payment or spending. The historical launchers remain unchanged. Withdraw the new entry and handlers to roll back. The release stays disabled.

## Review on the designated Mac

From the focused governance root run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB operator_entry.py --check
"$PY" -IB -m unittest discover -s . -p 'test_operator*.py'
shasum -a 256 operator_results.json
"$PY" -IB operator_entry.py --preflight BUILD cleanup
```

Expect HOLD, 15 tests passing and SHA-256 `a1f48c777fa4d759ab183bf3ff6c29646c33c742a495ac2c724e5b34b028042f`. The final command deliberately exits **3** with `admitted: false` and both Build cleanup refusals. Compare them with the saved BUILD cleanup row. Use `credential`, `renewal`, `BUILD_QUALIFY` or `BUILD` and `forward` or `cleanup` to inspect any single route.

Two parallel implementers owned access and Build entries with tests. The lead integrated request selection, isolated dispatch, evidence and handoffs. A separate tester reproduced all eight CLI refusals and challenged 96 malformed or mismatched requests and 22 prohibited events. No fallback. Checks passed for 15 operator, 11 planner, 10 stage, six workflow, nine backend candidate, 13 diagnostic and 29 governance tests, the three saved results, lint, disposable offline Prisma and Nest build with cleanup, architecture, frozen baseline, paired documentation and whitespace. No UI or database behavior changed, so browser and database QA did not apply.

## Decision and remaining evidence

**Engineering blocker.** Even a fresh approval cannot start this entry. It recognizes only the reviewed unsigned requests. The existing historical procedures depend on earlier sources and decisions. No installed operator binds a fresh decision to these requests, issues the one-use operation identity and window, and carries matching ownership to independent cleanup. Do not start a clock or reuse historical approvals.

**Smallest owner decision.** Keep the hold or authorize engineering to implement the operational path from committed decision through one-use entry and cleanup in one bounded change, preserving every independent gate and keeping live execution disabled. Require a locally verifiable valid path and refusal of stale or cross-session records before considering a live session. Avoid further refusal-only cycles. Credential, renewal, qualification, policy and Build decisions remain separate.

The next connected milestone is the diagnostic Build with a verified registry digest and cleanup. Separate staging deployment and a protected GET with correlated guard evidence must precede the same admitted job's signed Sandbox payment proof and acceptance. Authentication remains `AUTH_OUTCOME_UNKNOWN`. Walkthrough 1A, 1B, 2A and 2B accepted (4/8), 3A open. Overall MVP completion and ETA unverified.
