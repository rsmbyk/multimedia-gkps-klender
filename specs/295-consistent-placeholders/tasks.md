# Tasks: one placeholder per destination

**Spec**: `specs/295-consistent-placeholders/spec.md`
**Plan**: `specs/295-consistent-placeholders/plan.md`
**Verification split**: 10 test · 1 inspection · 1 manual

Run order is sequential in one thread ([P] = order-independent, not concurrent).
Test tasks come first per TDD and are run red before the implementation task that
greens them. The new module models `tests/e2e/test_navigation_pending.py`
(`StaticLiveServerTestCase`, `slow_network`, frame sampler); the media-direct
update reuses its page helper.

## Phase 1 — Setup

- [x] T001 Move ITEM-317 to In progress: `backlog/items/ITEM-317-consistent-placeholders.md`
  (`status: in-progress`, `updated: 2026-12-14`) and its `backlog/board.md` row.

## Phase 2 — Foundational

- [x] T002 [P] Add the shared harness to `tests/e2e/test_pending_consistency.py`
  (`StaticLiveServerTestCase`, `slow_network`, `_page`, placeholder probe, frame
  sampler) and one failing test
  `test_chapter_refresh_seeds_the_open_chapter`; run red.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: An in-place refresh of an open chapter/song/service/search/media page shows that
page’s own placeholder, not a generic Bible skeleton.

**Independent test**: Open `/bible/1/1/`, refresh in place with a delayed response; the
placeholder is the chapter anatomy seeded “Kejadian 1/2”, with the same box as the sidebar
click.

- [x] T003 [P] [US1] Write `test_chapter_refresh_seeds_the_open_chapter` (open the
  chapter, `window.gkpsNavigate(location.href, {kind:'refresh'})` with a slow route, assert
  `#pvPh-bible` name/no and 5 `p.v`, then settle with no placeholder/busy); run red.
- [x] T004 [US1] `static/web/reading.js`: add the refresh resolution in `navigate()`
  (~1866) — read the current `#read`/URL and pass the resolved kind/seed into
  `seedFrom()`/`placeholderFor()`; no change to `sectionsFor()` for a stage refresh.
  Run T003 green.

## Phase 4 — US2 (P2)

**Goal**: A song/service result click uses the song/service placeholder and seed, not a Bible
one.

**Independent test**: Search a known song and service, click each result with a delayed
response; the placeholder is `#pvPh-song`/`#pvPh-tatib` with the row title/meta (or the
service name), and not `#pvPh-bible`.

- [x] T005 [P] [US2] Write `test_song_search_result_uses_the_song_placeholder` and
  `test_service_search_result_uses_the_service_placeholder` (search the fixture titles,
  click the `songs`/`tatib` rows with a slow route, assert the placeholder id, name/eyebrow
  and row count); run red.
- [x] T006 [US2] `reading.js`: map `.result-row` `data-kind` (`songs`→`song`,
  `tatib`→`service`, `bible`/`passage`→`chapter`) in the result-row binding and add the
  result seed branch to `seedFrom()` (title/meta/URL; unknown part stays “Loading…”).
  Run T005 green.

## Phase 5 — US3 (P2)

**Goal**: A search refresh shows the results anatomy; a direct Media Library open shows the
same three file-row skeletons as the rail.

**Independent test**: Refresh `/search?q=Yoh 3:16` in place and open `/media-library/`
directly with a slow response; the first shows `#pvPh-results` with the query, the second
shows three `.media-library__file[data-skeleton]` rows and “Loading files…” before real rows.

- [x] T007 [P] [US3] Write `test_search_refresh_uses_the_results_placeholder` and
  `test_media_direct_matches_the_rail_skeleton`; run red.
- [x] T008 [US3] `reading.js`: resolve a `results` refresh from the current query/URL so
  `placeholderFor('results')` gets `data.query`; `media_library.html`: add three
  `.media-library__file` skeleton rows with `data-skeleton="true"` and no data/actions;
  `media-library.js`: `render()` removes `[data-skeleton]` rows before its reconcile and
  `init()` keeps the count “Loading files…”. Run T007 green.
- [x] T009 [US3] Update `tests/e2e/test_navigation_pending.py::test_media_library_direct_load_shows_a_loading_state`
  to the three-row skeleton (the spinner is gone by design; the count/settled assertions
  remain); run it green with T007/T008.

## Phase 6 — US4 (P2)

**Goal**: Clearance, supersede, failure and reduced motion keep one consistent pending state.

**Independent test**: Two rapid chapter clicks retarget and clear; a failed fetch falls back
with a full-page load; reduced motion keeps the placeholder and stops the bar sweep.

- [x] T010 [P] [US4] Write `test_pending_clears_on_settlement_and_supersede`,
  `test_failure_falls_back_to_a_full_page_load` and
  `test_pending_is_instant_under_reduced_motion`; run red.
- [x] T011 [US4] `reading.js`: ensure the existing `finish`/`cancel`/`fail` paths clear or
  retarget on the new resolution paths (no new state machine); the reduced-motion sweep is
  already stopped by the global reduced-motion rule. Run T010 green.

## Phase 7 — Polish

- [x] T012 [P] Run the sibling modules named in `quickstart.md`:
  `tests.e2e.test_navigation_pending` (24 tests, OK) and
  `tests.e2e.test_inplace_updates` (7 tests, OK); record the targeted result for Converge
  (SC-005, inspection).
- [x] T013 Run `preview/probe.py` (15/15) and the manual smoke in `quickstart.md`; the
  smoke’s five steps are exercised by the new tests and the sibling modules (chapter
  refresh, song/service search, media direct/rail, save-in-place regression, preview).

## Converge (2026-12-14)

- [x] T014 [Converge] Add `test_bible_search_result_uses_the_chapter_placeholder` for US2
  acceptance 3 (a passage result uses chapter anatomy with the parsed reference); run green.
- [x] T015 [Converge] Record the verification matrix and close Converge (findings C1–C5 in
  `analysis.md`); no code change for C1–C5.
- [x] T016 [Converge] Correct the duplicate R75 (the appearance control already owns it) to
  R86 in `spec.md`/`plan.md`, and add R86 plus the R61/R62 modifications to
  `docs/spec/reading.md`.
- [x] T017 [Converge] Re-run the new/updated tests, grep the pack for R75, and record the
  correction in C6; no code change.
- [x] T018 [Converge] Renumber the card and every spec-pack/board reference from the taken
  ITEM-316 to ITEM-317 (next free on develop/all refs); amend the Fold commit before push;
  no code change.
- [x] T019 [Converge] Re-grep the pack for ITEM-316/ITEM-317 and record C7; the board row
  moves with the PR (In review → Done).

### Converge results

- New/updated tests: 9 in `tests/e2e/test_pending_consistency.py` (OK) + 1 updated in
  `tests/e2e/test_navigation_pending.py` (OK); `test_navigation_pending` full 24 (OK);
  `test_inplace_updates` 7 (OK); `preview/probe.py` 15/15.
- FR-001–FR-012: all rows have a test; FR-005 includes the bible passage result added at
  T014. FR-012 cross-method equality is covered by the media direct/rail markup comparison
  and the preview After matrix (chapter_sidebar/chapter_refresh, song_search/song_sidebar,
  service_search/service_sidebar, search_refresh/search_click all identical in After).
- Findings (Converge run 2): C1 LOW test query fixture (“Verse 1” returns the passage; the
  book name does not); C2 LOW failure test distinguishes the aborted fetch from the fallback
  navigation and asserts the full-page load; pending-before-unload is covered by the
  slow-fetch/supersede tests, and `fail` was not changed; C3 LOW media markup comparison
  strips only `data-skeleton`; C4 INFO the preview’s Now matrix is the old generic state by
  design (Before/Now illustration); C5 INFO reduced-motion duration computes as 1e-05s and
  is asserted <1ms. No CRITICAL/HIGH/MEDIUM; no code change for C1–C5.