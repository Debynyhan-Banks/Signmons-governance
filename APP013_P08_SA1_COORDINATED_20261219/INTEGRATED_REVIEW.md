# APP-013 / 3A / P08 / SA1 · Integrated operational review

**December 26, 2026 · HOLD before scheduling.** The [package](integrated_review.json) now ties the revised polling runner and the authentication diagnostic to the same projected files. The last full-minute decision record is earlier than the standalone estimate. No operator has been installed, no credential accessed and no live session reserved. Approved spend is zero. Release remains disabled. AUTH_OUTCOME_UNKNOWN.

## Review the evidence

1. Compare the [polling results](polling_results.json) with `review.descriptors`. The [assembler](integrated_review.py) verifies the prior chain and computes full Build, qualification, renewal, credential, policy and authentication records. Five of 31 renewal sources and both Build dependencies change. All 11 pending fields and five decision forms remain empty. Historical locks retain their original purpose. Old operation identifiers are excluded from reuse. The earlier IAM condition remains a comparison for a fresh readback.
2. Check `proof.syntheticBuild` for six cases, including both entry boundaries, interrupted cleanup and permission refusal. The projected 417-file archive remains unchanged. All 31 renewal sources, two dependencies and 14 projected files were checked before and after the private directory changed names to satisfy both fixture harnesses. Release was disabled throughout.
3. Check `proof.syntheticNative` for six passing authentication-only tests with manifest `26301220…`. The [earlier diagnostic](auth_diagnostic_results.json) used `25e77ece…`. Both retain the same admission and cleanup requirements. Separate synthetic guard results distinguish acceptance, refusal and a later server failure. Missing evidence and timeouts remain unknown. The temporary directory was removed. No connected read or provider cleanup was verified.
4. Check `review.timingEvidence` for the field inventory, examples and actual missing-measurements stop. The [integrated timing check](integrated_timing.py) retains the earlier duration checks and intersects entry with the fixed minute enforced by [build_package.admission](build_package.py). No eligibility estimate creates authority.

## The decision deadline

Seconds below start at a hypothetical credential start. The [standalone timing model](diagnostic_timing.py) permits shifting the entry minute up to second 3,560 with a decision recorded by 3,440. The packaged operator closes entry at second 3,480. A full minute starting at second 3,420 needs the 120-second lead, so **record by second 3,300**. This preserves the entire minute even when the modeled submission budget would permit a later start.

| Decision recorded | Seconds of operator entry left | Result |
| ---: | ---: | --- |
| 3,300 | 60 | Fits the illustrative durations |
| 3,301 | 59 | Refused |
| 3,359 | 1 | Refused |
| 3,360 | 0 | Refused |

With the [prior polling assumptions](POLLING_REVIEW.md), qualification purge is at second 2,662. That leaves **638 seconds** for policy and cleanup-access review, delivery, the Build decision and its recording. The example records at 3,180 with 120 seconds to spare. Submission has 140 extra whole seconds and forward verification has 244. The modeled final purge is at 6,215. These margins cannot be pooled. The historical 1,238-second handoff would exceed this example by **600 seconds**. It included technical preparation, so it cannot measure the owner's response time.

## What is still missing

[Historical receipts](TIMING_MARGINS.md) provide seven comparison intervals and five partial or combined intervals. Eight fields have no separate interval. Five more cover submission, observation, normal cleanup, independent cleanup and purge for a Build that never ran. All 25 current measurement fields remain null. Even the old 60-second credential purge cannot stand in for worst-case entry through second 130. The current check stops at `MEASUREMENTS_MISSING`.

**Decision for Debynyhan Banks.** Authorize local preparation and testing of a first-run timing rule for review. Engineering would separate observed elapsed times from explicitly budgeted future operations, enforce source-backed ceilings and preserve both the fixed entry minute and all cleanup deadlines. Recheck available time before each decision and stop on missing coverage, insufficient reserve or uncertainty. Record actual intervals as they become observable. Unbounded assumptions cannot clear a gate. No such rule is adopted here. This would not authorize a session or any connected step.

Engineering must also bind any future operator to an actual verified source commit. Backend `0bc9327` contains a detached projection. The historical renewal template, qualification planner and Build operator still require their earlier sources. Operational source, tool, operator, session, decisions, targets and start remain unbound. A separate connected decision is required for each live scope. The next application proof remains a correlated protected read of the admitted job after a verified Build and separately approved deployment. Separate signed Sandbox proof must then clear only that job's gate once.

## Reproduce locally

Use the paired focused checkouts on the designated Mac. From the governance root on `codex/app013-stripe-recovery-20261225` run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB test_integrated_review.py
"$PY" -IB integrated_review.py --check
```

Expect 11 passing tests and HOLD with missing measurements and unknown authentication. The checker rebuilds and compares the record byte for byte. Its canonical review digest is `2ac5cbd17dd4d6ee2ee2dcb3000d4e62a4f7de115c2c9f5eb0eab63ecbfcf857`.

Additional checks passed for 65 earlier governance Python tests, three polling repetitions, the earlier advance and diagnostic checks, two backend projection tests including 13 isolated cases, 28 Node checks, 29 governance tests, lint, disposable build, architecture, frozen baseline, cross-repository consistency and whitespace. The historical package suite refused the current backend HEAD as intended. In disposable local clones at governance `8a6ae0d` and backend `3acf9ae`, it confirmed six scenarios, the fixed cutoff, concurrency and replay controls. That result applies only to the historical operator. The candidate checks ran separately against the projected files. No browser or database QA applied to this governance-only change.

Three read-only reviews covered source dependencies, measurement gaps and independent authentication evidence. The lead integrated the package. Withdraw the detached review to roll back. Walkthrough 4/8 accepted, 3A open. No scope deviation.
