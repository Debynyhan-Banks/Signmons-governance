// APP-035 is the owner-approved BookNow insertion. Preserve the entire CallDesk suffix.
export const sequence = ['APP-035', 'APP-013', 'APP-017', 'APP-018', 'APP-019', 'APP-015', 'APP-016', 'APP-033'];

function tickets(board, section) {
  const body = board.match(new RegExp('## ' + section + '\\r?\\n([\\s\\S]*?)(?=\\n## |$)'))?.[1] ?? '';
  return [...body.matchAll(/^- \[ \] ((?:APP|BE)-\d+)/gm)].map(m => m[1]);
}

// The pointer supplies the current decision. Dated evidence below each header
// may refer to other checkpoints and must never be interpreted as authority.
function readCheckpoint(text, label, errors) {
  const lines = text.split(/\r?\n/);
  const rows = lines.filter(line => line.trimStart().startsWith('**Active checkpoint**'));
  const first = lines.find(line => line.trim() && !line.startsWith('# '));
  const row = rows[0];
  const match = row?.match(/^\*\*Active checkpoint\*\* `(APP-\d+) \/ [0-9]+[A-Z] \/ P[0-9]+ \/ [A-Z][A-Z0-9-]*` · \*\*Work\*\* `[A-Z_]+` · \*\*External actions\*\* `[A-Z_]+` · \*\*Release\*\* `[A-Z_]+`$/);
  if (rows.length !== 1 || row !== first || !match) {
    errors.push(`[checkpoint] ${label} needs one complete active checkpoint at the top`);
    return;
  }
  return { ticket: match[1], row };
}

export function alignmentErrors(board, pointer, backend, records = {}) {
  const errors = [];
  const now = tickets(board, 'Now');
  const index = sequence.indexOf(now[0]);
  if (now.length !== 1 || index < 0) errors.push('intelligence Now is not a unique approved ticket');
  const currentCheckpoint = readCheckpoint(pointer, 'governance pointer', errors);
  if (currentCheckpoint && currentCheckpoint.ticket !== now[0]) {
    errors.push('[checkpoint] pointer ticket differs from Now');
  }
  const copies = { 'governance board': board, ...records };
  if (backend !== undefined) copies['backend board'] = backend;
  for (const [label, text] of Object.entries(copies)) {
    const copy = readCheckpoint(text, label, errors);
    if (copy && currentCheckpoint && copy.row !== currentCheckpoint.row) {
      errors.push(`[checkpoint] ${label} differs from governance pointer in ticket, section, stage, substage or authority`);
    }
  }
  const next = tickets(board, 'Next');
  if (JSON.stringify(next) !== JSON.stringify(sequence.slice(index + 1))) errors.push('intelligence Next does not match approved remaining dependency order');
  const current = pointer.match(/- Approved Next: ([^\n]+)/)?.[1] ?? '';
  const pointerNext = [...current.matchAll(/\x60(APP-\d+)\x60/g)].map(m => m[1]);
  if (JSON.stringify(pointerNext) !== JSON.stringify(next)) errors.push('intelligence pointer/Next mismatch');
  if (backend !== undefined && (JSON.stringify(tickets(backend, 'Now')) !== JSON.stringify(now) || JSON.stringify(tickets(backend, 'Next')) !== JSON.stringify(next))) errors.push('intelligence backend/governance queue mismatch');
  return errors;
}
