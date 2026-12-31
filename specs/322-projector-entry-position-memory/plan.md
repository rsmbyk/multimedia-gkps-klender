# Implementation Plan: the projector remembers where each PDF, deck, text, song, and passage entry was left

**Spec**: `specs/322-projector-entry-position-memory/spec.md` (Accepted — gate 1, 2026-12-31)
**Branch**: `fix/322-projector-entry-position-memory`
**Cards**: ITEM-355 (Speccing; Ready is the owner's move, BRD-04)
**Bump**: `patch` — a user-visible fix to the projector's navigation inside an open window and on
window reopen; no new capability, endpoint or persisted schema; declared at Plan per VER-03 /
C-SDD-VER, applied pre-merge per VER-04
**Preview**: `specs/322-projector-entry-position-memory/preview/index.html` (static; gate-1
accepted states including the corrected trailing-rest rule, 2026-12-31)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Vanilla JavaScript (ES5-style closure) in `static/web/projector.js`; Python E2E tests with Playwright (Python) via Django `StaticLiveServerTestCase` (versions pinned in `requirements.txt` and `requirements-dev.txt`) |
| Primary dependencies | None added. Existing browser globals used as they are: `window.GKPSMediaPDF`, `window.GKPSDisplayTransitions`, `window.GKPSDisplaySession`, `BroadcastChannel`; existing E2E helper `tests/e2e/browser.py::sync_playwright` and an inline three-page PDF fixture (the shape `tests/e2e/test_pdf_display.py::_pdf` uses) |
| Storage | No persisted storage. The remembered positions live in a plain object inside the `projector.js` closure for the open page only (FR-004, FR-012); `localStorage['gkps-display']` keeps its exact fields and meaning; no cookie, sessionStorage, server state, migration or schema change |
| Testing | New E2E module `tests/e2e/test_projector_entry_position.py` (class `ProjectorEntryPositionE2ETests`, `@tag('e2e')`) with 37 test functions; existing focused suites stay green as guards (`tests.e2e.test_pdf_display`, `test_powerpoint_display`, `test_live_display_transitions`, `test_projector`, `test_projector_media_loading`, `test_display_session`, `test_display_session_refresh`, `test_goto_shared_state`, `test_text_screen_breaks`, `test_single_screen_text_breaks`, `test_unified_text_screen_mode`, `test_image_display`) |
| Target platform | Projector page `/projector` (and its OBS/viewer surfaces sharing the same page), desktop Chromium E2E at 1440×900; light and dark themes are unaffected because no style changes |
| Project type | Server-rendered Django app with a vanilla JS projector page; no build step |
| Performance goals | No extra request and no new layout read: each page turn/screen step is one object read/write; landing resolution is a scan bounded by one entry's screens; no `localStorage` access is added; the PDF loading ring and existing morph timings stay as they are |
| Constraints | Memory is page-only: closing or reloading resets each entry to its first position even when the display state restores the same screen (FR-012); advancing onto the trailing rest is not completion, only advancing normally from the rest into the next entry completes (FR-011); direct jumps from the last position or rest never complete; Go To keeps its own position rules; fit (`T`), pan and passage translation are not remembered; single-screen text and single-verse passages have no inner position; no server, template, URL, CSS or dependency change; no commit before Fold; no checklist ticks or card move to Ready by the agent |
| Scale / scope | `static/web/projector.js` (position store, landing resolver, PDF page restore, completion, reflow/adopt/boot hooks) and one new E2E module; preview and spec pack unchanged apart from this plan pack |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | Behaviour folds into `docs/spec/projector.md` (`R24` new) at Fold; this pack carries design only |
| 2. The owner approves; the agent never grants itself an approval | pass | Owner accepted gate 1 on 2026-12-31 after the trailing-rest correction; checklist ticks, gate 2 and the card's Ready move stay with the owner (BRD-04) |
| 3. Evidence beats assertion | pass | Every FR, SC and story scenario has a declared verification method; 59 rows are `test` against real Playwright/Django runs, 2 are `inspection` naming what to look at |
| 4. The record keeps what it retracts | pass | The spec records the initial completion reading and the owner's trailing-rest correction; existing PDF/deck tests stay unchanged because the chosen rule preserves their rest-then-back behaviour |
| 5. Reversible by default | pass | No push, no commit before Fold, no branch or worktree deletion, no history rewrite; one JS file and tests are reversible |
| 6. No names, no secrets | pass | Artifacts and tests use roles only; no credentials or configuration values appear |
| 7. The smallest honest thing | pass | One page-memory map and four small helpers inside the existing closure; no new module, dependency, storage, endpoint or abstraction beyond what FR-002–FR-012 require |

Re-checked after Phase 1: pass — no new component, dependency, template, URL or persistent entity;
no Complexity Tracking entry is needed.

## Phase 0 — Research

See [`research.md`](research.md) (D001–D010). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — n/a for persisted entities: no model/migration; the
  page-only remembered-position record and invariants I1–I12 are recorded from the requirements.
- [`contracts/README.md`](contracts/README.md) — **none** for external interfaces: no endpoint,
  URL, template contract, CSS hook or storage key is added or changed; the internal helpers and
  the unchanged contracts the plan relies on are named there.
- [`quickstart.md`](quickstart.md) — preview open path, the focused E2E commands, the guard suites
  and the not-yet-runnable lane on this machine (no Playwright-enabled venv).
- Preview components: the gate-1 accepted five-entry static preview (`preview/index.html`:
  text, song, passage, PDF, closing text; in-window paths, rest-not-complete, completion
  past-rest, window-close reset) is this plan's design entry; the implementation carries its
  behaviour, not its sample data or custom simulator.

## Traceability

Every `FR-###`, `SC-###` and story scenario, with its component and verification method.
`E` = `tests/e2e/test_projector_entry_position.py` (`ProjectorEntryPositionE2ETests`); all test
functions live in that class unless an existing module is named.

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `static/web/projector.js` (`renderPDFScreen`, `move`, page memory helpers) | `test` → `E::test_pdf_page_survives_display_off_and_on`, `E::test_slides_page_survives_display_off_and_on` | Same page and `N/M` cue after display off/on for PDF and slides |
| FR-002 | `static/web/projector.js` (position store, `rememberCurrent`, `rememberPdfPage`, `moveToBait`) | `test` → `E::test_multiscreen_text_resumes_after_in_window_entry_jumps`, `E::test_song_resumes_after_in_window_entry_jumps`, `E::test_passage_resumes_after_in_window_entry_jumps`, `E::test_song_bait_selection_updates_remembered_screen` | Records page, text screen offset, song verse/split, passage verse on every step and bait jump |
| FR-003 | `static/web/projector.js` (`entryLanding`, `moveTo`, `moveEntry`, `unitBoundary`, `chooseEntryList`, `renderPDFScreen`, `applyGoto`, `adoptService`, `reflow`) | `test` → `E::test_pdf_page_resumes_after_in_window_entry_jumps`, `E::test_slides_page_resumes_after_entry_jump`, `E::test_multiscreen_text_resumes_after_in_window_entry_jumps`, `E::test_song_resumes_after_in_window_entry_jumps`, `E::test_passage_resumes_after_in_window_entry_jumps`, `E::test_pdf_page_resumes_after_go_to_then_back`, `E::test_text_screen_resumes_after_go_to_then_back`, `E::test_song_and_passage_resume_after_go_to_then_back`, `E::test_pdf_page_resumes_after_service_switch`, `E::test_text_screen_resumes_after_service_switch`, `E::test_song_and_passage_resume_after_service_switch`, `E::test_pdf_page_resumes_after_reflow_when_unchanged`, `E::test_text_screen_resumes_after_reflow_when_unchanged`, `E::test_song_and_passage_resume_after_reflow_when_unchanged` | Every in-window entry path resolves the remembered position; cues and bait marks follow |
| FR-004 | `static/web/projector.js` (closure `positions` object; no storage calls) | `test` → `E::test_memory_is_page_only_no_storage_written`, `E::test_pdf_page_resumes_after_service_switch`, `E::test_text_screen_resumes_after_service_switch`, `E::test_song_and_passage_resume_after_service_switch`, `E::test_pdf_entry_reorder_and_title_edit_keep_remembered_page` | Keyed by service id and `entries[].key`; no `localStorage`/cookie/sessionStorage/server write; service-switch keying proven |
| FR-005 | `static/web/projector.js` (`rememberCurrent`, `rememberPdfPage`, `move`, `moveToBait`, rest handling) | `test` → `E::test_pdf_trailing_rest_keeps_page_and_completion_past_rest_resets_to_page_one`, `E::test_text_trailing_rest_keeps_screen_and_completion_past_rest_resets_to_first`, `E::test_song_inter_verse_rest_keeps_last_screen_and_leaving_from_rest_resumes`, `E::test_song_and_passage_trailing_rest_and_completion_past_rest` | Written on each step; rest screens never write or overwrite; direct jumps from rest keep the position |
| FR-006 | `static/web/projector.js` (`entryLanding`, `renderPDFScreen` page fallback, `pdfEnterFromEnd`) | `test` → `E::test_first_visit_keeps_existing_entry_rules` | No memory and never completed: PDF from before/direct page 1, backward from after final page, text/song first screen, passage first verse |
| FR-007 | `static/web/projector.js` (reflow prune by entry key/content/verse identity; page clamp to `numPages`; landing fallback) | `test` → `E::test_pdf_content_edit_starts_page_one`, `E::test_passage_verse_outside_new_range_starts_passage_first`, `E::test_song_lyric_edit_drops_remembered_screen`, `E::test_pdf_entry_reorder_and_title_edit_keep_remembered_page` | Follows R17 content rules (title-only and reorder keep; content change drops; missing verse/screen/page falls back to first) |
| FR-008 | `static/web/projector.js` (`applyGoto`, `leaveDetour`, landing on service render) | `test` → `E::test_pdf_page_resumes_after_go_to_then_back`, `E::test_text_screen_resumes_after_go_to_then_back`, `E::test_song_and_passage_resume_after_go_to_then_back` | Go To detour rules unchanged; Back resolves the service entry's remembered position |
| FR-009 | `static/web/projector.js` (untouched fit/pan/cue/media code paths), existing guards | `test` → `E::test_other_entry_kinds_navigation_is_unchanged`, `E::test_single_verse_passage_and_single_screen_text_have_no_inner_position`, `E::test_unavailable_pdf_keeps_unavailable_mark_across_display_off_on` | No change to fit/pan, loading ring, unavailable, cue wording, selection, display channel, translation flip, other entry kinds |
| FR-010 | `static/web/projector.js` (`clearPDFScreen`, `renderPDFScreen` token/signal guards) | `test` → `E::test_pdf_page_survives_display_off_and_on`, `E::test_slides_page_survives_display_off_and_on`, `E::test_unavailable_pdf_keeps_unavailable_mark_across_display_off_on` | Off paints nothing; resume restores remembered page; existing token guards prevent late loads |
| FR-011 | `static/web/projector.js` (`move`, trailing-rest completion helper, `entryLanding`) | `test` → `E::test_pdf_trailing_rest_keeps_page_and_completion_past_rest_resets_to_page_one`, `E::test_text_trailing_rest_keeps_screen_and_completion_past_rest_resets_to_first`, `E::test_song_inter_verse_rest_keeps_last_screen_and_leaving_from_rest_resumes`, `E::test_song_and_passage_trailing_rest_and_completion_past_rest` | Last content → rest keeps position; rest → next entry (normal forward step) clears that entry; direct jump never completes |
| FR-012 | `static/web/projector.js` (boot `settle`, adopt-settle, `rereadSession`, no storage) | `test` → `E::test_window_close_resets_each_entry_to_first`, `E::test_reload_resets_each_entry_to_first`, `E::test_window_closed_display_off_reopens_entry_at_first_when_display_on`, `E::test_stored_rest_screen_reopens_as_rest_then_entry_first` | New page has empty positions; stored content screen clamps to entry first; stored rest stays rest; display-state fields untouched |
| SC-001 | `static/web/projector.js` | `test` → `E::test_pdf_page_survives_display_off_and_on` | Painted page 2 canvas size and cue `2/3` after Space twice |
| SC-002 | `static/web/projector.js` | `test` → `E::test_slides_page_survives_display_off_and_on` | Deck page 3 `3/3` after off/on |
| SC-003 | `static/web/projector.js` | `test` → `E::test_pdf_page_resumes_after_in_window_entry_jumps`, `E::test_pdf_page_resumes_after_go_to_then_back`, `E::test_pdf_page_resumes_after_service_switch`, `E::test_pdf_page_resumes_after_reflow_when_unchanged`, `E::test_slides_page_resumes_after_entry_jump` | Each in-window path for PDF/deck — no window close/reload restore |
| SC-004 | `static/web/projector.js` | `test` → `E::test_multiscreen_text_resumes_after_in_window_entry_jumps`, `E::test_text_screen_resumes_after_go_to_then_back`, `E::test_text_screen_resumes_after_service_switch`, `E::test_text_screen_resumes_after_reflow_when_unchanged` | Three-screen text at `2/3` restored by in-window paths |
| SC-005 | `static/web/projector.js` | `test` → `E::test_song_resumes_after_in_window_entry_jumps`, `E::test_passage_resumes_after_in_window_entry_jumps`, `E::test_song_bait_selection_updates_remembered_screen`, `E::test_song_and_passage_resume_after_go_to_then_back`, `E::test_song_and_passage_resume_after_service_switch`, `E::test_song_and_passage_resume_after_reflow_when_unchanged` | Song split/bait and passage verse counter restored |
| SC-006 | `static/web/projector.js` | `test` → `E::test_first_visit_keeps_existing_entry_rules` | First visits keep spec 117/118 rules |
| SC-007 | `static/web/projector.js` | `test` → `E::test_pdf_entry_reorder_and_title_edit_keep_remembered_page`, `E::test_pdf_content_edit_starts_page_one`, `E::test_passage_verse_outside_new_range_starts_passage_first`, `E::test_song_lyric_edit_drops_remembered_screen` | R17 content rules for all kinds |
| SC-008 | `static/web/projector.js`, existing E2E suites | `inspection` — run the focused guard suites named in `quickstart.md` and inspect `renderPDFScreen`/fit code to confirm the change is limited to position memory; probe single-verse passage and single-screen text through `E::test_other_entry_kinds_navigation_is_unchanged` and `E::test_single_verse_passage_and_single_screen_text_have_no_inner_position` | Existing suites remain green; claim only the runs made |
| SC-009 | `static/web/projector.js` | `test` → `E::test_pdf_trailing_rest_keeps_page_and_completion_past_rest_resets_to_page_one`, `E::test_text_trailing_rest_keeps_screen_and_completion_past_rest_resets_to_first`, `E::test_song_inter_verse_rest_keeps_last_screen_and_leaving_from_rest_resumes`, `E::test_song_and_passage_trailing_rest_and_completion_past_rest` | Rest keeps last position; rest→next completes and later return starts first; direct jump keeps |
| SC-010 | `static/web/projector.js` | `test` → `E::test_window_close_resets_each_entry_to_first`, `E::test_reload_resets_each_entry_to_first`, `E::test_window_closed_display_off_reopens_entry_at_first_when_display_on`, `E::test_stored_rest_screen_reopens_as_rest_then_entry_first` | Window close and reload open at first position; stored rest survives as rest |
| US1/AC1 | `static/web/projector.js` | `test` → `E::test_pdf_page_survives_display_off_and_on` | Page 2 after off/on |
| US1/AC2 | `static/web/projector.js` | `test` → `E::test_slides_page_survives_display_off_and_on` | Slide 3 after off/on |
| US1/AC3 | `static/web/projector.js` | `test` → `E::test_pdf_page_survives_display_off_and_on` | Repeated toggles; stepping forward still page 3 then next entry |
| US1/AC4 | `static/web/projector.js` | `test` → `E::test_unavailable_pdf_keeps_unavailable_mark_across_display_off_on` | Unavailable mark stays |
| US2/AC1 | `static/web/projector.js` | `test` → `E::test_pdf_page_resumes_after_in_window_entry_jumps` | Ctrl/Cmd+Arrow away/back and Ctrl/Cmd+Home/End |
| US2/AC2 | `static/web/projector.js` | `test` → `E::test_pdf_page_resumes_after_in_window_entry_jumps` | Service entries list and cue entry controls |
| US2/AC3 | `static/web/projector.js` | `test` → `E::test_pdf_page_resumes_after_go_to_then_back` | Go To then Back paints page 2 |
| US2/AC4 | `static/web/projector.js` | `test` → `E::test_pdf_page_resumes_after_service_switch` | Adopt another service and back |
| US2/AC5 | `static/web/projector.js` | `test` → `E::test_pdf_page_resumes_after_reflow_when_unchanged` | Stage Update/reflow keeps page 2 |
| US2/AC6 | `static/web/projector.js` | `test` → `E::test_pdf_page_resumes_after_in_window_entry_jumps` | Cue next-entry control and return |
| US2/AC7 | `static/web/projector.js` | `test` → `E::test_slides_page_resumes_after_entry_jump` | Deck page 3 by in-window path |
| US2/AC8 | `static/web/projector.js` | `test` → `E::test_pdf_trailing_rest_keeps_page_and_completion_past_rest_resets_to_page_one`, `E::test_first_visit_keeps_existing_entry_rules` | Rest keeps page 3; rest→next completes and later return page 1; direct jump keeps |
| US3/AC1 | `static/web/projector.js` | `test` → `E::test_multiscreen_text_resumes_after_in_window_entry_jumps` | Ctrl+Arrow away/back `2/3` |
| US3/AC2 | `static/web/projector.js` | `test` → `E::test_multiscreen_text_resumes_after_in_window_entry_jumps` | Entry list and cue controls `2/3` |
| US3/AC3 | `static/web/projector.js` | `test` → `E::test_text_screen_resumes_after_go_to_then_back` | Go To then Back `2/3` |
| US3/AC4 | `static/web/projector.js` | `test` → `E::test_text_screen_resumes_after_service_switch`, `E::test_text_screen_resumes_after_reflow_when_unchanged` | Service switch and Update keep `2/3` |
| US3/AC5 | `static/web/projector.js` | `test` → `E::test_text_trailing_rest_keeps_screen_and_completion_past_rest_resets_to_first` | Rest returned to resumes last text screen |
| US3/AC6 | `static/web/projector.js` | `test` → `E::test_single_verse_passage_and_single_screen_text_have_no_inner_position` | Single-screen text unchanged, no inner position |
| US3/AC7 | `static/web/projector.js` | `test` → `E::test_text_trailing_rest_keeps_screen_and_completion_past_rest_resets_to_first` | Last text → rest keeps; rest→next completes and later return `1/3` |
| US4/AC1 | `static/web/projector.js` | `test` → `E::test_song_resumes_after_in_window_entry_jumps` | Song verse 1 split `2/2` with bait marked |
| US4/AC2 | `static/web/projector.js` | `test` → `E::test_song_and_passage_resume_after_service_switch`, `E::test_song_and_passage_resume_after_reflow_when_unchanged` | Song verse 2 survives switch/Update |
| US4/AC3 | `static/web/projector.js` | `test` → `E::test_song_bait_selection_updates_remembered_screen` | Bait button sets remembered screen |
| US4/AC4 | `static/web/projector.js` | `test` → `E::test_passage_resumes_after_in_window_entry_jumps` | Passage verse 4 counter `4/5` after in-window paths |
| US4/AC5 | `static/web/projector.js` | `test` → `E::test_song_inter_verse_rest_keeps_last_screen_and_leaving_from_rest_resumes` | Inter-verse and trailing rests do not overwrite; leaving from rest resumes last non-blank screen |
| US4/AC6 | `static/web/projector.js` | `test` → `E::test_passage_translation_flip_is_not_remembered` | Verse resumes; translation flips back to entry default |
| US4/AC7 | `static/web/projector.js` | `test` → `E::test_song_and_passage_first_visit_starts_first` | First visits start first |
| US4/AC8 | `static/web/projector.js` | `test` → `E::test_song_and_passage_trailing_rest_and_completion_past_rest` | Rest keeps; rest→next completes, later return first; inter-verse rest not completion |
| US5/AC1 | `static/web/projector.js` | `test` → `E::test_window_close_resets_each_entry_to_first` | Close/reopen PDF page 2 → page 1 |
| US5/AC2 | `static/web/projector.js` | `test` → `E::test_window_close_resets_each_entry_to_first` | Close/reopen text screen 2 → screen 1 |
| US5/AC3 | `static/web/projector.js` | `test` → `E::test_window_close_resets_each_entry_to_first` | Close/reopen song/passage later position → first |
| US5/AC4 | `static/web/projector.js` | `test` → `E::test_reload_resets_each_entry_to_first` | Reload opens first position |
| US5/AC5 | `static/web/projector.js` | `test` → `E::test_window_closed_display_off_reopens_entry_at_first_when_display_on` | Closed while display off; reopen and turn on → first |
| US5/AC6 | `static/web/projector.js` | `test` → `E::test_stored_rest_screen_reopens_as_rest_then_entry_first` | Stored rest stays rest; entering starts first |
| US6/AC1 | `static/web/projector.js` | `test` → `E::test_first_visit_keeps_existing_entry_rules` | First visit PDF from before page 1; backward from after final page |
| US6/AC2 | `static/web/projector.js` | `test` → `E::test_first_visit_keeps_existing_entry_rules` | First visit multi-screen text starts first screen |
| US6/AC3 | `static/web/projector.js` | `test` → `E::test_pdf_entry_reorder_and_title_edit_keep_remembered_page`, `E::test_pdf_content_edit_starts_page_one`, `E::test_passage_verse_outside_new_range_starts_passage_first`, `E::test_song_lyric_edit_drops_remembered_screen` | R17 content rules; reorder/title-only keep |
| US6/AC4 | `static/web/projector.js` | `test` → `E::test_passage_verse_outside_new_range_starts_passage_first` | Missing passage verse starts first; page/screen bounds checked by the same landing guards (inspection in `research.md` D004) |
| US6/AC5 | `static/web/projector.js` | `test` → `E::test_single_verse_passage_and_single_screen_text_have_no_inner_position`, `E::test_other_entry_kinds_navigation_is_unchanged` | Single-verse passage, single-screen text, image/audio/video/note/break navigation unchanged |
| US6/AC6 | `static/web/projector.js`, existing E2E suites | `inspection` — run `tests.e2e.test_pdf_display`, `test_powerpoint_display`, `test_projector_media_loading` and `test_image_display`; read the changed `move`/`renderPDFScreen` paths and confirm fit/pan/loading-ring/cue code is untouched | Fit, pan, ring and cue wording stay as today |

**Verification split**: 59 test · 2 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

No constitution violation and no folded requirement is contradicted: the slice adds new
`projector/R24` at Fold and leaves R6–R10, R17, R20, R23 and specs 117/118 intact (the existing
PDF/deck rest-then-back tests stay green under the owner's trailing-rest rule).

## Project Structure

### Documentation

```
specs/322-projector-entry-position-memory/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md  analysis.md
  contracts/README.md  checklists/requirements.md  preview/index.html  preview/README.md
```

### Source

```
static/web/projector.js               page-only position store, landing resolver, PDF page
                                      restore, trailing-rest completion, reflow/adopt/boot hooks
tests/e2e/test_projector_entry_position.py
                                      ProjectorEntryPositionE2ETests (new E2E module)
backlog/items/ITEM-355-projector-entry-position-memory.md
                                      spec/branch/bump fields and gate notes (owner moves Ready)
docs/spec/projector.md                Fold: new projector/R24 (not in this stage)
CHANGELOG.md                          pre-merge delivery commit: one Fixed line (not in this stage)
```

### Structure Decision

The behaviour belongs in `static/web/projector.js`, where `pdfPage`, `current`, `move`,
`moveTo`, `moveEntry`, `unitBoundary`, `chooseEntryList`, `renderPDFScreen`, `reflow`,
`adoptService`, `settle` and `rereadSession` already live. The page-only memory is a private
closure object beside `pdfPage`; `display-transitions.js` stays a pure decision table and is not
widened. One new E2E module beside the existing projector suites carries the red-first acceptance
tests; no template, style, server, URL, storage schema or dependency is added.
