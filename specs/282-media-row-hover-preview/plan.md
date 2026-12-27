# Implementation Plan: Media Library file-row actions and click-to-preview

**Spec**: `specs/282-media-row-hover-preview/spec.md`
**Branch**: `feat/282-media-row-hover-preview`
**Bump**: `minor` — a new capability (click/Enter row preview) over a layout fix; `VERSION` is
`1.42.1` at Plan, re-checked before the pre-merge delivery commit (C-SDD-VER: applied late)
**Preview**: `specs/282-media-row-hover-preview/preview/README.md` (live worktree page, gate 1 accepted)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 server; vanilla JS + CSS in `static/web`, `static/styles/design` |
| Primary dependencies | none added; Playwright (Python) supplies user-visible E2E; existing `GKPSMediaImage`/audio/video/PDF loaders reused |
| Storage | none; no model, migration, endpoint or companion change |
| Testing | Django runner; Playwright E2E through `StaticLiveServerTestCase` with the companion mocked at the route layer (repo TDD deviation) |
| Target platform | Media Library file rows in the reading shell, light/dark, 1440px and 390px, mouse, touch and keyboard |
| Project type | Server-rendered Django page; behaviour in `static/web/media-library.js`, drawing in `static/styles/design/components.css` |
| Performance goals | none new; one payload template per row, built at render |
| Constraints | Reuse `#previewModal`/`preview.js` (no second viewer); supersede spec 276's grouping for this list only; no `@media (hover: hover)` wrapper on the hover rule (spec 239 finding) |
| Scale / scope | One list (`#mediaFileList`), its rows and dialogs; nothing outside the Media Library file rows |

## Constitution Check

No `CONSTITUTION.md` exists at the base commit — the constitution is optional and never
auto-created (SDD-01), so the table is empty by absence, not by waiver.

Re-checked after Phase 1: pass — no new component, dependency, interface or persisted shape;
the one shared-helper surface (`stage-nav.js`) is untouched.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the row record as read, the new client-side focus state, the preview payload shape.
- `contracts/README.md` — `none`: no HTTP, model, companion or event interface changes; spec 276's grouping superseded for this list by owner decision.
- `quickstart.md` — live preview (with the companion-origin note), probe, targeted E2E path.

## Traceability

New E2E module `tests/e2e/test_media_row_actions.py` (mocked companion, three sample files
unless noted). Existing suites updated at Implement: `tests/e2e/test_stage_keyboard.py`
(US4.4 media-library case) and the resting-button click sites in
`tests/e2e/test_media_library.py`.

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 | grid + `.media-library__acts` flex in `components.css`; new module | `test` → `test_the_row_buttons_sit_side_by_side_at_desktop_and_narrow_widths` | centres level, no empty column, 1440px |
| US1/AC2 | same | `test` → same fn | row height = tallest cell only (97px unused sample) |
| US1/AC3 | ≤600px grid rule; same | `test` → same fn at 390px | heights 97/119px, buttons 36×36 |
| US2/AC1 | rest opacity/pointer-events in `components.css` | `test` → `test_a_resting_row_hides_its_buttons_and_hover_reveals_them` | opacity 0, click passes through |
| US2/AC2 | `:hover` reveal + `--icon-hover-bg` | `test` → same fn | boxes identical rest → hover, light token value |
| US2/AC3 | `:focus-within` reveal | `test` → `test_focus_reveals_the_buttons_without_a_hover` | pointer away, Tab-focus shows buttons |
| US2/AC4 | `(hover: none)` media rule | `test` → `test_touch_shows_the_buttons_without_a_hover` | coarse-pointer emulation, opacity 1 at rest |
| US2/AC5 | unused-row hover | `test` → `test_an_unused_row_keeps_its_left_border_under_the_hover_fill` | fill replaces tint, 3px border kept |
| US2/AC6 | protected remove inline `visibility` | `test` → `test_a_protected_remove_stays_hidden_under_hover` | hidden + disabled under hover |
| US3/AC1 | `previewMarkup` pdf/slides branches + opener in `media-library.js` | `test` → `test_clicking_a_row_opens_that_files_preview` | pdf row opens dialog, `data-preview-pdf` host = SHA, unavailable on 404 bytes |
| US3/AC2 | image branch + `GKPSMediaImage.load` | `test` → same fn | `is-image-preview`, mocked PNG loads |
| US3/AC3 | audio/video branches + loaders | `test` → `test_every_family_carries_a_preview_payload` | all five hosts present per family; image is the load-proof |
| US3/AC4 | row click guard `closest('a, button')` | `test` → `test_buttons_and_service_links_do_not_open_the_preview` | share click and uses-link click leave dialog closed |
| US3/AC5 | existing `preview.js` close paths | `test` → `test_escape_closes_a_row_preview` | Escape closes; backdrop rule is the dialog's own, covered there |
| US3/AC6 | roving stops in `media-library.js` | `test` → `test_the_list_is_one_tab_stop_walked_with_the_arrows` | tabindexes `[0,-1,-1]`, Arrow Down moves, Enter opens |
| US3/AC7 | acts holder stop + Left/Right walk | `test` → same fn | Tab → first button, Right → remove, Left back; other rows' buttons untabbable |
| FR-001 | grid/acts rules | `test` → row-buttons fn | 42px/80px actions column, no empty column |
| FR-002 | reveal rules | `test` → resting/hover + focus fns | opacity + pointer-events, geometry frozen |
| FR-003 | touch media rule | `test` → touch fn | buttons painted outright |
| FR-004 | hover fill rule | `test` → unused-row fn + hover fn | token fill; border kept |
| FR-005 | payload builder + opener dispatch | `test` → click + payload fns | five families, filename title, SHA host |
| FR-006 | click guard | `test` → buttons/links fn | no preview from controls |
| FR-007 | untouched handlers; suites updated for hover-first clicks | `test` → updated `test_media_library` share/remove/protection cases pass | behaviour preserved |
| FR-008 | `syncRowStops` + list keydown | `test` → one-stop fn + updated `test_stage_keyboard` US4.4 | supersedes spec 276 for this list |
| FR-009 | glyph outside the reveal selector | `test` → `test_the_available_online_glyph_stays_visible_at_rest` | glyph + days painted while remove opacity 0 |
| FR-010 | two-file static diff | `inspection` — diff touches only `components.css` + `media-library.js` under the rows, plus tests/docs | no other surface's selectors or scripts move |
| SC-001 | grid/acts rules | `test` → row-buttons fn | boxes at 1440/390 |
| SC-002 | reveal rules | `test` → resting/hover/focus fns | computed opacity/pointer-events |
| SC-003 | fill token rule | `test` → unused-row fn | both rows, both themes sampled in probe |
| SC-004 | touch media rule | `test` → touch fn | opacity 1 coarse-pointer |
| SC-005 | opener + payload + keyboard | `test` → click, guard, one-stop fns | dialog state per click target |
| SC-006 | preserved handlers | `test` → updated `test_media_library` cases | share/remove/protected as before |

**Verification split**: 31 test · 1 inspection · 0 manual

## Plan exit gate (SDD-14)

| Check | Result |
| --- | --- |
| Requirement coverage — every FR/SC/story scenario traced | pass — 32 rows above |
| Entity coverage — row record, focus state, payload named | pass — `data-model.md` |
| Interface coverage — explicit `none` | pass — `contracts/README.md` |
| Decision provenance — every D has rationale, alternatives, provenance | pass — `research.md` D1–D6 |
| Constitution conformance — no constitution, no violations | pass — both checks above |
| Zero unknowns | pass — `research.md` ends at 0 |
| Verification declared — every row has a method and runnable path | pass — split 31/1/0; `quickstart.md` |

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| | | |

No violations.

## Project Structure

### Documentation

```
specs/282-media-row-hover-preview/
  spec.md plan.md research.md data-model.md quickstart.md
  contracts/README.md checklists/requirements.md
  preview/README.md preview/probe.py
  tasks.md analysis.md converge.md fold.md        (later stages)
```

### Source

```
static/styles/design/components.css               # row grid, acts flex, hover/focus/touch reveal, placement, focus ring
static/web/media-library.js                       # preview payload + opener, append order, roving stops, list keys
tests/e2e/test_media_row_actions.py               # new E2E module (written red-first at Implement)
tests/e2e/test_stage_keyboard.py                  # US4.4 media-library case re-pointed at the new model
tests/e2e/test_media_library.py                   # resting-button click sites hover first
docs/spec/media-library.md                        # R9 added at Fold
backlog/board.md, backlog/items/ITEM-345-*        # card moves with the slice
VERSION, CHANGELOG.md                             # minor bump + line at delivery (pre-merge)
```

### Structure Decision

The candidate already in the worktree from the preview follows this shape: CSS owns the grid,
the reveal and the focus ring beside the existing media-library rules; the script owns the
payload, the opener and the roving stops, because tabbability must follow re-renders the
script itself performs. Stage-nav is left untouched and the actions group simply stops
carrying its marking — the smallest surface that gives the list exactly one stop. Tests land
in a new module mirroring spec 239's, with the companion mocked as the gate-1 probe already
proved out.
