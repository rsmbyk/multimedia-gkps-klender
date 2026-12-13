# Convergence: Operator note entry (spec 287)

**Spec**: `specs/287-operator-note-entry/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-13

**Checked**: every row of `plan.md`'s traceability table against the working
tree — `multimedia/tatib/models.py` + migration 0016,
`multimedia/web/reading/entries.py`, `views.py`, `search.py`, the reading
templates, `static/web/entries.js`, `obs-dock.js`, `projector.js`,
`static/styles/design/components.css`, and the test suites — by the method
each row declared.

**Evidence**

- `test` rows, model lane (FR-001): `NoteEntryModelTests` — 3 green (kind
  value 7, blank refusal with the note sentence, resolve empty). Red first:
  `AttributeError: ... has no attribute 'NOTE'` on all three.
- `test` rows, payload lane (FR-005, US2 edges): the three payload cases in
  `OperatorNoteEntryTests` pass. Red first: entries typed
  `['text', 'text', 'text']` (note fell through to the text branch).
- `test` rows, editor lane (FR-002/003/004, US1): `OperatorNoteEntryTests`
  editor cases + generation carry pass; generation needed no code change
  (D004 held — `_copy_entry` is generic). Red first: 404 `Unknown kind.`
  across add/edit/form. The spec-131 empty-tile count pin was updated to
  five with its supersession named in the test.
- `test` rows, preview lane (FR-002): `test_entry_preview` — 20 ran green
  including both new note cases. Red first: `{"error": "Unknown kind."}`.
- `test` rows, search lane (FR-010): `tests.test_web_search` — green
  including `PageSearchTests::test_note_text_matches`. Red first:
  `StopIteration` (no matching row). Test home differs from the plan's
  naming (`tests/test_web_search.py`, the page matcher's own suite) —
  location only, method unchanged.
- `test` rows, browser lane (US2, US3, FR-006/007/008, SC-002):
  `tests.e2e.test_operator_note` — 8 ran, all pass: stepping onto the note
  (dock live + Rest row + kind mark, projector blank stage, overlay empty,
  cue still truncated with `…` and hover-scroll), next step, first/last/
  consecutive notes, Next band and cue-next naming, header toggle vs item
  jump, Next-band click keeping words hidden, projector entry list naming
  the note. Red first: cue rendered the plain label (no `.cue-running`)
  and the dock header carried no `data-kind="note"` mark.
- Neighbouring browser suites: `test_dock_entry_kind_icons` +
  `test_dock_item_click_keeps_hidden` — 7 green.
- `inspection` row (UI/UX preview): implemented surfaces compared with the
  accepted specimens — add row and 300px tile row, folded-page glyph at
  20px (stage heading) and 16px (dock/sidebar marks), cue still/hover,
  dock Rest row. Matches; the preview's own screenshots are the record.
- `manual` row (SC-003): verified by test instead of manual steps —
  `test_reduced_motion_keeps_the_cue_still` (emulated reduced motion: still
  copy only, hover does not start the scroll). Stronger than declared;
  method is a slice fact, Fold ignores it.
- Full targeted lane (`quickstart.md` unit lane + search + previews):
  552 ran, 6 failures + 2 errors, all pre-existing on the base commit and
  reproduced or board-recorded there: ITEM-217's known-red unit lane
  (legacy tatib payload `kind` field, image-projection screen count,
  shortcuts-sheet groups, slot-badge count — the first three re-run red on
  unmodified `develop` in the main checkout this session), ITEM-261's
  scripture-fragment placeholder pin, the scrollbar 5px pin (spec 270
  changed the lane to 3px), and the 2 Postgres-only PK-validator errors
  under the SQLite dev path (vault-recorded environment limit, spec 193).
  No failure names a note behaviour. `manage.py check` clean;
  `makemigrations --check --dry-run` reports no changes.

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| _(none)_ | — | — | every traceability row checked by its declared method; notes above record two method deviations (SC-003 test-over-manual, search test home), neither a behaviour gap |

**Outcome**: Converged — nothing remains. No `## Phase N: Convergence` tasks
appended. Ready for Fold.
