# Implementation Plan: One consistent target highlight cue

**Spec**: `specs/320-consistent-target-cue/spec.md`
**Branch**: `feat/320-consistent-target-cue`
**Bump**: `minor` — adds the unified destination target cue to the reading
shell (song entry targets and a temporary Bible target flash) and gives the
save cue one shared soft animation; a new reading requirement (`new: reading`)
plus a modification of `reading/R85` under VER-10. `VERSION` was `1.52.0` at
Plan; the slice was rebased onto `origin/develop` for delivery (29 commits
ahead, renumbered spec 312→320, card ITEM-339→ITEM-351, requirement R97→R100),
where `VERSION` is `1.53.3`, so the next minor, `1.54.0`, is applied with the
changelog line in the pre-merge delivery commit (C-SDD-VER).
**Preview**: `specs/320-consistent-target-cue/preview/index.html` (static
preview, gate 1 accepted 2026-12-29; six demos including a new flash during
active save flashes)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0.1; vanilla JS (no build step); CSS tokens |
| Primary dependencies | None added. Existing: `static/web/reading.js` (target reveal, quicklinks, quiet reconcile, `applyPage`, init), `static/styles/design/components.css` + `tokens.css`, `multimedia/web/reading/views.py`, reading templates, existing reorder scripts |
| Storage | None touched (no models, migrations, endpoints or payloads) |
| Testing | Playwright (Python) E2E via Django `StaticLiveServerTestCase`; Django test client for server tests; new/updated cases in `tests/e2e/test_reading.py`, `tests/e2e/test_inplace_updates.py`, `multimedia/web/tests.py`; targeted runs with `scripts/run_e2e.py`; no full-suite claim |
| Target platform | Desktop and narrow reading shell; Media Library unchanged |
| Project type | Server-rendered Django app, in-place shell navigation |
| Performance goals | No extra fetch, layout box or layout read loop: one class toggle per target element and the existing scroll calls; one shared CSS keyframe |
| Constraints | Gate 1 accepted 2026-12-29; spec 075 ignore rule superseded by retarget; `reading/R85` changed-row recipients, node identity, enter 180ms, exit 150ms, slide 200ms and reduced-motion rules unchanged; sidebar selected state, contents quicklink never-selected rule, search layout and search-result song/service rows unchanged; no template beyond song target marks, no server storage/API change; no commit before Fold (GIT-06) |
| Scale / scope | `static/web/reading.js`, `static/styles/design/components.css`, `multimedia/web/reading/views.py`, `multimedia/web/templates/reading/song.html`, three test files; no new module, template or dependency |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | Plan and research carry design; behaviour folds into `docs/spec/reading.md` at Fold (new reading requirement + R85 modified) |
| 2. The owner approves; the agent never grants itself an approval | pass | Gate 1 accepted by the owner 2026-12-29; the owner promoted ITEM-351 to Ready; checklists stay unticked by this plan |
| 3. Evidence beats assertion | pass | Every FR, SC and story scenario has a declared verification method; new tests fail red first under TDD |
| 4. The record keeps what it retracts | pass | Spec 075's ignore rule is kept as superseded and recorded in the spec Clarifications; its E2E case is rewritten under the new rule (SC-007); no retired requirement is erased silently |
| 5. Reversible by default | pass | No branch or worktree deletion, no push, no history rewrite; no commit before Fold |
| 6. No names, no secrets | pass | Artifacts and tests carry roles only; no credentials |
| 7. The smallest honest thing | pass | One CSS keyframe, one target-cue controller, one song query parameter; no new module, dependency or storage change |

Re-checked after Phase 1: pass — no principle violated; no Complexity Tracking
entries.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

UI/UX numbers confirmed with no revision from the accepted spec: one soft 1.8 s
flash (`targetFlash`), `var(--ease-timing)` (`cubic-bezier(.32,.72,.28,1)`),
0% transparent → 8% (~144 ms) full `--active-flash` → 40% (~720 ms) hold → 100%
transparent; tint token `--active-flash` (light `rgba(28, 92, 60, .16)`, dark
`rgba(124, 156, 240, .22)`); verse target `scroll-margin-top: 24px`, border-radius
3px on the flash; stage entry `scroll-margin-top: 44px`; save enter 180 ms,
exit 150 ms, slide 200 ms unchanged; reduced motion skips target flash and keep
save flash colour rule as `reading/R85` states.

- `data-model.md` — `none` (no entity or persistence change; transient target
  cue and URL target parameter described)
- `contracts/` — `none` (internal CSS class, JS controller and song query
  parameter only; see `contracts/README.md`)
- `quickstart.md` — static preview commands, targeted test commands, and the
  not-yet-runnable new tests

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `static/web/reading.js` (`startTargetCue`/`releaseTargetCue`, `revealTargets`, `jumpTatibItem`), `static/styles/design/components.css` (`.target-flash`) | `test` → `tests/e2e/test_reading.py::test_tatib_quicklink_flash_uses_shared_soft_cue`, `::test_bible_entry_header_flashes_target_verses_and_clears`, `::test_song_entry_header_flashes_named_verses_and_scrolls_first`, `::test_tatib_quicklink_during_flash_retargets_to_newest_pick` | One target cue at a time; clear class and tint after end |
| FR-002 | `static/styles/design/components.css` (`@keyframes targetFlash`, `.target-flash`, `.row-flash`, `.tatib__flash`, `.songrow.tatib__flash`, combined enter rules) | `test` → `tests/e2e/test_inplace_updates.py::test_save_and_target_cues_share_one_computed_animation`, `tests/e2e/test_reading.py::test_tatib_quicklink_flash_uses_shared_soft_cue` | Computed name/duration/timing on target and saved rows |
| FR-002 | `static/styles/design/components.css` | `inspection` — search `components.css` for `tatibFlash` and `tatibRowFlash`; confirm none remain and only `targetFlash` defines the 1.8 s 0/8/40/100% cue | Retired keyframes gone; no surface uses old timing |
| FR-003 | `static/web/reading.js` (`jumpTatibItem`, `startTargetCue`, `revealCurrent` without flash) | `test` → `test_reading.py::test_tatib_quicklink_flash_repeats_after_animation_ends`, `::test_tatib_quicklink_keyboard_activation_starts_flash`, `::test_tatib_quicklink_flash_releases_when_stage_is_replaced`, `::test_tatib_quicklink_during_flash_retargets_to_newest_pick` | Repeat, keyboard, release on stage swap, retarget |
| FR-004 | `static/web/reading.js` (`revealTargets` in init and `applyPage`), `multimedia/web/templates/reading/bible.html` | `test` → `test_reading.py::test_bible_entry_header_flashes_target_verses_and_clears`, `::test_bible_search_result_target_flashes_in_place`, `::test_bible_target_already_in_view_flashes_without_scroll_leap` | Full-load and in-place show the same cue |
| FR-005 | `multimedia/web/reading/views.py` (`_entry_jump`, `SongDetailView`), `multimedia/web/templates/reading/song.html`, `static/web/reading.js` | `test` → `multimedia/web/tests.py::test_song_entry_jump_carries_named_verse_ids`, `::test_song_detail_marks_only_target_verses`, `::test_song_detail_marks_all_verses_for_whole_body_target`, `tests/e2e/test_reading.py::test_song_entry_header_flashes_named_verses_and_scrolls_first`, `::test_song_entry_header_without_named_verses_flashes_whole_lyric_body`, `::test_song_entry_header_with_no_active_verses_opens_without_flash` | Named verse IDs on URL; first named in view; legacy whole body; empty no flash |
| FR-006 | `static/web/reading.js` (`revealCurrent`, `applyPage` service anchor, `jumpTatibItem`, `revealTargets`), `multimedia/web/reading/views.py` (`_search_row` unchanged) | `test` → `test_reading.py::test_tata_ibadah_item_result_centres_contents_row_and_flashes_stage_entry`, `::test_tata_ibadah_item_result_in_place_flashes_stage_entry`, `::test_song_search_result_opens_song_without_target_flash`, `multimedia/web/tests.py::test_song_search_result_url_has_no_verse_target` | Item result: stage entry only, contents row centred no flash; search song/whole-service rows unchanged |
| FR-007 | `static/web/reading.js` (visible-target filter, missing node returns), `multimedia/web/reading/views.py` (`SongDetailView` target resolution) | `test` → `test_reading.py::test_stale_target_url_opens_without_flash_or_error`, `::test_bible_hidden_edition_target_does_not_flash`, `::test_song_entry_header_with_no_active_verses_opens_without_flash`, `multimedia/web/tests.py::test_song_detail_ignores_unknown_or_deleted_target_verses` | Missing, removed, hidden or out-of-range target: no flash, no error |
| FR-008 | `static/web/reading.js` (`quietRowSignature`, `diffQuietGroup` recipients unchanged), `static/styles/design/components.css` (enter/exit/slide and reduced-motion rules) | `test` → `tests/e2e/test_inplace_updates.py` existing cases unchanged (`::test_edited_song_reorder_flashes_only_that_row`, `::test_client_only_row_state_never_flashes_unchanged_rows`, `::test_deleted_entry_leaves_without_flashing_unchanged_rows`), `tests/e2e/test_reading.py::test_sidebar_selection_tint_matches_theme_for_all_current_rows` | Sidebar state, recipients, node identity and motion rules unchanged; only flash timing joins shared cue |
| FR-009 | `multimedia/web/reading/views.py` (`_entry_jump`, `SongDetailView`), templates/tests | `test` → `multimedia/web/tests.py::test_song_entry_jump_carries_named_verse_ids`, `::test_song_entry_jump_without_named_verses_targets_whole_body`, `::test_song_search_result_url_has_no_verse_target` | Entry links keep normal routes; only song URL gains `?verses=` |
| FR-009 | `multimedia/web/reading/views.py`, `multimedia/web/urls.py`, `multimedia/*/migrations/` | `inspection` — confirm no endpoint, payload, model or migration change in the slice diff; only `_entry_jump` and `SongDetailView` read/emit the internal query parameter | No external interface change |
| FR-010 | `static/styles/design/components.css` (`.target-flash`), `static/web/reading.js` (`startTargetCue`/`releaseTargetCue`) | `inspection` — read the `.target-flash` rule and cue controller; confirm only a background animation and class/listener/timer toggles, with no `pointer-events`, overlay, focus lock or input blocking, and a 2000ms fallback release | Actions remain available during the cue; cue ends on its timeline |
| FR-011 | `static/styles/design/components.css` (save classes and combined enter rules), `static/web/reading.js` (`diffQuietGroup` unchanged) | `test` → `test_inplace_updates.py::test_save_and_target_cues_share_one_computed_animation`, `::test_added_entry_and_contents_row_enter_then_flash`, `::test_added_entry_flashes_without_enter_under_reduced_motion`, `::test_edited_song_row_flashes_only_that_row`, `::test_edited_entry_flashes_only_that_entry` | Shared animation/timing on changed and added rows; enter stays 180ms; recipients unchanged |
| FR-012 | `static/web/reading.js` (`startTargetCue` release-before-start; `.target-flash` separate from `.row-flash`/`.tatib__flash`) | `test` → `test_reading.py::test_tatib_quicklink_during_flash_retargets_to_newest_pick`, `::test_new_target_during_save_flash_keeps_save_cue` | Old target released at once; new gets full cue; save cue not cut short and target/save classes separate |
| SC-001 | `static/web/reading.js`, `components.css` | `test` → `test_reading.py::test_tatib_quicklink_flash_repeats_after_animation_ends`, `::test_tatib_quicklink_during_flash_retargets_to_newest_pick` | Class before/after end, repeat, retarget full 1.8 s |
| SC-002 | `reading.js`, `components.css`, `bible.html` | `test` → `test_reading.py::test_bible_entry_header_flashes_target_verses_and_clears` | Target flashes, first in view, rest background after end |
| SC-003 | `reading.js`, `views.py`, `song.html` | `test` → `test_reading.py::test_song_entry_header_flashes_named_verses_and_scrolls_first` | All named verses flash, first in view, unnamed clear, no residual tint |
| SC-004 | `reading.js`, `views.py` | `test` → `test_reading.py::test_bible_search_result_target_flashes_in_place`, `::test_tata_ibadah_item_result_in_place_flashes_stage_entry` | Search-result targets share cue on both paths |
| SC-005 | `reading.js`, `components.css` | `test` → `test_inplace_updates.py::test_save_and_target_cues_share_one_computed_animation`, `::test_edited_song_row_flashes_only_that_row`, `::test_edited_entry_flashes_only_that_entry`, `::test_edited_entry_label_flashes_only_its_contents_row` | Focused cases read cue classes and 1.8 s animation; no full-suite claim |
| SC-006 | `components.css`, `reading.js`, `views.py` | `test` → `test_inplace_updates.py::test_save_and_target_cues_share_one_computed_animation`, `test_reading.py::test_tatib_quicklink_flash_uses_shared_soft_cue` | One computed animation on each target surface and one saved row |
| SC-007 | `tests/e2e/` existing focused modules | `test` → `test_reading.py::test_sidebar_selection_tint_matches_theme_for_all_current_rows`, `::test_tatib_quicklink_respects_reduced_motion_without_locking`, `test_inplace_updates.py::test_unchanged_neighbour_row_keeps_its_dom_node_after_a_save`, `::test_deleted_sidebar_row_exits_and_neighbours_keep_their_nodes`, `::test_added_entry_enters_and_deleted_entry_leaves_with_neighbours_sliding`, `::test_in_place_changes_are_instant_under_reduced_motion` | Existing cases unchanged; spec 075 ignore case updated to retarget, timing pins updated to shared cue |
| US1/AC1 | `reading.js`, `components.css` | `test` → `test_reading.py::test_tatib_quicklink_flash_uses_shared_soft_cue` | Entry scrolls and flashes; no class or tint after |
| US1/AC2 | `reading.js` | `test` → `test_reading.py::test_tatib_quicklink_flash_repeats_after_animation_ends` | Second click after end flashes again |
| US1/AC3 | `reading.js` | `test` → `test_reading.py::test_tatib_quicklink_during_flash_retargets_to_newest_pick` | Old released at once; new gets full cue |
| US1/AC4 | `reading.js`, `components.css` | `test` → `test_reading.py::test_tatib_quicklink_respects_reduced_motion_without_locking` | Instant reveal, no flash, no lock |
| US1/AC5 | `reading.js` | `test` → `test_reading.py::test_tatib_quicklink_flash_releases_when_stage_is_replaced` | New page's row flashes; old node does not block |
| US2/AC1 | `reading.js`, `views.py`, `bible.html` | `test` → `test_reading.py::test_bible_entry_header_flashes_target_verses_and_clears` | Opens at verse range, scrolls, flashes once, clears |
| US2/AC2 | `reading.js` | `test` → `test_reading.py::test_bible_target_already_in_view_flashes_without_scroll_leap` | No unnecessary scroll leap; still flashes and clears |
| US2/AC3 | `components.css`, `reading.js` | `test` → `test_reading.py::test_bible_entry_header_flashes_target_verses_and_clears` | No persistent verse background after end |
| US2/AC4 | `reading.js`, `views.py` | `test` → `test_reading.py::test_bible_search_result_target_flashes_in_place` | Search result gets same reveal and flash as entry header |
| US3/AC1 | `views.py`, `song.html`, `reading.js` | `test` → `test_reading.py::test_song_entry_header_flashes_named_verses_and_scrolls_first` | First named verse in view; all named flash together |
| US3/AC2 | `reading.js`, `components.css` | `test` → `test_reading.py::test_song_entry_header_flashes_named_verses_and_scrolls_first` | No residual tint; sidebar `aria-current` unchanged |
| US3/AC3 | `views.py`, `song.html`, `reading.js` | `test` → `test_reading.py::test_song_entry_header_without_named_verses_flashes_whole_lyric_body`, `::test_song_entry_header_with_no_active_verses_opens_without_flash` | Legacy whole body flashes; empty song opens with no flash/error |
| US4/AC1 | `reading.js`, `views.py` | `test` → `test_reading.py::test_bible_search_result_target_flashes_in_place` | In-place and full-load Bible result share cue |
| US4/AC2 | `reading.js`, `views.py` | `test` → `test_reading.py::test_tata_ibadah_item_result_centres_contents_row_and_flashes_stage_entry`, `::test_tata_ibadah_item_result_in_place_flashes_stage_entry` | Service opens at entry; stage entry flashes; contents row centred without flash; never `aria-current` |
| US4/AC3 | `reading.js` | `test` → `test_reading.py::test_stale_target_url_opens_without_flash_or_error` | Missing target opens normally without flash or error |
| US5/AC1 | `reading.js`, `components.css` | `test` → `test_inplace_updates.py::test_edited_song_row_flashes_only_that_row`, `::test_edited_entry_label_flashes_only_its_contents_row`, `::test_unchanged_neighbour_row_keeps_its_dom_node_after_a_save` | Changed sidebar/contents row flashes with shared cue; unchanged/renumbered stay calm and keep nodes |
| US5/AC2 | `reading.js`, `components.css` | `test` → `test_inplace_updates.py::test_edited_entry_flashes_only_that_entry` | Changed stage entry flashes; others calm |
| US5/AC3 | `reading.js`, `components.css` | `test` → `test_inplace_updates.py::test_added_entry_and_contents_row_enter_then_flash`, `::test_added_entry_flashes_without_enter_under_reduced_motion` | Enter 180ms then shared flash; reduced motion skips enter and keeps flash colour |
| US5/AC4 | `reading.js` | `test` → `test_inplace_updates.py::test_second_song_save_flashes_only_the_newly_edited_row`, `::test_second_entry_save_flashes_only_the_newly_edited_entry` | Earlier cue class does not flash or cut short the later save |

**Verification split**: 37 test · 3 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

No constitution violation and no folded requirement is contradicted: the slice
adds a new reading requirement for the shared target cue and modifies
`reading/R85`'s flash timing, folded at Fold through the gate.

## Project Structure

### Documentation

```
specs/320-consistent-target-cue/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  analysis.md  contracts/  checklists/  preview/
```

### Source

```
static/web/reading.js
  startTargetCue/releaseTargetCue: one target-cue lifecycle (retarget releases
  the old cue, animationend/cancel + fallback timer, reduced-motion skip)
  jumpTatibItem uses it; revealCurrent no longer flashes contents rows;
  revealTargets finds visible verse targets and flashes them; applyPage and
  init run the target cue on every arrival path
static/styles/design/components.css
  @keyframes targetFlash + .target-flash; .row-flash/.tatib__flash bound to
  targetFlash 1.8s var(--ease-timing); combined enter rules use targetFlash;
  tatibFlash/tatibRowFlash removed; .v[data-search-target] keeps scroll margin
  only; reduced-motion rule for .target-flash
multimedia/web/reading/views.py
  _entry_jump adds ?verses=<ids|all> for song entries; SongDetailView resolves
  the target IDs/all flag for the template
multimedia/web/templates/reading/song.html
  target verse rows carry data-search-target="true"
tests/e2e/test_reading.py
  reading-shell target cue E2E cases (contents, Bible, song, search results,
  stale target, retarget, shared timing, save/target coexistence)
tests/e2e/test_inplace_updates.py
  timing pins updated to targetFlash/1.8s; shared cue timing case; recipient
  and enter/reduced-motion cases unchanged
multimedia/web/tests.py
  song entry jump URL and song target mark server tests
backlog/items/ITEM-351-consistent-target-cue.md
  card in In progress with bump minor and issue anchor
backlog/board.md
  ITEM-351 row in In progress
docs/spec/reading.md
  Fold: new reading requirement for the shared target cue; R85 modified
CHANGELOG.md
  delivery commit: one Unreleased line
```

### Structure Decision

The change stays beside the code that already owns reading-shell cue state
(`reading.js` target reveal, contents quicklink and `applyPage`; the flash
rules in `components.css`; `_entry_jump` and `SongDetailView` for entry
targets). No new JS module, template, model, endpoint or dependency is needed.
Existing E2E modules own the reading-shell and in-place harnesses; server
tests extend the existing web tests module.
