# APP-013 / 3A / P08 / SA1 · Polling review

**December 26, 2026 · Local correction ready for review. HOLD before scheduling.** The original entry minute now fits the offline model. Neither the candidate runner nor the new pins are installed. All five decisions remain empty. No activity used credentials, cloud services, payments or customer data. Release remains disabled. AUTH_OUTCOME_UNKNOWN.

## What changed

In the backend [projection](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/0bc93273cc4d7832ec5bc09fbfb06ec759ccac64/evidence/APP-013/p08-polling-review-20261226/poll_projection.py), compare OLD and NEW. On a slow response or a late wakeup, the runner skips an intermediate check only when its successor is already due. It rechecks the deadline, observes immediately at the start and keeps the final target at 1,336 seconds if still pending and within budget. A terminal result still needs ownership, source and registry verification. A pending result cannot establish success. The call ceiling remains 164. The full 60-second entry interval, propagation delay, queue lifetime, runtime, resource limits, cleanup reserves, purge and authorization rules are unchanged.

The disposable mirror verifies the previous projection, changes one runner and updates 33 references in ten manifests. [Review results](polling_results.json) show the five proposed changes among 31 renewal sources and both Build dependencies. Compare the previous [advance review](advance_review.json) and [failure samples](handoff_samples.json). The 417-file archive remains byte-identical. Withdraw this projection to roll back. No provider rollback is required.

## What the simulation proves

Each of three clean runs repeated six cases. The worker uses proof ports, a virtual clock and a fresh operation identity per case. All three runs must match the saved outcomes. Values below are whole seconds relative to the Build entry anchor. Forward verification must finish strictly before 2,700. The last admissible whole second to enter is 59.

| Scenario | Forward checks | Entry | Through verification from entry | Extra whole seconds |
| --- | ---: | ---: | ---: | ---: |
| Previous nominal budget | 164 | 59 | 2,680 needed | −40 |
| Ten-second responses | 135 | 0 | 2,390 | 309 |
| Ten-second responses | 135 | 59 | 2,390 | 250 |
| Mixed response budget | ≤164 | 59 | 2,396 | 244 |

The original stress fixture withheld success until check 164. The new slow fixture makes success available at elapsed second 1,336, independent of how many requests were made. This changes the simulation assumption. The fast final-check fixture still needs all 164 observations. A separate always-pending test verifies one owned cancellation and an unconfirmed outcome. Neither rehearsal predicts when a real Build will finish.

Under full simulated call costs, submission takes 1,000 seconds including propagation. The last status request starts 1,340 seconds after submission. Its response costs ten seconds and the two verification calls cost 40. Normal cleanup takes 184 seconds and independent closeout 96. All private roots were removed. The early success, permission refusal and interrupted cases also matched expectations. Late and duplicate entry failed. The [worker](poll_worker.py) retains the earlier proof procedure in a separate file so the pinned historical worker can still reproduce the original failure.

For mixed responses, allow a call just before 1,336 to occupy ten seconds, then ten for the last request and 40 for verification. This gives 1,396 seconds under nominal caps with no additional scheduling or processing delay. The remaining 244 seconds apply to forward work only. Submission has an earlier deadline and just 140 extra whole seconds. Real scheduler delays, command overhead, internal retries, local work and provider timing remain uncertain. At 245 extra forward seconds the model refuses the last entry.

## Reproduce offline

From the paired focused checkouts on the designated Mac, start at the governance root on `codex/app013-stripe-recovery-20261225`.

```sh
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
(cd ../signmons-backend-r08-recovery && "$PY" -IB evidence/APP-013/p08-polling-review-20261226/poll_projection.py --check && "$PY" -IB -m unittest discover -s evidence/APP-013/p08-polling-review-20261226)
cd APP013_P08_SA1_COORDINATED_20261219
"$PY" -IB advance_review.py --check
"$PY" -IB test_poll_rehearsal.py
"$PY" -IB poll_rehearsal.py --check
```

Expect two backend tests including 13 isolated runner cases, the original six-case baseline, seven review tests and three identical six-case offline outcomes with HOLD. The integrated checks also passed 16 earlier backend projection tests, 28 Node checks, 58 prior governance Python tests, the offline authentication diagnostic, timing checks, 29 governance tests, lint, disposable build, architecture, frozen baseline, cross-repository consistency and whitespace. No UI, application or database path changed. Browser and database QA do not apply.

## Remaining work

Engineering must reconcile the new pins with operational bindings and address the 25 missing duration inputs before proposing attendance. Keep the full decision and cleanup windows. No authority transfers from previous runs. Debynyhan Banks retains review, each separate connected decision and acceptance. The next connected application evidence remains a correlated protected read of the admitted job, then separate signed Sandbox proof clearing the same job's gate once. Walkthrough 4/8 accepted, 3A open. No scope deviation.
