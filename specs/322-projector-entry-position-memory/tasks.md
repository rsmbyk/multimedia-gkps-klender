# Tasks: the projector remembers where each PDF, deck, text, song, and passage entry was left

**Spec**: `specs/322-projector-entry-position-memory/spec.md` (Accepted — gate 1, 2026-12-31)
**Plan**: `specs/322-projector-entry-position-memory/plan.md`
**Branch**: `fix/322-projector-entry-position-memory` · **Card**: ITEM-355 (In progress)
**Bump**: patch (declared at Plan)
**Order run**: T001–T014 sequential (no `[P]` tasks), landed in Implement on 2026-12-31 after owner gate 2 acceptance; tasks marked `[X]` as they landed (SDD-20). Red-first was not observed for T002–T012 (recorded as a process deviation in `converge.md`); the checklist stays unticked (owner-owned). Check `converge.md` for actual run results and deviations.

## Format

`- [ ] T### [P?] [Story] description — **Covers:** FR/SC/US/AC; **Test:** test function or
inspection; **Done when:** …`

- `[P]` means parallel-safe; none of these tasks is marked `[P]` because they edit one JS
  closure or one test module in sequence.
- Every `test` requirement in `plan.md` has a red-first task (write the failing test, run it,
  read the failure reason) and a make-pass task in the same phase, per C-SDD-TDD-01.
- File paths are repository-root relative.

## Phase 1 — Setup

- [X] **T001** [Setup] Confirm the slice worktree and baseline before edits — **Covers:** gate 2
  precondition, card hygiene; **Test:** inspection; **Done when:** `git status` shows the spec
  pack/card/board/index as the only uncommitted changes, branch is
  `fix/322-projector-entry-position-memory`, the preview opens at
  `specs/322-projector-entry-position-memory/preview/index.html`, and `quickstart.md` records
  that the local workspace has no Playwright-enabled venv (no test result claimed yet).

## Phase 2 — US1: Display off and on keeps the page (MVP)

- [X] **T002** [US1] Add the failing E2E module scaffold and US1 tests in
  `tests/e2e/test_projector_entry_position.py` — **Covers:** SC-001, SC-002, US1/AC1–AC4;
  **Test:** `test_pdf_page_survives_display_off_and_on`,
  `test_slides_page_survives_display_off_and_on`,
  `test_unavailable_pdf_keeps_unavailable_mark_across_display_off_on`; **Done when:** the class
  `ProjectorEntryPositionE2ETests` (`@tag('e2e')`) builds one service with a three-screen text
  entry, a two-verse song (verse 1 split in two), a three-verse passage, a three-page PDF media
  entry and a single-screen closing text, plus a second service with a deck entry; routes
  `/v1/files/<sha>` and `/v1/slides/<sha>` serve the inline three-page PDF/deck fixture; helpers
  wait for painted PDF canvas/ring and read the active screen and cue; running the three tests
  before the fix fails because the PDF/deck paint page 1 (`1/3`) instead of the expected later
  page after display off/on.
- [X] **T003** [US1] Implement the page-only position store and PDF/deck page restore in
  `static/web/projector.js` — **Covers:** FR-001, FR-005 (write), FR-010, SC-001, SC-002,
  US1/AC1–AC4; **Test:** same three tests green; **Done when:** a closure `positions` map keyed
  by service id and entry key exists with no storage/network write; `projectorEntryPosition`
  helpers identify PDF/deck, text (`split_total > 1`), song and passage kinds; `renderPDFScreen`
  picks the remembered page when valid, else `pdfEnterFromEnd ? numPages : 1`, else 1, then
  remembers the painted page; `move`'s PDF page branch remembers the new page; `clearPDFScreen`
  still resets local `pdfPage`/destroys the document; unavailable PDFs keep their mark and the
  record; no template/CSS change. Run the three US1 tests plus
  `tests.e2e.test_pdf_display` and `tests.e2e.test_powerpoint_display`.

## Phase 3 — US2: PDF and deck entries resume on every in-window path

- [X] **T004** [US2] Add the failing PDF/deck in-window tests to the module — **Covers:** FR-003,
  FR-005, FR-011, FR-012 (completion), SC-003, SC-007, SC-009, US2/AC1–AC8, US6/AC3;
  **Test:** `test_pdf_page_resumes_after_in_window_entry_jumps`,
  `test_slides_page_resumes_after_entry_jump`, `test_pdf_page_resumes_after_go_to_then_back`,
  `test_pdf_page_resumes_after_service_switch`,
  `test_pdf_page_resumes_after_reflow_when_unchanged`,
  `test_pdf_trailing_rest_keeps_page_and_completion_past_rest_resets_to_page_one`,
  `test_pdf_entry_reorder_and_title_edit_keep_remembered_page`,
  `test_pdf_content_edit_starts_page_one`; **Done when:** the eight tests fail before this
  phase's code for the reported reasons (Ctrl+Arrow/Home/End, Service entries list and cue
  controls land page 1; Go To Back, service switch, reflow restart; last page→rest then leaving
  loses page 3 or rest→next fails to reset; content change keeps a stale page) and pass once
  T005 lands. The tests use real keyboard events, the Service entries list, the corner cue
  buttons, Go To/Back, `BroadcastChannel` `show` for service switch, an Update/service bump for
  reflow, and a media change for content edit.
- [X] **T005** [US2] Implement PDF/deck landing, trailing-rest completion and R17 memory
  reconciliation in `static/web/projector.js` — **Covers:** FR-003, FR-004 (PDF/deck keying),
  FR-005, FR-007, FR-008, FR-011, SC-003, SC-007, SC-009, US2/AC1–AC8, US6/AC3–AC4;
  **Test:** the eight T004 tests green plus existing `tests.e2e.test_pdf_display`,
  `tests.e2e.test_powerpoint_display`, `tests.e2e.test_projector`,
  `tests.e2e.test_live_display_transitions`, `tests.e2e.test_goto_shared_state`; **Done when:**
  `entryLanding`/`landingForEntry` resolve a target PDF/deck entry to `entry.start` with the
  remembered page restored by `renderPDFScreen` on every entry landing (`move` entry change,
  `moveTo`/`moveEntry`/`unitBoundary`/`chooseEntryList`, cue entry controls, `moveToBait`,
  channel `show`, `adoptService`, `rereadSession`, Go To Back); `move(+1)` lands on the trailing
  rest from the last page without clearing the record, and from a trailing rest into the next
  entry clears that entry's record; direct jumps from last content or rest never clear; reflow
  keeps title-only/reorder records, drops content-changed ones, and syncs current after
  `GKPSDisplayTransitions.decide`; `display-transitions.js` is unchanged. Existing
  `test_projector_steps_within_pdf_before_adjacent_entry` and
  `test_projector_steps_within_slides_before_adjacent_entry` stay unchanged and green (rest then
  back resumes page `3/3` under the owner's trailing-rest rule).

## Phase 4 — US3: Multi-screen text entries resume on every in-window path

- [X] **T006** [US3] Add the failing multi-screen text tests to the module — **Covers:** FR-002,
  FR-003, FR-005, FR-006, FR-011, SC-004, SC-009, US3/AC1–AC7, US6/AC2; **Test:**
  `test_multiscreen_text_resumes_after_in_window_entry_jumps`,
  `test_text_screen_resumes_after_go_to_then_back`,
  `test_text_screen_resumes_after_service_switch`,
  `test_text_screen_resumes_after_reflow_when_unchanged`,
  `test_text_trailing_rest_keeps_screen_and_completion_past_rest_resets_to_first`,
  `test_text_first_visit_starts_first_screen`; **Done when:** before T007 they fail for the
  reported reasons (text at `2/3` returns `1/3` after Ctrl+Arrow/list/cue jumps, Go To Back,
  service switch and Update; last screen→rest→direct return loses the last screen; rest→next
  fails to complete; a first visit with a backward arrow must still start its first screen).
- [X] **T007** [US3] Implement multi-screen text positions in `static/web/projector.js` —
  **Covers:** FR-002, FR-003, FR-005, FR-006, FR-007, FR-011, SC-004, SC-006, SC-009, US3/AC1–AC7,
  US6/AC2; **Test:** the six T006 tests green plus existing `tests.e2e.test_text_screen_breaks`,
  `tests.e2e.test_single_screen_text_breaks`, `tests.e2e.test_unified_text_screen_mode`,
  `tests.e2e.test_display_session`; **Done when:** multi-screen text (`split_total > 1`)
  remembers a `{kind: 'screen', offset}` record on every content screen step, resolves it on
  every entry landing, keeps it across reflow when the entry content is unchanged (drops on
  content change/title-only rules per D004), leaves blank/rest screens unwritten, clears only on
  trailing rest → next entry, and single-screen text entries get no record. Run the listed
  existing text suites.

## Phase 5 — US4: Song and passage entries resume on every in-window path

- [X] **T008** [US4] Add the failing song and passage tests to the module — **Covers:** FR-002,
  FR-003, FR-005, FR-006, FR-007, FR-008, FR-011, SC-005, SC-007, SC-009, US4/AC1–AC8, US6/AC1,
  US6/AC3; **Test:** `test_song_resumes_after_in_window_entry_jumps`,
  `test_passage_resumes_after_in_window_entry_jumps`,
  `test_song_bait_selection_updates_remembered_screen`,
  `test_song_and_passage_resume_after_go_to_then_back`,
  `test_song_and_passage_resume_after_service_switch`,
  `test_song_and_passage_resume_after_reflow_when_unchanged`,
  `test_song_inter_verse_rest_keeps_last_screen_and_leaving_from_rest_resumes`,
  `test_song_and_passage_trailing_rest_and_completion_past_rest`,
  `test_passage_translation_flip_is_not_remembered`,
  `test_song_and_passage_first_visit_starts_first`,
  `test_passage_verse_outside_new_range_starts_passage_first`,
  `test_song_lyric_edit_drops_remembered_screen`; **Done when:** before T009 the twelve tests
  fail for the reported reasons (song verse 1 split `2/2` or verse 2 and passage verse 4 return
  to first on entry jumps/paths; bait click not remembered; leaving from an inter-verse/trailing
  rest loses the last non-blank screen; translation flips and stays flipped after return; a
  removed passage verse or edited song lyric keeps a stale position; first visits with backward
  input still start first).
- [X] **T009** [US4] Implement song and passage positions in `static/web/projector.js` —
  **Covers:** FR-002, FR-003, FR-005, FR-006, FR-007, FR-008, FR-011, SC-005, SC-007, SC-009,
  US4/AC1–AC8, US6/AC1, US6/AC3–AC4; **Test:** the twelve T008 tests green plus existing
  `tests.e2e.test_projector` song/passage display and cue tests,
  `tests.e2e.test_live_display_transitions`, `tests.e2e.test_goto_shared_state`; **Done when:**
  song entries remember `{kind: 'song', verse, split}` from the screen's verse id and split on
  every non-blank step and bait jump (`moveToBait` and bait selection); passage entries with more
  than one verse screen remember `{kind: 'verse', verse}` from `data-verse`; both resolve on
  every entry landing; inter-verse rests and trailing rest never write; trailing rest → next
  entry clears; reflow keeps a surviving passage verse and an unchanged song lyric/split (clamp
  split), drops removed verse/changed lyric/removed song verse, and syncs current after
  `decide`; translation flip remains reset on entry change (not remembered); single-verse
  passage gets no record.

## Phase 6 — US5: Closing or reloading the window starts each entry at its first position

- [X] **T010** [US5] Add the failing window close/reload/stored-rest tests to the module —
  **Covers:** FR-004, FR-012, SC-010, US5/AC1–AC6; **Test:**
  `test_window_close_resets_each_entry_to_first`,
  `test_reload_resets_each_entry_to_first`,
  `test_window_closed_display_off_reopens_entry_at_first_when_display_on`,
  `test_stored_rest_screen_reopens_as_rest_then_entry_first`; **Done when:** before T011 they
  fail for the reported reasons (reopening after closing/reloading restores a stored mid content
  screen of a text/song/passage entry; closing while display off then turning on shows the later
  screen instead of first; a stored rest screen is wrongly clamped to first instead of staying a
  rest); the PDF close/reload reset cases pass in both modes as today.
- [X] **T011** [US5] Add the new-page boot clamp in `static/web/projector.js` — **Covers:**
  FR-004, FR-012, SC-010, US5/AC1–AC6; **Test:** the four T010 tests green plus existing
  `tests.e2e.test_projector` reopen tests, `tests.e2e.test_display_session`,
  `tests.e2e.test_display_session_refresh`; **Done when:** a new page's `positions` is empty;
  boot `settle` and adopt boot clamp a stored non-blank content screen inside a positioned
  entry to `entry.start` before render, while a stored blank/rest screen (including trailing
  rest) stays that rest; `rereadSession` in the open page resolves through memory (other tab
  `show`/hide and focus keep the position); no `localStorage`/sessionStorage/cookie/server write
  is added and `gkps-display` fields are untouched.

## Phase 7 — US6: Guards, other kinds, content fallback and Polish

- [X] **T012** [US6] Add the failing guard tests to the module — **Covers:** FR-003, FR-004,
  FR-007, FR-009, SC-006, SC-008, US6/AC1–AC5; **Test:**
  `test_first_visit_keeps_existing_entry_rules`,
  `test_single_verse_passage_and_single_screen_text_have_no_inner_position`,
  `test_other_entry_kinds_navigation_is_unchanged`,
  `test_memory_is_page_only_no_storage_written`; **Done when:** the four tests exist and fail
  before T013 where expected (PDF first visit from before starts page 1, backward from after
  final page starts final page, text/song first screen, passage first verse; single-verse passage
  and single-screen text navigation unchanged with no inner position; image/audio/video/note/
  section-break entry navigation and fit `T`/pan/translation flip are unchanged; no new storage
  key appears while positions restore in-window).
- [X] **T013** [US6] Implement remaining guard/fallback adjustments and run focused guard suites
  — **Covers:** FR-006, FR-007, FR-009, SC-006, SC-008, US6/AC1–AC6; **Test:** the four T012
  tests green; inspection: run the focused guard suites listed in `quickstart.md` and inspect
  changed `move`/`renderPDFScreen` paths; **Done when:** first visits and Go To keep existing
  spec 117/118 rules; out-of-range remembered page/screen/verse falls back to first; no changes
  to fit/pan/loading-ring/cue wording/other kinds; existing guard suites
  (`test_pdf_display`, `test_powerpoint_display`, `test_projector_media_loading`,
  `test_image_display`, `test_live_display_transitions`, `test_display_session`,
  `test_display_session_refresh`, `test_goto_shared_state`, `test_text_screen_breaks`,
  `test_single_screen_text_breaks`, `test_unified_text_screen_mode`) have the same pass result
  as baseline and the two existing rest-then-back PDF/deck tests stay unchanged and green.
  Record every run's real result (or the not-runnable environment reason from `quickstart.md`);
  never claim a run that did not happen.
- [X] **T014** [Polish] Final convergence checks before Fold — **Covers:** all; **Test:**
  inspection of changed files and preview; **Done when:** only `static/web/projector.js` and
  `tests/e2e/test_projector_entry_position.py` are added/changed in source (no template, CSS,
  server, URL, storage, dependency or `display-transitions.js` change); preview states match the
  corrected trailing-rest rule; checklist stays unticked (owner-owned); card remains `speccing`
  with `spec`, `branch`, `bump: patch` filled; no commit, push, branch/worktree deletion or Ready
  move; verification results recorded honestly in `analysis.md` Converge/History (to be updated
  by owner/Implement later, not pre-filled).

## Dependency graph

`T001 → T002 → T003 → T004 → T005 → T006 → T007 → T008 → T009 → T010 → T011 → T012 → T013 → T014`

Sequential because all source tasks edit the same `projector.js` closure and all test tasks edit
one E2E module; phases follow story priority (US1 MVP, then PDF/deck paths, text, song/passage,
window reset, guards). No task is parallel-safe.

## Gate 2 boundary

Gate 2 accepted by the owner on 2026-12-31 (plan/research/data-model/contracts/quickstart/tasks/analysis);
the owner chose to move the card Ready and implement. Implementation ran 2026-12-31: all 14 tasks
landed; Converge (`converge.md`, pass 1, 0 requirement gaps) and Fold (`fold.md`, `projector/R24`)
completed. Checklist items remain unticked (owner-owned). No push was made.
