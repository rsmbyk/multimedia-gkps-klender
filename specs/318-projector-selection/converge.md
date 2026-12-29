# Converge: the projector page and the reading page select only the texts the owner named

**Spec**: `specs/318-projector-selection/spec.md`
**Plan**: `specs/318-projector-selection/plan.md` (traceability table, 72 rows)
**Base**: `develop` at `f3b55d46`; slice branch `feat/318-projector-selection` in this worktree.

## Phase 1: Convergence (Pass 1, 2026-12-29)

Code assessed against Plan's traceability table, each row by its declared method. Evidence is this
slice's own test runs on the final tree.

**Environment note.** The E2E lane ran on Python 3.11.9 with a temporary venv holding Django 5.2.9
and Playwright 1.66.1 (Chromium 161.0.8219.4), because this machine has no venv for the pinned
`requirements.txt` (Django 6.1.4, Playwright 1.47.0). Commands: `manage.py test <labels> --tag=e2e
--noinput` with `DJANGO_DEVELOPMENT_MODE=True` (SQLite in-memory). Run the lane again in CI's pinned
environment before merge.

**New modules (red first, then green):**

- `tests.e2e.test_projector_selection` — on the base rule 6/6 failed: computed `user-select` read
  `auto` on the root, `.screen__line`, `.cue`, `.entry-list__heading`, `.projector-find label`,
  `.sheet`; drags selected `Nas` (cue), the stage line, the empty notice; `Ctrl+A` selected the
  page's text. After the `projector.css` rule: **6/6 OK** (47 s).
- `tests.e2e.test_reading_selection` — on the base CSS 10 of 12 failed and 1 errored: shell drag
  selected `PERJANJIAN LAMA`; `Ctrl+A` included `Kejadian`, `Project`, `TB`, `SIM`, `Add verse`,
  `+ Text`, `Preview`, `Edit`, `Delete`; computed values read `auto` on the shell and header rows,
  `auto` on the closed Filter sheet (inside an open dialog Chromium reports `text`, e.g.
  `.preview__row`, `.sheet__title`); the controls' `#bookFilter`/`#songFilter`/`#searchQuery` and
  stage rows passed before and after. After the `components.css` block: **12/12 OK** (64 s).

**Neighbour suites:**

- Projector (with `tests.test_ci_test_selection`): `test_projector`, `test_projector_cue`,
  `test_projector_keys`, `test_projector_media_loading` — 99 tests, 1 failure
  (`test_the_service_passage_cue_counts_the_current_and_end_verse`, a cue part centre read 869
  where the test expects 868 ± 0.5) and 1 skip. Re-run with `projector.css` reverted to HEAD: the
  same failure reproduces identically — pre-existing, not caused by this slice. The E2E tagging
  test passed (both new classes carry the `e2e` tag).
- Reading: `test_reading`, `test_reading_history`, `test_reading_project`,
  `test_live_reading_freshness`, `test_targeted_reading_updates` — 153 tests in the first run: 1
  failure + 1 error. The failure (`test_song_sort_toggles_between_last_modified_and_alphabetical`,
  `Alpha` first where `Zebra` was expected) reproduces on the untouched stylesheets (both reverted)
  — pre-existing. The errors are environment flakes and move between runs: `sqlite3.OperationalError:
  database table is locked: tatib_tataibadah` and Playwright `TimeoutError` waiting for `.v` /
  `#read` while the shared in-memory SQLite test database is written from two threads (the
  full 153-test run errored once; a verbose rerun cascaded; `test_reading_history` alone errored 2
  of 23; the remaining three modules errored 1 of 28 on `test_service_opened_from_the_list_page_is_tracked`
  with the table lock). None of the errors touches selection or names a selector this slice adds.

**Inspection rows (T017):**

- `git diff static/styles/design/projector.css static/styles/design/components.css`: `projector.css`
  +12 lines only (the `body.projector` rule and the `input, textarea` re-allow after the existing
  `body.projector` block); `components.css` +38 lines appended only (the marked spec 318 block).
- The block carries exactly the accepted preview's selectors; `.entry__plus` (svg-only row),
  `.entry__empty-actions`, `.sheet__title` and `.search-aside` carry no `none` rule. The spec-138
  rule `.rail, .topbar, .drawer-backdrop` (line 4003), `.v__n` (line 1722) and the ≤720px
  `#readBody .v, #readBody .v__text` rule (line 4535) are unchanged (no diff lines there).
- `git status`: only the two stylesheets, the two new test modules, the spec pack, the card and the
  two index/board rows changed — no template, JS, view or model file.
- FR-005 loading/media limb: the rule is on `body.projector` (every loading label is a descendant);
  `test_projector_media_loading` and `test_projector_keys` are green in the projector neighbour run.

**Manual rows (T019):** a throwaway probe (deleted after the run) drove the browser's own
commands in place of the context menu: `document.execCommand('selectAll')` and `'copy'` on the
projector service state left the selection empty and the clipboard at the sentinel; on the reading
side, the Bible chapter selectAll took the stage alone (`Kejadian` absent), the open Filter sheet
(390×844) selectAll gave nothing, and the entry preview modal selectAll took the entry text and its
title and excluded `Add break` and `Multi-line`. 2/2 OK. A human right-click spot-check by the
owner at delivery is still recommended.

**Test-detail notes (no requirement change):**

- Plan traceability mentioned `.preview__ref` alongside `.preview__row`; the live editable-text
  modal renders the title in `.preview__head` (`#previewTitle`) and has no `.preview__ref`, so the
  E2E asserts `.preview__row` (text selectable) and the modal selection. Same FR-012 behaviour.
- The real search-aside title is `Filter by section` and its first chip is `All` (the preview used
  `FILTER BY SECTION` / `Semua`); the E2E asserts `FILTER BY SECTION` (the rendered uppercase
  transform) and `All`.
- On an open `<dialog>` Chromium reports computed `user-select: text` for its content (the UA
  default), so the modal's `.preview__row` and the action sheet's `.sheet__title` assert `text`;
  `.preview__ref` and the closed `.search-sheet` read `auto` before the change.
- At 390×844 the reading title/eyebrow are `display: none` (`:root[data-topbar]`), so the phone
  Bible `Ctrl+A` selects nothing after the change (the old 143-character selection included the
  sidebar, TB/SIM and Project); the phone assertion excludes `Matius` too.

| Requirement | Method | Evidence | Result |
| --- | --- | --- | --- |
| FR-001 (gestures) | test | `P::test_drag_double_click_and_triple_click_select_nothing_on_the_stage`, `P::test_cue_entries_goto_and_shortcuts_words_do_not_select` | met |
| FR-001 (context-menu Select all, projector) | manual | `execCommand('selectAll')` on the service state — selection empty (throwaway probe); owner right-click spot-check recommended | met |
| FR-002 | test | `P::test_ctrl_a_selects_nothing_and_copy_leaves_the_clipboard_unchanged` (five states, sentinel kept) | met |
| FR-003 | test | `P::test_the_two_search_fields_keep_selection_and_copy` (`#entry-list-search`) | met |
| FR-004 | test | `P::test_the_two_search_fields_keep_selection_and_copy` (`#projectorFindInput`) | met |
| FR-005 (states) | test | `P::test_ctrl_a_selects_nothing_and_copy_leaves_the_clipboard_unchanged` (`service`, `entries`, `goto`, `shortcuts`, `empty`), `P::test_empty_service_notice_selects_nothing` | met |
| FR-005 (loading lock, media screen) | inspection | root rule on `body.projector`; `test_projector_media_loading` and `test_projector_keys` green | met |
| FR-006 | test | projector neighbour suites (`test_projector`, `test_projector_cue`, `test_projector_keys`, `test_projector_media_loading`) — only the pre-existing 869/868 failure | met |
| FR-007 (shell chrome) | test | `R::test_computed_map_on_the_bible_chapter`, `R::test_shell_drag_and_double_click_select_nothing`, `R::test_bible_chapter_ctrl_a_takes_the_stage_alone` | met |
| FR-007 (context-menu Select all, reading) | manual | Bible chapter selectAll stage alone; Filter sheet selectAll nothing; preview modal selectAll entry text + title only (throwaway probe) | met |
| FR-008 | test | `R::test_header_eyebrow_and_title_select_while_its_controls_do_not`, `R::test_computed_map_on_the_bible_chapter` | met |
| FR-009 | test | `R::test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing` | met |
| FR-010 | test | `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_computed_map_on_the_bible_chapter` (`.v__n` none), `R::test_phone_width_keeps_the_map` (`.v`/`.v__text` none at 390) | met |
| FR-011 (labels) | test | `R::test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels`, `R::test_phone_action_sheet_actions_do_not_select` | met |
| FR-011 (boundaries) | inspection | `.entry__plus`, `.entry__empty-actions`, `.sheet__title` have no `none` rule in the block; diff shows no such selector | met |
| FR-012 | test | `R::test_preview_modal_break_and_mode_labels_do_not_select`, `R::test_read_only_preview_footer_does_not_select` | met |
| FR-013 | test | `R::test_search_fields_select_and_copy_on_the_reading_pages`, `R::test_computed_map_on_the_bible_chapter` (`#bookFilter`/`#songFilter` text) | met |
| FR-014 | test | `R::test_bible_chapter_ctrl_a_takes_the_stage_alone` (copy limb), `R::test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing` (sheet clipboard sentinel), `R::test_phone_action_sheet_actions_do_not_select` | met |
| FR-015 | test | `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_search_fields_select_and_copy_on_the_reading_pages` (`#searchQuery`) | met |
| FR-016 | test | reading neighbour suites (`test_reading`, `test_reading_history`, `test_reading_project`, `test_live_reading_freshness`, `test_targeted_reading_updates`) — pre-existing failures/flakes only | met |
| SC-001 | test | projector drag/double-click/triple-click tests | met |
| SC-002 | test | `P::test_ctrl_a_selects_nothing_and_copy_leaves_the_clipboard_unchanged` | met |
| SC-003 | test | `P::test_drag_double_click_and_triple_click_select_nothing_on_the_stage` | met |
| SC-004 | test | `P::test_the_two_search_fields_keep_selection_and_copy` | met |
| SC-005 | test | four projector neighbour suites (one pre-existing pixel-centre failure, reproduced on HEAD) | met |
| SC-006 | test | `R::test_bible_chapter_ctrl_a_takes_the_stage_alone`, `R::test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels` | met |
| SC-007 | test | `R::test_computed_map_on_the_bible_chapter`, `R::test_shell_drag_and_double_click_select_nothing` | met |
| SC-008 | test | `R::test_header_eyebrow_and_title_select_while_its_controls_do_not` | met |
| SC-009 | test | `R::test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing` | met |
| SC-010 | test | `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels`, `R::test_phone_action_sheet_actions_do_not_select` | met |
| SC-011 | test | `R::test_preview_modal_break_and_mode_labels_do_not_select`, `R::test_read_only_preview_footer_does_not_select` | met |
| SC-012 | test | `R::test_search_fields_select_and_copy_on_the_reading_pages` | met |
| SC-013 | test | `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_phone_width_keeps_the_map` | met |
| SC-014 | test | five reading neighbour suites (pre-existing failure/flakes only) | met |
| US1/AC1–6 | test + manual | projector module + `execCommand` probe for the menu path | met |
| US2/AC1–5 | test | `P::test_the_two_search_fields_keep_selection_and_copy` | met |
| US3/AC1–4 | test | `R::test_bible_chapter_ctrl_a_takes_the_stage_alone`, `R::test_shell_drag_and_double_click_select_nothing`, `R::test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels`, `R::test_computed_map_on_the_bible_chapter` | met |
| US4/AC1–3 | test | `R::test_header_eyebrow_and_title_select_while_its_controls_do_not`, `R::test_bible_chapter_ctrl_a_takes_the_stage_alone` | met |
| US5/AC1–4 | test | `R::test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing`, `R::test_search_fields_select_and_copy_on_the_reading_pages`, `R::test_stage_text_drag_doubleclick_unchanged` | met |
| US6/AC1–4 | test | `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels`, `R::test_phone_action_sheet_actions_do_not_select` | met |
| US7/AC1–4 | test | `R::test_preview_modal_break_and_mode_labels_do_not_select`, `R::test_read_only_preview_footer_does_not_select` | met |
| US8/AC1–5 | test | `R::test_search_fields_select_and_copy_on_the_reading_pages` | met |
| US9/AC1–3 | test | `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_search_fields_select_and_copy_on_the_reading_pages` | met |

**Outcome**: Converged — nothing remains. 0 gaps (missing / partial / contradicts / unrequested).
The neighbour failures are pre-existing (reproduced with the stylesheets reverted) or environment
flakes (SQLite table lock / timeout), not gaps in this slice; the manual rows were exercised
through the browser's own commands and remain for the owner's spot-check.

## Accepted gaps

(none)

## Cap reached

Not reached — converged on pass 1.

## Phase 2: Convergence (Pass 2, 2026-12-29 — refinement after the owner tried the local branch server)

**Owner instruction**: "can you make the search filters on the sidebars only selectable if you
select it manually in it? i mean, when i press ctrl+A, it only select everything outside the
sidebars (or, in other ways, only texts on the reading stage)".

**Change**: `static/web/reading.js` gains one `keydown` listener — on `Ctrl+A`/`Cmd+A` (no Alt,
no Shift) while `#bookFilter` or `#songFilter` (an `input`/`textarea` inside `#panel` or
`#chapters`) holds focus it calls `preventDefault()`, blurs the field and runs the browser's
Select All, so the selection is the reading stage's text alone; the filter text stays selectable
by hand (drag; typing replaces the dragged span). `multimedia/web/templates/reading/base.html`
bumps the script cache-buster `reading.js?v=15` → `?v=16`. The preview `reading.html` carries the
same listener in its own script (off under "See production") and its readout text says so.
`spec.md` FR-013, US8 and SC-012, the `## UI/UX` fields table, Assumptions and Clarifications
were updated; `docs/spec/reading.md` R99's sidebar-filter sentence and scenario were refined
(same slice, before delivery).

**Evidence (live branch server, 127.0.0.1:63404, Chromium 161 via Playwright)**:

- Before the change: `#bookFilter` focused with `Mat` and Ctrl+A selected `Matius`/`Kej` — the
  field's value only (3 chars), the stage not selected. After: the field is blurred and the
  selection is the stage text — 6,421 characters on `/bible/40/5/` (same as Ctrl+A from the
  stage), 836 on `/songs/1329/`, 450 on `/tatib/1/`; the clipboard carries the stage text
  (6,521 characters with CRLF); the field value and its selection range stay as they were.
- Manual drag inside the field still selects `Mat` (3 characters) and copies it; typing after a
  drag replaces the dragged span.
- `#searchQuery` on the stage, the desktop filter panel and the projector are unchanged.

**Tests**: `tests/e2e/test_reading_selection.py` — `_field_round_trip` now treats the sidebar
fields as manual-only (drag, copy, type replaces the dragged span, Ctrl+A selects the stage) and
`#searchQuery` as the normal stage field; a new
`test_ctrl_a_in_a_sidebar_filter_selects_the_reading_stage` asserts Ctrl+A in `#bookFilter`,
`#songFilter` (song list) and `#songFilter` (Tata Ibadah) selects the stage text alone, equals
the Ctrl+A-from-stage baseline on the Bible page, excludes the filter value, leaves the value
and `activeElement` changed as specified, copies the stage text (case-normalised: the clipboard
keeps the DOM case while `getSelection()` reflects `text-transform: uppercase`), and that
`#searchQuery` still selects its own value. Red before the change (`'Kej' != 'Matius 5\n…'`),
green after: 13/13 in the module (was 12) plus the projector module 6/6.

**Outcome**: converged on pass 2 — 0 gaps; the refinement is folded into R99 with no new
requirement (R99 was added by this slice, not yet delivered).

## Phase 2 (continued) — paint follow-up, 2026-12-29

**Owner report**: "are you sure it is already been applied? both the placeholder and the texts in
the search filters still get selected when i ctrl+A".

**Cause**: the DOM selection (`getSelection()`) and the clipboard excluded the sidebar filters
(measured: `r.intersectsNode(#bookFilter)` false, `Ctrl+A` selection = the stage text), but
Chromium's native document Select All still **paints** the highlight over an `<input>`'s value and
placeholder. Screenshot probes: blue over "Kej"/"Filter books…" after Ctrl+A from the stage and
after the keydown handler; 437 pixels changed against the resting filter region (`Control+A` from
the stage) without the rule.

**Fix**: in the spec 318 CSS block in `static/styles/design/components.css`:
`.panel input:not(:focus)::selection, .chapters input:not(:focus)::selection { background:
transparent; color: inherit; }`. An unfocused filter paints nothing; a drag inside the focused
field still paints its span (more than 20 pixels). The `Ctrl+A` listener in `static/web/reading.js`
stays as written (it blurs the field before Select All, so its paint is also gone). The preview
`reading.html` carries the same rule in its `proposed318` block.

**Evidence**: new `tests.e2e.test_reading_selection.ReadingSelectionE2ETests::
test_ctrl_a_paints_no_highlight_on_the_sidebar_filters` compares screenshots of the filter region
(pixel diff beyond anti-alias threshold): red without the rule (`437 != 0` — Ctrl+A from the stage
painted the typed filter); green with it — 0 pixels for Ctrl+A from the stage, Ctrl+A in the field
and the empty placeholder; a manual drag inside the focused field paints (`> 20` pixels); the song
filter 0 pixels. Module state: 14 tests (was 13) — the paint test, the Ctrl+A test and the fields
test all green (3/3, 40 s); `converge` pass 2 updated, R99 sentence and scenario note the paint.

**Outcome**: converged — 0 gaps. No requirement added; R99 refined in place (same slice, before
delivery).
