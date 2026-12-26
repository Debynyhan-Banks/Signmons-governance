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
- Use subagents automatically for independent local tasks on one approved card within the sole Now ticket. The lead assigns each a specific result and read-only access or disjoint file ownership. Run serially if isolation or delegation is unavailable.
- Use synthetic data and isolated, disposable test outputs. Workers must leave shared state, credentials, locks, provider systems and customer data untouched. For Stripe integration or API questions, use the relevant `stripe-best-practices` or `stripe-docs` skill within the approved access limits. A skill grants no authority.
- The lead reviews each diff and verifies evidence against the exact sources, dependencies, environment and command. Cite matching prior evidence as historical. Rerun affected checks and all required gates on the integrated result. Only the lead updates handoffs, commits or pushes when authorized.
- Escalate conflicts, scope changes and missing authority to the lead. Continue independent authorized work and ask the owner only for unresolved decisions. No concurrent live workers. End all delegated tasks before any separately authorized live session. Preserve each approval, timing, cleanup, cost and release constraint.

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
