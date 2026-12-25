# Fold: Undo a deleted legacy Tata Ibadah row

**Spec**: `specs/311-undo-legacy-row-delete/spec.md` · **Folded**: 2026-12-25

## Capabilities touched

- `reading` (`docs/spec/reading.md`)

## Operations

- **modified** — `reading/R96` "The open service and song page can undo and redo
  its own edits": legacy row create, edit and delete added to the enumerated
  stage saves; the exclusion sentence ("Deleting a legacy TataIbadahItem row is
  outside this history ...") replaced by the recreate rule (recreate as a
  `TataIbadahItem` with its kind, title/text and original `order_number` — the
  rows at or after that number shift back up — never a `ServiceEntry`; Redo
  deletes it); a new scenario "delete a legacy row, undo, redo" added.
- Header: `last folded` moved 2026-12-24 → 2026-12-25; `311-undo-legacy-row-delete`
  prepended to the slices list.

## Counts

- Requirements (`### R<n>` headings, unique): 98 → 98 (no new requirement; R96
  modified).

## Drift guard

- **Files changed in this capability**: `docs/spec/reading.md` (header + R96);
  source: `multimedia/web/reading/views.py`, `multimedia/web/urls.py`,
  `multimedia/web/templates/reading/_old_item_form.html`,
  `multimedia/web/templates/reading/_editor_modal.html`, `static/web/entries.js`,
  `static/web/songs_verse.js`, `multimedia/web/tests.py`,
  `tests/e2e/test_reading_history.py`.
- **Declared no behaviour change**: no — the behaviour delta is R96 above. The
  `songs_verse.js` change is a regression repair restoring `reading/R81`'s "one
  place per press" (the release merge `65ce3915` registered the verse-grip
  keydown handler twice); the `test_media_entry_delete_undo_and_redo` selector
  change is a test-only repair. No undeclared behaviour change ships.

## Verification note

Fold ran only at Converged (pass 1, clean). The delta is the complete behaviour
change of the slice; nothing undeclared shipped. The two pre-existing red tests
fixed in this slice on the owner's baseline decision
(`test_verse_reorder_undo_and_redo`, `test_media_entry_delete_undo_and_redo`)
are covered above.
