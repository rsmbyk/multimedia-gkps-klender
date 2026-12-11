# Data Model: Discard Use template progress from the leave confirmation

**Spec**: `specs/274-discard-use-template-progress/spec.md`

No entity changes shape in this slice: the spec 255 record is reused as-is, and Discard adds one
state transition (live → absent) reached from the leave confirmation. This file restates the
record only where Discard touches it.

## Entities

### Saved progress record (unchanged from spec 255)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| key | `gkps:generate:<templateId>` in `localStorage` | one record per template, this browser only | spec 255 |
| `v` | `2` | other versions ignored | spec 255 |
| `settled` | object slotId → resolution | slot ids no longer in the template are dropped on restore | spec 255 |
| `step` | `1 \| 2` | restored step | spec 255 |
| `name`, `date` | strings | restored step-2 values | spec 255 |
| `savedAt` | epoch ms | record is live for 168 h from the last write | spec 255 |

**Relationships**: one record —0..1→ one template (by id in the key); templates never share a
record.
**Validation**: `liveRecord()` rejects wrong version, missing `settled`, or expiry, and removes
an expired key — unchanged.
**State transitions**: `absent → live` on any settle/name/date change (`save()`),
`live → live` on rewrite (refreshes `savedAt`), `live → absent` on expiry, on successful Create,
**and on Discard (this slice)**. Discard is the only transition the operator can invoke directly.

### Draft mark (derived, not stored)

The Use template button's corner dot and accessible name are repainted from record liveness by
`paintMark()` on save, on clear, on shell page swaps and at boot. Discard clears through
`clearSaved()`, so the mark drops by the same seam Create uses — no new state.

## Invariants

- Discard removes only this template's key (and its legacy session-storage twin); another
  template's record survives (FR-005).
- After Discard, reopening finds no record: the modal resets from defaults exactly as a template
  with no draft does (FR-003).
- The template's own rows are never written by any transition (R67 byte-identical rule, FR-005).
- Storage refusal never traps the operator: removal is best-effort inside `clearSaved()`'s
  try/catch, and the modal still closes (Edge Cases).

## Not modelled

- The in-memory `settled` map: Discard drops it so a close-then-reopen in the same page cannot
  resurrect rows from memory; `open()` already re-resets from storage, so this is belt and
  braces, not new state.
- Multi-tab behaviour: two tabs on one template already race on the same key today (spec 255);
  Discard adds no new rule.
