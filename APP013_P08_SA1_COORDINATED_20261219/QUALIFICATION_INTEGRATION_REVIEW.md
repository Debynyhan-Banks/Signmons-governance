# APP-013 / 3A / P08 / SA1 · Integrated qualification rehearsal

**December 21, 2026. Local integration passed. No live session was opened.** Debynyhan Banks approved [this offline section](QUALIFICATION_INTEGRATION_CARD.md) only. The [unbound proposal](qualification_session.json) has new identifiers and no reservation, start, decisions or spending. It is a review artifact. The synthetic adapters cannot be used for live work.

## What the rehearsal changes

The [previous proof](QUALIFICATION_TIMING_REVIEW.md) allowed earlier qualification but the archived Build reviewer rejected a gap longer than six minutes. The [integration](qualification_integration.py) verifies the actual simulated credential and IAM closeouts, the single-use qualification record, the exact target and its cleanup before Build review. It accepts **at least six minutes** from qualification purge deadline to the unchanged Build anchor. The original scope checks, cost and policy review, cleanup rights, freshness, one-minute entry and 1,000-second submission reserve still apply. The prior operators remain unchanged.

The owner can review qualification terms before a future credential session. A fresh decision would still follow verified IAM cleanup. Record by minute 31 after credential start. The start is the later of six minutes after IAM cleanup and two minutes after recording. One second beyond the recording deadline was rejected. The window never moves past minute 33. The proposed Build anchor stays at minute 57. The qualification credential horizon ends at minute 51 and does not establish Build credential coverage.

| Synthetic schedule | Recorded | Qualification starts | Purge deadline | Gap before Build | Margin to record |
| --- | --- | --- | --- | --- | --- |
| Early | 16m 40s | 21m 09s | 39m 09s | 17m 51s | 14m 20s |
| Delayed | 30m 32s | 32m 32s | 50m 32s | 6m 28s | 28s |
| Last permitted | 31m 00s | 33m 00s | 51m 00s | 6m 00s | 0s |

Times are relative to the simulated credential start. The prior estimate used a historical IAM purge at 12m 49s. The full mock exchange finished cleanup at 15m 09s. Adding the previous 14m 23s review-to-observation interval and 60s for recording leaves **28 seconds**. The previous interval includes unknown message delivery time. A further 29 seconds would close this path. Have the review ready before starting and present the exact target immediately after cleanup. If the deadline cannot be met, stop. No late entry, extensions or carried approvals.

## Evidence and limitations

The [session planner](qualification_session.py) verified the TR77 seal, [R10 result and cleanup](../APP013_P08_SA1_IT1_R10_COMPLETION_20261221.md), [BQ23 retirement](../APP013_P08_SA1_BQ23_EXPIRED_UNEXECUTED_20261221.md), 31 pinned renewal sources and 1,330 distinct SDK file hashes. The next simulated replacement targets only the expired IT1-R10 condition on signmons-build@signmons.iam.gserviceaccount.com for debynyhan@signmons.com. Its role still contains only iam.serviceAccounts.getAccessToken. R10's recorded expiration is 11:52:54 a.m. Eastern and TR77 ends at 11:56:54. Nothing was revoked, renewed or rescheduled. Current policy state is unknown.

The [test](test_qualification_integration.py) creates one synthetic credential session, then branches into isolated cases from verified proof records. The worker uses fake process, cache, clock, identity and HTTP responses. The IAM adapter checks the new predecessor with the reviewed policy parser, exchange, journal, 420-second propagation wait, readback and independent cleanup. Synthetic decisions and fixture provenance substitute for live authority. The Build rehearsal uses the existing collector, reconstructs the 416-file archive in memory and checks the native decision schema with inert references. Policy visibility and cleanup authority are fixtures. No actual cloud credentials, cloud API calls, token creation, IAM edits, SQL, upload, Build, deployment, payments, customer actions or spending.

- The [sanitized results](qualification_integration_results.json) reproduce byte for byte. All three timing paths reached a simulated submission and independently verified cleanup. Of eight Build scenarios, five deliberately stayed unconfirmed. All eight rejected replay and passed local purge.
- Short coverage, unclear policy and insufficient owner permissions stopped before simulated grants. Missing serviceusage.services.use or an interrupted primary stopped before upload. Independent cleanup verified removal of the simulated grants. Real Build principal access remains UNKNOWN.
- The 46 expected refusals include stale or substituted evidence, incomplete cleanup, missing and reused decisions, historical exact-gap failures, policy changes, unconfirmed writes and boundary checks. The credential harness recorded 20 cases. Competing reservations and admissions each had one winner in their respective races.
- The first development run reached report generation and stopped on an unqualified variable name. The corrected harness also checks missing, wrong-target and replayed policy decisions. Two complete runs of the final harness matched. The previous qualification timing suite, 138 SA1 tests, lint, disposable offline Prisma and Nest build, architecture, 25 governance checks, frozen baseline, cross-repository consistency, Python syntax, indentation, hashes, links and whitespace passed. No browser or database behavior changed.

## Review without dispatch

1. Inspect the proposal's empty start, reservation and decisions. Compare the predecessor, 31-minute recording deadline, 57-minute Build anchor and zero authorized spend with the table and the [advance terms](qualification_terms.json).
2. From the focused governance root with backend 3acf9aeded35a8bf49d26bb547a38c2114140e69 and the reviewed SDK files, run the following comparisons. Both should exit silently.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B qualification_session.py | cmp - qualification_session.json
python3 -I -B test_qualification_integration.py | cmp - qualification_integration_results.json
```

3. In the results inspect paths.delayed.margin, the quota and interrupted cleanup records and all three success cases. Confirm the absence of live authority. Do not launch historical templates.

## Decision remaining

Hold for owner review before engineering prepares a separately reviewable operational package. That package must bind real decision and receipt verification, recheck sources and current prerequisites, and preserve the new timing and cleanup checks without test adapters. Operational preparation would confer no authority to run it. A future session requires fresh attendance without overlap and separate live decisions. No Build approval, policy verification or spending carries over.

Release DISABLED. AUTH_OUTCOME_UNKNOWN. Walkthrough 4/8 accepted, 3A OPEN, R1 newly closed 0/27. Overall progress and delivery date remain unverified. No scope deviation.
