# APP-013 / 3A / P08 / SA1 timing review

**December 26, 2026 · Hold before scheduling.** Neither December 21 attempt ran a Build. The last full-minute entry calculation alone overstates the time available in the previous example by **2 minutes 20 seconds**. There is no confirmed window for another attempt. All times below are relative to credential start unless stated otherwise.

## What took time

The [comparison](timing_margins.py) reads the two latest paired credential and renewal histories from governance `e0be2ec798589fe7ce52be5050fcd03eddb48b03`. It checks file bytes, links the plans, operations, decisions, results and closeouts, and keeps the histories separate. The TR76 and R9 file suffixes identify the December 20 revision. The observations occurred December 21 UTC. See the [derived intervals](timing_margins.json).

| Recorded interval | TR76 / R9 / BQ22 | TR77 / R10 / BQ23 |
| --- | ---: | ---: |
| Credential consent first observed to recording | 68 s | 61 s |
| Credential start to local purge | 60 s | 60 s |
| Purge to renewal consent first observed | 74 s | 97 s |
| Renewal consent first observed to recording | 112 s | 57 s |
| First renewal entry time to result, including 420 s settlement | 426 s | 425 s |
| Renewal result to purge | 1 s | 10 s |
| Renewal purge to qualification consent first observed | 707 s | 1,887 s |
| Qualification start to verified local purge | 61 s | No launch |
| Qualification purge to Build decision recorded locally | 1,238 s | No decision |

- [BQ22](../APP013_P08_SA1_BQ22_COMPLETION_20261221.md) took 13.25 seconds from launch to worker exit. The 61 seconds includes the wait for the entry window to close. The interval to [policy consent](../APP013_P08_SA1_BQ22_POLICY_VERIFICATION_20261221.md) included local package preparation and took 1,060 seconds. The visible policy result followed 29 seconds later. Build approval took another 28 seconds to record once observed. These observations cannot separate every review, response and publication delay. The [Build stopped](../APP013_P08_SA1_BQ22_BUILD_HELD_UNEXECUTED_20261221.md) because evidence was incomplete despite timely approval.
- [BQ23](../APP013_P08_SA1_BQ23_EXPIRED_UNEXECUTED_20261221.json) consent was first observed 616 seconds after the historical cutoff. That is also 796 seconds beyond the revised latest recording point. No dispatch. There is no reliable clock for how long the owner personally took to answer.

## When the existing example breaks

The following uses the [reviewed example](diagnostic_timing.py) for sensitivity only. No historical interval fills a missing measurement.

1. Renewal cleanup in the example finishes at second 1,223. Qualification must be recorded by 1,860. The 637 seconds available include the response and its recording. Historical delays to first observation alone exceeded that budget by 70 and 1,250 seconds. The actual renewals finished earlier at seconds 793 and 769.
2. The example allows a Build decision request only after fresh qualification purge and policy and cleanup-access review, and no earlier than second 3,000. A full entry minute plus the 1,000-second submission reserve permits recording through 3,440. Subtracting all modeled work and cleanup durations from their respective exclusive deadlines moves the limiting recording point to **3,300**. At most five minutes remain from the earliest request to recording. A later request shortens that interval. Publication must also fit before entry.
3. BQ22 recorded at second 3,279, 21 seconds before that example limit. With the slower example qualification purge at second 2,662, only 638 seconds remain to record. Repeating the old 1,238-second handoff would miss by 600 seconds. This is a stress comparison, not a claim that BQ22 missed its deadline.
4. The sample worker, normal cleanup, independent cleanup and purge finish one second before their respective exclusive cutoffs. There are **zero extra whole seconds** at those boundaries. A faster decision alone cannot move entry before the anchor. The model now enforces the [R11 write cap and settlement reserve](../APP013_P08_SA1_IT1_R11_OPERATOR_TEMPLATE_20261221.py.txt) and the backend launch.py rule requiring purge to begin strictly after cutoff. A model fit never authorizes dispatch.

## How to reduce delay

Engineering can preassemble static source comparisons, change lists, cost and risk disclosures, rollback instructions and the decision forms before attendance. Leave identities, decisions and time-sensitive checks unbound. Time the handoff from verified renewal purge through qualification recording, then separately from verified qualification purge through policy review and Build recording. Record the time each decision becomes durable and when the prepared evidence is available. Preserve actual stage order, attendance, cleanup verification, credential coverage, and the full entry minute. No live check follows automatically.

For the next review, use independent elapsed intervals with their provenance. The [25 inputs](auth_diagnostic_results.json) require actual publication delays, renewal substeps, qualification closeout and purge breakdown, policy and decision boundaries and Build submission, observation, normal cleanup, independent cleanup and purge. Git timestamps cannot establish delivery. Both prior Builds were unexecuted. A timed operator rehearsal can measure local overhead. For unobserved provider work, review conservative source-based bounds separately with Debynyhan before relying on them for a first run. Never label assumptions as measurements. If margins are inadequate, revise the proposal for review before starting any clock. Keep authentication in its own later window.

## Verify locally

From the paired governance checkout on `codex/app013-stripe-recovery-20261225` with backend `a7e49284f603c2feddf81751df8c18d01ec43735`, run the following.

```sh
cd APP013_P08_SA1_COORDINATED_20261219
python3 -I -B timing_margins.py --check
python3 -I -B test_timing_margins.py
python3 -I -B test_diagnostic_timing.py
/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -B auth_diagnostic.py --check
```

Expected results include 5 and 11 passing tests and both HOLD messages. Three sequential runs of the last command took 13,941, 12,875 and 13,058 ms on the designated Mac, measured by parent monotonic clock through process exit. These are local verification costs only. The revised diagnostic reproduces all earlier outcomes and adds the timing margins. The prior record remains in `e0be2ec`.

Three read-only reviewers checked the historical receipts and model. The lead integrated and verified the change. Validation passed 48 Python checks, 28 backend diagnostic and deadline checks, six mirrored native tests and 29 governance safeguards plus frozen baseline, paired consistency, architecture and whitespace. No backend, UI or database change. Application lint, build, database and browser QA were outside this timing-only change. No credential access, live session, cloud, payment, customer or production action. Release disabled. Authentication remains unknown. 4/8 accepted, 3A open. No scope deviation.
