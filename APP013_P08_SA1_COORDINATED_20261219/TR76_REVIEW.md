# APP-013 / 3A / P08 / SA1 · December 21, 2026

**TR76 is unscheduled. IT1-R9 is available for advance review. Both decisions are empty.** No live action, reservation or clock. [TR75 was consumed and R8 expired](../APP013_P08_SA1_IT1_R8_EXPIRED_UNEXECUTED_20261221.md). The prior reservation ends at **8:51:22 a.m. Eastern on December 21**. This remains the default approval boundary. The [optional early closure](EARLY_CLOSURE_REVIEW.md) is prepared only. It requires a separate owner decision, verified terminal evidence and a committed closure before a fresh TR76 decision. The original end remains recorded in earliestApproval. No scope deviation.

## Read before starting a session

The [untimed proposal](TR76_REVIEW.json) binds the following terms to one new session. The owner can review both stages now. A later TR76 decision would cover only the credential check. R9 still needs a separate decision **after** successful credential verification and independent cleanup.

| Stage | What a future approval would permit | Stop conditions |
| --- | --- | --- |
| TR76 | One gcloud config-helper check for debynyhan@signmons.com requesting 55 minutes of validity. Discard output. One conditional cache read to check coverage strictly beyond minute 51. | No retry. Stop on configuration drift, inadequate coverage, unconfirmed exit or missing purge. |
| IT1-R9 | Replace only the expired IT1-R6 condition for debynyhan@signmons.com on signmons-build@signmons.iam.gserviceaccount.com. The existing SignmonsBuildAccessToken role must contain only iam.serviceAccounts.getAccessToken. Access would expire at minute 116. | At most two owner CLI calls, nine direct HTTPS requests and one policy write. Zero role changes, direct cache reads, service account tokens, retries, automatic rollback or spend. A lost response may still mean the policy changed. Stop on uncertainty. |

The SDK may authenticate, refresh, retry internally, consult metadata and maintain its cache. Internal request counts are unknown. R9 checks project and account identity, permissions, the existing role and the exact old binding. The only proposed title is IT1-R9-384cf308-0095-5d05-a23b-79a547952a65. Preserve unrelated bindings. Require acknowledgement, 420 seconds for propagation and final role, policy and permission verification. Neither step permits qualification, cloud Build or other work.

## Time needed

Allow 122 uninterrupted minutes with no other Signmons operator, measured from a future TR76 recording. The first approval must be at most eight minutes old when recorded. T is two minutes after recording. The [planner](on_demand_76.py) can display the absolute UTC deadlines with `iam_preview(plan)` from the sealed plan. This display never supplies a decision. Show the exact expiry and recording deadline again when reporting actual purge.

| Relative to T | Boundary |
| --- | --- |
| First minute | Single TR76 entry. Confirm worker exit, process group absence and unchanged configuration before minute 3. |
| Minute 1 to before minute 4 | Independent private directory cleanup after exit. Confirm removal and preserve the SDK cache. The owner must wait for verified cleanup before deciding R9. |
| Through minute 8 | Record R9 by this point to retain a full 60 seconds for entry. Leave time for recording. Aim to reply within two minutes of the purge report if proceeding. |
| Strictly before minute 9 | Last possible recording. Entry opens at the later of minute 5 and recording plus 120 seconds. It closes at the earliest of opening plus 60 seconds, approval plus 601 seconds and minute 11. |
| Before minutes 15, 25, 26 and 27 | Policy dispatch, verification, cleanup and independent purge respectively. Preserve the 240-second pre-write reserve. |
| Minutes 116 and 120 | Grant expiry if granted, then attendance end. Credential proof through minute 51 establishes no later Build coverage. |

R8 approval was first observed 631 seconds after purge. Owner submission time is unknown. Advance reading reduces time spent reviewing after purge. The same delay would still fail. No automatic extension or restart.

## Verify without execution

1. Confirm [session](TR76_REVIEW.json) SHA-256 `8aab4c30656aa01a835dff159c2ce2a93ddb9643dc22ad0f366644fa1f83ccc8` and [package](../APP013_P08_SA1_IT1_R9_EXECUTION_PACKAGE_20261220.json) SHA-256 `0a7c76a13a3dbe78997b34a9f804e7e3f67facbbb161b9111329b1b101840133`. The 20261220 file suffix identifies the retained contract revision. Compare the [unbound operator](../APP013_P08_SA1_IT1_R9_OPERATOR_TEMPLATE_20261220.py.txt) functions `advance_terms`, `credential_proof` and `interval` and the [independent closeout](../APP013_P08_SA1_IT1_R9_CLOSEOUT_20261220.py.txt). Never bind or run the operator for review.
2. In the focused governance root, before any actual records exist, reproduce the offline checks below. Expect UNTIMED_REVIEW_ONLY, null decisions and start, reserved false, and both comparisons silent.

```sh
set -eo pipefail
python3 -I -B APP013_P08_SA1_COORDINATED_20261219/check_tr76.py
python3 -I -B APP013_P08_SA1_COORDINATED_20261219/test_tr76.py | cmp - APP013_P08_SA1_COORDINATED_20261219/tr76_results.json
python3 -I -B APP013_P08_SA1_IT1_R9_VALIDATION_20261220.py.txt | cmp - APP013_P08_SA1_IT1_R9_RESULTS_20261220.json
```

3. Review [73 session cases](tr76_results.json), [12 IAM scenarios and 45 refusal checks](../APP013_P08_SA1_IT1_R9_RESULTS_20261220.json) and the [readiness record](TR76_CARD.md). Synthetic evidence only. Release DISABLED. Live configuration, access and credential coverage UNKNOWN. No credential reads, provider calls, IAM actions, SQL, billing, payment, deployment, customer changes or spending.

Engineering completed all four preparation items. The owner retains the first live decision and attendance confirmation. The next observable result, if separately authorized, is a sanitized TR76 result with verified independent purge. Walkthrough 4/8 accepted, 3A OPEN, R1 newly closed 0/27, AUTH_OUTCOME_UNKNOWN. Overall completion and ETA remain unverified.
