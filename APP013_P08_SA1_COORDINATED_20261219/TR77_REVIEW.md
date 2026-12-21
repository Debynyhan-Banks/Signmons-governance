# APP-013 / 3A / P08 / SA1 · TR77 and IT1-R10 review

**Prepared locally on December 21, 2026. Neither step is authorized or scheduled.** The [joint review](TR77_REVIEW.json) has two empty decisions. The [readiness report](TR77_readiness.json) shows no reservation, start, credential access, provider calls or approved spending. The [scope card](TR77_CARD.md) records local approval.

## First decision

The earliest time to approve TR77 is **9:45:57 a.m. Eastern on December 21** (14:45:57 UTC). That is when the [TR76 reservation](TR76_PLAN.json) ends. No need to hit that second. The owner can choose a later start and must be available without another Signmons operator for 122 minutes from recording. No early closure. An earlier answer cannot be held for later execution. Engineering must verify the current branch tips, empty reservation, source, installed files, command and timing before proceeding.

A separate, timely TR77 decision would permit **one credential check only** for debynyhan@signmons.com. The proposed command uses gcloud config config-helper with a 55-minute minimum expiry, prompts and logging disabled, output discarded, and at most one conditional local cache read to verify coverage strictly through the qualification deadline. The SDK may authenticate, refresh credentials, retry internally, consult metadata and maintain its persistent cache. No direct HTTPS requests, resource queries, SQL, IAM, Build, automatic retry or extra spending. Verify process exit, group absence, unchanged configuration and private cleanup. Preserve the SDK cache. Stop on any uncertainty.

## Advance review of the second decision

Only after a successful credential result and independent purge can the owner decide on IT1-R10. Engineering must show the absolute proposed expiry and decision cutoff when reporting that purge. The [renewal package](../APP013_P08_SA1_IT1_R10_EXECUTION_PACKAGE_20261221.json) and [predecessor evidence](../APP013_P08_SA1_IT1_R10_PREDECESSOR_20261221.json) replace the stale R6 assumption with the [last verified R9 grant](../APP013_P08_SA1_IT1_R9_COMPLETION_20261221.md).

| Condition | Exact proposal |
| --- | --- |
| Account | signmons-build@signmons.iam.gserviceaccount.com in Signmons |
| Member and role | user:debynyhan@signmons.com under projects/signmons/roles/SignmonsBuildAccessToken with only iam.serviceAccounts.getAccessToken |
| Existing row | IT1-R9-384cf308-0095-5d05-a23b-79a547952a65 expiring December 21 at 9:41:57 a.m. Eastern. Check for exactly that expired binding. |
| Proposed replacement | IT1-R10-25538e4f-b83e-5962-840b-182db5e99a93 expiring 116 minutes after the credential start. Preserve every unrelated entry. |
| Limit | Two owner CLI calls, nine direct HTTPS requests including at most one conditional policy write, no direct cache read or SQL. No role edit, service account token minting, rollback, retry or additional spending. |

The [operator template](../APP013_P08_SA1_IT1_R10_OPERATOR_TEMPLATE_20261221.py.txt) verifies project, identity, existing role, permissions, policy and matching etag before any write. Already sufficient access ends without a write. An absent or different condition does not permit adding access. After an acknowledged replacement, allow 420 seconds for propagation and verify the role, policy delta and effective permissions. The temporary permission would allow the member to obtain Build-account tokens. Expiry can leave a policy row. A lost response may still mean the write occurred. Preserve UNKNOWN and reconcile separately. The [independent closeout](../APP013_P08_SA1_IT1_R10_CLOSEOUT_20261221.py.txt) removes verified temporary local files after worker exit. It does not revoke access.

## Timing

T is the credential start, 120 seconds after recording the future TR77 decision. At recording the approval may be at most eight minutes old. The [planner](on_demand_77.py) uses one exclusive reservation. Neither a missed window nor a failed attempt creates a new one.

| Relative to T | Boundary |
| --- | --- |
| First minute | One credential entry. Confirm worker exit before minute 3 and independent purge from minute 1 to before minute 4. |
| After verified purge | A fresh IAM decision must follow the purge. Record by minute 8 for the full entry minute, strictly before minute 9 for any entry. Time spent recording counts. |
| Minute 5 or later | Entry opens at the later of minute 5 or 120 seconds after IAM recording. It closes at the earliest of 60 seconds later, 601 seconds after approval or minute 11. Preserve 240 seconds for pre-write checks. |
| Before minutes 15, 25, 26 and 27 | End policy dispatch, verification, cleanup and independent purge respectively. |
| Minutes 33 to 51 | Proposed qualification horizon only. A new reviewed plan and separate decision would be required. |
| Minutes 57 to 115 | [Build review](PACKAGE_REVIEW.md) offsets only. Credential coverage through minute 51 proves no Build coverage. BQ22 stays retired. |
| Minutes 116 and 120 | Proposed grant expiry and attendance end. |

## Offline evidence and reproduction

[Credential tests](tr77_results.json) cover 77 cases. Short coverage, nonzero exit and interruption all blocked the IAM handoff. Concurrent reservations had one winner. [IAM tests](../APP013_P08_SA1_IT1_R10_RESULTS_20261221.json) cover 12 scenarios and 52 refusal checks. They preserved the unrelated binding, rejected R6, changed members, wrong expiry and unexpired R9, and kept an interrupted or unacknowledged write uncertain. A successful synthetic case used two CLI calls, nine HTTPS requests, one policy replacement and zero role changes. No external action was performed.

From the focused governance root with backend [3acf9ae](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/commit/3acf9aeded35a8bf49d26bb547a38c2114140e69) and the reviewed SDK files, before any live records exist, compare the saved outputs. Each command should exit successfully without differences. Never run the pending operator for review.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B test_tr77.py | cmp - tr77_results.json
python3 -I -B check_tr77.py | cmp - TR77_readiness.json
python3 -I -B ../APP013_P08_SA1_IT1_R10_VALIDATION_20261221.py.txt | cmp - ../APP013_P08_SA1_IT1_R10_RESULTS_20261221.json
```

The [checks](check_tr77.py) verify the runtime, command, filtered SDK settings and 1,330 distinct installed SDK files. The [credential rehearsal](test_tr77.py) uses mock process and cache results. The [renewal rehearsal](../APP013_P08_SA1_IT1_R10_VALIDATION_20261221.py.txt) uses synthetic responses and private disposable roots. The prior session’s early closure was specific to TR75. TR77 derives the ordinary credential template from TR75, refreshes its source reference and requires TR76 to finish. Actual credentials, policy, current permissions, provider behavior, propagation and real cleanup remain UNKNOWN.

Release DISABLED. AUTH_OUTCOME_UNKNOWN. Walkthrough 4/8 accepted. 3A OPEN. R1 newly closed 0/27. Overall completion and ETA unverified. No scope deviation.
