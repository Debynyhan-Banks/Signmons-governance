# APP-013 / 3A / P08 / SA1 · Continuous qualification and Build rehearsal

**December 26, 2026 · Ready for offline review. HOLD before attendance.** One synthetic qualification now feeds one simulated Build and its independent cleanup on the [disabled package](DISABLED_PACKAGE.md) schedule. The [saved result](continuous_results.json) uses governance `697d087` and backend `b127e25` on `codex/app013-stripe-recovery-20261225`. No live operator, session, decision, provider call, spend or change to the release. AUTH_OUTCOME_UNKNOWN.

## What the run proves

The older proof used a qualification start of 1,980 seconds. The new [worker](continuous_worker.py) uses 1,778 on the proposed first-run clock. The old check rejects the resulting 562-second gap because it expects exactly 360. The new [proof-only gate](continuous_gate.py) measures the minimum 360 seconds from the scheduled purge deadline. It tests 359 and 360 explicitly. The original check and historical evidence remain intact.

| Event | Seconds from virtual start |
| --- | ---: |
| Qualification entry at the last eligible second | 1,837 |
| Collector stamps the receipt | 2,677 |
| Qualification purge completes | 2,857 |
| Qualification purge deadline | 2,858 |
| Policy check completes | 3,037 |
| Simulated decision recorded | 3,277 |
| Fixed Build minute opens | 3,420 |
| One simulated entry | 3,479 |
| Submission completes | 4,479 |
| Observation completes after 135 forward polls | 5,869 |
| Normal cleanup completes | 6,053 |
| Independent cleanup completes | 6,149 |
| Local purge completes | 6,209 |

The [review](continuous_review.py) rechecks the 25 ordered intervals and transcript. The first 13 fields are synthetic budget inputs. The projected worker supplies the last 12 transitions, including simulated reviews and waits. The target, resolved inputs, source, archive, request and registry digest are checked throughout. Temporary proof trees and one-use seals are removed. The check compares normalized results while each replay creates fresh synthetic identifiers. Cleanup evidence covers fixtures only. The synthetic Build plan's dollar limit is a schema value. Approved spend is zero.

Negative checks cover changed inputs, wrong target, missing policy or cleanup evidence, replay, simultaneous attempts, late entry, clock disagreement and timeout cleanup. The independent tester found an early monotonic clock edge and a mutable schedule reference. Both clocks must now be within the original minute and the schedule is copied into immutable intervals. Both fixes passed retesting.

## What still blocks a connected run

The [audit](continuous_sources.py) checks 62 backend paths. Of the 31 renewal sources, 26 match the projection. Five differ under `evidence/APP-013/p08-sa1-release-local-20261129/` — `artifact.py`, `build-inputs.json`, `build.py`, `contract.py` and `source-manifest.json`. Both Build dependency manifests differ as well. These are expected differences between the proposed 14-file projection and the focused checkout. The projection exists only in a disposable directory during the proof.

Engineering's next reviewable result should be a disabled, committed candidate whose actual renewal and Build dependencies match its source manifest. Preserve all historical pins and do not install an active release. Connected use would also require bound operator and tool identities, authenticated same-session receipts, durable one-use controls and measured timing enforcement through cleanup. The synthetic operator has no live watchdog. The [first-run margins](FIRST_RUN_TIMING.md) remain tight. There is one second of renewal recording margin in the all-limits case. No attendance request is pending.

## Reproduce

From the paired focused governance root run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB -m unittest discover -s . -p 'test_continuous*.py'
"$PY" -IB continuous_review.py --check
```

Expect 17 tests and a byte-identical replay with HOLD and AUTH_OUTCOME_UNKNOWN. Compare `simulationSha256` with `09f9f9f1f74f71723daf59d65f436859e028cee848f6da61e4ad6f3f9ef8fc04`. Inspect `result.stageEnds`, `timing.status`, `sourceAudit.renewalSources`, `sourceAudit.buildDependencies` and `sourceAudit.activationGaps`. The operational identities remain null.

Two implementers worked in parallel on the worker and the source audit with its tests. The lead integrated the gate, timeline, regression tests, evidence and handoff. The independent tester repeated the combined check, 17 tests and 213 additional negative cases after fixes. No fallback. Prior timing, operator, integration, advance, polling, diagnostic and projection regression suites passed. The 28 Node checks, 29 governance tests, lint, disposable backend build, architecture, frozen baseline, paired consistency and whitespace checks passed. Browser and database QA were inapplicable to this offline tooling change.

Withdraw the standalone proof to roll back. Debynyhan Banks retains acceptance and separate connected decisions. Walkthrough 4/8 accepted, 3A open. A verified Build and separately approved deployment still precede the protected read of the admitted job and separate signed Sandbox proof on that job. No scope deviation.
