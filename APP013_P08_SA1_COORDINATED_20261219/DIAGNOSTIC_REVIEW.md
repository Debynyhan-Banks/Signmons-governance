# Signmons diagnostic package review

**December 25, 2026 · APP-013 / 3A / P08 / SA1 · Release disabled**

**Recommendation.** Review the revised input files and keep connected work on hold. The isolated candidate fixes the source mismatch and preserves the approval, payment and cleanup rules. It has no permission to run. The old package still rejects the new code.

The protected job read previously stopped after five seconds despite its eight-second allowance. The corrected reader respects that allowance and earlier cancellation. A timeout alone cannot tell us whether Firebase accepted the operator. We still need a correlated server response for the admitted job before a separate signed Sandbox payment test.

## What was verified

| Check | Evidence and limit |
| --- | --- |
| Application | Reconstructed the original 416-file archive byte for byte, then rebuilt 417 files from the published source. Nine files changed and the checkout-attempt helper was added. Both Dockerfile stages passed the fixture rendering check. |
| Source integrity | Replayed all 13 proposed file changes independently from the original files. They include the application inventory, seven literal changes in two release modules, and 53 digest replacements in ten manifests. All other launch and approval files remain in place. |
| Native check | The historical manifest correctly refused the changed transport. The isolated projection cleared that mismatch and reached the original Mac checkout requirement. The exact checkout was absent here. All 20 restoration hashes matched the local build, dependencies and source. |
| Authority | Matched 31 prior renewal file hashes and 11 prior session file hashes. Four renewal references and both build dependencies would change. All 11 pending build fields remain empty. No decision, session, spend, permission or cleanup verification was created. |
| Installed tools | The declared SDK inventories agree on 1,330 distinct paths and hashes. The Linux workspace cannot attest to the files installed on the designated Mac. |
| Timing | In two estimates the qualification decision had 28 seconds of margin. With 61 seconds through qualification cleanup, a 60-second build entry window fit. With 1,079 seconds through cleanup, no entry fit. The full window missed by 901 seconds. Both estimates use simulated durations. |

[Backend review package](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/tree/9fb796f7ece584e20309c110b1344b731792ab21/evidence/APP-013/p08-sa1-diagnostic-review-20261225) · [Input inventory](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/9fb796f7ece584e20309c110b1344b731792ab21/evidence/APP-013/p08-sa1-diagnostic-review-20261225/build-inputs.json) · [Exact before and after lines](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/9fb796f7ece584e20309c110b1344b731792ab21/evidence/APP-013/p08-sa1-diagnostic-review-20261225/line-replacements.json) · [Verification results](diagnostic_results.json) · [Payment card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md)

## Decision boundary

The only decision under review is whether these exact inputs are suitable for a subsequent operational proposal. Accepting them would start nothing. The original [TR78 review](TR78_REVIEW.md) binds a different backend commit. Do not edit or reuse that approval, the retired qualification, or any earlier clock. Do not copy the substitutions over the historical tools.

1. Engineering must verify the designated Mac paths, pinned interpreter, installed SDK and runtime files. Resolve any difference before proposing an operation.
2. A separate proposal must bind committed operational sources, the four updated renewal references, both revised build dependencies, and the new archive. It must preserve independent cleanup, authority and cost checks and show feasible timing through the last decision. No image or upload digest has been qualified. Keep the hold if the available time cannot cover cleanup.
3. Only after separate authorization could a connected diagnostic correlate the same request marker, guard result, elapsed time and cleanup. A subsequent separately authorized test must prove one matching signed Stripe Sandbox event clears that same job's payment gate exactly once. The client redirect is insufficient.

Debynyhan retains all operational and acceptance decisions. No merge, cloud operation, deployment, secret access, provider request, customer action or billing was performed. To withdraw the proposal, discard the detached review files and their documentation updates. No runtime rollback is needed. Sections 1A, 1B, 2A and 2B remain accepted (4/8). Section 3A remains open. No scope deviation.

## Reproduce the checks

The source commit is `572bb3bc1f813c4428f68cda0534e260ca8eb3ef`. The review package is `9fb796f7ece584e20309c110b1344b731792ab21` and the starting governance commit is `165c89dd7ae392b3066e7b641ff2f028e99c0db9`. Use the full paired recovery checkouts with their history. The source archive is 616,203 bytes with SHA-256 `8bd131b753c55bb6d10b202ffa08a6d906ca987c9f4f468c60bd96bdab0b5518`. This identifies the untransformed source. The archive is reconstructed in memory.

From the governance root, export `SIGNMONS_BACKEND_REPO` to the absolute backend checkout. With existing local dependencies and build outputs, the following commands are offline.

```sh
set -eu
backend="${SIGNMONS_BACKEND_REPO:?Set the absolute backend checkout}"
review=APP013_P08_SA1_COORDINATED_20261219
inputs=evidence/APP-013/p08-sa1-diagnostic-review-20261225
python3 -I -B "$backend/$inputs/verify.py"
python3 -I -B "$review/verify_diagnostic.py" "$backend"
python3 -I -B -m unittest discover -s "$backend/$inputs" -v
python3 -I -B "$review/test_review_controls.py"
python3 -I -B "$review/test_verify_diagnostic.py"
python3 -I -B -m unittest discover -s "$review" -p test_assess_handoff.py
node scripts/frozen-baseline-check.mjs
node scripts/docs-consistency-check.mjs
node --test scripts/frozen-baseline-check.test.mjs scripts/execution-placement.test.mjs scripts/intelligence-alignment-check.test.mjs
export SIGNMONS_GOVERNANCE_REPO="$PWD"
(cd "$backend" && node scripts/check-governance-baseline.mjs && node scripts/architecture-check.mjs && node --test scripts/p08-auth-read-deadline.test.mjs)
```

## Designated Mac check

The designated Mac also has a separate, read-only installation check. Use the original reviewed checkout locations and Python 3.14.2. It hashes only the declared runtime and SDK files and does not invoke the Google Cloud CLI. It cannot authorize a launch.

```sh
/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -B \
  "$HOME/Web Projects/signmons-governance-r08-recovery/APP013_P08_SA1_COORDINATED_20261219/verify_diagnostic.py" \
  "$HOME/Web Projects/signmons-backend-r08-recovery" --check-mac
```

## Verification results

**Observed locally.** All 16 backend review tests passed. One ran 14 original release tests in an isolated mirror, including missing approval, archive drift and cleanup failures. All 10 governance review, 4 timing, 15 protected read and 29 governance regression tests passed. Architecture, frozen baseline, paired consistency and whitespace checks passed. The Mac option refused the Linux interpreter as designed. Browser and database suites were outside this package-only change. These results establish local reproducibility only.
