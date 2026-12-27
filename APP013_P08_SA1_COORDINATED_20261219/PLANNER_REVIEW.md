# APP-013 / 3A / P08 / SA1 · Consolidated local planners

**December 27, 2026 · Complete for local review. External HOLD. Release DISABLED.** Debynyhan Banks approved the single [staging decision](STAGING_REVIEW.md) recorded on the [section card](../APP013_3A_PAYMENT_SECTION_CARD_20261020.md). Governance `8f53ae2` and backend `536b1f6` are the inputs on `codex/app013-stripe-recovery-20261225`. The two preceding engineering checkpoints `96bdf79` and `8f53ae2` and this change produced no connected observation. Stop and escalate to Debynyhan. No scope deviation.

## Local result

The [entry point](execution_planner.py) resolves four forward requests and four matching cleanup requests. All use the verified local backend tools at `0a1e6261b257cd28288d006642678f87eb693a1f`. The application archive still comes from `572bb3bc1f813c4428f68cda0534e260ca8eb3ef` and contains 417 files. Each cleanup request includes the digest of its forward request. The [result](planner_results.json) records module and request hashes, decision order and expected refusals.

- [Credential and renewal](planner_access.py) bind the tool commit as their source and carry the application revision separately. The historical credential preflight also resolves the old checkout inside its renewal check. Replacing the top-level path alone would leave the wrong tree comparison. The new entry checks the staged Git diff and verifies 12 distinct dependencies through staged imports without loading the historical packet. As before, 20 locked restoration files still depend on the original focused backend.
- [Qualification and Build](planner_build.py) use the application revision as their source and the staged revision for tools. They derive the native request inventory from the verified checkout. Qualification cleanup stays local. Build cleanup is limited to closeout. No resubmission.
- Credential, renewal, qualification, policy and Build each retain a separate empty decision. A historical policy comparison does not establish current access. Every route refuses missing authority. No live operator is installed. No session, credential access, SDK call, IAM change, provider request, Build, deployment, customer action, payment or spending occurred. Authentication remains `AUTH_OUTCOME_UNKNOWN`.

## Review on the designated Mac

From the focused governance root with the [verified detached checkout](STAGING_REVIEW.md) preserved, run

```sh
cd APP013_P08_SA1_COORDINATED_20261219
PY=/opt/homebrew/Cellar/python@3.14/3.14.2/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$PY" -IB execution_planner.py --check
"$PY" -IB -m unittest discover -s . -p 'test_planner*.py'
shasum -a 256 planner_results.json
"$PY" -IB execution_planner.py --plan BUILD cleanup
```

Expect HOLD, 11 passing tests and SHA-256 `bdb0e9024848e7e952f85f049b7d53eeb4b488ce989d052ea93a2904d1a17e09`. Compare the last output's `forwardSha256` with the BUILD forward plan hash in the result. Inspect the five empty decisions. Use `credential`, `renewal`, `BUILD_QUALIFY` or `BUILD` with `forward` or `cleanup` for the other views. Withdrawing this entry leaves the original scripts unchanged and the hold in place.

Two parallel implementers owned access and Build planning with tests. The lead integrated the source checks, decision links, evidence and handoffs. The independent tester reproduced all eight CLI routes and verified eight missing-authority refusals plus 40 refusals for changed spend type, revision, external flag, decision or mode. The tester confirmed the staged imports and allowed restoration paths. No fallback.

Local checks passed for 11 planner tests, 10 staging regressions, both saved results, six workflow tests, nine disabled backend candidate tests, 13 Node diagnostic tests, lint, disposable offline Prisma and Nest build with cleanup, architecture, frozen baseline, paired documentation, 29 governance tests and whitespace. Browser and database QA were inapplicable because neither UI nor database behavior changed.

## Owner decision

Engineering has resolved the source mismatch in planning only. The [historical launcher](on_demand_78.py#L89-L114) still selects the old revision and cannot dispatch these requests. Do not start it or reuse a prior approval. The smallest next decision is whether to authorize one **local integration of these verified requests into the actual operator entry and cleanup paths** or keep the hold. Preserve the separate fresh authorization checks. No extra detached rehearsal, automatic continuation or attendance request.

The next connected result remains a verified diagnostic Build with registry digest and cleanup. Deployment requires a separate decision before a protected GET with correlated guard evidence on the admitted job. Signed Sandbox payment evidence on that same job and owner acceptance remain outstanding. Walkthrough milestones 1A, 1B, 2A and 2B remain accepted (4/8). Section 3A is open. Overall MVP percentage and delivery date remain unverified.
