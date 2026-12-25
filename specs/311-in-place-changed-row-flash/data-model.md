# Data Model: Only changed rows flash after an in-place update

**Spec**: `specs/311-in-place-changed-row-flash/spec.md`

`none` — no model, field, endpoint or persistence change. The slice is
client-side presentation only:

- **Quiet row record** is a transient in-browser snapshot entry with `key`
  (existing `nodeIdentity`), `el` (row link or stage entry), `rowEl` (the
  containing `li` or the entry), `signature` (normalised row HTML) and `top`
  (scroll-adjusted position), computed inside one quiet refresh and discarded
  when the refresh finishes.
- **Change kind** (`entered` / `edited` / `moved` / `left`) is inferred by
  comparing the before and after records in `diffQuietGroup`; nothing is
  stored, sent or read back.
- **Row identity** already exists (`data-i`, `data-name`, `data-entry-pk`,
  `data-old-item-pk`); the slice reads it and never writes it.
- **Presentation state** (`tabindex`, `style`, `data-nav-group`,
  `aria-describedby`, `aria-current`, cue classes, `is-hidden`,
  `focus-restore-quiet`, `is-modal-origin`) and order bookkeeping (`data-o`,
  contents `data-num` and `.songrow__c`) are excluded from the signature; see
  `research.md` D002 and D003.

**Invariants**

- A row whose normalised signature is equal before and after the refresh never
  receives a flash class (FR-001, FR-002, FR-003).
- An added row receives the enter class when motion is allowed and always its
  surface flash class (FR-004).
- No template, model, migration or endpoint changes (FR-006, Assumptions).
