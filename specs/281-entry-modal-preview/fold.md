# Fold: Preview the current value in a service entry's new/edit modal

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-13
**Slice**: `specs/281-entry-modal-preview` · **Card**: ITEM-305 · **Spec**: 280

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `R83` | The service entry new/edit modal's **Preview** control at the left end of the action row (before Cancel/Save), opening the existing read-only `#previewModal` built from the form's current values for Text, Passage, Song and Media in Create and Edit; unsaved values appear; a chosen media file is read from the browser and an unsaved slides file is imported so its slides render; a text line-shape change shows the reset split plus notice; the control is disabled until the form is previewable and mirrors Save; Escape/overlay closes only the preview and focus returns; the dialog sits above the page sidebars and its confirm layer is hidden while its popover is closed; no save request. Six scenarios follow. |
| `modified` | header `slices` | `281-entry-modal-preview` added after `279-chooser-preview-read-only` (the list was otherwise `279, 278, …`). |
| `modified` | header `last folded` | 2026-12-12 → 2026-12-13 (this fold). |

No requirement was modified, removed or renamed; no existing `R<n>` text changed. R83 is new and
R82 remains the last prior requirement.

## Drift guard

- **Files changed in this capability**: `docs/spec/reading.md` (R83 + header); the slice's
  implementation and tests — `multimedia/web/reading/views.py`, `multimedia/web/urls.py`,
  `multimedia/web/templates/reading/_entry_form.html`,
  `multimedia/web/templates/reading/_entry_preview_fragment.html`,
  `multimedia/web/templates/reading/_preview_src.html`, `static/web/entries.js`,
  `static/web/media-entry.js`, `static/web/media-pdf.js`, `static/web/preview.js`,
  `static/styles/design/components.css`, `tests/e2e/test_entry_preview.py`,
  `multimedia/web/reading/test_entry_preview.py`; the prepared card/board rows
  (`backlog/items/ITEM-305-preview-entry-modal.md`, `backlog/board.md`); the pack under
  `specs/281-entry-modal-preview/`.
- **Accounted for**: every implementation file maps to FR-001–FR-009 (or is a test/pack file), and
  every changed behavior is in R83 or is the read-only layer/visibility the requirement states. No
  file changed without a corresponding requirement or test. The card/board rows are prepared, not
  moved, per instruction.
- **Declared no behaviour change**: no — this is a new user-visible capability (the Preview control,
  the read-only preview endpoint, and two preview-layer CSS fixes). Save, models, migrations and the
  Save payload are unchanged; that is a *no-change* scope statement, not a no-behaviour-change claim.

## Operations

| Operation | File | Before | After |
| --- | --- | --- | --- |
| Appended requirement | `docs/spec/reading.md` | ended at R82 | R83 + six scenarios |
| Header slices list | `docs/spec/reading.md` | `279, 278, …` | `279, 281-entry-modal-preview, 278, …` |
| Header last folded | `docs/spec/reading.md` | 2026-12-12 | 2026-12-13 |
| Pack | `specs/281-entry-modal-preview/` | absent | spec/plan/research/data-model/quickstart/tasks/contracts/checklists/preview |
| Implementation | `views.py`, `urls.py`, templates, JS, CSS | no Preview control/endpoint | control, endpoint, fragment, media plumbing, CSS fixes |
| Tests | `test_entry_preview.py` (e2e + app) | none for the modal preview | 2 E2E + 9 app tests, fixture verse-ID fix |

No removals. No old-dated sections. Every new/changed record carries `spec 280 / ITEM-305`.

## Counts

- `reading.md` requirements: +1 (`R83`), 0 modified/removed/renamed.
- `reading.md` R83 scenarios: 6.
- `reading.md` header slices: +1 (`281-entry-modal-preview` after 279).
- `reading.md` header last folded: 2026-12-12 → 2026-12-13.
- Pack: 12 files (spec, plan, research, data-model, quickstart, tasks, analysis, fold,
  contracts/README, contracts/entry-preview, checklists/requirements, preview/README).

## Accepted gaps / not folded

- A1 — the card's unsaved-PPTX identity+note sketch vs the implementation's import-then-render:
  escalated; the spec and fold record the import. Not a requirement change.
- A2 — close-only-preview/focus-return for the modal pairing is inspection-only: accepted for this
  slice, with a follow-up E2E recommended. Not a code gap.
- A3 — read-only single-screen splits with blank paragraphs render gap rows (wider than 279's
  wording): escalated; no code change until the owner decides.
- A5 — 280/ITEM-305 collides with the already-merged spec 280-edit-fill-in-prefill (PR #719) on
  `origin/develop`: escalated; renumber before merge.
- A4 — probe re-run environment note: the recorded results stand; no code change.

## Delivery

- Not committed, not pushed, no PR, no board move. The card stays `backlog` with empty
  `spec`/`bump`/`release_version` as instructed; the declared bump is patch 1.41.3 → 1.42.1 and is
  not applied. The spec stays **Draft** (owner review pending); the fold is recorded in the working
  tree only.
- `VERSION`/`CHANGELOG.md` are not touched in this working tree (the slice is uncommitted).
- The reading.md slice list is otherwise newest-first; 280 is placed after 279 per the fold
  instruction, so it reads `279, 280, 278` — move it to the head if the owner prefers strict
  descending order.

## Post-fold notes

None.