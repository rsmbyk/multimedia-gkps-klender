# Tasks: freshness updates the page in place (spec 324)

**Spec**: `specs/324-freshness-in-place/spec.md`
**Plan**: `specs/324-freshness-in-place/plan.md`
**Branch**: `feat/324-freshness-in-place`

Red-first per C-SDD-TDD: each pair writes the failing test, then makes it pass. Verification
names match plan.md (`E1`, `E2`, `E3`, `R`, `U`).

## Setup

- [X] T001 Bump the script cache-busters in `multimedia/web/templates/reading/base.html` (`freshness.js?v=3`, the `editors.js` include) so the browser picks up the changed scripts.
- [X] T002 Write the shared test helpers of the new modules (a reading page opened with `window.GKPS_FRESHNESS_INTERVAL = 100`, a version bump thread like `test_live_reading_freshness._bump`, a route-delayed page fetch to observe the badge mid-flight, an open-editor helper).

## US1 — An open page updates itself in place (P1)

- [X] T003 [RED] `E1::test_version_ahead_swaps_the_page_in_place`, `E1::test_same_version_leaves_the_page_alone` (FR-001, US1/AC1, AC4, SC-001).
- [X] T004 [GREEN] `freshness.js`: `pollPage` on a version difference starts `startUpdate()` — the quiet `gkpsNavigate(location.pathname + search, {kind: 'refresh', quiet: true, skipHistory: true, forceServer: true, noLocationFallback: true})`; `shell:page` refresh clears the badge (D001–D003).
- [X] T005 [RED] `E1::test_no_stale_state_and_no_disabled_controls`, `E1::test_update_adds_no_history_entry` (FR-001, FR-002, US1/AC2).
- [X] T006 [GREEN] the normal path no longer calls `invalidate()`; the update adds no history entry (skipHistory) and no pending bars (quiet).
- [X] T007 [RED] `E1::test_badge_says_updating_then_hides` with the page fetch delayed (FR-002, US1/AC2, SC-002).
- [X] T008 [GREEN] badge text set to the being-updated notice while updating; the original badge sentence restored when hidden (D004).
- [X] T009 [RED] `E1::test_template_and_song_pages_update_in_place` (FR-001, US1/AC3, SC-004).
- [X] T010 [GREEN] the update path is page-kind agnostic (the three `TRACKABLE_KINDS` already poll).

## US2 — The operator's place and work survive (P2)

- [X] T011 [RED] `E1::test_place_cue_and_undo_history_survive_the_update` (FR-003, US2/AC1, SC-003).
- [X] T012 [GREEN] confirm the reused `gkpsNavigate` refresh keeps the place, adds no target flash and keeps the undo history; fix only what it does not.
- [X] T013 [RED] `E1::test_dialog_stays_open_and_keeps_typed_text`, `E1::test_dialog_closes_when_its_entry_is_removed` (FR-005, US2/AC2, SC-002).
- [X] T014 [GREEN] `freshness.js`: after a landed swap close only a dialog whose own entry (`#editorModal form[data-entry-id]` / `[data-old-item-pk]`) is absent from `#read` (D007); other dialogs stay untouched.
- [X] T015 [RED] `E1::test_pending_write_and_save_refresh_skip_the_update`, `E1::test_malformed_or_failed_poll_changes_nothing`, `E1::test_navigating_away_discards_the_update_answer` (FR-004, US1/AC5, US2/AC3–AC4, SC-005).
- [X] T016 [GREEN] keep the fences; add the `updating` flag so no poll (and no Reload) starts a second navigation (D006).
- [X] T017 [RED] `E1::test_version_ahead_again_mid_update_wins`, `E1::test_same_content_bump_is_harmless`, `E1::test_list_only_navigation_keeps_freshness_state` (edge cases, FR-009).
- [X] T018 [GREEN] the flag clears when the promise settles; the next poll runs normally.
- [X] T019 [RED] `E3::test_conflict_save_keeps_typed_text_and_reopens_fresh` (FR-012, US2/AC6, SC-007).
- [X] T020 [GREEN] `editors.js` `submit()`: a 409 with `error: 'conflict'` captures the typed field values by name (never the hidden versions), re-opens the entry form, and restores the values into the fresh form (D008).
- [X] T021 [RED] `E3::test_second_save_applies_the_text`, `E3::test_conflict_reopen_saves_nothing_until_save` (FR-012, SC-007, I7).
- [X] T022 [GREEN] the re-opened form carries the fresh `expected_version`, so the next Save passes; nothing auto-submits.

## US3 — When the page cannot be updated in place (P3)

- [X] T023 [RED] `E2::test_failed_fetch_applies_invalidation_then_retry_clears` (FR-006, US3/AC1–AC2, SC-005).
- [X] T024 [GREEN] `startUpdate` resolves `false` → `invalidate()` (the today's invalidation, unchanged); while the fallback is up the poll retries the update (D005).
- [X] T025 [RED] `E2::test_404_is_treated_as_a_failed_update`, `E2::test_malformed_poll_never_falls_back` (FR-006, US3/AC4, FR-004).
- [X] T026 [GREEN] the 404 path resolves false the same way; a malformed poll answer never triggers anything.
- [X] T027 [RED] `E2::test_reload_button_clears_the_invalidation`, `E2::test_reload_during_an_update_applies_once` (FR-007, US3/AC3, I5).
- [X] T028 [GREEN] the Reload handler keeps the manual path and is a no-op while an update is already running.

## Rewritten pins and guards

- [X] T029 Rewrite the invalidation expectations in `R` (`test_live_reading_freshness.py`) to the new rule (in place; dialog stays; removed-entry dialog closes), keeping the fence tests intact (D010).
- [X] T030 Update the `U` pins (`tests/test_freshness_js.py`) that assert the old `invalidate()` call path; red first where the pin checks behaviour.
- [X] T031 Run the guard suites: `R`, `test_navigation_freshness`, `test_sidebar_save_freshness`, `test_text_screen_breaks`, `U` (SC-006).

## Converge, Fold and delivery

- [X] T032 [INSPECTION] INSP-1: the diff touches no endpoint, route, model, migration or payload key (contracts); no storage added for the badge, version or captured text (data-model).
- [X] T033 [INSPECTION] INSP-2: `docs/spec/reading.md` R72/R74 rewritten and the R96/R100 badge sentences reconciled (FR-011) — checked on the Fold diff.
- [X] T034 [MANUAL] The two-client look on a real deployment (edit in one browser, watch the other, block the network for a poll) — recorded in `converge.md` (not executable in this environment).
- [X] T035 Run the new modules and guards green; run the preview probe; write `converge.md` (pass 1).
- [X] T036 Fold `docs/spec/reading.md`: rewrite `R72` (updates itself in place instead of invalidating), rewrite `R74` (the badge wording/Reload as the manual path), reconcile the badge mentions in `R96` and `R100`; Fold commit.
- [ ] T037 Delivery on the owner's word: push, anchor issue for ITEM-360, draft PR with Refs, card In review.
- [ ] T038 Delivery close: bump `patch` (`VERSION` 1.54.3 → 1.54.4) + CHANGELOG line, card Done, merge on the owner's word.
