import { test } from 'node:test';
import assert from 'node:assert/strict';
import { alignmentErrors, sequence } from './intelligence-alignment-check.mjs';
const checkpoint = (ticket = sequence[0]) =>
  '**Active checkpoint** `' + ticket + ' / 3A / P08 / SA1` · **Work** `LOCAL_ONLY` · **External actions** `HOLD` · **Release** `DISABLED`';
const board = (now, next) => '# Board\n\n' + checkpoint(now) + '\n\n## Now\n\n- [ ] ' + now + '\n\n## Next\n\n' + next.map(x => '- [ ] ' + x).join('\n') + '\n\n## Later\n';
const pointer = (next, now) => '# Pointer\n\n' + checkpoint(now) + '\n\n- Approved Next: ' + next.map(x => '`' + x + '`').join(' → ');
test('current synchronized dependency order passes', () => {
  const b = board(sequence[0], sequence.slice(1));
  assert.deepEqual(alignmentErrors(b, pointer(sequence.slice(1)), b), []);
  assert.deepEqual(alignmentErrors(b, pointer(sequence.slice(1)), b.replaceAll('\n', '\r\n')), []);
});
test('blank Next and stale backend fail', () => {
  assert.ok(alignmentErrors(board(sequence[0], []), pointer(sequence.slice(1)), board('APP-011', [])).length >= 2);
});
test('out-of-order queue and pointer fail', () => {
  assert.ok(alignmentErrors(board(sequence[0], [...sequence.slice(1)].reverse()), pointer(sequence.slice(1))).length >= 2);
});
test('full acceptance promotion can advance to the remaining suffix', () => {
  const b = board(sequence[1], sequence.slice(2));
  assert.deepEqual(alignmentErrors(b, pointer(sequence.slice(2), sequence[1]), b), []);
});

const current = board(sequence[0], sequence.slice(1));
const active = pointer(sequence.slice(1));
test('a matching ticket cannot hide stage, section, work, hold or release drift', () => {
  for (const [from, to] of [['3A', '2B'], ['P08', 'P07'], ['SA1', 'SA2'], ['LOCAL_ONLY', 'LIVE'],
                            ['HOLD', 'APPROVED'], ['DISABLED', 'ENABLED']]) {
    const stale = current.replace(from, to);
    assert.match(alignmentErrors(current, active, stale).join(), /backend board differs/);
    assert.match(alignmentErrors(stale, active, current).join(), /governance board differs/);
    assert.match(alignmentErrors(current, active.replace(from, to), current).join(), /differs/);
    assert.match(alignmentErrors(current, active, current, { handoff: stale }).join(), /handoff differs/);
  }
});
test('missing, duplicated, malformed or buried checkpoints cannot pass as history', () => {
  for (const row of ['', checkpoint() + '\n' + checkpoint(), checkpoint() + '\n  ' + checkpoint(),
                     checkpoint().replace(' / SA1', ''),
                     'Old instructions\n\n' + checkpoint()]) {
    assert.match(alignmentErrors(current, active.replace(checkpoint(), row), current).join(), /governance pointer needs/);
    assert.match(alignmentErrors(current, active, current.replace(checkpoint(), row)).join(), /backend board needs/);
    assert.match(alignmentErrors(current, active, current, { ticket: row }).join(), /ticket needs/);
  }
});
test('all copies can agree with one another and still identify the wrong Now ticket', () => {
  const stale = current.replace(sequence[0], 'APP-017');
  assert.match(alignmentErrors(stale, active.replace(sequence[0], 'APP-017'), stale).join(), /ticket differs from Now/);
});
test('earlier dated evidence can remain below the current header', () => {
  const history = '\n\n## October 20\n\nAPP-013 / 3A / P07 was pending.';
  assert.deepEqual(alignmentErrors(current, active, current + history, { ticket: checkpoint() + history }), []);
});

test('BookNow precedes the full paused CallDesk sequence without closing any ticket', () => {
  assert.deepEqual(sequence, ['APP-035', 'APP-013', 'APP-017', 'APP-018', 'APP-019', 'APP-015', 'APP-016', 'APP-033']);
  const skipped = sequence.slice(2);
  assert.match(alignmentErrors(board('APP-035', skipped), pointer(skipped, 'APP-035')).join(), /remaining dependency order/);
  const bn = t => t.replace('3A / P08 / SA1', '1A / P01 / BOOKNOW');
  assert.deepEqual(alignmentErrors(bn(current), bn(active), bn(current), {ticket: bn(checkpoint())}), []);
  assert.match(alignmentErrors(bn(current), bn(active), bn(current), {ticket: checkpoint('APP-013')}).join(), /ticket differs/);
});
