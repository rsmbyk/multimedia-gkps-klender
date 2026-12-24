# Converge: Undo and redo on the open service and song reading stage

**Spec**: `specs/310-reading-stage-undo-redo/spec.md`

## Phase 1: Convergence — 2026-12-24

**Checked**: every row of `plan.md`'s traceability table against the landed
code, by its declared method. Tasks T001–T027 all landed (27/27).

Evidence (all run in this worktree, `DJANGO_DEVELOPMENT_MODE=True`):

- `tests.test_history_js` — 5 tests OK (stack/pointer/truncation, failed-undo
  pointer, identity clearing, badge hide/restore, rapid-toggle cancel).
- `tests.e2e.test_reading_history` — 21 tests OK (edit/add/delete/reorder,
  media delete, screen-breaks, choice group, legacy edit, sidebar rename,
  failed undo, verse edit/add/delete/reorder, hymn lyric, lifetime/reload,
  freshness hide/restore, native undo, geometry, phone geometry, dark press).
- Regression lanes: `tests.test_freshness_js` + `multimedia.web.reading.test_verses`
  (33 unit tests incl. history lane OK); E2E `test_entries`, `test_reorder`,
  `test_verse_reorder`, `test_live_reading_freshness`,
  `test_sidebar_save_freshness`, `test_hymn_verse_owner_edit`,
  `test_add_verse_header`, `test_entry_preview` (102 tests OK);
  `test_tatib_templates`, `test_media_library` (115 tests OK).
  `manage.py check` clean; `makemigrations --check --dry-run` no changes.

Inspection row (T027): checked by inspection — dark-mode pressed accent is
E2E-asserted at the held state (`rgb(124, 156, 240)`), morph classes/timings
are JS-unit asserted, and the morph's feel was owner-approved in the gate-1
preview. No manual rows exist.

### Findings

| ID | Type | Finding | Evidence |
| --- | --- | --- | --- |
| G1 | partial | **Legacy-row deletes are unrecorded.** There is no create endpoint for `TataIbadahItem` (only edit/save/delete), so a deleted legacy row cannot be replayed; `entries.js` capture returns null for old items by design. FR-002/FR-003's "every successful stage save" (Clarify) is met for every kind except this one. Edits to legacy rows do undo/redo. | `multimedia/web/urls.py` old-item routes; `entries.js` `captureDeleteForHistory` oldItem early-return; E2E legacy test covers edit only |
| G2 | partial (residual) | R3 from research (delete seam after an intervening reorder) is argued by stack order (LIFO) and unit truncation tests, but no E2E scenario interleaves a reorder between a delete and its undo. | plan traceability US1 rows; choice/delete E2E pass without the interleave |
| G3 | partial (residual) | Media *create* undo (add-by-upload → undo → redo) is not browser-exercised; the delete/recreate leg is (T009's happy path), and create replay is the same `execForm` mechanism the text-add E2E proves. | media E2E `test_media_entry_delete_undo_and_redo` |

No `missing`, no `contradicts`, no `unrequested` findings. Risks R1 (verse
no-reload), R2 (screen-breaks signatures) and R4 (media recreate) are retired
by their E2E rows. Gate-2-accepted A1 (verse two-step) and A2 (choice group)
both pass their scenarios; the group replay needed one implementation fix
found by E2E (parent guard dropped after step one — 409 without it), now in
`history.js` with the reasoning recorded inline.

**Outcome**: Converged with one accepted gap (G1), pending the owner's
acceptance at this presentation; G2/G3 are residuals inside converged rows,
recorded here and in the closing report. G1 becomes ITEM-336 (backlog) either
way. Pass 1 of 3 — no cap question needed unless the owner rejects the gap.

**Owner disposition (2026-12-24)**: G1 accepted — "accept G1 gap, fold spec 310
without it". Folded with G1 as `not folded — accepted gap` (see `fold.md`).
