# APP-013 / 3A / P08 / SA1 · Isolated source staging

**December 27, 2026 · Source checks passed. Stop before operator changes.** Debynyhan Banks approved the staging decision in the [local package](LOCAL_PACKAGE.md). The [card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md) covers one local revision and verification. No installation, executed historical operator, live admission, credential access, IAM change, provider traffic, payment, customer action, cloud Build, deployment or spending. Release DISABLED. AUTH_OUTCOME_UNKNOWN.

## What changed

The focused pair on `codex/app013-stripe-recovery-20261225` started at backend `cc1cbc47bb8eeb0ab2fec616aa6551e71fa017d1` and governance `96bdf79a13b5144bd1907e3d5ab9b7bd4b52348b`. The lead created a detached worktree of the same backend, `signmons-backend-sa1-stage-20261227`, beside the paired worktrees. It contains exactly the 14 replacements from the reviewed patch. The existing release checkout and its original tools remain intact.

| Verified item | Result |
| --- | --- |
| Detached local tool commit | `0a1e6261b257cd28288d006642678f87eb693a1f` |
| Parent from the original review | `566de6765a5a1735cd2ada3293ab40e347a46863` |
| Exact expected Git tree | `5d1b04d950771a3c78ced98f30dd4de8d0fd5d54` |
| Application input | `572bb3bc1f813c4428f68cda0534e260ca8eb3ef`, 417 files, 616,203 archive bytes |
| Local source inputs | 31 renewal files, both Build dependencies and 52 committed source checks matched |
| Native validators | Release manifest, authority sources, qualification manifest and locked qualification sources passed |

The [source checker](stage_native.py) runs the unmodified validators in a separate Python process and checks the files against committed bytes. The [restoration check](https://github.com/Debynyhan-Banks/signmons-calldesk-backend/blob/566de6765a5a1735cd2ada3293ab40e347a46863/evidence/APP-013/p08-restoration-local-20261028/source/restore.py#L27-L36) reads 20 pinned files in the original focused backend, including compiled output and local pg files. The initial isolation guard blocked that dependency. It now permits reads of those specific files after checking the lock digest and path. The final guard also rejects write flags and paths escaping the allowed directories. No native source rule changed. The staged checkout still depends on those original local files.

## Escalation and decision

The [source inputs](stage_results.json) are bound to the new revision for local review. The [comparison](stage_inputs.py) finds five changed renewal files, two changed dependency manifests and a different application archive. The [old planner](on_demand_78.py#L89-L114) requires the historical checkout at `3acf9ae`. The [renewal template](../APP013_P08_SA1_IT1_R11_OPERATOR_TEMPLATE_20261221.py.txt#L522-L566) reconstructs its original package, and [qualification](qualification_24.py#L136-L142) requires the previous session source. This is a static mismatch. No historical operator ran. The full native authorization path remains unverified.

**Decision for Debynyhan Banks.** Approve a single local change to make the credential, renewal, qualification and Build planners consume the staged source bindings together, including their cleanup counterparts. Preserve the historical files and the external hold. Finish when each planner resolves the same staged tools and intended application source and refuses missing authority, or report the first specific incompatibility. The alternative is to hold. No more detached rehearsal or attendance request. Do not reuse approvals or ask for a live start based on these results.

The two prior engineering checkpoints `3d9154f` and `96bdf79` and this owner-approved staging step produced no connected observation. This review closes the approved local objective. The next connected evidence is a source-verified Build with registry digest and cleanup, then separate deployment and a correlated protected read of the admitted job. Section 3A still requires separate signed Sandbox payment evidence on that same job and owner acceptance. Walkthrough 4/8 accepted. No change to overall MVP estimate or date. No scope deviation.

## Review on the designated Mac

From the focused governance root, run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB stage_review.py --check
"$PY" -IB -m unittest discover -s . -p 'test_stage*.py'
shasum -a 256 stage_results.json
git -C ../../signmons-backend-sa1-stage-20261227 status -sb
git -C ../../signmons-backend-sa1-stage-20261227 diff HEAD^ HEAD --stat
```

Expect HOLD, ten tests, SHA-256 `4fa25245f501095e49cc977145c7751a2362c45a567cf8fc738cbe7105619d00`, a clean detached HEAD and 14 files. Compare the revision and the historical and new source fields. [Verification](stage_review.py) reads the paired history, rejects a different commit, tree or checkout and verifies the saved result byte for byte.

Only the feature branches receive published evidence. The tool revision is local and retained by its detached worktree. For recovery, the prior package generates the exact patch via `local_package.py --patch`. The revision fields in the result record the base, tree, subject, original parent identities and timestamps for reconstruction. The checker verifies the exact commit bytes. Withdrawing the review leaves the release disabled. Retire only the owned detached worktree after confirming it remains unchanged and preserving the revision if still needed.

Two implementers owned source validation and input binding with their tests. The lead staged the patch, integrated the checks and updated the handoffs. A separate tester verified the 14 blobs and modes, 413 manifest links, 417 archive records, all 52 source and 20 restoration digests and negative drift cases. After the guard correction the tester reran all ten tests and the saved result check, and verified 275 rejected open cases. No fallback.

Other passing checks include 71 staged release tests, 14 local package tests, six workflow and proposal tests, the prior package check, nine backend candidate tests, 13 Node diagnostic tests, backend lint, disposable offline Prisma and Nest build, architecture, frozen baseline, paired documentation, 29 governance checks and whitespace. The application source is identical across the focused and staged worktrees. There was no browser or database change, so no browser or database QA ran.
