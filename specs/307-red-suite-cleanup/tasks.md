# Tasks: Fix the red test suite

Ordered by family (shared root causes first). Each task ends with its module(s) green in the
sweep shape (`scripts/run_e2e.py <module> --workers 4`; serial fallback where D001 applies).

## Phase 1 — Harness families (product unchanged)

- [x] T001 Fix FR-001: vendor-aware `SongSearchView` (Postgres phrase FTS; SQLite `icontains`
      phrase fallback) in `multimedia/api/search/views.py`; unit lane green on SQLite and
      Postgres [US1] — both full lanes verified 934 OK on 2026-12-19 (`unit-pg-2.log`,
      `unit-sqlite-2.log`). See `converge.md`.
- [x] T002 Drawer dismissal in helpers: `test_entry_pickers` ✓, `test_entry_preview` ✓,
      `test_immediate_editor_open` ✓ (drawerControl at 320px), `test_mobile_pickers` ✓ [US2]
- [x] T003 Scope editor locators (form-scoped; see `converge.md` Pass 3–4):
      `test_sidebar_save_freshness` ✓, `test_immediate_editor_open` ✓,
      `test_edit_request_feedback` ✓, `test_old_rows` ✓, `test_entries` ✓,
      `test_editor` ✓, `test_tatib_hover` ✓ [US3]

## Phase 2 — Stale-expectation families (spec-cited)

- [x] T004 Spec-296 geometry: `test_deleted_stage`, `test_home_search_center`,
      `test_mobile_toolbar`, `test_entry_modal_title`, `test_entry_modal_frame`,
      `test_verse_modal_header` ✓; product fixes: editor head/title band restored per R10/R54
      (spec 266 P4 was never approved), Tata Ibadah topbar identity kinds
      (`service`/`template`), search-home height/centre on phone (R15/R88) — see Pass 5
- [x] T005 Token/colour families: `test_media_filter_pill_hover` ✓, `test_media_age_buckets` ✓,
      `test_tatib_preview_parity` ✓ (theme pin + calendar fixture + spec 266/287 updates) — see Pass 6
- [x] T006 Reading family: `test_reading` (102 OK serial), `test_text_wrap`,
      `test_song_label_typography`, `test_songrow_focus_ring`, `test_speaker_voices`,
      `test_tatib_section_break`, `test_picker_menu_scrollbar_edge` ✓ (home_search_center
      done in T004). Product fixes: `applySongOrder()` no-op when song sort is hidden (R57,
      hymn number order) + item-level Tata Ibadah result reveal/flash for `#ti-<anchor>`
      rows (spec 004 reveal). Test-side: theme cycle count (spec 267), phone layout for
      spec 296 R88, empty-songbook copy (spec 129), animation settle before header
      baseline. — see Pass 7
- [x] T007 Editor/dialog family remainder: `test_editor` ✓, `test_verse_modal_header` ✓,
      `test_entry_preview` ✓, `test_verse_reference_notice` ✓ (13), `test_preview_body_ring` ✓ (7),
      `test_song_modal_scrollbar` ✓ (7, modal settle wait), `test_slot_title_field` ✓,
      `test_modal_keyboard` ✓ (6), `test_passage_search_pickers` ✓ (7),
      `test_song_entry_pickers` ✓ (6). Root cause (D005, spec 296 FR-017 "Above 720px all pickers SHALL be unchanged"):
      `entries.js` injected the mobile sheet-search into pickers unconditionally; gated to
      `mqNarrowPicker.matches`. Outside-click guard cleared on outside pointerdown. Tab-open
      kept focus on trigger (popover steals focus to filter); Tab-away closed immediately so the
      filter leaves tab order before browser moves focus. — see Pass 8/9

## Phase 3 — Behaviour families (attribute first: stale vs product per D005)

- [x] T008 `test_tatib_templates` 49 OK + `test_use_template_progress` 18 OK (ITEM-294). Product
      fix: generate Escape handler ignores `.closing` dialogs so a closing editor no longer steals
      Escape from the leave-confirm path. Stale tests updated with attribution (spec 278 Note tile,
      spec 214 TOC kind badges, copy-confirm dialog semantics vs spec 212/215, read-only gap hover
      probe). Product CSS hardening: preview gap hover/armed scoped to `[data-can-edit="true"]`.
      See Pass 10 / research.md.
- [x] T009 Projector/display family: `test_projector` **82/82 OK serial** (verse IDs bound in the
      fixture; hold only the first Go To fetch; `.keys` token and spec-187 cue expectation
      updated), `test_projector_keys` 8✓, `test_audio_display` 16✓, `test_video_display` 9✓,
      `test_single_screen_text_breaks` ✓ (read-only preview limited to choice options),
      `test_unified_text_screen_mode` ✓, `test_goto_shared_state` 19✓, `test_dock_keys` ✓,
      `test_obs_dock` ✓ (rest tint measured with the pointer away), `test_obs_dock_follow` ✓.
      See Pass 17–18b in `converge.md`.
- [x] T010 Media family: `test_media_library` 66✓, `test_media_library_poll` ✓,
      `test_media_row_actions` ✓, `test_stage_keyboard` ✓ (Pass 13/17).
- [x] T011 Freshness/save-feedback remainders: `test_live_reading_freshness` 14✓,
      `test_targeted_reading_updates` ✓, `test_navigation_pending` 24✓,
      `test_search_results_layout` 3✓, `test_reading` 102✓ (search field scoped by id),
      `test_hymn_verse_owner_edit` ✓, `test_tatib_hover` 14✓, `test_tatib_entry_controls` ✓,
      `test_old_rows` 4✓, `test_app_settings` 2✓ (Pass 17–18b).

## Phase 4 — Sweep, board, fold

- [x] T012 Full per-module sweep in the all-serial authoritative shape (124 modules),
      run repeatedly across Passes 22–31. Final run **124/124 OK, no failures**
      (`converge.md` Pass 31); unit lanes 934 OK on Postgres and SQLite. The rotating
      reds were never accepted as flakes — each was root-caused (harness sequencing,
      stale expectations, or product races in the picker/nav/version code) and fixed.
- [x] T013 All 16 absorbed known-red cards annotated with dated spec-307 evidence and a closure
      proposal; statuses left at backlog because BRD-11 reserves closing for the owner
- [x] T014 Fold: `docs/spec/search.md` carries `search/R1` (typed `added`); `fold.md` records
      the product restorations and `no behaviour change` deltas. Committed at Fold with the
      suite green (GIT-06/C-TDD-GIT); not pushed (GIT-07).
- [x] T015 Closing report per SDD-27 delivered with the Fold commit (no push without the
      owner's word); ITEM-331's GitHub anchor backfill rides with that decision (BRD-10).
