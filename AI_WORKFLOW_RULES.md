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
