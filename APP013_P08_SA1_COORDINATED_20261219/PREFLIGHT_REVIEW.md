# Coordinated Build preflight · December 21, 2026

**Local correction verified. Live execution remains on hold.** The [scope card](PREFLIGHT_CARD.md) records the owner’s approval. BQ22 was retired without dispatch. Its approval, policy result and qualification cannot be reused.

## What changed

[Backend 3acf9ae](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/commit/3acf9aeded35a8bf49d26bb547a38c2114140e69) changes four files under `evidence/APP-013/p08-sa1-release-local-20261129` and the ten dependent manifests. No application, infrastructure or credential change.

1. **Decision.** In transport.py, authorize_native requires an exact owner decision in both modes. The coordinated review now requires `cleanupAuthorityReviewed: true` and `cleanup: REQUIRE_VERIFICATION_BEFORE_GRANTS`. This records the independent review of cleanup rights and requires the runner to verify actual coverage. An earlier `VERIFIED_THROUGH_PURGE` claim is rejected. Human policy visibility and cleanup-rights review still need separate evidence. Software cannot establish the truth of those review fields from their presence.
2. **Before a grant.** In build.py, preflight verifies the active owner, requests one refresh, verifies token and cache coverage through purge, inspects the resources and policies, checks the complete owner permission sets and rereads the bucket fingerprint. The runner saves a short proof in the locked attempt journal, verifies its contents against the current plan and attempt, and checks the remaining time before recording a grant intent. The token and provider responses stay out of the proof. There is no extra provider request.
3. **Enforcement.** In launch.py, each Build grant, Build token request, upload and submission must pass require_preflight before a call reservation. A generic operation has no forward authority. A Build needs its live lock, successful persistence, the same in-memory digest, the correct journal and attempt and both clocks within bounds. A copied journal alone cannot enable another worker.
4. **Recovery.** Independent closeout verifies its own owner token and cache without a second refresh. Existing ownership fingerprints and conditional removal checks still govern cleanup. If the preflight proof is missing or inconsistent after an intent, verified removals can continue. The outcome stays unconfirmed with `PREFLIGHT_UNCONFIRMED`. Unknown ownership still blocks removal. No cleanup can grant new access.

## Reproduce locally

Use the paired focused worktrees on `codex/p06-r08-recovery-20260918`. The replay expects backend `3acf9aeded35a8bf49d26bb547a38c2114140e69` with the pinned SDK files installed. It refuses network, SDK launch, private credential paths and database access. The only permitted child processes are local Git reads. All review inputs use reserved fixture identities for operations and synthetic receipts in memory. The historical files supply read-only shapes and provenance checks.

From the governance root, run

```sh
set -eo pipefail
python3 -I -B APP013_P08_SA1_COORDINATED_20261219/preflight_review.py | cmp - APP013_P08_SA1_COORDINATED_20261219/preflight_results.json
```

From the focused backend root, run

```sh
set -eo pipefail
npm run lint
npm run arch:check
cd evidence/APP-013/p08-sa1-release-local-20261129
python3 -B -m unittest test_release test_qualification test_lifecycle test_integration
```

Inspect [test_release.py](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/3acf9aeded35a8bf49d26bb547a38c2114140e69/evidence/APP-013/p08-sa1-release-local-20261129/test_release.py) and the [ten synthetic results](preflight_results.json). The initial focused run against the prior runner produced 18 failures and two errors across subcases. The corrected focused run passed all six selected tests. The full suite then passed 138 tests. The isolated replay matched byte for byte on two runs. The exact authorization checks used 1,330 installed SDK file pins and both dependency manifests. The SA1 manifest SHA-256 is `16335cf4c964facb6e6e3144134d55ed15ae5723e75d69046f4f16de364b8d7b`.

| Simulated situation | Observed |
| --- | --- |
| Success and competing entry | One submission in each scenario. The competing worker was excluded. All owned memberships were verified absent. |
| Inadequate coverage, unclear policy, incomplete rights, missing proof, insufficient time, replaced attempt | Zero grants and zero submissions in all six. Independent recovery also refused the foreign attempt. |
| Interruption with intact or missing proof | Both independent workers removed verified grants and submitted nothing. Missing proof retained a residual. Neither run claimed a successful Build. |

The maximums remain 40 CLI calls, 220 direct HTTPS requests, two cache reads, zero SQL, one refresh and one submission. The ceiling includes the existing cleanup reserve. The successful fixture used 24 CLI, 43 HTTPS and two cache reads. These counts describe simulation only.

## Remaining decision

Do not start a live session from this checkpoint. A fresh local review would need to bind any future planner, qualification, IAM review and Build decision to the new source and hashes. Historical planners and templates remain unchanged. The prior quota finding concerned one principal at one time. Current access, credential coverage, grant propagation, actual cost and cleanup are unknown. No operation, new access, spending authority, release adoption or deployment was created. If the local correction is withdrawn, revert its code and pins together and keep the release disabled.

APP-013 / 3A / P08 / SA1. Four local items complete. Walkthrough 4/8 accepted, 3A OPEN, R1 newly closed 0/27. Release DISABLED. AUTH_OUTCOME_UNKNOWN. Overall completion and ETA remain unverified. No scope deviation.
