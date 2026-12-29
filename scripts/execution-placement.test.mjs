import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { executionPlacementErrors } from "./execution-placement.mjs";

const pointer = readFileSync("GLOBAL_EXECUTION_POINTER.md", "utf8");
const handoff = readFileSync("SESSION_HANDOFF.md", "utf8");
const row = pointer.match(/^\|\s*Backend\s*\|.*$/m)?.[0];
// Match structure in the canonical section, not historical action wording.
const next = handoff.match(/## Next Actions \(Strict Order\)\s*\n([\s\S]*?)(?:\n## |$)/)?.[1] ?? "";
const step = next.match(/^2\. .*$/m)?.[0];
test("current pointer and handoff have properly placed status and ordered steps", () => {
  assert.deepEqual(executionPlacementErrors(pointer, handoff), []);
});
test("prior swapped-row/step failure is rejected without touching repository files", () => {
  assert.ok(row && step);
  const errors = executionPlacementErrors(pointer.replace(row, step), handoff.replace(step, row));
  assert.equal(errors.length, 2);
});
test("missing or duplicated backend rows fail", () => {
  assert.ok(row);
  for (const replacement of ["", row + "\n" + row]) assert.equal(executionPlacementErrors(pointer.replace(row, replacement), handoff).length, 1);
});
test("missing or nonsequential next actions fail", () => {
  assert.ok(step);
  for (const replacement of ["", step.replace(/^2\./, "9.")]) assert.equal(executionPlacementErrors(pointer, handoff.replace(step, replacement)).length, 1);
});

const readGuide = path => readFileSync(path, "utf8").replaceAll("\r\n", "\n");
const agents = readGuide("AGENTS.md");
const backend = process.env.SIGNMONS_BACKEND_REPO;

test("the starter and workflow guides share the same delivery and delegation rules", () => {
  const guides = ["AI_WORKFLOW_RULES.md", "UNIVERSAL_AGENT_EXECUTION_GUIDE.md"];
  if (backend) {
    assert.equal(readGuide(backend + "/AGENTS.md"), agents, "paired AGENTS.md drift");
    guides.push(backend + "/AI_WORKFLOW_RULES.md");
  }
  const rules = (text, path) => {
    const blocks = text.split(/\n\s*\n/).filter(block => block.startsWith("- One lead resolves"));
    assert.equal(blocks.length, 1, path);
    return blocks[0];
  };
  const expected = rules(agents, "AGENTS.md");
  for (const path of guides) assert.equal(rules(readGuide(path), path), expected, path);
});

test("the team delivers one approved local section before owner review", () => {
  const delivery = agents.slice(agents.indexOf("## Coordinate the team"), agents.indexOf("## Keep technical work"));
  for (const instruction of [
    "Standing owner delegation covers one bounded section of the approved Now objective",
    "No intermediate owner approval is needed for these steps",
    "After required checks pass, the lead commits only scoped changes",
    "pushes only to the authorized focused branch and verifies the remote revision",
    "owner review afterward",
    "Stop at one outcome",
    "resume the same unfinished section from verified evidence",
    "After two consecutive checkpoints without connected progress on the same blocked objective",
  ]) assert.ok(delivery.includes(instruction), `Missing delivery rule: ${instruction}`);
});

test("local implementation proceeds independently while owner decisions stay personal", () => {
  // Guard the instructions themselves. Human or provider outcomes require separate evidence.
  for (const instruction of [
    "two parallel implementers and one independent tester",
    "fix failures and retest without owner attendance",
    "finish independent approved work on the same card",
    "Never infer consent, enter an owner response or turn a local approval into live access",
    "Keep every required live decision separate",
    "Before starting a timed step, explain every prompt",
    "stop before starting the clock",
  ]) assert.ok(agents.includes(instruction), `Missing agent rule: ${instruction}`);
});
