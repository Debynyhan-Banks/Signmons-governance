# APP-013 / 3A / P08 / SA1 · Committed disabled candidate

**December 26, 2026 · Local review ready. HOLD before scheduling.** The [candidate](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/tree/566de6765a5a1735cd2ada3293ab40e347a46863/evidence/APP-013/p08-disabled-candidate-20261226) closes the seven source differences identified in [continuous review](CONTINUOUS_REVIEW.md) for this candidate only. The historical release paths remain unchanged. Release DISABLED. AUTH_OUTCOME_UNKNOWN.

## Evidence

| Check | Result |
| --- | --- |
| Source identity | Backend `566de6765a5a1735cd2ada3293ab40e347a46863` on `codex/app013-stripe-recovery-20261225`, governance inputs `47ab516aae5fbdfa43923e6ddf4f79c04ac961f5` |
| Renewal sources | 31 of 31 match. The five changed files are artifact.py, build-inputs.json, build.py, contract.py and source-manifest.json |
| Build dependencies | Both HTTPS and native entry manifests match |
| Linked sources | All 413 repository references across ten manifests match. Of these, 53 use candidate files and 360 refer to 104 unchanged files |
| Application | All 417 entries agree with the committed sources. The deterministic 616,203-byte archive retains its original digest and excludes all evidence paths |
| Continuous rehearsal | One synthetic receipt, one simulated submission, 135 polls, verified fixture cleanup and purge |
| Native authentication rehearsal | Six tests passed on the same files with a separate synthetic clock. No connected opening observed |

The [reviewer](candidate_review.py) verifies the Git inventory, modes and exact working bytes. It uses the prior disposable fixture layout, writes the 14 files read from the candidate commit at their reviewed relative locations, and verifies unchanged inputs against that same commit. The two compiled policy files use pinned local output hashes. The pre-existing local parser package is version checked. These runtime inputs are separate from the source commit. Both rehearsals check the same 146 files before and after use. The private directory is removed even on failure.

The [saved result](candidate_results.json) maps the 33 renewal and Build paths under `sourceLocations`. Compare `candidateFiles` with the earlier polling projection. Inspect `links`, `continuous.result`, `syntheticNative` and the empty operational identities. The candidate is separate from the historical operator, which still expects its earlier sources. The prior refusal remains valid.

## Reproduce offline

Use the focused pair with the reviewed local dependencies installed. From the focused governance root run

```sh
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB -m unittest discover -s ../signmons-backend-r08-recovery/evidence/APP-013/p08-disabled-candidate-20261226
cd APP013_P08_SA1_COORDINATED_20261219
"$PY" -IB test_candidate_review.py
"$PY" -IB candidate_review.py --check
```

Expect nine backend tests, nine governance tests and a byte-identical HOLD result. The simulation digest is `c3d0c5c35a4c709fce0c431259ebf64045543c0917a85559d137a06931ad83ff`. Earlier continuous, timing, operator, integration, polling, advance, diagnostic and projection regressions passed. The 28 Node tests, 29 governance tests, lint, disposable backend build, architecture, frozen baseline, paired consistency and whitespace checks passed. No browser or database path changed.

Two implementers owned candidate validation and dependency verification with their respective tests. The lead assembled the candidate, coordinated the two rehearsals and recorded the evidence. The independent tester identified a missing destination check in the staging helper. The final version checks private root ownership, location, source identities and destinations before any copy. Independent retesting passed all 18 new tests, the replay and 323 negative cases. No fallback.

## Review boundary

Engineering's next local result should bind the disabled operator and closeout checks to the candidate commit and exact source locations, with refusal on stale or mixed inputs. Retain separate session authority, durable one-use ownership and authenticated elapsed-time checks through cleanup as prerequisites for connected use. No live measurements or fresh permissions were obtained. No connected session, payment, Build, deployment or spend was authorized or performed. Withdraw the separate review and candidate to roll back.

Debynyhan Banks retains connected decisions and acceptance. Walkthrough 4/8 accepted, 3A open. A verified Build and separately approved deployment still precede the protected read of the admitted job and separate signed Sandbox proof on that same job. No scope deviation.
