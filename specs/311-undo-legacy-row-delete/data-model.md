# Data Model: Undo a deleted legacy Tata Ibadah row

**Spec**: `specs/311-undo-legacy-row-delete/spec.md`

## Entities

### Legacy row (`TataIbadahItem`) — recreated

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `tatib` | FK → `TataIbadah` | required | FR-002 |
| `item_type` | int (TEXT=0, END_OF_SECTION=1) | required; kept from the deleted row | FR-002 |
| `title` | varchar(64) | optional; blank for END_OF_SECTION | FR-002 |
| `text` | text | required for TEXT | FR-002 |
| `order_number` | int | the deleted row's original number (k) | FR-002 |
| `version` | int | 1 on create | FR-003 |

**Validation**: `LegacyItemForm` rules (text required for TEXT; title popped for
END_OF_SECTION).
**State transitions**: deleted → recreated (new pk, version 1) → deleted again on
Redo.

### Undo history entry — the delete entry

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `op` | `'delete'` | | FR-001 |
| `label` | `'delete row'` | | FR-001 |
| `targetKind` | `'old-item'` | | FR-001 |
| `targetId` | pk of the deleted row | | FR-001 |
| `saveUrl` | `/editor/item/new/save/?tatib=<id>` | | FR-003 |
| `before` | fields: `kind`, `title`, `text`, `order_number` | | FR-002 |
| `seam` | `l<pk>` / `e<pk>` / `start` | | FR-002 |

**Relationships**: the entry's `targetId` maps to the recreated row's new pk via
the existing `idMap`.
**Invariants**: the recreated row is a `TataIbadahItem`, never a `ServiceEntry`;
the row's original `order_number` is restored and the rows at >= k return to
their original numbers.

## Not modelled

- The row's pk is not preserved (a new pk is assigned; the `idMap` remaps it).
- No server-side history; the stack stays in the tab (spec 310 R96).
