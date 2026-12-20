# TR73 · December 20 on-demand credential review

**Ready for a decision whenever the owner is available.** No clock is running. The [December 19 session](../APP013_P08_TR72_COMPLETION_20261219.md) ended at 8:46:56 p.m. Eastern. Its credential result and cleanup were verified. The separate R6 renewal had no recorded approval or attempt. The [expiration record](TR72_EXPIRED_20261220.json) retires all four IDs. Current access is unknown.

## Owner decision

TR73 would allow one Google Cloud credential check for `debynyhan@signmons.com` with gcloud config-helper requesting 55 minutes of validity. The SDK may authenticate, refresh, retry internally, check metadata or regional access and maintain its persistent cache. Internal request counts are unknown. Process input and output are discarded. After successful exit and verification of stable configuration, one conditional local cache read may confirm expiry strictly beyond 51 minutes after start. Discard the token immediately. Verify the temporary directory is removed and preserve the SDK cache.

No repeat attempt, direct HTTPS, project resource read, SQL, IAM change, qualification, Build, deployment, payment, billing change, customer action or additional spend. Only the credential check and independent cleanup are proposed.

- Confirm availability without another Signmons operator for 122 minutes from recording. No advance appointment. A decision more than eight minutes old at recording cannot be used.
- Start T is two minutes after recording. Admit once during the first minute. Verify worker exit, process group absence, coverage and stable configuration before T+3 minutes. Verify the exclusive lock, ownership, inventory and private directory purge from T+1 until before T+4 minutes.
- A successful check permits review of a separate [IT1-R6 renewal](../APP013_P08_SA1_IT1_R6_REVIEW_20261219.md). Approval would be needed after verified cleanup and before T+5. This can leave only a minute. No automatic follow-up or time extension. Attendance ends at T+120. The [observed missing Build permission](../APP013_P08_SA1_BQ20_POLICY_VERIFICATION_20261219.md) remains a separate issue.

## Review offline

1. Compare the [untimed object](TR73_REVIEW.json) and [local readiness](TR73_READINESS.json). Credential operation `5d03d275-fc30-596b-b422-bffa7168b7d9`. File and canonical SHA-256 `a4b772cbe90caf968cc47176fa35957d6e03f5bbaeb8f8807d7bd232a37f0fa1`. The inherited credentialScopeSha256 pins TR72 source material. It does not transfer approval.
2. From focused governance with backend `6f77aee3afcfe03180ffff0c72667a548a9e9d85`, reproduce the following comparisons before any recording. Inspect the [card](TR73_CARD.md) and [test evidence](tr73_results.json). The test uses disposable synthetic data only.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
shasum -a 256 TR73_REVIEW.json
python3 -I -B check_tr73.py | cmp - TR73_READINESS.json
python3 -I -B test_tr73.py | cmp - tr73_results.json
```

3. Use [on_demand_73.py](on_demand_73.py) and the saved review exactly once after independent confirmation of the owner, time, scope, attendance and current tips. No new review ID. The planner input is APPROVE_TR73_ON_DEMAND_ONCE. Preserve the resulting TR73_schedule.json, TR73_PLAN.json, timed scope, pending worker, independent purge and separate committed credential decision. Require the exact owner response, timestamps, owner, operation, review, source, reservation, authority, derived horizon and scope digest. Verify template SHA-256 `e39596fc6275a1f7c18725004bc37bf95a6c20b7b5f3b8214bbdddf82ea05187` and purge SHA-256 `43c8e3a3f0c8158b03e12981fc18a7db1a45fbb11383432875f1e589a3517695` before substituting the committed decision reference. Never use the synthetic approval or invoke the consumed worker.
4. Reconcile any uncertainty before proceeding. Only after independent cleanup and a verified result can engineering present the new pending renewal from the sealed plan. Use the [separate package](../APP013_P08_SA1_IT1_R6_TR73_EXECUTION_PACKAGE_20261220.json) and [pending template](../APP013_P08_SA1_IT1_R6_TR73_OPERATOR_TEMPLATE_20261220.py.txt) with the TR73-specific plan and decision filenames. Preserve the original R6 limits, no automatic rollback and no retry. No current IAM authority.

Release DISABLED. AUTH_OUTCOME_UNKNOWN. 3A OPEN. Walkthrough 4/8 accepted. No overall ETA inferred. No scope deviation.
