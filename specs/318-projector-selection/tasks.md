# Tasks: the projector page and the reading page select only the texts the owner named

**Spec**: `specs/318-projector-selection/spec.md` (Accepted — gate 1, 2026-12-29)
**Plan**: `specs/318-projector-selection/plan.md`
**Verification split**: 68 test · 2 inspection · 2 manual
**Order run**: to be recorded at Implement; the tasks are sequential (no `[P]` tasks) — each story writes its failing tests before the stylesheet edit that turns them green (TDD-01)

## Phase 1 — Setup

- [X] T001 Confirm the slice at its starting point: worktree on `feat/318-projector-selection` with the accepted spec pack and card uncommitted (`C-SDD-GIT`); card ITEM-349 stays in Backlog for the owner to promote (`BRD-04`); record the baseline of the neighbouring suites where the browser lane is available (`tests.e2e.test_projector`, `test_projector_cue`, `test_projector_keys`, `test_projector_media_loading`, `test_reading`, `test_reading_history`, `test_reading_project`, `test_live_reading_freshness`, `test_targeted_reading_updates`), and name any lane not runnable on the machine in `converge.md` (quickstart §Not yet runnable).

## Phase 2 — US1 (P1) 🎯 MVP: the projector page selects nothing

**Goal**: outside its two fields the projector page selects nothing by drag, double-click, triple-click or `Ctrl+A`, and a copy leaves the clipboard unchanged.
**Independent test**: `test_drag_double_click_and_triple_click_select_nothing_on_the_stage` — red on the base rule (computed `auto`, `Ctrl+A` non-empty), green after T003.

- [X] T002 [US1] Write the failing E2E module `tests/e2e/test_projector_selection.py` (`ProjectorSelectionE2ETests`, `@tag('e2e')`, shared `sync_playwright`, `chromium.launch()`, fixtures: a service with a text entry and a text-only service with no entries): `test_computed_user_select_roots_and_fields`, `test_drag_double_click_and_triple_click_select_nothing_on_the_stage`, `test_ctrl_a_selects_nothing_and_copy_leaves_the_clipboard_unchanged` (sentinel written, context granted clipboard permissions), `test_cue_entries_goto_and_shortcuts_words_do_not_select` (`j`, `g`, `k`), `test_empty_service_notice_selects_nothing` (US1/AC1–6, FR-001, FR-002, FR-005, SC-001, SC-002, SC-003). Run it and read the failure (TDD-02).
- [X] T003 [US1] Make it pass with the least change: in `static/styles/design/projector.css`, after the existing `body.projector { … }` block, add `body.projector { -webkit-user-select: none; user-select: none; }` and `body.projector input, body.projector textarea { -webkit-user-select: text; user-select: text; }` (FR-001, FR-002, FR-005). Run T002 green.

## Phase 3 — US2 (P1): the two projector search fields keep selection and copy

**Goal**: the entries and Go To search fields select and copy by drag and `Ctrl+A`, and typing replaces a selection, exactly as today.
**Independent test**: `test_the_two_search_fields_keep_selection_and_copy` — green before and after T003.

- [X] T004 [US2] Add `test_the_two_search_fields_keep_selection_and_copy` to `tests/e2e/test_projector_selection.py`: `j` → `#entry-list-search`, `g` → `#projectorFindInput`; a mouse drag within the value selects a span, `Control+A` selects the whole value, `Control+C` copies exactly it, typing replaces the selection; focus in a field then a click on the stage clears the field's selection and leaves the page selecting nothing (US2/AC1–5, FR-003, FR-004, SC-004). Run it before and after T003 and record that both are green.

## Phase 4 — US3 (P1): the reading shell selects nothing

**Goal**: the sidebar list and chapter rail (and the already-covered main rail) never enter a selection; the shell's search fields keep it.
**Independent test**: `test_computed_map_on_the_bible_chapter` shell rows and `test_shell_drag_and_double_click_select_nothing` — red on the base rule (`auto`), green after T006.

- [X] T005 [US3] Write the failing E2E module `tests/e2e/test_reading_selection.py` (`ReadingSelectionE2ETests`, `@tag('e2e')`, shared `sync_playwright`, `chromium.launch()`; fixtures: Bible language/version, books in both testaments with chapters and verses, a hymn songbook and song, a Tata Ibadah service with a text entry, searchable words): `test_computed_map_on_the_bible_chapter` (shell rows: `.rail__name`, `.group__head`, `.book__n`, `.ch-num`; `#bookFilter` text), `test_shell_drag_and_double_click_select_nothing` (drag from the group heading across the last book name; double-click the heading), `test_bible_chapter_ctrl_a_takes_the_stage_alone` (stage words kept; chrome words "Project", "TB", "SIM", "Undo", "Redo", other book names absent; copied selection carries the stage alone) (US3/AC1, AC2, AC4, FR-007, FR-013, FR-014, SC-006 shell part, SC-007). Run it and read the failure (TDD-02).
- [X] T006 [US3] Add the marked `/* spec 318 — selection map */` block at the end of `static/styles/design/components.css`: `.rail, .panel, .chapters { -webkit-user-select: none; user-select: none; }` and the `input, textarea` re-allow for `.rail, .panel, .chapters` (`.rail` is already `none` via the untouched spec-138 rule; the duplicate keeps the accepted block verbatim) (FR-007, FR-013). Run T005 green.

## Phase 5 — US4 (P1): the reading header selects only its eyebrow and title

**Goal**: `header.read__head` is unselectable except `.read__eyebrow` and `.read__title`.
**Independent test**: `test_header_eyebrow_and_title_select_while_its_controls_do_not` — red on the base rule, green after T008.

- [X] T007 [US4] Extend `tests/e2e/test_reading_selection.py` with `test_header_eyebrow_and_title_select_while_its_controls_do_not`: double-click a word of the eyebrow and of the title; drag from the eyebrow across the title; `Ctrl+A` excludes "Project", "TB", "SIM", "Undo", "Redo"; computed `.read__head` `none`, `.read__eyebrow`/`.read__title` `text`, `.read__lang a`, `.reading-history button`, `.read__project-btn` `none` (US4/AC1–3, FR-008, SC-008). Run it red.
- [X] T008 [US4] Add the header group to the `components.css` block: `.read__head { -webkit-user-select: none; user-select: none; }` and `.read__eyebrow, .read__title { -webkit-user-select: text; user-select: text; }` (FR-008). Run T007 green.

## Phase 6 — US5 (P1): search selects as today except the Filter sheet

**Goal**: search results keep selecting, including the desktop filter panel; the Filter sheet dialog selects nothing.
**Independent test**: `test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing` — the sheet limb red before T010, the desktop-panel limb green throughout.

- [X] T009 [US5] Extend the module with `test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing`: at 1440×900 on `/search?q=<q>` assert `.search-aside__title` and `.search-aside__opt` compute `auto`, a double-click on the panel title and a drag title→last chip select, and `Ctrl+A` includes the filter words; at 390×844 click `#searchFilterTrigger` to open `#searchFilterSheet`, assert `.search-sheet__title`, `.search-sheet__opt`, `.search-sheet__close` compute `none`, `Ctrl+A` in the sheet leaves 0 characters and the clipboard sentinel unchanged, and a drag across the sheet selects nothing (US5/AC1–3, FR-009, SC-009). Run it and read the failure.
- [X] T010 [US5] Add `.search-sheet` to the shell rule in the `components.css` block, with the `.search-sheet input, .search-sheet textarea` re-allow (the final block matches the accepted preview selector for selector) (FR-009). Run T009 green; confirm `.search-aside` has no `none` selector in the diff.

## Phase 7 — US6 (P1): Bible, song and service text selects except the service's button labels

**Goal**: reading text selects as today; the service add-row labels and entry-action labels (and the phone action sheet's actions) do not.
**Independent test**: `test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels` and `test_phone_action_sheet_actions_do_not_select` — red on the base rule, green after T012.

- [X] T011 [US6] Extend the module with `test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels` (song `Ctrl+A`: lyric kept, "Add verse"/"Project"/songbook code and sidebar rows absent; Tata Ibadah `Ctrl+A`: entry text kept, "+ Text", "+ Song", "+ Add option", "Preview", "Edit", "Delete" absent; computed `.entry__add-label`, `.entry__ctrl-label`, `.slot__add-row`, `.entry__acts` `none`, `.tatib__tx` `auto`) and `test_phone_action_sheet_actions_do_not_select` (390×844 touch context: tap the entry text → `#actionSheet[open]`; computed `.sheet__actions` and `.sheet__action span` `none`, `.sheet__title` `auto`; `Ctrl+A` in the sheet leaves the actions out and the entry title in) (US6/AC2–4, US3/AC3, FR-011, SC-010). Run them red.
- [X] T012 [US6] Add the service group to the block: `.entry__start, .entry__add, .slot__add-row, .entry__acts, .sheet__actions { -webkit-user-select: none; user-select: none; }` (FR-011). Run T011 green.

## Phase 8 — US7 (P1): the entry preview modal selects except its break and mode labels

**Goal**: the modal's entry text and reference keep selecting; "Add break"/"Remove break" and the mode switch labels (and the read-only "Custom breaks" footer) do not.
**Independent test**: `test_preview_modal_break_and_mode_labels_do_not_select` and `test_read_only_preview_footer_does_not_select` — red on the base rule, green after T014.

- [X] T013 [US7] Extend the module with `test_preview_modal_break_and_mode_labels_do_not_select` (click `[data-preview-open]`, wait for `#previewModal[open]`; computed `.preview__gap`, `.preview__gap [data-break-label]`, `.preview__screen-mode`, `.preview__screen-mode button` `none`, `.preview__row`/`.preview__ref` `auto`; `Ctrl+A` in the modal keeps the entry text and excludes "Add break", "Remove break", "Multi-line", "Single-screen"; a double-click on a gap label and on a mode button selects 0) and `test_read_only_preview_footer_does_not_select` (`@override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True)`: `[data-mode-readonly]` visible, computed `none`, `Ctrl+A` excludes "Custom breaks" and the switch labels, entry text kept) (US7/AC1–4, FR-012, SC-011). Run them red.
- [X] T014 [US7] Add the preview group to the block: `.preview__gap, .preview__screen-mode, .preview__mode-readonly { -webkit-user-select: none; user-select: none; }` (FR-012). Run T013 green.

## Phase 9 — US8 + US9 (P1/P2): the reading fields and the stage keep their selection

**Goal**: `#bookFilter`, `#songFilter` and `#searchQuery` still select and copy; the reading text and the phone width follow the same map.
**Independent test**: `test_search_fields_select_and_copy_on_the_reading_pages` (control), `test_stage_text_drag_doubleclick_unchanged`, `test_phone_width_keeps_the_map` — green after T014; the field and stage controls green before as well.

- [X] T015 [US8] Add `test_search_fields_select_and_copy_on_the_reading_pages` to `tests/e2e/test_reading_selection.py`: `#bookFilter` (Bible), `#songFilter` (song list and Tata Ibadah), `#searchQuery` (search landing) — a mouse drag within the value selects a span, `Control+A` selects the whole value, `Control+C` copies exactly it, typing replaces; focus in a field then a click on the sidebar, a chapter tile or the filter panel title clears the field's selection and the chrome behaves (US8/AC1–5, US9/AC3, FR-013, FR-015, SC-012). Run it before and after T014 and record that both are green.
- [X] T016 [US9] Add `test_stage_text_drag_doubleclick_unchanged` (Bible verse drag/double-click, song verse, Tata Ibadah text, results intro; `.v__text` `auto`, `.v__n` `none`) and `test_phone_width_keeps_the_map` (390×844: Bible `Ctrl+A` excludes "TB", "SIM", "Undo", "Project", `.v__text` `none` (existing ≤720px rule), `.v__n` `none`, `.read__head` `none`, `.read__eyebrow` `text`; Tata Ibadah `Ctrl+A` excludes the service labels) (US9/AC1–2, US6/AC1, FR-010, FR-015, FR-016 phone limb, SC-013). Run them green.

## Phase 10 — Polish

- [X] T017 Inspect the boundaries and the diff: `.entry__plus` (svg-only row) and `.entry__empty-actions` and `.sheet__title` carry no `none` rule (FR-011 boundary row); the spec-138 `.rail, .topbar, .drawer-backdrop` rule, the `.v__n` rule and the ≤720px `#readBody .v, #readBody .v__text` rule are unchanged; no template, JS, view or model file is touched.
- [X] T018 Run the targeted modules green (`tests.e2e.test_projector_selection`, `tests.e2e.test_reading_selection`) and the neighbouring suites listed in T001; re-read the two previews' before/after toggles against the shipped selectors; record in `converge.md` any lane not runnable in the environment.
- [X] T019 Manual context-menu checks (plan traceability `manual` rows): projector — right-click the stage → Select all then Copy, selection stays empty and the clipboard keeps the sentinel; reading — Bible chapter Select all takes the stage alone, the Filter sheet Select all selects nothing, the entry preview modal Select all takes the entry text and reference alone. Record the outcome in `converge.md`.
- [X] T020 Fold bookkeeping at Converge: add `projector/R23` to `docs/spec/projector.md` and `reading/R99` to `docs/spec/reading.md` (guards R13/R19 and R50/R79/R80/R97 preserved), write `fold.md`, make the Fold commit; apply `bump: patch` with its `CHANGELOG.md` `[Unreleased]` line pre-merge (VER-04); push only on the owner's word; card moves follow the board rules (owner's Ready promotion, delivery's `In review`).

## Phase 11 — Convergence

- Recorded: `converge.md` pass 1 against the plan's traceability table (72 rows: 68 test · 2 inspection · 2 manual) — converged, 0 gaps; the manual rows exercised through the browser's own selectAll/copy commands in a throwaway probe (2/2 OK), owner spot-check recommended. Fold: `projector/R23` and `reading/R99` added, `fold.md` written, Fold commit `feat(reading): limit text selection to the owner's map (spec 318)`. The `bump: patch` with its `CHANGELOG.md` `[Unreleased]` line and the delivery steps remain for the owner's word (VER-04; no push without it).
- Refinement (2026-12-29, after the owner tried the local branch server): "can you make the search filters on the sidebars only selectable if you select it manually in it? i mean, when i press ctrl+A, it only select everything outside the sidebars (or, in other ways, only texts on the reading stage)" → `static/web/reading.js` gains the sidebar-filter `Ctrl+A` listener (field blurred, browser Select All → the reading stage's text); `base.html` bumps `reading.js?v=16`. Spec FR-013/US8/SC-012, UI/UX fields, Assumptions and Clarifications updated; `docs/spec/reading.md` R99 sentence and scenario refined; preview `reading.html` + README carry the same listener and rows. `tests/e2e/test_reading_selection.py`: `_field_round_trip` treats the sidebar filters as manual-only plus new `test_ctrl_a_in_a_sidebar_filter_selects_the_reading_stage`; red before (`'Kej' != 'Matius 5…'`), green after — 13/13 in the module, projector 6/6, `tests.test_ci_test_selection` OK. `converge.md` pass 2; second commit on the same local branch (unpushed).
- Follow-up (2026-12-29, owner: "both the placeholder and the texts in the search filters still get selected when i ctrl+A"): the selection and clipboard excluded the filters but Chromium painted the highlight over the unfocused input. The spec 318 CSS block in `static/styles/design/components.css` gains `.panel input:not(:focus)::selection, .chapters input:not(:focus)::selection { background: transparent; color: inherit; }` (a drag in the focused field still paints); preview `reading.html` carries the same rule. New `test_ctrl_a_paints_no_highlight_on_the_sidebar_filters` (screenshot pixel diff: red 437 px without the rule, green 0 with it; manual drag > 20 px). Module 14 tests; spec FR-013/US8/SC-012, UI/UX table, Assumptions, Clarifications; `docs/spec/reading.md` R99; `converge.md` pass 2 continued; `fold.md` note.
