# Tasks: mobile reading layout revamp

**Spec**: `specs/296-mobile-reading-layout/spec.md`
**Plan**: `specs/296-mobile-reading-layout/plan.md`
**Verification split**: 23 test · 1 inspection · 2 manual

Run order is sequential in one thread ([P] = order-independent, not concurrent).
Test tasks come first per TDD and run red before the implementation task that
greens them. Phone-viewport tests live in `tests/e2e/` (new modules per story
group, `StaticLiveServerTestCase`, `e2e` tag); geometry probes reuse the
preview-box measurement style. Heavy/browser suites run at the delivery step,
targeted classes during the slice (owner preference recorded in memory).

## Phase 1 — Setup

- [ ] T001 Move ITEM-318 to In progress: `backlog/items/ITEM-318-mobile-reading-layout.md`
  (`status: in-progress`, `updated` = implement date) and its `backlog/board.md` row.

## Phase 2 — Foundational

- [x] T002 [US3] Write the sheet-contract tests in `tests/e2e/test_mobile_sheet.py`:
  hold opens the sheet on a songbook row, release-after-hold fires no navigation,
  movement cancels into scroll, Escape/scrim dismiss with focus returned; run red.
- [x] T003 [US3] Implement the shared sheet in `multimedia/web/templates/reading/base.html`
  + `static/styles/design/components.css` (native `<dialog>`, bottom-anchored,
  `--backdrop` scrim, handle zone) and the hold binding in `static/web/reading.js`
  (500 ms, ~10px movement cancel, `contextmenu` suppressed, click-after-open
  suppressed). Run T002 green.

## Phase 3 — US1 (P1) Toolbar identity + stage scroller

**Goal**: Bible/Tatib/Song identity and the translation toggle live in the phone
toolbar; the stage scrollbar starts below it; search centring survives.

**Independent test**: at 390×844 the toolbar carries each page's identity, the
logo is absent there, Use template is in the toolbar on templates, Media files
is absent on dated services, and the scrollbar track's top is at/below the
toolbar's bottom.

- [x] T004 [US1] Write `tests/e2e/test_mobile_toolbar.py` (Bible header+toggle in
  toolbar, Tatib name/date stack, Song title/songbook stack, logo absent on
  identity pages and present on landing, Use template in toolbar, Media files
  hidden, scrollbar-track geometry, landing centre within 1px); run red.
- [x] T005 [US1] `base.html` topbar identity slots + `reading.js` swap sync (identity
  text/toggle update on in-place swaps) + `components.css`: `--topbar-h` per
  identity kind (58px Bible, 66px two-line), stage-as-scroller at ≤720px with
  `scroll-padding-top`. Run T004 green.

## Phase 4 — US2 (P1) Alkitab books + chapter picker

**Goal**: no collapse button on phone books; labelled full-width back bar and a
number grid in chapters; no scroll chevrons.

**Independent test**: at 390×844 the books drawer shows no collapse control; the
chapter drawer shows "Back to books" full-width and a ≥44px-tile grid, no chevrons.

- [x] T006 [US2] Write `tests/e2e/test_mobile_chapters.py`; run red.
- [x] T007 [US2] `base.html` (visible label in `#chCollapse`), `components.css`
  (hide `#panelCollapse` at ≤720px, grid `#chList` in chapter mode, hide
  `.ch__ind`), `reading.js` (mini unreachable by button at ≤720px). Run T006 green.

## Phase 5 — US3 (P1) List rows hold-to-sheet

**Goal**: songbook/song/service rows lose inline buttons on phone; hold opens
the sheet with today's Edit/Delete flows.

**Independent test**: hold each list's actionable row (sheet with correct
record/actions), tap each (navigation unchanged), hold hymn/disabled/pending
rows (nothing).

- [x] T008 [US3] Extend `tests/e2e/test_mobile_sheet.py` to songs and services
  rows (buttons absent, no trailing reserve, hold sheet, tap navigation, inert
  cases); run red.
- [x] T009 [US3] `reading.js` hold binding on `#panelBody`/`#chList` rows +
  `components.css` (hide `.row-edit/.row-delete` at ≤720px, release the 74px
  reserve/date stack only where the audit probe shows it belongs). Run T008 green.

## Phase 6 — US4 (P1) Song verses tap/hold

**Goal**: verse rows carry tap-to-edit and hold-to-reorder; no gutter buttons on phone.

**Independent test**: tap a verse → its edit modal; hold+drag a verse → order
writes once with renumbering; hymn/single-verse inert.

- [x] T010 [US4] Write `tests/e2e/test_mobile_verses.py`; run red.
- [x] T011 [US4] `songs_verse.js` (row tap → existing verse editor open; row
  pointerdown hold → existing `startDrag`; release-after-hold suppresses edit)
  + `components.css` (gutter acts hidden at ≤720px, number stays). Run T010 green.

## Phase 7 — US5 (P1) Tata Ibadah stage

**Goal**: entries open their sheet on tap (title link exempt), seam bars become
full-width ＋ rows opening the add sheet at that seam.

**Independent test**: tap an entry (sheet: Preview/Edit/Delete), tap its title
(jump unchanged), press a ＋ row (sheet lists the seam's kinds incl. template
slots), add via a kind and land at the right seam.

- [x] T012 [US5] Write `tests/e2e/test_mobile_tatib_stage.py`; run red.
- [x] T013 [US5] `tatib.html` (＋ row per seam incl. start, same insertion markers),
  `_entry_acts.html` consumers, `entries.js` (entry tap → sheet, title-link
  carve-out, add sheet kinds from the same context as today's bars),
  `components.css` (cluster hidden, controls column released at ≤720px). Run T012 green.

## Phase 8 — US6 (P3) Media Library sheet

**Goal**: row tap opens Preview/Remove sheet; remove button off the row; cloud
control stays with its three states.

- [x] T014 [US6] Write `tests/e2e/test_mobile_media_library.py` (row click opens
  sheet not preview, cloud states on row, service links still jump); run red.
- [x] T015 [US6] `static/web/media-library.js` (sheet wiring reusing preview opener
  and remove dialog) + `components.css` (remove hidden at ≤720px). Run T014 green.

## Phase 9 — US7 (P1) Modal fit repairs

**Goal**: every dialog fits phone viewports; the large frame and nested stacks
work with the keyboard open; editor Preview is icon-only on phone.

**Independent test**: the fit-matrix probe passes at 320×568 and 390×844 for
every dialog; nested stacks preserve parent state/scroll/focus.

- [x] T016 [US7] Write the fit audit probe `tests/e2e/test_mobile_dialog_fit.py`
  over the FR-015 matrix (large, compact, preview, chooser, confirmations,
  transfers, service-media, media dialogs, date calendar; nested pairs);
  run and record failing boxes as the audit evidence. [inspection input: probe output]
- [x] T017 [US7] Icon-only editor Preview at ≤720px (`_entry_form.html` span
  visually hidden, aria-label kept) with test in the fit module; run red→green.
- [x] T018 [US7] Repair mechanisms per dialog family chosen by T016's failures
  (D5 candidates) in `components.css`/`generate.css`, `preview.js`, `entries.js`,
  `generate.js`, `date-picker.js`, viewport meta in `base.html`; rerun probe green.
- [ ] T019 [US7] Manual hardware pass (SC-006): real phone, keyboard open/closed,
  landscape, sticky-hover check; record results in `converge.md`. [manual]

## Phase 10 — US8 (P2) Preview gaps two-tap

**Goal**: coarse-pointer gaps reveal on first tap and save on second; dismiss paths save nothing.

- [x] T020 [US8] Write `tests/e2e/test_mobile_preview_gaps.py` (touch context:
  first tap paints reveal + zero save requests, second tap saves once, tap
  elsewhere/scroll disarms; fine-pointer single-click regression); run red.
- [x] T021 [US8] `static/web/preview.js` armed-gap state under `(pointer: coarse)`
  + armed paint class in `components.css`. Run T020 green.

## Phase 11 — US9 (P1) Pickers

**Goal**: Book/Song sheets, Chapter/Verse grids, modal date at ≤720px; desktop menus unchanged.

**Independent test**: each picker in the passage/song editors and the date field
at 390×844 with keyboard open; commits and cascades match today's outcomes.

- [x] T022 [US9] Write `tests/e2e/test_mobile_pickers.py` (sheet presentation,
  ≥44px rows, ≥16px search text, grid tiles, range paint, date OK/Cancel commit
  semantics, desktop anchored-menu regressions); run red.
- [x] T023 [US9] `entries.js` (≤720 presentation for picker menus: sheet restyle,
  search-node lift for Book/Song, grid options, filter hidden), `date-picker.js`
  (modal pending-selection mode), `components.css` sheet/grid/modal rules. Run T022 green.

## Phase 12 — Polish

- [x] T024 [P] Run the fast lane (`manage.py test --exclude-tag=e2e`) and targeted
  existing E2E for reading, sandbox/touch, preview, pickers, and media library;
  fix only regressions this slice caused. [inspection: suite output at Converge]
- [ ] T025 Apply the pre-merge delivery commit when gated: `VERSION` bump (minor)
  + `CHANGELOG.md` [Unreleased] line + board Done (`status: done`, row move) —
  after Gate 2 acceptance and Converge, never before (C-SDD-VER/C-BOARD-GIT).
  The PR opens as draft on the owner's push word; title/body are the squash message.
