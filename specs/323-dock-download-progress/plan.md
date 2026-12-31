# Implementation Plan: dock download state, in-place list updates and the stale-screen sweep

**Spec**: `specs/323-dock-download-progress/spec.md` (Accepted — gate 1, 2026-12-31)
**Branch**: `feat/323-dock-download-progress`
**Cards**: ITEM-356, ITEM-357, ITEM-358 (Speccing; Ready is the owner's move, BRD-04)
**Bump**: `patch` — user-visible behaviour and fixes on the existing dock and the surfaces that
share its display state (the mark, auto-download for every media entry, in-place list updates
and the stale-screen sweep); no new capability area, route, model or entity, following the spec
321 precedent for visible behaviour added inside an existing capability; declared at Plan per
VER-03 / C-SDD-VER, applied pre-merge per VER-04
**Preview**: `specs/323-dock-download-progress/preview/index.html` (static; the gate-1 accepted
states, including the merge/split control added at gate 1)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Vanilla JS in `static/web/obs-dock.js` (mark, auto-download, in-place reconcile, browsing re-read), `static/web/display-transitions.js` (`decide` text-layout landing), `static/web/obs-overlay.js` and `static/web/obs-media.js` (paint through `decide`), `static/web/projector.js` (write-back), `static/web/reading.js` (`update` broadcast); CSS in `static/styles/design/obs-dock.css`; no Python change (screens and manifest are already fresh per request) |
| Primary dependencies | None added. Playwright (Python) E2E driving the real dock, projector, overlay and media-source pages with the companion's HTTP answers intercepted by `page.route('http://127.0.0.1:63174/**')`; `node` for the `decide()` unit check on the `tests/test_freshness_js.py` seam |
| Storage | None — no model, migration or payload key change (data-model; invariants I1–I9) |
| Testing | Four new E2E modules (`tests/e2e/test_dock_download_state.py`, `tests/e2e/test_dock_inplace_updates.py`, `tests/e2e/test_dock_screen_breaks.py`, `tests/e2e/test_stale_screen_sweep.py`), one new Node-seam unit test (`tests/test_display_transitions_js.py`), and the neighbouring dock/screen-break modules as guards (SC-005) |
| Target platform | The OBS dock page (`/obs/dock`), the projector (`/projector?service=<id>`), the overlay and the media source pages — Chromium, desktop OBS panel widths, light and dark themes; reduced motion |
| Project type | Server-rendered Django templates with vanilla JS and static stylesheets (no framework) |
| Performance goals | A poll that advances `bytes_done` rebuilds no row (I2); the companion poll runs only while a media entry is unsettled (FR-006); a re-read lands in place with the same DOM nodes for unchanged rows (FR-007) |
| Constraints | No new endpoint, model field or companion route (FR-002, contracts); the transport row still narrates no byte state (spec 314 owner call); the mark is report-only (Clarify); the shared decision's passage, song and title-only rules are unchanged (FR-014, I8) |
| Scale / scope | 6 JS files, 1 stylesheet, 4 new E2E modules + 1 unit test, `docs/spec/dock.md` at Fold |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | The behaviour lands in `dock/R21` (modified) and new `dock/R23` at Fold; this plan carries no capability text |
| 2. The owner approves; the agent never grants itself an approval | pass | Owner accepted gate 1 on 2026-12-31 after three rounds (screen-break report, preview fix, stale audit); the cards' Ready move stays the owner's (BRD-04); gate 2 precedes Implement |
| 3. Evidence beats assertion | pass | Every FR, SC and scenario is a red-first Playwright test or the Node `decide()` check, except two named inspections and one manual look (the split below) |
| 4. The record keeps what it retracts | pass | Gate-1 feedback rounds are recorded in the spec's Clarifications; the audit table names what was checked and found not stale; the decision's old rule stays for passages, songs and title-only edits (FR-014) |
| 5. Reversible by default | pass | Guarded JS edits in one worktree; no push or commit before Fold; no branch or worktree deletion |
| 6. No names, no secrets | pass | No person named; the permission JSON is fetched from the existing endpoint and never logged; anchors are created when the cards enter Ready (BRD-10) |
| 7. The smallest honest thing | pass | The mark derives from the three lists the dock already reads; auto-download reuses the companion's persisted scheduler; the reconciler rebuilds only what changed; no new abstraction beyond `markState`/`reconcileList` helpers |

Re-checked after Phase 1: pass — no new component, dependency, endpoint or payload the FRs do
not require.

## Phase 0 — Research

See [`research.md`](research.md) (D001–D011). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — n/a: no persisted entity; invariants I1–I9 and the
  browser-side view state (the mark, the asked set, the corrected screen) named.
- [`contracts/README.md`](contracts/README.md) — none exposed; the existing companion and server
  endpoints and the display-channel message the slice relies on are listed.
- [`quickstart.md`](quickstart.md) — the targeted E2E and `decide()` unit commands, the guard
  run, the preview check and the manual look on a real companion.
- Preview components: `preview/index.html` (the gate-1 accepted states; the mark, the merge
  control and the in-place edit/flash/add/remove) is this plan's design entry; the
  implementation carries the preview's mark CSS and the `targetFlash` numbers (research D004).

## Traceability

Every `FR-###`, `SC-###` and story scenario, with its component and verification method.
`E1` = `tests/e2e/test_dock_download_state.py` (class `DockDownloadStateE2ETests`);
`E2` = `tests/e2e/test_dock_inplace_updates.py` (class `DockInplaceUpdatesE2ETests`);
`E3` = `tests/e2e/test_dock_screen_breaks.py` (class `DockScreenBreaksE2ETests`);
`E4` = `tests/e2e/test_stale_screen_sweep.py` (class `StaleScreenSweepE2ETests`);
`U` = `tests/test_display_transitions_js.py` (class `DisplayTransitionsJsTests`, Node seam).
A `test` row becomes two TDD tasks (red, then green) per C-SDD-TDD.

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 mark on every media entry's header row | `obs-dock.js` `markState`/`markFor`/`entryRowContent`; `obs-dock.css` `.entrydl*` | `test` → `E1::test_states_at_rest_mark_available_online_missing`, `E1::test_only_media_entries_carry_the_mark`; `inspection` → INSP-1 | glyph `aria-hidden`, words on the mark's `aria-label`+`title` (D002) |
| FR-002 state from existing data; unknown ≠ not available | `obs-dock.js` `markState` (companion/files/transfers/manifest) | `test` → `E1::test_states_at_rest_mark_available_online_missing`, `E1::test_unknown_when_companion_unreachable`, `E1::test_slow_companion_never_shows_missing` | I1 |
| FR-003 determinate/indeterminate progress, in place | `obs-dock.js` `paintMarks` (only the `.entrydl` node of the row) | `test` → `E1::test_progress_moves_in_place_on_the_same_row` | I2 |
| FR-004 completion, retrying, failed, cancelled | `obs-dock.js` `markState`/`paintMarks` | `test` → `E1::test_completion_turns_the_mark_available`, `E1::test_retrying_failed_and_online_gone_states`, `E1::test_cancelled_transfer_returns_to_online` | |
| FR-005 auto-download every media entry; companion retries | `obs-dock.js` `reconcileAutoDownloads` (sync, permission, automatic transfer) | `test` → `E1::test_auto_download_asked_for_every_media_entry`, `E1::test_no_media_entries_no_auto_download`, `E1::test_mark_without_local_or_online_asks_no_download` | I3; D003 |
| FR-006 existing cadences; picker carries no mark | `obs-dock.js` `startMediaBytePoll276`/`refreshMarks`; `wireReread` | `test` → `E1::test_hidden_page_stops_the_marks_poll`, `E1::test_only_media_entries_carry_the_mark` | |
| FR-007 in-place reconcile, flash, enter/leave, browsing re-read, screen rows | `obs-dock.js` `reconcileList`/`applyFreshData` | `test` → `E2::test_title_edit_updates_the_row_in_place_with_flash`, `E2::test_same_data_reread_keeps_hover_block_and_scroll`, `E2::test_added_entry_enters_at_its_position`, `E2::test_removed_entry_leaves_and_live_follows_decide`, `E3::test_dock_screen_rows_reconciled_when_count_changes`, `E2::test_browsing_dock_applies_the_reread` | I5, I6 |
| FR-008 existing dock rules hold | `display-transitions.js` `decide`; `obs-dock.js` `openService`/`effectiveOpen` | `test` → `E2::test_removed_entry_leaves_and_live_follows_decide`, `E2::test_picker_view_is_untouched`, `E2::test_reduced_motion_lands_instantly`; guards SC-005 | |
| FR-009 reconcile keys: entry key + data-screen, no new id | `obs-dock.js` `reconcileList` | `test` → `E2::test_title_edit_updates_the_row_in_place_with_flash` | I9 |
| FR-010 screen arrangement change reaches every surface | `obs-dock.js`; server screens already fresh | `test` → `E3::test_merge_removes_the_old_screen_row`, `E3::test_split_and_mode_change_follow_the_new_set`; `E4::test_overlay_paints_by_the_decision_after_a_count_change` | |
| FR-011 browsing dock applies the re-read; no display write | `obs-dock.js` `applyFreshData` | `test` → `E2::test_browsing_dock_applies_the_reread`, `E2::test_browsing_dock_writes_no_display_state` | I4; D006 |
| FR-012 any screen-count change sweeps all screens surfaces | `display-transitions.js`; `obs-overlay.js`; `obs-media.js`; `obs-dock.js` | `test` → `E3::test_song_verse_removal_lands_by_decision`, `E3::test_deleted_entry_falls_back`, `E4::test_media_source_resolves_the_held_entry_by_identity` | |
| FR-013 overlay and media source paint through the decision | `obs-overlay.js` `sync`; `obs-media.js` `sync`/`stillOn` | `test` → `E4::test_overlay_paints_by_the_decision_after_a_count_change`, `E4::test_media_source_resolves_the_held_entry_by_identity` | I7; D007 |
| FR-014 `decide` lands a re-laid-out text entry on the lines' screen | `display-transitions.js` `decide` | `test` → `U::test_text_layout_change_lands_on_the_screen_holding_the_lines`, `U::test_unchanged_text_entry_keeps_offset`, `U::test_title_only_edit_keeps_its_rule`, `E3::test_projector_from_screen_two_lands_on_the_merged_screen` | I8; D008 |
| FR-015 reading-shell save broadcasts `update` at once | `reading.js` `editor:saved` → `gkpsDisplay.changed()` | `test` → `E4::test_reading_save_broadcasts_update` | D009 |
| FR-016 corrected screen written back to the state | `projector.js` `reflow` write-back | `test` → `E4::test_projector_corrected_screen_is_written_back` | D010 |
| SC-001 mark states at rest and unknown | `E1` | `test` → `E1::test_states_at_rest_mark_available_online_missing`, `E1::test_unknown_when_companion_unreachable` | |
| SC-002 progress advances in place | `E1` | `test` → `E1::test_progress_moves_in_place_on_the_same_row` | same row node |
| SC-003 every media entry auto-downloads with none live | `E1` | `test` → `E1::test_auto_download_asked_for_every_media_entry` | three automatic requests |
| SC-004 one row updates in place and flashes, others keep nodes | `E2` | `test` → `E2::test_title_edit_updates_the_row_in_place_with_flash` | |
| SC-005 neighbouring dock suites stay green | existing modules | `test` → `tests/e2e/test_dock_keys.py`, `test_dock_goto.py`, `test_dock_open_reset.py`, `test_dock_item_click_keeps_hidden.py`, `test_dock_stuck_corner.py`, `test_dock_top_pin.py`, `test_dock_entry_kind_icons.py`, `test_media_play_states.py`, `test_live_display_transitions.py`, `test_text_screen_breaks.py` (guard run) | |
| SC-006 merge removes old row; split adds; cue count agrees | `E3` | `test` → `E3::test_merge_removes_the_old_screen_row`, `E3::test_split_and_mode_change_follow_the_new_set` | |
| SC-007 browsing dock picks up the re-read in place | `E2` | `test` → `E2::test_browsing_dock_applies_the_reread` | |
| SC-008 overlay/media source via decision; projector from screen 2 lands on merged | `E3`, `E4`, `U` | `test` → `E3::test_projector_from_screen_two_lands_on_the_merged_screen`, `E4::test_overlay_paints_by_the_decision_after_a_count_change`, `U::test_text_layout_change_lands_on_the_screen_holding_the_lines` | |
| SC-009 update broadcast and write-back | `E4` | `test` → `E4::test_reading_save_broadcasts_update`, `E4::test_projector_corrected_screen_is_written_back` | |
| US1/AC1 available mark | `E1` | `test` → `E1::test_states_at_rest_mark_available_online_missing` | |
| US1/AC2 online and not available marks | `E1` | `test` → `E1::test_states_at_rest_mark_available_online_missing` | |
| US1/AC3 companion unreachable → unknown | `E1` | `test` → `E1::test_unknown_when_companion_unreachable` | |
| US1/AC4 same SHA, same state | `E1` | `test` → `E1::test_two_entries_same_sha_show_same_state` | |
| US1/AC5 only media entries carry the mark | `E1` | `test` → `E1::test_only_media_entries_carry_the_mark` | |
| US2/AC1 all media entries auto-downloaded | `E1` | `test` → `E1::test_auto_download_asked_for_every_media_entry` | |
| US2/AC2 progress in place | `E1` | `test` → `E1::test_progress_moves_in_place_on_the_same_row` | |
| US2/AC3 indeterminate with size 0 | `E1` | `test` → `E1::test_progress_moves_in_place_on_the_same_row` | `size: 0` fixture |
| US2/AC4 completion turns available | `E1` | `test` → `E1::test_completion_turns_the_mark_available` | |
| US2/AC5 retrying / online gone / failed | `E1` | `test` → `E1::test_retrying_failed_and_online_gone_states` | |
| US2/AC6 live entry follows the same transfer | `E1` | `test` → `E1::test_live_entry_follows_the_same_transfer` | |
| US3/AC1 title edit flashes in place | `E2` | `test` → `E2::test_title_edit_updates_the_row_in_place_with_flash` | |
| US3/AC2 added entry enters at position | `E2` | `test` → `E2::test_added_entry_enters_at_its_position` | |
| US3/AC3 removed entry leaves; live follows decide | `E2` | `test` → `E2::test_removed_entry_leaves_and_live_follows_decide` | |
| US3/AC4 same-data re-read keeps hover, block and scroll | `E2` | `test` → `E2::test_same_data_reread_keeps_hover_block_and_scroll` | |
| US3/AC5 go to block untouched | `E2` | `test` → `E2::test_goto_block_is_untouched` | |
| US3/AC6 picker untouched | `E2` | `test` → `E2::test_picker_view_is_untouched` | |
| US3/AC7 reduced motion instant | `E2` | `test` → `E2::test_reduced_motion_lands_instantly` | |
| US4/AC1 merge removes the old screen row | `E3` | `test` → `E3::test_merge_removes_the_old_screen_row` | |
| US4/AC2 split and mode change follow | `E3` | `test` → `E3::test_split_and_mode_change_follow_the_new_set` | |
| US4/AC3 browsing dock applies break save in place | `E2` | `test` → `E2::test_browsing_dock_applies_the_reread` | |
| US4/AC4 projector lands on an existing screen; cue count | `E3` | `test` → `E3::test_projector_lands_on_a_screen_that_exists` | |
| US4/AC5 overlay paints an existing screen | `E4` | `test` → `E4::test_overlay_paints_by_the_decision_after_a_count_change` | |
| US4/AC6 dock block reconciled when count changes | `E3` | `test` → `E3::test_dock_screen_rows_reconciled_when_count_changes` | |
| US4/AC7 overlay paints by the decision, never the raw index | `E4` | `test` → `E4::test_overlay_paints_by_the_decision_after_a_count_change` | |
| US4/AC8 media source resolves its held entry by identity | `E4` | `test` → `E4::test_media_source_resolves_the_held_entry_by_identity` | |
| US4/AC9 projector from screen 2 lands on the merged screen | `E3` | `test` → `E3::test_projector_from_screen_two_lands_on_the_merged_screen` | |
| US4/AC10 reading-shell save broadcasts `update` at once | `E4` | `test` → `E4::test_reading_save_broadcasts_update` | |
| US4/AC11 corrected screen written back to the state | `E4` | `test` → `E4::test_projector_corrected_screen_is_written_back` | |
| Edge 1 slow companion never shows missing | `E1` | `test` → `E1::test_slow_companion_never_shows_missing` | |
| Edge 2 replaced file re-evaluates | `E1` | `test` → `E1::test_replaced_file_reevaluates_the_mark` | new SHA |
| Edge 3 hidden page stops the poll | `E1` | `test` → `E1::test_hidden_page_stops_the_marks_poll` | |
| Edge 4 changed row keeps hover and focus | `E2` | `test` → `E2::test_changed_row_keeps_hover_and_focus` | |
| Edge 5 crossing morph finishes, then reconciles | `E2` | `test` → `E2::test_crossing_morph_finishes_then_reconciles` | |
| Edge 6 rest/break beside media carries no mark | `E1` | `test` → `E1::test_only_media_entries_carry_the_mark` | |
| Edge 7 cancelled transfer returns to online | `E1` | `test` → `E1::test_cancelled_transfer_returns_to_online` | |
| Edge 8 no media entries: no auto-download, no poll | `E1` | `test` → `E1::test_no_media_entries_no_auto_download` | |
| Edge 9 neither local nor manifest: no download asked | `E1` | `test` → `E1::test_mark_without_local_or_online_asks_no_download` | |
| Edge 10 text break change while live on removed screen | `E3` | `test` → `E3::test_edge_text_break_change_while_live_on_removed_screen` | |
| Edge 11 any screen-count change sweeps all surfaces | `E3` | `test` → `E3::test_song_verse_removal_lands_by_decision`, `E3::test_deleted_entry_falls_back` | |
| Edge 12 browsing dock re-read writes no display state | `E2` | `test` → `E2::test_browsing_dock_writes_no_display_state` | |
| INSP-1 mark CSS matches the approved preview numbers and no endpoint/model added | `obs-dock.css` `.entrydl*`; `git diff --stat` | `inspection` — look for `.entrydl` 20×20 box, 16 px glyph, 10 px gap before `.entryicon`, 38 px row; and no change under `multimedia/` urls/views/models | |
| INSP-2 `decide` keeps passage, song and title-only rules | `display-transitions.js` diff | `inspection` — the passage/song/title branches are unchanged; only a new text-layout branch precedes the fall-through | |
| MAN-1 real companion on the projector computer | `/obs/dock` and `/projector` against a live companion | `manual` — a non-local media entry shows downloading with progress and turns available; merging two screens drops the old row in the dock while the projector lands on an existing screen | |

**Verification split**: 66 test · 2 inspection · 1 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| none | | |

## Project Structure

### Documentation

```
specs/323-dock-download-progress/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md  analysis.md
  contracts/README.md  checklists/requirements.md  preview/index.html  preview/README.md
```

### Source

```
static/web/obs-dock.js            mark, auto-download reconcile, in-place list reconcile, browsing re-read
static/web/display-transitions.js decide() text-layout landing
static/web/obs-overlay.js         paint through decide
static/web/obs-media.js           paint/stillOn through decide
static/web/projector.js           write-back of a corrected screen
static/web/reading.js             editor:saved -> gkpsDisplay.changed()
static/styles/design/obs-dock.css .entrydl* mark rules + dock targetFlash keyframes
tests/e2e/test_dock_download_state.py
tests/e2e/test_dock_inplace_updates.py
tests/e2e/test_dock_screen_breaks.py
tests/e2e/test_stale_screen_sweep.py
tests/test_display_transitions_js.py
docs/spec/dock.md                 R23 added, R21 modified at Fold
```

### Structure Decision

The dock stays one IIFE (`obs-dock.js`) with the mark and reconciler helpers beside the
existing 276 helpers; the shared decision stays the single home of the landing rule
(`display-transitions.js`) so the projector, dock, overlay and media source cannot disagree; the
mark CSS sits in `obs-dock.css` beside `.entryicon`/`.entrychev` it mirrors; the E2E modules live
in `tests/e2e/` beside the existing dock modules and the Node seam test beside
`tests/test_freshness_js.py`.
