# December 28 attended timing review

**HOLD before requesting attendance.** Governance a9eb2dd and backend 8fba2ed provide no measured fit for the attended path. Dispatch remains disabled. This review uses the [activation bounds](activation_results.json) and [supervised manifest](supervised_results.json) only.

## Five decisions

Seconds relative to credential start. Exclusive attendance runs from recording at −120 through +7200. Each successor needs the preceding committed evidence, fresh approval strictly after completion and recording at or after approval. The last entry second must fall within 600 seconds of approval. Both UTC and projected monotonic time must fit the same 60-second entry window and agree within two seconds. No session is scheduled.

| Stage | Binding limits |
| --- | --- |
| Credential | Approve −541 through −120. At entry +59 the 60, 3 and 8 second allowances leave 49 whole seconds for overhead and removal. Verify coverage beyond +3060 and purge from +60 before +180 to advance. Cleanup alone remains available before +240. |
| Renewal | Record by +480. Start at the later of +300 and recording plus 120. Preliminary work ends before the earlier of start plus 240 and +850. Write before +900, allow 420 for settlement and 30 for verification. Result before +1500. Purge from +720 before +1560 to advance. Cleanup alone remains available before +1620. |
| Qualification | Record by +1860. Start Q at the later of renewal purge plus 360 and recording plus 120. Q ≤ +1980 leaves zero spare time at the limit for 1080 seconds of coverage followed by 360 before Build. Work and exit before Q+900 and Q+1020. Purge from Q+61 before Q+1080. |
| Policy | Record by +3240. The minute starts immediately. Completion at +3299 forces both Build approval and recording into +3300. |
| Build | Approve from +3000, record by +3300. Enter from +3420. Reserve 1000 seconds before +4620 submission cutoff. Work ends before +6120. Primary exit, capture, seal, revalidation and independent entry must precede +6480. Independent exit before +6840. Separate purge after exit, from +4621 before +6900. Grant expires +6960. |

See [clock](attended_clock.py) lines 17–85, [completion](attended_operator.py) 240–263 and 319–335, [renewal](operational_renewal.py) 213–257, [boundary calculations](activation_timing.py) 39–121 and [supervisor](supervised_entry.py) 66–129 and 162–189.

## Where time runs out

The latest qualification purge leaves 241 seconds through Build recording. The [December 21 evidence](TIMING_MARGINS.md) lines 11–22 shows 1,238 seconds including preparation and 29 seconds from policy consent to visible result. Neither interval predicts current performance.

Within the policy minute, the proposed successful path calls `load_inputs` 17 times including nested manifests. The [decision writer](integrated_records.py) lines 125–165 accounts for two, [supervisor resolution](supervised_entry.py) 26–58 and 232–252 for six and [policy](supervised_records.py) 136–155 for nine including [completion](integrated_dispatch.py) 145–187. An average of 3.53 seconds per call alone would exceed 60 seconds. That average is unmeasured. Decision commit and synchronous human observation after the claim share the minute. The callback has no timeout. Outbox creation and separate result commit still precede the Build decision.

[Prior local measurements](SUPERVISED_REVIEW.md) lines 33–52 charged one 4,978 ms source check plus 161 ms for qualification purge. Against +2858, entry at +2018 leaves 834,861 ms and +2857 misses by 4,139 ms. The 24 ms synthetic policy excludes attended replay and human review.

Keep all five decisions. Resolve repeated validation costs and bound observation through publication locally before activation. Stop on insufficient margin or uncertain exit. Preserve cleanup and reconcile without retry.
