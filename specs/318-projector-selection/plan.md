# Implementation Plan: the projector page and the reading page select only the texts the owner named

**Spec**: `specs/318-projector-selection/spec.md` (Accepted — gate 1, 2026-12-29)
**Branch**: `feat/318-projector-selection`
**Card**: ITEM-349 (Backlog; Ready is the owner's move, BRD-04)
**Bump**: `patch` — user-visible behaviour change (selection and copy on two pages); declared at Plan per VER-03 / C-SDD-VER, applied pre-merge per VER-04
**Preview**: `specs/318-projector-selection/preview/index.html` and `specs/318-projector-selection/preview/reading.html` (static; gate-1 accepted numbers)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Vanilla CSS in `static/styles/design/projector.css` and `static/styles/design/components.css`; Python 3.12 + Django 4.0.1 for fixtures and the E2E server; no JS, template, view or model change |
| Primary dependencies | None added; Playwright (Python) E2E through the shared browser in `tests/e2e/browser.py` |
| Storage | None — no model, migration or persisted state |
| Testing | Two new Playwright E2E modules (`tests/e2e/test_projector_selection.py`, `tests/e2e/test_reading_selection.py`), plus the neighbouring projector and reading suites green as guards |
| Target platform | Projector page (standalone `projector.html`, `body.projector`, 1440×900 and any viewport) and the reading shell pages (Bible chapter, song list, Tata Ibadah, search results, Filter sheet, action sheet, entry preview modal) at desktop 1440×900 and phone 390×844, light and dark themes |
| Project type | Server-rendered Django templates, vanilla JS (unchanged), static stylesheets |
| Performance goals | None — no runtime work added; one stylesheet rule per page root/region |
| Constraints | CSS only: no copy-event handler, no `Ctrl+A` interception, no markup, script, view or endpoint change. The existing `.v__n`, the spec-138 `.rail, .topbar, .drawer-backdrop` rule and the ≤720px `#readBody .v, #readBody .v__text` rule stay untouched; `.search-aside`, `.sheet__title`, `.entry__empty-actions` and `.entry__plus` are deliberately outside the unselectable set (research D003) |
| Scale / scope | Two stylesheets (one block each); two new E2E modules; the spec pack; `docs/spec/projector.md` (new R23) and `docs/spec/reading.md` (new R99) at Fold |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | The behaviour lands in `projector/R23` and `reading/R99` at Fold; this plan carries no capability text |
| 2. The owner approves; the agent never grants itself an approval | pass | Owner accepted gate 1 on 2026-12-29 before Plan; the card's move to Ready stays the owner's (BRD-04); gate 2 precedes Implement |
| 3. Evidence beats assertion | pass | Headline rows are `test` (red-first E2E, computed `user-select` and the real selection API); the two inspection rows and two manual rows name their readout |
| 4. The record keeps what it retracts | pass | The earlier Draft assumption that the desktop filter panel was unselectable is recorded as reversed in the spec's Assumptions; no existing requirement changes; nothing deleted |
| 5. Reversible by default | pass | Two stylesheet blocks; no push or commit before Fold; no branch or worktree deletion |
| 6. No names, no secrets | pass | Artifacts carry roles only; the card's GitHub anchor is created when the card enters Ready (BRD-10), not in this stage |
| 7. The smallest honest thing | pass | The accepted preview block verbatim; no extra selector (research D003); no JS; two focused E2E modules |

Re-checked after Phase 1: pass — no new component, dependency, interface, markup or runtime behaviour beyond the two CSS blocks already previewed.

## Phase 0 — Research

See [`research.md`](research.md) (D001–D006). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — n/a: no persisted entity; invariants recorded from FR-001 to FR-016.
- [`contracts/README.md`](contracts/README.md) — `none`: no external interface changes; DOM classes and ARIA are pre-existing.
- [`quickstart.md`](quickstart.md) — preview open, targeted E2E commands, manual context-menu steps; the E2E lane is marked not-yet-runnable on a machine without the Playwright venv, with the reason.
- Preview components are this table's design entries: the accepted `<style id="proposed318">` blocks in `preview/index.html` and `preview/reading.html` carry the exact selectors; implementation moves them into the two stylesheets selector for selector (research D001–D003).

## Traceability

Every `FR-###`, `SC-###` and story scenario, with its component and verification method.
`P` = `tests/e2e/test_projector_selection.py`; `R` = `tests/e2e/test_reading_selection.py`. A `test` row becomes two TDD tasks (red, then green) per C-SDD-TDD.

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 gestures on the projector | `projector.css` `body.projector` rule | `test` → `P::test_drag_double_click_and_triple_click_select_nothing_on_the_stage`, `P::test_cue_entries_goto_and_shortcuts_words_do_not_select` | drag, double-click, triple-click, `Ctrl+A` |
| FR-001 context-menu Select all (projector) | `projector.css` `body.projector` rule | `manual` — open `/projector?service=<pk>`, write a clipboard sentinel, right-click the stage → Select all, then Copy; selection stays empty, clipboard still the sentinel | no context-menu automation in Playwright |
| FR-002 projector copy leaves the clipboard | `projector.css` `body.projector` rule | `test` → `P::test_ctrl_a_selects_nothing_and_copy_leaves_the_clipboard_unchanged` | granted clipboard permissions; 8-character sentinel |
| FR-003 entries search field | `projector.css` `body.projector input, textarea` rule; `projector_controls.html` `#entry-list-search` (unchanged) | `test` → `P::test_the_two_search_fields_keep_selection_and_copy` | drag, `Ctrl+A`, copy, type replaces |
| FR-004 Go To search field | same rule; `projector.html` `#projectorFindInput` (unchanged) | `test` → `P::test_the_two_search_fields_keep_selection_and_copy` | |
| FR-005 projector states | `projector.css` `body.projector` rule | `test` → `P::test_cue_entries_goto_and_shortcuts_words_do_not_select`, `P::test_empty_service_notice_selects_nothing`, `P::test_computed_user_select_roots_and_fields` | service · entries (`j`) · Go To (`g`) · shortcuts (`k`) · empty service |
| FR-005 Go To loading lock, media screen | `projector.css` `body.projector` rule (root) | `inspection` — read the rule on `body.projector`; every loading/media label is a descendant of body; `tests/e2e/test_projector_media_loading.py` and `tests/e2e/test_projector_keys.py` stay green | no static state without a held fetch or media fixture |
| FR-006 projector guards | `projector.css` (no other rule touched) | `test` → `tests/e2e/test_projector.py::ProjectorE2ETests`, `test_projector_cue.py::ProjectorCueE2ETests`, `test_projector_keys.py::ProjectorKeyboardE2ETests`, `test_projector_media_loading.py::ProjectorMediaLoadingE2ETests` (unchanged, green) | `projector/R13`, `projector/R19` |
| FR-007 reading shell chrome | `components.css` spec-318 block: `.rail, .panel, .chapters, .search-sheet` + `input, textarea` re-allow | `test` → `R::test_computed_map_on_the_bible_chapter`, `R::test_shell_drag_and_double_click_select_nothing`, `R::test_bible_chapter_ctrl_a_takes_the_stage_alone` | `.rail` already `none` via the untouched spec-138 rule (diff inspection) |
| FR-007 context-menu Select all (reading) | `components.css` spec-318 block | `manual` — Bible chapter → Select all (stage alone); `/search?q=<q>` at 390×844 → open the Filter sheet → Select all (nothing); Tata Ibadah entry preview → Select all (entry text and reference alone) | no context-menu automation |
| FR-008 reading header | `components.css` `read__head` none + `read__eyebrow, .read__title` text | `test` → `R::test_header_eyebrow_and_title_select_while_its_controls_do_not`, `R::test_computed_map_on_the_bible_chapter` | actions, TB/SIM switch, Undo/Redo `none` |
| FR-009 search and Filter sheet | `components.css` `.search-sheet` (in the shell group); `.search-aside` not in the block | `test` → `R::test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing` | desktop panel stays selectable; sheet selects nothing |
| FR-010 Bible and song text, `.v__n`, ≤720px rule | `components.css` (no existing rule touched) | `test` → `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_computed_map_on_the_bible_chapter` (`.v__n` none), `R::test_phone_width_keeps_the_map` (`.v__text` none at 390) | guard |
| FR-011 service labels | `components.css` `.entry__start, .entry__add, .slot__add-row, .entry__acts, .sheet__actions` | `test` → `R::test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels`, `R::test_phone_action_sheet_actions_do_not_select` | names, not counts (research D006) |
| FR-011 boundaries | `components.css` block selectors | `inspection` — `.entry__plus` is an `<svg>`-only row (`tatib.html:71/143`), `.entry__empty-actions` and `.sheet__title` are not in the block; `git diff` shows no `none` on them | research D003; one selector later if the owner asks |
| FR-012 preview modal labels | `components.css` `.preview__gap, .preview__screen-mode, .preview__mode-readonly` | `test` → `R::test_preview_modal_break_and_mode_labels_do_not_select`, `R::test_read_only_preview_footer_does_not_select` | editable switch and read-only footer |
| FR-013 shell search fields | `components.css` `input, textarea` re-allow inside `.rail, .panel, .chapters, .search-sheet` | `test` → `R::test_search_fields_select_and_copy_on_the_reading_pages`, `R::test_computed_map_on_the_bible_chapter` | `#bookFilter`, `#songFilter` |
| FR-014 reading copy carries only the selection | `components.css` spec-318 block | `test` → `R::test_bible_chapter_ctrl_a_takes_the_stage_alone` (copy limb), `R::test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing` (sheet clipboard sentinel), `R::test_phone_action_sheet_actions_do_not_select` | granted clipboard permissions |
| FR-015 reading stage keeps selection | `components.css` (stage rules untouched) | `test` → `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_search_fields_select_and_copy_on_the_reading_pages` (`#searchQuery` limb) | `reading/R50` guard |
| FR-016 reading guards | `components.css` (no existing rule touched) | `test` → `tests/e2e/test_reading.py::ReadingE2ETests`, `test_reading_history.py::ReadingHistoryE2ETests`, `test_reading_project.py::ReadingProjectE2ETests`, `test_live_reading_freshness.py::LiveReadingFreshnessE2ETests`, `test_targeted_reading_updates.py::TargetedReadingUpdatesE2ETests` (unchanged, green) | `reading/R50`, `R79`, `R80`, `R97` |
| SC-001 projector drags select nothing | `projector.css` root rule | `test` → `P::test_drag_double_click_and_triple_click_select_nothing_on_the_stage`, `P::test_cue_entries_goto_and_shortcuts_words_do_not_select`, `P::test_empty_service_notice_selects_nothing` | lengths 0; preview 93/38/61/41/23/50 before |
| SC-002 projector `Ctrl+A` and copy | `projector.css` root rule | `test` → `P::test_ctrl_a_selects_nothing_and_copy_leaves_the_clipboard_unchanged` | 0 in five states; sentinel intact (preview 157/245/237/355/93) |
| SC-003 projector double-click | `projector.css` root rule | `test` → `P::test_drag_double_click_and_triple_click_select_nothing_on_the_stage` | preview 9 before |
| SC-004 projector fields unchanged | `projector.css` input re-allow | `test` → `P::test_the_two_search_fields_keep_selection_and_copy` | `selectionStart/End`, copied value, type replaces |
| SC-005 projector neighbours | unchanged stylesheets/templates | `test` → the four existing projector suites (`test_projector`, `test_projector_cue`, `test_projector_keys`, `test_projector_media_loading`) | green |
| SC-006 reading `Ctrl+A` takes the stage alone | `components.css` spec-318 block | `test` → `R::test_bible_chapter_ctrl_a_takes_the_stage_alone`, `R::test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels` | chrome words absent; stage words present; preview 684/400/640 → 506/198/207 |
| SC-007 reading shell regions | `components.css` shell group | `test` → `R::test_computed_map_on_the_bible_chapter`, `R::test_shell_drag_and_double_click_select_nothing` | `.group__head`, `.book__n`, `.ch-num`, `.rail__name` |
| SC-008 header | `components.css` header group | `test` → `R::test_header_eyebrow_and_title_select_while_its_controls_do_not`, `R::test_bible_chapter_ctrl_a_takes_the_stage_alone` | eyebrow/title select; controls not |
| SC-009 search and Filter sheet | `components.css` `.search-sheet`; `.search-aside` untouched | `test` → `R::test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing` | desktop panel selectable; sheet 0 and clipboard sentinel |
| SC-010 content and service labels | `components.css` service group | `test` → `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels`, `R::test_phone_action_sheet_actions_do_not_select` | text selects; labels absent |
| SC-011 preview modal and read-only footer | `components.css` preview group | `test` → `R::test_preview_modal_break_and_mode_labels_do_not_select`, `R::test_read_only_preview_footer_does_not_select` | preview 194/183 → 145 |
| SC-012 reading search fields | `components.css` input re-allow | `test` → `R::test_search_fields_select_and_copy_on_the_reading_pages` | drag, `Ctrl+A`, copy, type replaces |
| SC-013 stage control and phone width | `components.css` (stage untouched; existing ≤720px rule untouched) | `test` → `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_phone_width_keeps_the_map` | 390×844; preview 143 → 73, 378 → 207 |
| SC-014 reading neighbours | unchanged stylesheets/templates | `test` → the five existing reading suites in FR-016 | green |
| US1/AC1 drag across stage | `projector.css` root rule | `test` → `P::test_drag_double_click_and_triple_click_select_nothing_on_the_stage` | |
| US1/AC2 `Ctrl+A` + copy | `projector.css` root rule | `test` → `P::test_ctrl_a_selects_nothing_and_copy_leaves_the_clipboard_unchanged` | |
| US1/AC3 corner cue | `projector.css` root rule | `test` → `P::test_cue_entries_goto_and_shortcuts_words_do_not_select` | |
| US1/AC4 entries panel | `projector.css` root rule | `test` → `P::test_cue_entries_goto_and_shortcuts_words_do_not_select` | |
| US1/AC5 Go To panel | `projector.css` root rule | `test` → `P::test_cue_entries_goto_and_shortcuts_words_do_not_select` | |
| US1/AC6 shortcuts sheet and empty notice | `projector.css` root rule | `test` → `P::test_cue_entries_goto_and_shortcuts_words_do_not_select`, `P::test_empty_service_notice_selects_nothing` | |
| US2/AC1 drag in entries field | `projector.css` input re-allow | `test` → `P::test_the_two_search_fields_keep_selection_and_copy` | |
| US2/AC2 `Ctrl+A` in entries field | same | `test` → `P::test_the_two_search_fields_keep_selection_and_copy` | |
| US2/AC3 Go To field drag/`Ctrl+A` | same | `test` → `P::test_the_two_search_fields_keep_selection_and_copy` | |
| US2/AC4 typing replaces | same | `test` → `P::test_the_two_search_fields_keep_selection_and_copy` | |
| US2/AC5 field focus then click stage | same | `test` → `P::test_the_two_search_fields_keep_selection_and_copy` | selection clears, page selects nothing |
| US3/AC1 Bible `Ctrl+A` | `components.css` spec-318 block | `test` → `R::test_bible_chapter_ctrl_a_takes_the_stage_alone` | |
| US3/AC2 sidebar heading drag/double-click | `components.css` shell group | `test` → `R::test_shell_drag_and_double_click_select_nothing` | |
| US3/AC3 song and Tata Ibadah `Ctrl+A` | `components.css` spec-318 block | `test` → `R::test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels` | |
| US3/AC4 computed shell values | `components.css` shell group | `test` → `R::test_computed_map_on_the_bible_chapter` | |
| US4/AC1 eyebrow/title double-click | `components.css` header group | `test` → `R::test_header_eyebrow_and_title_select_while_its_controls_do_not` | |
| US4/AC2 eyebrow→title drag | same | `test` → `R::test_header_eyebrow_and_title_select_while_its_controls_do_not` | |
| US4/AC3 header controls | same | `test` → `R::test_header_eyebrow_and_title_select_while_its_controls_do_not`, `R::test_computed_map_on_the_bible_chapter` | |
| US5/AC1 search `Ctrl+A` incl. desktop panel | `components.css` (`.search-aside` absent) | `test` → `R::test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing` | |
| US5/AC2 desktop panel double-click/drag | same | `test` → `R::test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing` | |
| US5/AC3 Filter sheet open | `components.css` `.search-sheet` | `test` → `R::test_search_keeps_the_filter_panel_and_the_filter_sheet_selects_nothing` | |
| US5/AC4 `#searchQuery` and results intro | `components.css` (stage untouched) | `test` → `R::test_search_fields_select_and_copy_on_the_reading_pages`, `R::test_stage_text_drag_doubleclick_unchanged` | |
| US6/AC1 Bible and song text | `components.css` (stage untouched) | `test` → `R::test_stage_text_drag_doubleclick_unchanged`, `R::test_computed_map_on_the_bible_chapter` | |
| US6/AC2 Tata Ibadah text | same | `test` → `R::test_stage_text_drag_doubleclick_unchanged` | |
| US6/AC3 add-row and entry-action labels | `components.css` service group | `test` → `R::test_song_and_tatib_ctrl_a_exclude_chrome_and_service_labels` | |
| US6/AC4 phone action sheet | `components.css` `.sheet__actions` | `test` → `R::test_phone_action_sheet_actions_do_not_select` | tap entry at 390×844 opens `#actionSheet` |
| US7/AC1 editable modal `Ctrl+A` | `components.css` preview group | `test` → `R::test_preview_modal_break_and_mode_labels_do_not_select` | |
| US7/AC2 modal double-clicks and drags | same | `test` → `R::test_preview_modal_break_and_mode_labels_do_not_select` | |
| US7/AC3 modal text still selects | same | `test` → `R::test_preview_modal_break_and_mode_labels_do_not_select` | |
| US7/AC4 read-only footer | `components.css` `.preview__mode-readonly` | `test` → `R::test_read_only_preview_footer_does_not_select` | `SIDEBAR_EDITORS_REQUIRE_LOGIN=True` viewer |
| US8/AC1 `#bookFilter` | `components.css` input re-allow | `test` → `R::test_search_fields_select_and_copy_on_the_reading_pages` | |
| US8/AC2 `#songFilter` | same | `test` → `R::test_search_fields_select_and_copy_on_the_reading_pages` | song list and Tata Ibadah |
| US8/AC3 `#searchQuery` | `components.css` (stage field untouched) | `test` → `R::test_search_fields_select_and_copy_on_the_reading_pages` | |
| US8/AC4 typing replaces | `components.css` input re-allow | `test` → `R::test_search_fields_select_and_copy_on_the_reading_pages` | |
| US8/AC5 field focus leaves | same | `test` → `R::test_search_fields_select_and_copy_on_the_reading_pages` | selection clears; chrome behaves |
| US9/AC1 verse drags | `components.css` (stage untouched) | `test` → `R::test_stage_text_drag_doubleclick_unchanged` | |
| US9/AC2 stage double-clicks | same | `test` → `R::test_stage_text_drag_doubleclick_unchanged` | |
| US9/AC3 `#searchQuery` field | same | `test` → `R::test_search_fields_select_and_copy_on_the_reading_pages` | |

**Verification split**: 68 test · 2 inspection · 2 manual (72 traceability rows)

## Plan exit gate (SDD-14)

1. Requirement coverage — every FR-001..FR-016, SC-001..SC-014 and all 38 US scenarios has a row above. ✓
2. Entity coverage — `data-model.md` states there is no persisted entity and records the invariants. ✓
3. Interface coverage — `contracts/README.md` states `none` explicitly. ✓
4. Decision provenance — `research.md` D001–D006, each with alternatives and provenance. ✓
5. Constitution conformance — seven principles, pass; re-checked after Phase 1. ✓
6. Zero unknowns — research exits at 0; no open question. ✓
7. Verification declared — split above; `quickstart.md` carries the preview, E2E and manual commands with the one not-yet-runnable reason (no local Playwright venv). ✓

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

## Project Structure

### Documentation

```text
specs/318-projector-selection/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md  analysis.md
  contracts/README.md  checklists/requirements.md
  preview/index.html  preview/reading.html  preview/README.md
backlog/items/ITEM-349-projector-selection.md  backlog/board.md
specs/INDEX.md
```

### Source

```text
static/styles/design/projector.css        # body.projector none + input/textarea text (FR-001..FR-005)
static/styles/design/components.css       # spec 318 block: shell, header, service labels, preview modal (FR-007..FR-016)
tests/e2e/test_projector_selection.py    # new E2E module (FR-001..FR-005, SC-001..SC-005)
tests/e2e/test_reading_selection.py      # new E2E module (FR-007..FR-016, SC-006..SC-014)
docs/spec/projector.md                    # new R23 at Fold; R13, R19 preserved
docs/spec/reading.md                      # new R99 at Fold; R50, R79, R80, R97 preserved
VERSION, CHANGELOG.md                     # patch applied pre-merge only (VER-04), not in the Fold commit
```

### Structure Decision

The declarations live in the two stylesheets that already own their surfaces:
`projector.css` is the projector page's only stylesheet and `body.projector`
is its root; `components.css` holds the reading shell rules (including the
spec-138 rail rule) and receives one marked block that mirrors the accepted
preview selector for selector. The E2E modules live beside the existing
projector and reading suites, use the shared Chromium from `tests/e2e/browser.py`
and carry the `e2e` tag that `tests/test_ci_test_selection.py` enforces.
