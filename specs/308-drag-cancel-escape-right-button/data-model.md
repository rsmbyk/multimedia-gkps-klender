# Data Model: Escape or right-click cancels a reorder drag

**Spec**: `specs/308-drag-cancel-escape-right-button/spec.md`

No persisted entity changes: no schema, no endpoint, no payload. This file models
the client-side grab state the cancel has to put back, because that state is the
whole behaviour.

## Entities

### Entry grab (`static/web/reorder.js`, existing)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `drag.pk` | number | the grabbed entry's pk | FR-001 |
| `drag.order` | number[] | pks in sidebar order at grab time; the restore target | FR-001, FR-002 |
| `drag.moved` | boolean | true once past the 3px dead zone (ghost exists) | FR-002 (click swallow) |
| `settled` | number[] | last server-confirmed order; a cancel never changes it | FR-001 |

**State transitions**: `idle → grabbed (≤3px, no ghost) → dragging (ghost) → dropped (writes once) | cancelled (restores drag.order, writes nothing)`.

### Verse grab (`static/web/songs_verse.js`, extended)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `drag.row` | element | the grabbed `.v` | FR-003 |
| `drag.order` | element[] | `.v` elements in page order at grab time; added by this slice | FR-003, FR-005 |
| `drag.from` | number | 1-based start index, for the `from→now` paint | existing |
| `row.dataset.fullText` | string | set at grab while compact; cleared by `setCompact(false)` | FR-003 |

**State transitions**: `idle → grabbed+compact → dragging (ghost) → dropped (writes once) | cancelled (restores drag.order, expands, writes nothing)`.

## Invariants

- A cancel posts nothing: neither engine writes before a drop/settle, so the
  server order and `settled` are untouched by construction (FR-001–FR-005).
- After a cancel, sidebar/stage (entries) and the verse list equal their pre-grab
  DOM order — the same order the server last confirmed (FR-001, FR-003).
- The cancel listeners are inert while `drag` is null (FR-006).

## Not modelled

- Keyboard moves: no grab state exists for them (D005 in research.md).
- The phone hold arming (`holdTimer` in `songs_verse.js`): it precedes the grab
  and keeps its own cancel rules (spec 296); the slice changes only what happens
  once the drag is armed.
