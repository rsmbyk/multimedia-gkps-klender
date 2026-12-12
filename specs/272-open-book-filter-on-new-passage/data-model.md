# Data Model: Open the book filter on a new passage

**Spec**: `specs/272-open-book-filter-on-new-passage/spec.md`

No product entity is added or changed. The slice changes client state on an existing form.

## Entities

### Entry form (client state)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `data-entry-mode` | `new` \| `edit` | the only mode switch this slice reads | FR-001/FR-003 |
| `#entry-book-search` | text input | focus target for `new`; empty query on a fresh new form | FR-001 |
| `#id_book_translation` | hidden select | the posted book id; unchanged by opening the menu | FR-001/FR-005 |
| `#id_chapter`, `#id_verse_start` | hidden selects | the posted chapter/verse; unchanged by opening the menu | FR-005 |
| form values | strings/ids | unchanged by opening/closing the menu; changed only by choosing a book or editing | FR-004/FR-005 |

**Relationships**: the entry form contains the book picker; the picker contains the search
input, the menu and the option list. The hidden selects belong to the form, not the menu.

**Validation**: the form's existing server validation is unchanged. Opening the menu runs no
validation and posts nothing.

**State transitions**: `fetched → rendered → wired → (menu open if new) → operator chooses or
dismisses → save/cancel`. A 400 re-render returns to `rendered → wired` without the open flag.

### Book picker menu (client state)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| open/closed | boolean | one open at a time; new opens, edit starts closed | FR-001/FR-003/FR-006 |
| query | string | empty on a fresh new form; filters the options | FR-001/FR-002 |
| options | book ids/names | full list, grouped by Testament, active translation | FR-002 |

**Relationships**: the menu belongs to the book picker; the options are the existing book data.

**Validation**: the menu's existing viewport cap/flip and dismissal rules apply unchanged.

**State transitions**: `closed → open (new form) → filter → choose/dismiss → closed`; `closed`
for edit; a 400 re-render leaves it closed.

### Book option (existing data)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| id | int | the hidden select's value | FR-002 |
| name (TB/SIM) | string | the active translation's label | FR-002 |
| testament group | group | the menu's grouping | FR-002 |

**Relationships**: many options per menu; one option maps to the hidden book id.

**Validation**: unchanged from spec 238.

**State transitions**: unchanged; the option list is filtered by the query.

## Invariants

- At most one picker menu is open in the modal at a time (R59).
- A new scripture form opens the book menu with the Book input focused and an empty query.
- An edit form keeps the book menu hidden and the Book input unfocused; the stored book remains.
- Opening/closing the menu changes no form value and runs no chapter/verse cascade.
- A 400 re-render wires without the open flag, so an error does not open the menu.
- The hidden selects remain the posted values.

## Not modelled

- No server entity, column, endpoint or migration: the menu state is client-only.
- No design token or geometry change: the existing popover/placement rules apply.
- The E2E fixture's book list is a test fixture, not a product entity; its one-book list is
  not the product's full list (the live probe shows 66).