# Universal Agent Execution Guide

Purpose: provide one copy-paste protocol you can use with any chatbot/coding agent.

## Copy-Paste Starter Prompt

```txt
Work in the paired Signmons repositories for this assignment.

Read AGENTS.md in each checkout. Use the focused governance SYSTEM_OF_RECORD.md
and GLOBAL_EXECUTION_POINTER.md. Verify the repository names, branches, commit
ancestry, HEADs and local changes against the approved checkpoint. Set
SIGNMONS_GOVERNANCE_REPO and SIGNMONS_BACKEND_REPO to those resolved roots.
Keep user changes and pin restrictions intact.

Follow the session-start contract in AI_WORKFLOW_RULES.md, including the product,
marketing, screen, route, CTA, backlog and quality documents. Read both boards,
handoffs, the active ticket and the current section card. Reconcile ticket,
section, stage, substage, authority and next result before feature work.

- One lead resolves both worktrees from the current assignment and governance pointer. Fetch and compare each focused branch with its explicit `origin/<branch>` even when no upstream is configured. Resolve drift before assigning work.
- Multiagent development is mandatory for every approved local change within the sole Now ticket. Use one integration lead, two parallel implementers and one independent tester when work is divisible. Keep everyone on one card.
- Give each implementer a concrete deliverable, exclusive file ownership, agreed interfaces and focused checks. Assign independent implementation work concurrently whenever possible. Analysis alone does not fulfill an implementation assignment. Each implementer reports changed files, checks and unresolved risks to the lead.
- Reserve a tester who did not implement the change. The tester prepares cases during implementation, then runs relevant positive, negative and regression checks on the combined result. Report commands, results and blockers to the lead. After fixes, repeat affected checks against the final integration.
- For indivisible changes, use one writer and a separate independent tester. If constrained, sequence assignments while preserving independent review. If independent testing is unavailable, report the blocker and hold completion. Record assignments, verification, limitations and any fallback reason in the handoff. Never present self-review as independent.
- Use synthetic data and isolated, disposable test outputs. Workers must leave shared state, credentials, locks, provider systems and customer data untouched. For Stripe integration or API questions, use the relevant `stripe-best-practices` or `stripe-docs` skill within the approved access limits. A skill grants no authority.
- The lead reviews each diff and verifies evidence against the exact sources, dependencies, environment and command. Cite matching prior evidence as historical. Rerun affected checks and all required gates on the integrated result. Only the lead updates handoffs, commits or pushes when authorized.
- Escalate conflicts, scope changes and missing authority to the lead. Continue independent authorized work and ask the owner only for unresolved decisions. No concurrent live workers. End all delegated tasks before any separately authorized live session. Preserve each approval, timing, cleanup, cost and release constraint.
- Complete routine implementation and verification within one owner-approved local package without repeated approval prompts. Fix its observable connected objective, acceptance criteria and exit tests before coding. Reuse verified work. No moving finish lines or standalone rehearsal cycles without evidence of an acceptance blocker. A new security subsystem requires a demonstrated failure of existing controls and an approved change request before implementation.
- Before starting and at each handoff, compare the last two completed engineering checkpoints on this objective, across branches and sessions. Cite the connected evidence gained or record none. After two consecutive checkpoints without progress on the connected journey, stop further engineering and escalate to Debynyhan Banks with the blocker, alternatives and smallest decision. Tests, documentation, source preparation and renamed tasks cannot reset the count. Record the owner’s resolution and its exact scope before resuming. Stop again at the approved finish or any unresolved material blocker.
- Prepare static reviews together. Use on-demand starts only within the reviewed timing rules and after fresh evidence confirms enough time through independent cleanup. Keep every required live decision separate. Never convert a local approval, time estimate or completed rehearsal into connected authority.

- Execute only the current Now ticket.
- No scope expansion.
- Finish routine steps within the approved card. Keep separately authorized
  commits focused and retain each required evidence commit.
- Do not infer permission from a review, checkpoint, historical approval or test.
- Run required gates and show evidence.
- Update SESSION_HANDOFF.md at end.
- Report: files changed, why, tests, risks, exact commit message.
```

## Session Workflow (Strict)

1. Verify global pointer and repo board alignment.
2. Confirm exactly one `Now` ticket.
3. Implement only that ticket.
4. Run required gates.
5. Capture evidence artifacts.
6. Move ticket state only after evidence passes.

## Mandatory Commands By Repo

### Governance

- `node scripts/frozen-baseline-check.mjs`
- `SIGNMONS_BACKEND_REPO="${SIGNMONS_BACKEND_REPO:?}" node scripts/docs-consistency-check.mjs`
- `node --test scripts/frozen-baseline-check.test.mjs scripts/execution-placement.test.mjs scripts/intelligence-alignment-check.test.mjs`

### Frontend

- `npm run -s build`
- `npm run -s lint`
- `npm test -- --runInBand`

### Backend

- `SIGNMONS_GOVERNANCE_REPO="${SIGNMONS_GOVERNANCE_REPO:?}" node scripts/check-governance-baseline.mjs`
- `npm run -s build`
- `npm test -- --runInBand`
- `npm run -s arch:check`

## Non-Negotiable Constraints

- No dead CTA links on public pages.
- Contact conversion must persist to backend (email minimum).
- Demo conversion must run live API flow.
- Docs must not contradict `SYSTEM_OF_RECORD.md`.
- Superseded docs/tickets must be archived in the same PR.
