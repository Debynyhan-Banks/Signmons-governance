# Universal Agent Execution Guide

Use the product in the current global pointer. For BookNow, follow the standalone ticket and its research. Do not resume a paused CallDesk checkpoint from an older handoff.

## Starter prompt

```txt
Work in the paired Signmons repositories. Follow both AGENTS.md files,
governance SYSTEM_OF_RECORD.md and AI_WORKFLOW_RULES.md. Fetch both origins.
Verify branches, ancestry, revisions and local changes. Set SIGNMONS_GOVERNANCE_REPO
and SIGNMONS_BACKEND_REPO to the resolved roots. Preserve edits and pins.

Reconcile GLOBAL_EXECUTION_POINTER.md, boards, handoffs, the Now ticket,
current card, execution contract, relevant DATA_CONTRACTS.md and receipts.
Resolve differences in section, stage, substage, authority or evidence.
Consult product, marketing, screen, route, CTA and backlog references
only when relevant to the work or a conflict. Start with what the user
should be able to do and how the current card proves it.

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

Give the team one outcome. For an approved API fix, split the handler and
fixture work so the independent tester can check the combined behavior.
Resolve routine technical choices and verify the work without owner prompts.

If a live step stops, preserve its evidence. Finish independent approved
work on this card and keep the missing live result open. Before requesting
attendance, verify a usable entry and time through independent cleanup.
Explain the specific decision or personal observation still needed.
Never supply or infer approval. Reviews, skills, tests and old decisions
grant no live authority. Preserve timing, cleanup, cost and release limits.

For changed work, run applicable gates, update SESSION_HANDOFF.md once and
report files, rationale, evidence, risks and next result. Include exact commit
messages and hashes when authorized. Preserve separate evidence commits.
Move the ticket only after full acceptance and approved promotion.
```

## Checks for changed work

Use the paired baseline, consistency, governance, architecture and whitespace commands in `AGENTS.md`. Apply `QUALITY_GATES.md` for the affected work. Documentation alone uses documentation, architecture and whitespace checks.

- Frontend changes — `npm run -s build`, `npm run -s lint`, `npm test -- --runInBand`.
- Backend changes — `npm run -s build`, `npm test -- --runInBand`, `npm run -s arch:check` and applicable lint.
- Public conversion changes — verify working CTA links, backend contact persistence including email at minimum, and the demo’s live API flow under separate authority.
- Archive superseded documents and tickets in the same PR.
