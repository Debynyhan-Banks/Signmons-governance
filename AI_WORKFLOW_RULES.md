# AI Workflow Rules

## Active work

Resolve the paired worktrees using the [current pointer](GLOBAL_EXECUTION_POINTER.md) and both `AGENTS.md` files. Verify each repository, branch, starting revision, actual HEAD and working tree before coding. Use the active header for section, stage, substage and authority. Keep local changes and exact operational pins intact.

The owner-reviewed queue from [PRs #28 and #22](INTELLIGENCE_ALIGNMENT_ADOPTION.md) retains the six-ticket dependency order. BE-001 residual acceptance belongs to APP-013. Older dated checkpoint instructions are historical. This guide cannot grant external authority.

## Session Start Contract

Before coding, the AI agent must read:

- `SYSTEM_OF_RECORD.md`
- `WHAT_SIGNMONS_IS_AND_DOD.md`
- `SAAS_SCOPE_DOD.md`
- `MARKETING_RELEASE_DOD.md`
- `EXECUTION_BOARD.md`
- `GLOBAL_EXECUTION_POINTER.md`
- `SCREEN_INVENTORY.md`
- `SCREEN_ROUTE_API_MATRIX.md`
- `LINK_CTA_MAP.md`
- `MVP_BACKLOG.md`
- `QUALITY_GATES.md`
- `SESSION_HANDOFF.md`

## Parallel local work

- One lead resolves both worktrees from the current assignment and governance pointer. Fetch and compare each focused branch with its explicit `origin/<branch>` even when no upstream is configured. Resolve drift before assigning work.
- Use subagents automatically for independent local tasks on one approved card within the sole Now ticket. The lead assigns each a specific result and read-only access or disjoint file ownership. Run serially if isolation or delegation is unavailable.
- Use synthetic data and isolated, disposable test outputs. Workers must leave shared state, credentials, locks, provider systems and customer data untouched. For Stripe integration or API questions, use the relevant `stripe-best-practices` or `stripe-docs` skill within the approved access limits. A skill grants no authority.
- The lead reviews each diff and verifies evidence against the exact sources, dependencies, environment and command. Cite matching prior evidence as historical. Rerun affected checks and all required gates on the integrated result. Only the lead updates handoffs, commits or pushes when authorized.
- Escalate conflicts, scope changes and missing authority to the lead. Continue independent authorized work and ask the owner only for unresolved decisions. No concurrent live workers. End all delegated tasks before any separately authorized live session. Preserve each approval, timing, cleanup, cost and release constraint.

## Execution Rules

- Owner-reviewed queue progression: complete the entire Now acceptance and required human/provider evidence, synchronize both boards/global pointer, then promote the first approved Next. Do not ask for routine phase selection; do not skip blocked Now or treat a mock as live proof. This does not grant merge/deploy/IAM/secrets, customer-contact, billing or training permission. Save a resumable checkpoint when required authority is missing.

- Execute only the current `Now` ticket.
- No scope expansion.
- When commits are authorized, use one focused commit per logical change. Keep required approval, result and independent closeout commits distinct. Preserve immutable evidence and its order.
- Enforce `QUALITY_GATES.md` before marking ticket complete.
- Run `node scripts/docs-consistency-check.mjs` for governance PRs. For cross-repository work supply `SIGNMONS_BACKEND_REPO` and run the backend wrapper with `SIGNMONS_GOVERNANCE_REPO`. A governance-only pass covers no backend files.
- Archive superseded docs/tickets in the same PR.
- Update `SESSION_HANDOFF.md` before ending session.
- Report changed files, rationale, gates, and risks.

## Marketing-First Phase Rule

- While `MARKETING_RELEASE_DOD.md` is active, APP ticket implementation is blocked unless `EXECUTION_BOARD.md` and `GLOBAL_EXECUTION_POINTER.md` move `Now` to APP explicitly.
- FE-007 must complete before FE-008; FE-008 must complete before APP-006 unlock.

## Cross-Repo Alignment Rules

- The global pointer records the active checkpoint. Copy its exact checkpoint line immediately below the title of both boards and handoffs and, during APP-013, the ticket and remaining execution contract. Keep prior evidence below the header. A checkpoint records authority and can never grant it.
- If any board diverges from the global pointer, fix board state before coding feature work.
- Demo and contact CTAs must be mapped in both `SCREEN_ROUTE_API_MATRIX.md` and `LINK_CTA_MAP.md`.

## Reporting Format

- Ticket ID
- Scope completed
- Files changed
- Tests/gates run with outcomes
- Risks and follow-up
- Exact commit message/hash
