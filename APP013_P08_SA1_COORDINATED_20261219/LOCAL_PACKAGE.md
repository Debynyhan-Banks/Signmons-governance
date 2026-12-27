# APP-013 / 3A / P08 / SA1 · Consolidated local package

**December 26, 2026 · Stop for review.** The [approved section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md) fixes one local package. Debynyhan Banks agreed to change the workflow and pursue the diagnostic image. The decision covers local implementation and verification only. No live operation, installation, provider access, customer data, booking, billing, deployment or spend. Release DISABLED. AUTH_OUTCOME_UNKNOWN.

## Decision and evidence

The [November protected read](../APP013_P08_R72_CLOSEOUT_HANDOFF_20261129.md) timed out without a correlated response. The [December Build](../APP013_P08_SA1_BQ22_BUILD_HELD_UNEXECUTED_20261221.md) never started despite timely approval. The preflight ordering correction is local. The live permissions and runtime outcome are unknown. Neither earlier approval is reusable.

**Escalation remains open.** The previous engineering checkpoints 6fe060e and 3d9154f, and this owner-approved response to the stall, produced zero connected observations. The next measurable infrastructure result is one source-verified Build with registry digest and verified cleanup. A separately authorized staging deployment must precede the exact admitted job GET with correlated revision, request ID, guard entry, exit, HTTP result and cleanup. A separate matching signed Sandbox event must clear that same job's payment gate once. Walkthrough acceptance remains 4/8, 3A open. Overall MVP percentage and date remain unverified.

**Smallest decision for Debynyhan Banks.** Authorize staging the verified 14 replacements at their native relative paths in an isolated, disabled backend revision and binding the local operator inputs to that revision for review. Preserve the historical operator, release binding and original checkout. Require the actual native source checks to pass or report their first specific refusal. The alternative is to hold. Repeating the old request cannot guarantee a correlated guard result. No further standalone rehearsal, release activation or fresh attendance request follows from this checkpoint.

- The [native transport](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/566de6765a5a1735cd2ada3293ab40e347a46863/evidence/APP-013/p08-sa1-release-local-20261129/transport.py#L211-L246) checks working files and committed bytes at the same paths. The [historical renewal](../APP013_P08_SA1_IT1_R11_OPERATOR_TEMPLATE_20261221.py.txt) fixes the original checkout and source 3acf9ae. Staging in isolation must explicitly reconcile those bindings. The history cannot be silently repointed. The current [disabled candidate](CANDIDATE_REVIEW.md) stores replacements under a separate tree.
- The [entry](local_package.py) verifies the committed inputs, builds a deterministic patch and applies it to a private bare Git index at backend 566de6765a5a1735cd2ada3293ab40e347a46863. Every changed path, mode and output blob is verified against the candidate. Only temporary Git objects are written. The projected tree 5d1b04d950771a3c78ced98f30dd4de8d0fd5d54 is a content identifier for that base plus the patch. No operational commit, release image or launch authority exists. Later instruction changes alter the full tree. Keep the verified paths and re-evaluate the actual revision.
- [Results](local_package_results.json) bind governance 3d9154f1ba4acb0e3f2274b7c2a50c3b7dc2919f, 14 replacements, 413 links, 31 renewal inputs, both Build dependencies and the 417-file archive. The five [review forms](ADVANCE_REVIEW.md) remain blank. Reuse static terms and review fresh evidence separately for credentials, renewal, qualification, policy and cleanup access, and Build. The proposed dollar is unapproved. No scheduling. Historical windows are closed.
- [Clock enforcement](package_clock.py) samples actual wall and monotonic time for the two private worker processes. It stops pending work at its limit, checks elapsed time on completion and reserves later cleanup in the supplied horizon. All 25 stage limits remain first-run proposals. This does not measure provider latency, adopt new live timing rules or supervise a live session.
- [Handoff](package_handoff.py) authenticates the stopped attempt and consumed claim, seals the private synthetic payload and consumes it once. The saving process exits. A replacement [worker](package_worker.py) receives only the identity and a caller-held random key for recovery. The existing journal, cleanup reservation and readbacks control exactly what can continue. All four interrupted or expired fixtures completed cleanup with zero new forward calls. Both observation cases remained BUILD_UNCONFIRMED. The two BUILT labels are prior synthetic outcomes. Replay was refused and temporary roots were removed.
- This protects replacement after a completed save while the parent retains the key and directory on the same boot. Loss of the parent, key, directory or interrupted recovery still leaves an unknown outcome. No automatic retry. No new credential store or generic recovery service.

## Verification

From the focused governance root on the designated Mac with its existing dependencies, run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB -m unittest discover -s . -p 'test_package_*.py'
"$PY" -IB test_operational_proposal.py
"$PY" -IB local_package.py --check
set -o pipefail
"$PY" -IB local_package.py --patch | shasum -a 256
```

Expect 14 package tests, six workflow and proposal tests, a verified HOLD and patch SHA-256 a2cd6dd83587c623171de43b7af2e0c42198f4b3a4c2a868df216829c3d648f9. The JSON SHA-256 is 969b51456a7468c58cae489f5fbf74cc41710d91468bdc4ff04fc3ab3cfc175c. Inspect the five sets of pending evidence and four fixture results. The patch command prints a diff only. Do not apply it to the historical worktree.

Two implementers owned the clock and handoff with their tests. The lead integrated the source package, workers, rules, local task and evidence. A separate tester decoded the patch, checked Git applicability without changes, independently reconstructed the same tree, verified the forms and four results, checked 25 exact finishes and 75 pending refusals and tested the five instruction blocks. No fallback. An initial output name collided with historical package_results.json. The lead restored its exact original bytes, renamed the new output and verified no historical diff. The tester caught a delegation wording regression. All six tests and 30 independent deletion checks passed after correction.

Additional passed checks include 14 recovery, five interruption, 13 bound and nine candidate governance tests, recovery and authentication replays, nine backend candidate and 13 Node diagnostic tests, lint, isolated offline Prisma and Nest build, architecture, frozen baseline, paired consistency, 29 governance tests and whitespace. No UI or database behavior changed. No browser or database test ran.

The five repository instruction blocks and the local automation prompt now require multiagent development, independent testing and escalation after two consecutive engineering checkpoints without connected progress. The local task prompt SHA-256 is 413873f08a5d10cab91d5f87e34e6d3fd38fff91efe410ef1e1ad9243218c886. The task remains active on its existing weekday schedule. The saved file was parsed and checked locally. Scheduler pickup is unobserved. Rollback withdraws the package and reverts the paired workflow changes and local prompt together. No scope deviation.
