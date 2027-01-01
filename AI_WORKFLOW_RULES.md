# AI Workflow Rules

The current pointer and sole Now ticket determine the product. For BookNow, verify the research, booking terms, customer flow and office evidence. Keep provider review and commercial launch separate.

## Start with the approved product outcome

Follow both `AGENTS.md` files and the precedence in `SYSTEM_OF_RECORD.md`. Compare the [pointer](GLOBAL_EXECUTION_POINTER.md), both `EXECUTION_BOARD.md` and `SESSION_HANDOFF.md` files, the Now ticket, current card, execution contract, relevant `DATA_CONTRACTS.md` and latest receipts. Resolve drift in the section, stage, substage, authority or evidence before assigning work. Preserve user changes and operational pins.

Identify the customer or operator task on the card and the observable behavior that would satisfy it. Consult these references for affected work or conflicts.

- Product, acceptance or queue — `WHAT_SIGNMONS_IS_AND_DOD.md`, `SAAS_SCOPE_DOD.md`, `MVP_BACKLOG.md`.
- Screens, routes, APIs or CTAs — `SCREEN_INVENTORY.md`, `SCREEN_ROUTE_API_MATRIX.md`, `LINK_CTA_MAP.md`. Map public CTAs in both route and link records.
- Marketing — `MARKETING_RELEASE_DOD.md`. During marketing-first work, APP requires an explicit board and pointer change. Finish FE-007 before FE-008 and FE-008 before APP-006. Leave paused work alone.

## Choose work that changes the result

- One lead resolves both focused worktrees and compares each fetched origin/<branch> to HEAD. The lead architect owns design, interfaces and integration. Use one card for one user-visible result or its first proven blocker.
- Multiagent development is mandatory for every approved local change within the sole Now ticket. Assign two parallel implementers and one independent tester when divisible. Give writers exclusive file ownership and run implementation work concurrently. Sequence overlapping edits or use one writer. Use disposable synthetic data.
- Rotate specialists as needed. Backend owns APIs and tenant data, frontend owns customer and dispatcher flows, payments owns Checkout and signed events, cloud owns builds, deployment and cleanup, and Google integrations owns booking links and calendars. Prefer published standards and supported provider workflows. Explain the specific gap before building custom tooling. Use stripe-best-practices or stripe-docs for Stripe integration or API questions.
- Standing owner delegation covers one bounded section of the approved Now objective. Choose reversible technical defaults, resolve routine questions from the repositories and deliver locally in one run without repeated approval prompts. Implementers handle prerequisites, implementation and evidence, then fix failures and retest without owner attendance. No intermediate owner approval is needed for these steps.
- Assign independent QA to a tester who did not implement the change. Verify the combined result and repeat affected checks after fixes. If unavailable, report the blocker and hold completion. Record assignments, checks and any fallback reason. Only the lead updates handoffs, reviews all diffs, verifies required gates and makes authorized commits and pushes.
- After required checks pass, the lead commits only scoped changes, pushes only to the authorized focused branch and verifies the remote revision. Report assumptions and the result for owner review afterward. Stop at one outcome. On continuation, resume the same unfinished section from verified evidence. Never substitute standalone process work for product progress.
- Before work and at handoff, name the next observable result, first unproven step and evidence that would change the decision. Compare the last two engineering checkpoints across sessions and branches. Separate local fixes from connected evidence and owner acceptance.
- After two failures at the same step, stop repeating setup. The lead architect proposes a redesign using the simplest supported path. Keep setup on hold until evidence distinguishes the failure, the revised path passes independent tests and any required approvals are current.
- If the blocker and evidence are unchanged, skip repeat work. With no authorized action that can change the result, report once and stop without another packet, commit or approval prompt. After two consecutive checkpoints without connected progress on the same blocked objective, stop further engineering and escalate to Debynyhan Banks with evidence, alternatives and the smallest decision. Tests, documents, renaming and reviews cannot reset the count. Record the owner’s exact resolution and resume only that scope.
- No moving finish lines or standalone rehearsals without evidence of an acceptance blocker. Require demonstrated failure of existing controls and prior owner approval for a new security subsystem. Stop on genuine ambiguity about scope or authority. If a live step is blocked, finish independent approved work on the same card. Keep live acceptance open.
- Batch routine review into one handoff. Ask only for a missing decision, permission or personal observation. Never infer consent, enter an owner response or turn a local approval into live access. No concurrent live workers. End delegation before live work. Keep every required live decision separate.

## Deliver the change

Give each writer an interface, files and a finish test. Resolve conflicts through the lead. For an approved payment status fix, one writer can correct the service while another updates the caller against the agreed contract. The independent tester checks the combined flow, including a duplicate event and a failed request. Use isolated fixtures without credentials, shared state, providers or customer data.

If a live dependency is blocked, finish any independent work already approved on this card. Leave the dependent result open. A local payment test cannot establish receipt of a signed Sandbox event. Never infer a decision from silence, an ambiguous reply or an earlier approval.

Consolidate technical checks and explain the evidence in plain language. Ask only for the decision or personal observation still needed. Before requesting attendance, verify a usable entry and fresh timing through independent cleanup. Preserve every timing, cost and release limit. No local approval, skill or past result permits external action.

## Verify and hand off

Run applicable `QUALITY_GATES.md` checks on the combined change, including positive, negative and regression cases. Match historical evidence to source, dependencies, environment and command.

For changed work only, update the handoff once with the ticket, rationale, files, evidence, checks, risks and next result. Include exact commit messages and hashes when authorized. Separate decisions from completion evidence. Keep result and cleanup records together when the stage requires it. Archive superseded documents and tickets in the same PR.

For a new checkpoint, copy the exact pointer line below the titles of both boards and handoffs and, during APP-013, its ticket and remaining execution contract. Retain earlier evidence. Run `node scripts/docs-consistency-check.mjs` for governance PRs. For paired work set `SIGNMONS_BACKEND_REPO` and run the backend wrapper with `SIGNMONS_GOVERNANCE_REPO` as specified in `AGENTS.md`.

Preserve the [approved queue](INTELLIGENCE_ALIGNMENT_ADOPTION.md) and BE-001 residual acceptance in APP-013. Require full Now acceptance, including human and provider evidence, before marking Done. Synchronize boards and pointer. Promote only the first approved Next.
