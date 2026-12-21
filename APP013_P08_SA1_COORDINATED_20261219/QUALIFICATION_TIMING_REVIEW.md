# APP-013 / 3A / P08 / SA1 · On-demand qualification review

**December 21, 2026 · Offline proof only.** Debynyhan Banks approved [local preparation and rehearsal](QUALIFICATION_TIMING_CARD.md). No credential check, policy access, new session, target, live decision, launch or spending. [BQ23 expired unexecuted](../APP013_P08_SA1_BQ23_EXPIRED_UNEXECUTED_20261221.md). Its target and approval remain retired. [R10](../APP013_P08_SA1_IT1_R10_COMPLETION_20261221.md) expires at 11:52:54 a.m. Eastern. The [TR77 reservation](TR77_PLAN.json) runs to 11:56:54. Neither has been changed.

## What changes for the owner

Review [the terms](qualification_terms.json) before starting a future credential session. After independent credential and IAM cleanup, engineering would present the fresh target, evidence and latest recording time. The owner could then give a separate one-use decision while available with no overlap. Engineering would record it once and compute the entry time. No one needs to reply at a particular second. Starting after coverage expires still fails closed.

Under the proposed terms one read-only check for debynyhan@signmons.com in signmons covers identity, billing link and open status, services, storage and object absence, registry metadata, repository and tags, relevant policies and owner permissions. Limits remain 20 CLI calls, 40 direct HTTPS requests, one conditional cache read, zero SQL and USD 0. SDK authentication, refresh, retries and persistent cache maintenance could occur on a future live run. Internal SDK requests are outside the direct HTTPS count. No Build identity token, IAM or billing change, upload, Build, deployment, customer action or payment. No retry or chained approval.

## Timing proof

The [planner](qualification_timing.py) uses the credential start as minute zero. The relative plan keeps credential coverage through minute 51, the proposed Build anchor at minute 57, target horizon at minute 115, grant expiry at minute 116 and attendance through minute 120. All durations below are minutes and seconds after credential start.

| Simulated case | Decision recorded | Entry opens | Purge before |
| --- | --- | --- | --- |
| Prompt response | 14m 10s | 18m 49s | 36m 49s |
| Repeated review delay | 28m 12s | 30m 12s | 48m 12s |
| Last possible recording | 31m 00s | 33m 00s | 51m 00s |
| One second later | 31m 01s | Refused | No worker |

The entry opens at the later of six minutes after verified IAM cleanup and two minutes after recording. The full 60-second entry must fit the ten-minute approval age limit. A single reservation fixes the plan and one admission consumes it even on interruption. Stop work before 15 minutes, exit before 17 minutes and independently purge after exit and cutoff but before 18 minutes from entry opening. Leave at least six minutes before the unchanged Build anchor. There is no extension for a late decision.

The prior IAM cleanup completed 12m 49s after credential start. The interval from the BQ23 review commit to first observed approval was 14m 23s. The owner's send time is unknown. If a pre-reviewed package were ready at cleanup, the same delay plus an assumed 60 seconds to record would leave **2m 48s of margin**. This is a simulation. Extra preparation after cleanup, slower review or later cleanup can still exhaust the window. The old absolute observation at 44m 16s is rejected.

## Verification and limits

The [test](test_qualification_timing.py) uses synthetic credential and IAM summaries, fixed fixture identities and an isolated clock with the real qualification collector behind fake provider responses. The planner checks the pinned package, 18 descriptors, 878 SDK file hashes, TR72 through TR77 identities, R10 evidence and BQ23 retirement. Each case uses a private disposable directory. No live decision, raw credential, SDK process or provider result is created. The [results](qualification_timing_results.json) reproduced byte for byte.

- Three simulated paths qualified. Short credential coverage, an identity read failure, interrupted collection, malformed permissions and an existing object each yielded QUALIFICATION_UNKNOWN without a receipt. All eight rejected replay and passed local purge. Concurrent reservation and entry each had one winner.
- The 90 expected refusals include expired and stale authority, evidence substitution, timing and clock drift, missing cleanup, a changed target and the two archived compatibility failures. A changed Build anchor fails. The synthetic handoff checks the saved result, exit and purge, target, policy-independent receipt schema and remaining coverage. No Build is attempted.
- The [archived session planner](on_demand_77.py) and [renewal template](../APP013_P08_SA1_IT1_R10_OPERATOR_TEMPLATE_20261221.py.txt) pin qualification to minute 33. The [archived Build timing check](build_timing.py) requires exactly six minutes from qualification purge deadline to Build. Both earlier receipts pass the native schema but fail that archived timing check. The latest-start case still passes it. The new proof accepts a longer gap only for the original target and fixed outer deadlines. Earlier observations are older when Build begins. Live credentials, permissions, resource state and independent cleanup rights must still be verified separately.

### Review without execution

1. Confirm session, target, start and decision are null in the terms. Compare the latest permitted offsets and the case table to the results.
2. From the focused governance root with backend 3acf9aeded35a8bf49d26bb547a38c2114140e69 and the reviewed SDK files, run the isolated comparisons. Both comparisons should be silent.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B qualification_timing.py | cmp - qualification_terms.json
python3 -I -B test_qualification_timing.py | cmp - qualification_timing_results.json
```

3. Check that the earlier handoff remains pending separate review. The previous templates must stay inactive. Local regression coverage included 138 SA1 tests, lint, architecture, disposable Prisma and Nest build, governance safeguards, cross-repository consistency, Python syntax and indentation, links and whitespace. Browser and database QA do not apply to this governance-only change.

## Decision remaining

Hold for owner review of **local integration and end-to-end synthetic rehearsal only**. Engineering would connect the advance terms to a new unbound credential and renewal package for the exact R10 predecessor, use verified closeout receipts and the new target, and test the revised handoff through the unchanged downstream checks. Keep the previous operators immutable. A subsequent live session requires its own fresh approvals. No evidence here establishes Build principal access, authentication, payment or release readiness.

Release DISABLED. AUTH_OUTCOME_UNKNOWN. Walkthrough 4/8 accepted, 3A OPEN, R1 newly closed 0/27. Overall completion and ETA unverified. No scope deviation.
