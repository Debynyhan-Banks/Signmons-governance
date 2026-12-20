# APP-013 / 3A / P08 / SA1 · Integrated renewal rehearsal

**The delayed renewal passed end to end offline.** The [approved section](RENEWAL_INTEGRATION_CARD.md) is complete. A disposable, proof-only successor used the pinned operator and independent purge code. No active appointment, live session, credential read, SDK execution, Google Cloud call, IAM write, SQL, deployment, billing, payment, customer action or spend. TR74 is consumed. IT1-R7 and dependent operations stay retired. No scope deviation.

## What changed

[Integration](renewal_integration.py) verifies the private session and fresh decision against the reviewed [timing module](renewal_timing.py). It derives a worker and closeout in memory from byte-checked sources. Exact replacements must match their expected counts. The proof decision binds the session, credential evidence, original plan, timing, derived code and one-use admission. Entry rechecks the seal before and after source verification and consumes it before creating worker files. Checks before each simulated command and the policy exchange use the revised preliminary cutoff. The original policy dispatch, propagation, cleanup, qualification, Build, grant and attendance deadlines remain fixed.

The [test](test_renewal_integration.py) runs the existing credential fixture and purge, then the successor preflight, worker, policy parsing and replacement, seven-minute wait, readback, independent local purge and qualification candidate validation. The exercise uses temporary files, synthetic project and account identifiers, mock configuration, clock, CLI and HTTP. It checks the original source and SDK file hashes without running the SDK. Historical templates and release binding are unchanged. No real decision is written. Only a stage name, window and empty decision are exposed by the handoff.

## Measured and simulated times

The [expired record](../APP013_P08_SA1_IT1_R7_EXPIRED_UNEXECUTED_20261220.json) established 382 seconds between credential purge and first observation of the reply. Actual send time is unknown. The simulation adds 20 seconds to record the decision and 120 seconds of preparation. T is the simulated credential start. The existing credential fixture purges at T+61, one second later than the historical purge. That moves this example one second later than the [standalone timing proof](RENEWAL_TIMING_REVIEW.md).

| Simulated event | Seconds from T |
| --- | ---: |
| Credential purge | 61 |
| Separate renewal decision observed / recorded | 443 / 463 |
| Entry window including both endpoints | 583–642 |
| Tested entry | 642 |
| Policy dispatch / exclusive cutoff | 768 / 900 |
| First readback after response and 420-second wait | 1198 |
| Worker completion and independent purge | 1236 |
| Original purge deadline / qualification start | 1620 / 1980 |

The simulated write had **132 seconds** to spare. Purge finished 384 seconds before its deadline. The 60-second entry and 240-second preliminary reserve still bound the operation. This test cannot guarantee live latency. Credentials cover the simulated qualification horizon only. No qualification or Build was launched.

## Review and reproduction

1. Inspect [sanitized results](renewal_integration_results.json). Two independent runs matched byte for byte. All 12 scenarios completed, including 13 credential cases on the full path and 31 expected refusals across the integration suite. The success path used two simulated commands, nine simulated HTTP requests, one simulated policy change and no role write. Source checks covered 31 backend files and 882 SDK files.
2. Check that late entry, expiry during preflight, clock drift, altered session and authorization, missing project fields, null policy, changed role or policy, dispatch cutoff, active worker lock, missing exit confirmation, replay after purge and altered receipts cannot advance. Interruption and unreadable acknowledgement preserve UNKNOWN write status even when later readback is favorable. Both block handoff. No automatic retry or rollback. The checked-in test uses temporary proof roots and isolated Python. The first credential run stopped because the narrower post-credential audit hook rejected a required read-only Git diff. Restoring the established two-stage audit order resolved this. Both stages prohibit network, SDK, credential store and database access.
3. In the focused governance checkout with backend 6f77aee3afcfe03180ffff0c72667a548a9e9d85 beside it, run the offline comparison below. Governance input revision bce572529b83a709378b19770988f85d0d00d2bf. A successful comparison is silent.

```sh
set -eo pipefail
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B test_renewal_integration.py | cmp - renewal_integration_results.json
python3 -I -B test_renewal_timing.py | cmp - renewal_timing_results.json
```

4. Python compilation and tabnanny passed. Timing comparison included the competing reservation and admission cases and 51 refusals. R7 validator reproduced 38 transactions, seven entries and 80 history checks from b44c621. Build timing, session and owner outputs matched. All 133 backend tests passed, along with lint, disposable offline Nest build and Prisma generation, architecture, both repository baselines, governance consistency, 25 safeguards and whitespace checks. No browser or database path changed.

## Readiness and remaining work

December 20, 2026 at 15:59 UTC. Engineering verified the local interfaces and gates above. The integration accepts simulated decisions only. Real authority, actual credential configuration, effective permissions, current grant state, service availability, real latency and cleanup access remain UNKNOWN. Existing live templates enforce the old timing. Reusing these test files as a live worker is prohibited. Release DISABLED.

Owner review is next. The remaining decision is whether to adopt the tested rule in a fresh, unbound operational package for review. Engineering would need to bind actual identity checks, decision provenance and independent process closeout to the same timing rule and verify the exact package before proposing any attended action. No repeat timing study is needed. No live action, grant, spend or scheduling is authorized. Each future live stage still requires fresh, separate approval.

AUTH_OUTCOME_UNKNOWN. 3A OPEN. Walkthrough 4/8 accepted. R1 newly closed 0/27. Overall completion percentage and ETA remain unvalidated.
