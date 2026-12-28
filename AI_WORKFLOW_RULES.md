# AI Workflow Rules

## Start from the active header

Follow both `AGENTS.md` files and the precedence in `SYSTEM_OF_RECORD.md`. Compare the [pointer](GLOBAL_EXECUTION_POINTER.md), both `EXECUTION_BOARD.md` and `SESSION_HANDOFF.md` files, the Now ticket, current card, execution contract, relevant `DATA_CONTRACTS.md` and latest receipts. Resolve drift in the section, stage, substage, authority or evidence before assigning work. Preserve user changes and operational pins.

Consult references when relevant to the change or a conflict.

- Product, acceptance or queue — `WHAT_SIGNMONS_IS_AND_DOD.md`, `SAAS_SCOPE_DOD.md`, `MVP_BACKLOG.md`.
- Screens, routes, APIs or CTAs — `SCREEN_INVENTORY.md`, `SCREEN_ROUTE_API_MATRIX.md`, `LINK_CTA_MAP.md`. Map public CTAs in both route and link records.
- Marketing — `MARKETING_RELEASE_DOD.md`. During marketing-first work, APP requires an explicit board and pointer change. Finish FE-007 before FE-008 and FE-008 before APP-006. Leave paused work alone.

## Choose work that changes the result

- One lead resolves both focused worktrees and compares each fetched origin/<branch> to HEAD. Work on one card.
- Before work and at handoff, name the next observable result, first unproven step and evidence that would change the decision. Compare the last two engineering checkpoints across sessions and branches. Separate local fixes from connected evidence and owner acceptance.
- If the blocker and evidence are unchanged, skip repeat work. With no authorized action that can change the result, report once and stop without another packet, commit or approval prompt. After two consecutive checkpoints without connected progress, stop further engineering and escalate to Debynyhan Banks with evidence, alternatives and the smallest decision. Tests, documents, renaming and reviews cannot reset the count. Record the owner’s exact resolution and resume only that scope.
- Complete approved local work through verification without repeated approval prompts. No moving finish lines or standalone rehearsals without evidence of an acceptance blocker. Require demonstrated failure of existing controls and prior owner approval for a new security subsystem.
- Multiagent development is mandatory for every approved local change within the sole Now ticket. Assign two parallel implementers and one independent tester when divisible. Give writers exclusive file ownership and run implementation work concurrently. Otherwise use one writer or sequence assignments. Use disposable synthetic data.
- Reserve a tester who did not implement the change. Test the combined result and repeat affected checks after fixes. If independent testing is unavailable, report the blocker and hold completion. Record assignments, checks and any fallback reason. Only the lead updates handoffs, reviews all diffs, verifies required gates and makes authorized commits and pushes.
- Use stripe-best-practices or stripe-docs for Stripe integration or API questions. No concurrent live workers. End delegation before live work. Keep every required live decision separate.

## Work and handoff

Keep work within the approved card. Assign concrete deliverables, interfaces and focused checks. Report conflicts to the lead. Keep tests isolated from credentials, shared state, providers and customers. Match historical evidence to source, dependencies, environment and command. Run applicable `QUALITY_GATES.md` checks on the combined change, including positive, negative and regression cases.

Group static reviews. Before requesting attendance verify a usable entry and fresh timing through independent cleanup. Preserve every timing, cost and release limit. No local approval, skill or past result permits external action.

For changed work only, update the handoff once with the ticket, rationale, files, evidence, checks, risks and next result. Include exact commit messages and hashes when authorized. Separate decisions from completion evidence. Keep result and cleanup records together when the stage requires it. Archive superseded documents and tickets in the same PR.

For a new checkpoint, copy the exact pointer line below the titles of both boards and handoffs and, during APP-013, its ticket and remaining execution contract. Retain earlier evidence. Run `node scripts/docs-consistency-check.mjs` for governance PRs. For paired work set `SIGNMONS_BACKEND_REPO` and run the backend wrapper with `SIGNMONS_GOVERNANCE_REPO` as specified in `AGENTS.md`.

Preserve the [approved queue](INTELLIGENCE_ALIGNMENT_ADOPTION.md) and BE-001 residual acceptance in APP-013. Require full Now acceptance, including human and provider evidence, before marking Done. Synchronize boards and pointer. Promote only the first approved Next.
