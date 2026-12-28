# Universal Agent Execution Guide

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
only when relevant to the work or a conflict.

- One lead resolves both focused worktrees and compares each fetched origin/<branch> to HEAD. Work on one card.
- Before work and at handoff, name the next observable result, first unproven step and evidence that would change the decision. Compare the last two engineering checkpoints across sessions and branches. Separate local fixes from connected evidence and owner acceptance.
- If the blocker and evidence are unchanged, skip repeat work. With no authorized action that can change the result, report once and stop without another packet, commit or approval prompt. After two consecutive checkpoints without connected progress, stop further engineering and escalate to Debynyhan Banks with evidence, alternatives and the smallest decision. Tests, documents, renaming and reviews cannot reset the count. Record the owner’s exact resolution and resume only that scope.
- Complete approved local work through verification without repeated approval prompts. No moving finish lines or standalone rehearsals without evidence of an acceptance blocker. Require demonstrated failure of existing controls and prior owner approval for a new security subsystem.
- Multiagent development is mandatory for every approved local change within the sole Now ticket. Assign two parallel implementers and one independent tester when divisible. Give writers exclusive file ownership and run implementation work concurrently. Otherwise use one writer or sequence assignments. Use disposable synthetic data.
- Reserve a tester who did not implement the change. Test the combined result and repeat affected checks after fixes. If independent testing is unavailable, report the blocker and hold completion. Record assignments, checks and any fallback reason. Only the lead updates handoffs, reviews all diffs, verifies required gates and makes authorized commits and pushes.
- Use stripe-best-practices or stripe-docs for Stripe integration or API questions. No concurrent live workers. End delegation before live work. Keep every required live decision separate.

Keep the approved scope. Preserve timing, cleanup, cost and release limits.
Confirm a usable entry and time through independent cleanup before requesting
attendance. Reviews, skills, tests and old decisions grant no live authority.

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
