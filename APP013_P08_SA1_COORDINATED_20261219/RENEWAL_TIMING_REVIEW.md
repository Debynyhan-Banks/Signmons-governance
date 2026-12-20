# APP-013 / 3A / P08 / SA1 · Fresh renewal timing review

**The observed delay fits locally.** The [section card](RENEWAL_TIMING_CARD.md) is complete. [TR74 and R7](../APP013_P08_SA1_IT1_R7_EXPIRED_UNEXECUTED_20261220.md) stay retired, including both downstream targets. Release DISABLED. Live IAM state UNKNOWN. No new session, live decision, credential access, SDK invocation, provider call, IAM change, cloud Build, spend, deployment, SQL, payment or customer action. No scope deviation.

## How much time remains

T is the credential check start, two minutes after the initial decision is recorded. The [old planner](on_demand_74.py) required a separate renewal decision before T+300. The [R7 operator](../APP013_P08_SA1_IT1_R7_OPERATOR_TEMPLATE_20261220.py.txt) closed entry at T+360. Independent credential purge occurred at T+60. The first observation of the reply was T+442. Its send time is unknown.

The [proof](renewal_timing.py) uses a fresh simulated identity and separate renewal decision after confirmed purge. It checks all four targets, exact plan and receipts, attendance and no overlap. Each reservation binds the evidence, code and decision. Entry consumes the reservation even if interrupted. The original renewal start remains the anchor for deadlines. Only admission and the preliminary configuration and CLI checks follow the new decision.

| Whole seconds from T | Local rule |
| --- | --- |
| 300 or later | Enter at the later of T+300 and recording plus 120 seconds. Stop before the first of 60 more seconds, approval age 601 seconds and T+660. Recheck wall and elapsed time. |
| 480 / 539 / 540 | Last recording for a full minute, last for a single second, then refusal before reservation. At the observed T+442 return this leaves 38 seconds to record for a full minute, or 97 for one second. These are limits, not targets. |
| Before 900 | Keep over 240 seconds from admission to the policy dispatch limit. Two 8-second checks, two 30-second calls and five 10-second reads consume 126 seconds at their caps. The preliminary guard closes by the earlier of first entry plus 240 and T+850. Timeouts or drift can still prevent completion. |
| 1500 / 1560 / 1620 | Keep the 10-second policy call, 420-second wait, three 10-second final reads, then original verification, cleanup and independent purge cutoffs. |
| 1980 / 3060 | Qualification start and purge unchanged. Credential proof covers strictly through that purge only. |
| 3420 / 4620 / 6120 | Build start, submission cutoff and work end unchanged. Separate qualification, access, policy, cleanup, cost, credential and owner checks still apply. |
| 6480 / 6840 / 6900 / 6960 / 7200 | Normal cleanup, independent cleanup, purge, grant expiry and attendance end unchanged. |

## Results and review

1. Compare the [recorded evidence](../APP013_P08_SA1_IT1_R7_EXPIRED_UNEXECUTED_20261220.json) with the [test](test_renewal_timing.py). Only the measured 382 seconds after purge are carried into the synthetic timing example. An assumed 20-second lag gives recording at T+462, then entry from T+582 through T+641. At T+641 the fake transport reached the single policy write at T+767, 133 seconds before cutoff. The original exchange verified readback at T+1227 with no role write. A separate last-second test entered at T+659. There is no guarantee of live latency or access.
2. From the focused governance root with backend 6f77aee3afcfe03180ffff0c72667a548a9e9d85 alongside it, run the following offline comparison. Do not run the operator.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B test_renewal_timing.py | cmp - renewal_timing_results.json
```

3. Inspect the [results](renewal_timing_results.json). Two isolated runs matched. All 51 refusal cases passed, including retired identities, evidence or clock drift, coverage loss, one-use recovery, partial seal, role and policy changes, and a stalled write. Two competing reservations and two competing admissions each produced one winner. The test uses temporary private seals and an offline audit hook. It models CLI time and injects synthetic responses into the unbound exchange. The initial test hit the default small receipt size limit on the historical plan. Using the existing 1 MiB plan limit and checking the archived digest resolved it.
4. Python compile and tabnanny passed. Existing Build timing, session and owner comparisons matched. The unchanged R7 validator reproduced all 38 transaction, seven entry and 80 history checks against the pre-session b44c621 snapshot. All 133 focused backend tests, lint, offline Nest build with Prisma generation in a disposable copy, architecture, both baselines, consistency, 25 governance safeguards and whitespace checks passed. No application, database or browser surface changed. Browser and database QA inapplicable.

## Decision

Engineering recommends adopting this rule in the next **local** successor package before requesting another attended session. The old planner, operator preflight and preliminary call gates still enforce the old start. The successor needs matching decision and seal checks at those points with the original absolute write and cleanup anchors. The next observable result would be a full offline successor rehearsal including preflight and closeout at the delayed time. Owner approval for that work is pending. No session or execution is authorized by this proof. Each future live step needs fresh IDs and separate timely approval.

3A OPEN. AUTH_OUTCOME_UNKNOWN. Walkthrough 4/8 accepted. R1 newly closed 0/27. Overall completion and ETA remain unvalidated.
