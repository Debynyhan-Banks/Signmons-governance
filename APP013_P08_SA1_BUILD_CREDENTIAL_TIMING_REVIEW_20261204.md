# Build credential timing review

APP-013 / 3A / P08 / SA1. Backend e01ef47 and build repair package 0d3e4d5. This is read-only local preparation. No credential action was approved or performed. The previous TR54 result verified only a 40-minute lower bound for another operation. It cannot be reused for this Build.

The exact Build needs an existing company user token whose cache value matches the immediately preceding owner token command and whose expiry is strictly later than the build's purge. Both main and independent cleanup use the current source checks. The frozen Build envelope is 3,480 seconds from its launch S_B. Google documents one hour for a regular user access token. A 58-minute Build thus leaves less than two minutes for renewal-to-launch if the token is issued at renewal start. Future expiry must be verified, not inferred from token type, command success or an assumed full lifetime.

## Candidate bounded credential procedure

After the repair and build qualification have supplied the exact Build plan and independently reviewed scope, consider a fresh company credential check at R = S_B − 90 seconds. The candidate SDK argv is the reviewed TR54 command with only its threshold changed:

`/opt/homebrew/bin/gcloud config config-helper --account=debynyhan@signmons.com --min-expiry=3570s --format=json --quiet --verbosity=none`

The pinned SDK accepts this within its 0s to 1h duration range, and conditionally refreshes when the cached expiry is at or below now plus the threshold. This threshold does not request a longer token lifetime. It can reuse sufficient credentials or refresh, with SDK internal authentication, cache and retry count UNKNOWN. A shorter-than-normal result or timeout can stop the path. Discard all SDK standard streams at OS level, require owned exit and configuration comparison, then permit one bounded, immutable company cache check against S_B+3480. Retain only the fixed coverage result and cutoff, not actual expiry, cache token, SDK output or private config. Build rechecks current token-to-cache equality and the same purge horizon.

The old four-minute credential closeout window cannot be reserved before this Build. The existing 60-second command, three-second group cleanup and eight-second one-cache test allow up to 71 seconds before local preparation/verification overhead. At R = S_B − 90 this leaves at most 19 seconds for overhead and independent cleanup and proof binding. A theoretical one-hour token beginning at R leaves only 30 seconds of lifetime margin if S_B stays fixed. This is a conditional candidate, not a demonstrated feasible execution timeline. Before issuing a live review, establish a tested bounded dispatch and closeout schedule, pre-stage the separately reviewed Build plan and applicable decisions, confirm the complete Build and purge fit the IAM expiry and owner availability, and refuse dispatch on any late/insufficient credential result. If these exact prerequisites cannot fit, report the blocker and separately propose an in-Build near-hour conditional refresh using its existing token and cache boundary. No implicit retries, forced login, service account impersonation, or code changes are authorized here.

## Evidence and next decision

Source: SA1 transport.py owner token and cache branches, contract.py Build offsets, and the installed SDK config_group config_helper and credential store. Inputs to an executable review remain unknown: exact Build receipt and fixed start, owner readiness, IAM condition expiry, actual company token coverage and proof of the shortened cleanup window. The implementer prepares that exact timed packet only after the downstream check and clock proof. Owner retains separate credential and Build decisions. Success requires an observed sufficient expiry bound, exact independent credential cleanup, and a subsequent live Build preflight. Release DISABLED. AUTH_OUTCOME_UNKNOWN. Accepted 4/8, 3A OPEN, R1 newly closed 0/27. No scope deviation.

Source on user credential lifetime: https://docs.cloud.google.com/docs/authentication/token-types.
