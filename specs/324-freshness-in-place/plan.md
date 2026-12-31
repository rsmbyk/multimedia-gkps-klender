# Implementation Plan: a page that changed elsewhere updates itself in place

**Spec**: `specs/324-freshness-in-place/spec.md` (Accepted — gate 1, 2026-12-31)
**Branch**: `feat/324-freshness-in-place`
**Cards**: ITEM-360 (Speccing; Ready is the owner's move, BRD-04)
**Bump**: `patch` — user-visible behaviour change on the existing reading freshness: the
in-place update replaces the stale-page invalidation for the normal case (the badge notice,
the dialog rule and the conflict re-open are behaviour inside the existing capability); no new
capability area, route, model or entity, following the spec 321/323 precedent; declared at
Plan per VER-03 / C-SDD-VER, applied pre-merge per VER-04
**Preview**: `specs/324-freshness-in-place/preview/index.html` (static; the Clarify-accepted
states: updating badge, update behind the dialog, conflict re-open, removed-entry close,
failure fallback, Today mode for comparison)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Vanilla JS: `static/web/freshness.js` (the update trigger, badge notice, fallback, stale retry, dialog check), `static/web/editors.js` (409 conflict re-open); templates' script cache-busters in `multimedia/web/templates/reading/base.html`; no Python change |
| Primary dependencies | None added. Playwright (Python) E2E (the reading page, the version bump made by a thread like the existing freshness modules); `node` for the `freshness.js` unit pins on the `tests/test_freshness_js.py` seam |
| Storage | None — no model, migration or payload key change (data-model; invariants I1–I8) |
| Testing | Three new E2E modules (`tests/e2e/test_freshness_in_place.py`, `tests/e2e/test_freshness_fallback.py`, `tests/e2e/test_editor_conflict_reopen.py`), the rewritten invalidation tests in `tests/e2e/test_live_reading_freshness.py`, the updated unit pins in `tests/test_freshness_js.py`, and the freshness/navigation/sidebar/editor modules as guards (SC-006) |
| Target platform | Reading pages (`/tatib/<id>/`, template, song) — Chromium, desktop widths; a second client simulated by a version bump and a page fetch `no-store` |
| Project type | Server-rendered Django templates with vanilla JS and static stylesheets (no framework) |
| Performance goals | The update is one `no-store` page fetch per version difference (the same fetch the badge's Reload made); no extra request per poll; one update at a time (I5) |
| Constraints | No endpoint, model field or payload change (contracts); the existing in-place refresh path is reused (D001); the fences and reading/R73 stay unchanged (FR-004, FR-010); no per-entry changed count/names/flash (owner skipped; FR §Assumptions, I8) |
| Scale / scope | 2 JS files, 1 template (cache busters), 3 new E2E modules + 1 rewritten module + updated unit pins, `docs/spec/reading.md` at Fold |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | The behaviour lands in `reading/R72` (rewritten), `reading/R74` (rewritten) and the badge sentences of `reading/R96`/`R100` (FR-011) at Fold; this plan carries no capability text |
| 2. The owner approves; the agent never grants itself an approval | pass | Owner accepted gate 1 on 2026-12-31 after four Clarify rounds (badge, failure, dialog rule, changed entries skipped); the cards' Ready move stays the owner's (BRD-04); gate 2 precedes Implement |
| 3. Evidence beats assertion | pass | Every FR, SC and scenario is a red-first Playwright test except one inspection (the docs sentences reconciled at Fold) and one manual two-client look (recorded at Converge) |
| 4. The record keeps what it retracts | pass | The deferred, corrected and skipped Clarify rounds are recorded in the spec's Clarifications; the old invalidation stays exactly as the fallback (FR-006) and as reading/R74 for Reload |
| 5. Reversible by default | pass | Guarded JS edits in one worktree; no push or commit before Fold; no branch or worktree deletion |
| 6. No names, no secrets | pass | No person named; no credential touched; anchors are created when the cards enter Ready (BRD-10) |
| 7. The smallest honest thing | pass | One quiet `gkpsNavigate` refresh (already exists), the shipped badge with a second sentence, a dialog-removed check, a 409 handler that re-opens the same form — no new abstraction beyond small helpers in `freshness.js` |

Re-checked after Phase 1: pass — no new component, dependency, endpoint or payload the FRs do
not require.

## Phase 0 — Research

See [`research.md`](research.md) (D001–D010). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — n/a: no persisted entity; invariants I1–I8 and the
  browser-side view state (baseline, `updating` flag, badge text, `pageStale`, dialog ↔ entry
  check, captured typed values) named.
- [`contracts/README.md`](contracts/README.md) — none exposed; the existing endpoints, the
  `gkpsNavigate` API and the DOM events the slice relies on are listed.
- [`quickstart.md`](quickstart.md) — the targeted E2E and unit commands, the guard run and the
  preview check.
- Preview components: `preview/index.html` is this plan's design entry; the implementation
  carries the badge's being-updated wording and the dialog/conflict rules.

## Traceability

Every `FR-###`, `SC-###` and story scenario, with its component and verification method.
`E1` = `tests/e2e/test_freshness_in_place.py` (class `FreshnessInPlaceE2ETests`);
`E2` = `tests/e2e/test_freshness_fallback.py` (class `FreshnessFallbackE2ETests`);
`E3` = `tests/e2e/test_editor_conflict_reopen.py` (class `EditorConflictReopenE2ETests`);
`R` = `tests/e2e/test_live_reading_freshness.py` (class `LiveReadingFreshnessE2ETests`,
rewritten and guard);
`U` = `tests/test_freshness_js.py` (unit pins, updated).
A `test` row becomes two TDD tasks (red, then green) per C-SDD-TDD.

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 update in place on version difference (no reload, no `pageStale`, no disabled control, no dialog closed) | `freshness.js` `pollPage` → `startUpdate`; `reading.js` `gkpsNavigate` (existing) | `test` → `E1::test_version_ahead_swaps_the_page_in_place`, `E1::test_no_stale_state_and_no_disabled_controls`, `E1::test_template_and_song_pages_update_in_place` | D001, D002; I1 |
| FR-002 badge says "edited elsewhere — updating…" during the fetch, hides after; quiet (no bars, no history entry) | `freshness.js` badge text + `shell:page` clearStale; `skipHistory` | `test` → `E1::test_badge_says_updating_then_hides`, `E1::test_update_adds_no_history_entry` | D004; I2 |
| FR-003 place kept, no target flash, undo history kept | `gkpsNavigate` `kind: 'refresh'` / `applyPage` (existing) | `test` → `E1::test_place_cue_and_undo_history_survive_the_update` | reading/R96, R100 unchanged for a same-target refresh |
| FR-004 fences hold (generation, pending writes, save refresh, reorder baseline, live check, malformed no-op) | `freshness.js` `pollPage` gates, `editor:saved`, `freshness:write`, `freshness:baseline` | `test` → `E1::test_pending_write_and_save_refresh_skip_the_update`, `E1::test_malformed_or_failed_poll_changes_nothing`; `U` | unchanged from spec 258; I6 |
| FR-005 dialog stays open with typed text; removed entry → dialog closes at once | `freshness.js` after `shell:page` refresh: `#editorModal form[data-entry-id]` vs `#read [data-entry-pk]` | `test` → `E1::test_dialog_stays_open_and_keeps_typed_text`, `E1::test_dialog_closes_when_its_entry_is_removed` | D007; I1 |
| FR-006 failed update fetch → today's invalidation meanwhile; next poll retries; later success clears it | `freshness.js` `startUpdate` `.then(ok)` → `invalidate()`; stale-retry poll | `test` → `E2::test_failed_fetch_applies_invalidation_then_retry_clears`, `E2::test_404_is_treated_as_a_failed_update`, `E2::test_malformed_poll_never_falls_back` | D003, D005; I3 |
| FR-007 badge Reload stays the manual path | `freshness.js` reload handler | `test` → `E2::test_reload_button_clears_the_invalidation`, `E2::test_reload_during_an_update_applies_once` | reading/R74 |
| FR-008 bfcache `pageshow` persisted quiet refresh | `freshness.js` pageshow handler | `test` → `R::test_from_server_uses_no_store_and_pageshow_persisted_quietly_refreshes` | same path as FR-001 (D001) |
| FR-009 `shell:page` stage swap clears; `lists`-only keeps | `freshness.js` `shell:page` listener | `test` → `R::test_stage_swaps_clear_stale_while_list_swaps_preserve_stale` | unchanged |
| FR-010 endpoints, R73 sidebar, in-page nav, save refreshes unchanged | `freshness.js` `watchList`/`reconcile`; `reading.js` | `test` → guard modules `test_sidebar_save_freshness`, `test_navigation_freshness`, `R` | no code change |
| FR-011 R96/R100 badge sentences reconciled | `docs/spec/reading.md` at Fold | `inspection` → INSP-2 (diff at Fold) | with FR-005/FR-002 wording |
| FR-012 conflict-refused (409) save keeps typed text and re-opens the entry with fresh content; one more Save applies | `editors.js` `submit()` 409 branch | `test` → `E3::test_conflict_save_keeps_typed_text_and_reopens_fresh`, `E3::test_second_save_applies_the_text`, `E3::test_conflict_reopen_works_for_text_entry_textarea` | D008; I7 |
| SC-001 new content within one poll, no reload | `E1` | `test` → `E1::test_version_ahead_swaps_the_page_in_place` | poll interval forced to 100 ms |
| SC-002 badge during, hidden after; no disabled control; dialog stays; removed-entry closes | `E1` | `test` → `E1::test_badge_says_updating_then_hides`, `E1::test_no_stale_state_and_no_disabled_controls`, `E1::test_dialog_stays_open_and_keeps_typed_text`, `E1::test_dialog_closes_when_its_entry_is_removed` | |
| SC-003 place kept; no target flash; undo history survives | `E1` | `test` → `E1::test_place_cue_and_undo_history_survive_the_update` | |
| SC-004 template and song pages update in place | `E1` | `test` → `E1::test_template_and_song_pages_update_in_place` | |
| SC-005 failed poll nothing; failed update invalidates; later success/Reload clears | `E1`, `E2` | `test` → `E1::test_malformed_or_failed_poll_changes_nothing`, `E2::test_failed_fetch_applies_invalidation_then_retry_clears`, `E2::test_reload_button_clears_the_invalidation` | |
| SC-006 unchanged freshness behaviour stays green (R73, save refresh, reorder baselines, in-page nav, bfcache) | `R`, guards, `U` | `test` → `R`, `test_sidebar_save_freshness`, `test_navigation_freshness`, `U` | |
| SC-007 conflict save refused, re-opened fresh, typed text kept, second Save applies | `E3` | `test` → `E3::test_conflict_save_keeps_typed_text_and_reopens_fresh`, `E3::test_second_save_applies_the_text` | |
| US1 AC1–AC5 | `E1` | `E1::test_version_ahead_swaps_the_page_in_place`, `E1::test_no_stale_state_and_no_disabled_controls`, `E1::test_template_and_song_pages_update_in_place`, `E1::test_same_version_leaves_the_page_alone`, `E1::test_malformed_or_failed_poll_changes_nothing` | |
| US2 AC1–AC5 | `E1` | `E1::test_place_cue_and_undo_history_survive_the_update`, `E1::test_dialog_stays_open_and_keeps_typed_text`, `E1::test_pending_write_and_save_refresh_skip_the_update`, `E1::test_navigating_away_discards_the_update_answer`, `R::…pageshow…` | |
| US2 AC6 | `E3` | `E3::test_conflict_save_keeps_typed_text_and_reopens_fresh`, `E3::test_second_save_applies_the_text` | |
| US3 AC1–AC4 | `E2` | `E2::test_failed_fetch_applies_invalidation_then_retry_clears`, `E2::test_404_is_treated_as_a_failed_update`, `E2::test_reload_button_clears_the_invalidation` | |
| Edge: newest content wins (version ahead again mid-update) | `E1` | `E1::test_version_ahead_again_mid_update_wins` | the poll after the swap sees the newer version |
| Edge: harmless bump with identical content | `E1` | `E1::test_same_content_bump_is_harmless` | |
| Edge: Reload during an update applies one update | `E2` | `E2::test_reload_during_an_update_applies_once` | I5 |
| Edge: `lists`-only switch keeps the freshness state | `E1` | `E1::test_list_only_navigation_keeps_freshness_state` | |
| Edge: a dialog for another entry stays open | `E1` | `E1::test_dialog_stays_open_and_keeps_typed_text` | |
| Edge: conflict re-open saves nothing on its own | `E3` | `E3::test_conflict_reopen_saves_nothing_until_save` | I7 |
| Edge: malformed poll never falls back | `E2` | `E2::test_malformed_poll_never_falls_back` | |
| Edge: two tabs update from their own polls | not separately automated | covered by `E1::test_version_ahead_swaps_the_page_in_place` (each page owns its poll); `inspection` in INSP-1 (no shared state) | |
