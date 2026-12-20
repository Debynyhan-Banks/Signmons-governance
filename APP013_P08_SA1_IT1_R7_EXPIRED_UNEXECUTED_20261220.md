# APP-013 / 3A / P08 / SA1 · December 20, 2026

**IT1-R7 expired without execution.** The owner approved the exact 10:33:18 a.m. Eastern renewal. The first clock observation of that reply was 10:35:40. The actual send time is unknown. No timely approval could be recorded. No retry, rescheduling or carryover.

## Timing and scope

The [TR74 result and cleanup](APP013_P08_TR74_COMPLETION_20261220.md) remain verified. The independent purge at 10:29:18 left four minutes until the renewal decision deadline. The reply was observed 6 minutes 22 seconds after purge. Entry had closed 82 seconds earlier. The policy write deadline applies only to an operation admitted on time. The later Build timing adjustment does not affect this earlier stage.

The [record](APP013_P08_SA1_IT1_R7_EXPIRED_UNEXECUTED_20261220.json) retires the unused renewal and both downstream targets. At first observation 112 minutes 38 seconds remained before the 12:28:18 p.m. attendance limit. A fresh 122-minute session would exceed that limit. No credential, cache, SDK, IAM, qualification, Build, SQL, deployment, billing or customer action during this check. No cleanup was needed for R7. USD 0 authorized. The last R6 condition has passed its recorded expiry. Current provider state is UNKNOWN.

## Offline verification

1. At governance `8db76b4b935702fc491a7f77912b7929dc92e57a` and backend `6f77aee3afcfe03180ffff0c72667a548a9e9d85`, compare the [sealed session](APP013_P08_SA1_COORDINATED_20261219/TR74_PLAN.json), [seal](APP013_P08_SA1_COORDINATED_20261219/TR74_schedule.json), [R7 plan](APP013_P08_SA1_IT1_R7_PLAN_20261220.json) and [package](APP013_P08_SA1_IT1_R7_EXECUTION_PACKAGE_20261220.json). The hashes and IDs matched. No R7 execution decision, result, closeout or session attempt directory was present.
2. Inspect [operator preflight](APP013_P08_SA1_IT1_R7_OPERATOR_TEMPLATE_20261220.py.txt) and [renewal_candidate](APP013_P08_SA1_COORDINATED_20261219/on_demand_74.py). The operator requires approval strictly before start and entry within 60 seconds. In-memory checks with committed TR74 receipts accepted planning one second before start and rejected it at start, at entry close and at the observed time. Never run the operator for review.
3. The [synthetic validation](APP013_P08_SA1_IT1_R7_LOCAL_VALIDATION_20261220.json) reproduced byte for byte in a temporary snapshot of b44c621. The first comparison stopped because the contract referenced the working governance directory. Pointing that path to the same snapshot as the unmodified validator resolved the mismatch. All 38 policy cases, seven entry cases and 80 history tamper checks matched with zero provider calls.

## Decision before another session

Engineering recommends local preparation and synthetic testing of a renewal interval based on a fresh, separate owner decision after verified credential cleanup. Test at least the observed 382-second turnaround plus recording time against the actual remaining credential, propagation, qualification, Build, attendance and cleanup limits. Reject insufficient time before issuing a plan. Preserve all prior evidence and require new IDs and exact approvals. No change implemented or authorized here. Owner review is next. Release DISABLED. AUTH_OUTCOME_UNKNOWN. 3A OPEN. Walkthrough 4/8 accepted. R1 newly closed 0/27. Overall completion and ETA remain unvalidated. No scope deviation.
