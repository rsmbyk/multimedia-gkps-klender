# Implementation Plan: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md` — Accepted at gate 1, 2026-12-10 (revision 5).
**Branch**: `feat/270-softer-scrollbars` (cut from `develop` at `ae040d2c`).
**Bump**: `patch` — `VERSION` reads `1.38.3` at Plan, so the target is `1.38.4`. Re-check
`origin/develop:VERSION` immediately before the pre-merge stamp; a sibling slice may take the next
patch while this pack is open.
**Preview**: static at `specs/270-softer-scrollbars/preview/index.html` and
`specs/270-softer-scrollbars/preview/dock-projector.html`; numbers frozen in the spec's `## UI/UX`
after five gate-1 revisions, all probe-measured.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0; ES5 vanilla JS (`static/web/*.js`), hand-written CSS |
| Primary dependencies | none added — tokens/components/generate/obs-dock/projector sheets; three template script tags |
| Change surface | `tokens.css` (resting tones + `@property`), `components.css` + `generate.css` (universal 3px, morph wiring, per-pane gutter/padding swaps), `obs-dock.css`, `projector.css`, new `static/web/scrollbars.js`, script tags in reading base / dock / projector templates |
| Storage | no migration, model, route, API or storage key |
| Testing | stylesheet-contract pins in `tests/test_design_scrollbars.py`; Playwright E2E in `tests/e2e/` (spec-087 scrollbar class, picker-menu, song-modal, projector-keys modules); full suite deferred to push |
| Target platform | Chromium (reading shell, OBS dock browser source, projector page); standard-properties engines keep the gated thin path |
| Performance goals | one delegated scroll listener + one timer per scrolling pane; no layout work added (gutter/padding values are static CSS) |
| Constraints | no custom scrollbar element (native mechanics unchanged); reduced-motion zeroes the morph; no commit before Fold; no push without a separate word |
| Scale / scope | 5 stylesheets + tokens, 1 new JS module (~40 lines), 3 template lines, ~4 test files updated/extended |

## Constitution Check (before Phase 0)

No `CONSTITUTION.md` at the repo root — nothing to check. Complexity Tracking stays empty.

## Phase 0 — Research

See `research.md`: D001–D013, each with decision, rationale, alternatives and provenance.
**Unknowns remaining: 0.** Thickness (3px), the reserved-space float, the morph mechanism, the
hover trigger and the strip revert were all closed by owner answers at Clarify and gate-1
revisions 1–5, and every per-pane padding/gutter value is inventoried and probe-verified, so no
later stage needs to change the accepted spec.

## Phase 1 — Design

- `data-model.md` — no new entity; the scrollbar drawing's objects (tones, morph variable,
  padded/edge scrollers, scroll-activity state) are named with their invariants.
- `contracts/README.md` — `none`, with the reason written down.
- `quickstart.md` — static preview paths plus the targeted test commands; both run from this worktree.
- `preview/README.md` — static shape and every state reachable by hand.

The design follows the accepted preview: flat 3px everywhere, resting tones dimmed, scroll
morph via the registered `--scroll-dim`, gutter/padding swaps on the inventoried padded panes,
hidden-bar exceptions untouched.

## Constitution Check (after Phase 1)

Unchanged: still no constitution; no Complexity Tracking entry added.

## Traceability

| Requirement / scenario | Component | Verified by |
| --- | --- | --- |
| FR-001 — flat 3px bar, buttonless, transparent track | `components.css` universal block; `obs-dock.css`, `projector.css` sheet blocks | `test` → `test_the_custom_bar_is_four_pixels_and_buttonless`, `test_the_sheet_and_find_panel_join_the_shared_drawing` (+ updated projector-keys width assertion) |
| FR-002 — dim resting tones; instant thumb hover; 200ms scroll morph; reduced-motion 0ms | `tokens.css` tones; thumb `:hover` rules; morph wiring in the three sheets | `test` → `test_the_light_thumb_sits_in_the_intended_band`, `test_the_dark_thumb_sits_in_the_intended_band` (new hexes/ratios), `test_the_thumb_morphs_via_the_registered_property` |
| FR-003 — 100ms scroll-activity window via one delegated listener; no custom element; `@supports` fallback | `static/web/scrollbars.js`; `@supports` blocks in the three sheets | `test` → `test_the_panel_thumb_morphs_when_the_list_scrolls` (browser: mid/active/rest samples); fallback by `inspection` of the gated blocks |
| FR-004 — padded panes reserve the 3px lane in padding; boxes identical | per-pane gutter/padding rules in the three sheets | `test` → `test_the_padded_panes_reserve_their_lane_inside_padding`; browser inset evidence in the updated spec-087 E2E class |
| FR-005 — edge panes lane-only at 3px (≤3px toggle shift) | universal rule (service-media list, entry list, textareas) | `test` → updated spec-087 E2E occupied-width assertions (3px) |
| FR-006 — picker/Transfers seating preserved at 3px | `.editor__picker-options`, `.media-transfers__list` rules | `test` → `tests/e2e/test_picker_menu_scrollbar_edge.py` and the Transfers scenarios in `tests/e2e/test_media_library.py`, run with thickness pins updated to 3px |
| FR-007 — hidden bars stay hidden, reserve nothing | mini/chapter/bait/toast/tab rules (untouched) + mini `gutter: auto` | `test` → existing `test_the_deliberately_hidden_bars_stay_hidden` |
| FR-008 — native mechanics unchanged except the grab assist; no custom element | diff surface (CSS + one class-toggling script with assist) | `test` → `test_the_panel_thumb_can_be_dragged` + `test_the_panel_can_be_dragged_by_its_grab_strip`; painted-lane path by `inspection` (assist bypasses the lane) |
| FR-009 — projector sheet/entry list/find panel at 3px in their own sheet | `projector.css` blocks | `test` → `test_the_sheet_and_find_panel_join_the_shared_drawing` + updated `test_projector_keys` sheet assertions |
| SC-001 — flat 3px everywhere, buttonless, transparent-tracked | universal + sheet blocks | `test` → design pins above |
| SC-002 — padded content boxes Δ0 across overflow toggle | gutter/padding swaps | `test` → spec-087 E2E class (panel occupied width) + preview probe numbers in UI/UX |
| SC-003 — dim rest; scroll morph samples between/active/rest; instant thumb hover | morph wiring + hover rules | `test` → `test_the_panel_thumb_morphs_when_the_list_scrolls` |
| SC-004 — picker/Transfers seating unchanged | FR-006 rows | `test` → picker/Transfers E2E modules |
| SC-005 — hidden bars hidden; adjacent behaviour green | FR-007 rows | `test` → design hidden-bar pin + targeted modules at push |
| SC-006 — flat 3px thumb drags natively | native scrollbar (unchanged mechanics) | `test` → `test_the_panel_thumb_can_be_dragged` (classic-forced harness) |
| US1/AC1 — 3px bar, resting tone `1.31:1` | universal block + tokens | `test` → SC-001/SC-003 rows |
| US1/AC2 — scroll morphs bright 200ms, dims back after 100ms | `scrollbars.js` + morph wiring | `test` → SC-003 row |
| US1/AC3 — thumb hover instant; pane hover does not brighten | thumb `:hover` rules; absence of pane-hover rules pinned | `test` → `test_the_thumb_morphs_via_the_registered_property` (asserts no pane-hover `--scroll-dim` rule) + thumb-hover snap sample in the morph E2E |
| US1/AC4 — dark resting tone `1.28:1`, dark hover unchanged | `tokens.css` dark block | `test` → dark band pin |
| US2/AC1 — sidebar list boxes do not move | `.panel__body` swap | `test` → SC-002 row |
| US2/AC2 — editor/chooser/generate/preview/calendar/rail/dock/keysheet/sheet/find boxes do not move | per-pane swaps | `test` → `test_the_padded_panes_reserve_their_lane_inside_padding` (per-pane values) + preview numbers |
| US2/AC3 — fitting pane paints no bar, no extra inset | gutter-in-padding geometry | `inspection` — preview Short states + inset numbers in UI/UX |
| US2/AC4 — thumb drag scrolls the pane | native thumb | `test` → SC-006 row |
| US3/AC1 — edge panes shift ≤3px | universal lane-only rule | `test` → FR-005 row |
| US3/AC2 — picker scrollport 1px from borders, boxes unchanged | picker-options swap | `test` → SC-004 row |
| US3/AC3 — Transfers seating + 22px end inset; fitting list reserves no lane | transfers swap | `test` → SC-004 row |
| Edge — mini/chapter hidden, no lane, tiles centred | mini `gutter: auto` + untouched hidden rules | `test` → FR-007 row |
| Edge — dynamic panels brighten (delegated listener) | `scrollbars.js` document capture | `test` → morph E2E runs on the live shell's swapped-in panel |
| Edge — document scroll brightens page bar | root `is-scrolling` + `:root` transition | `inspection` — same wiring as panes; page bar read in the morph E2E if reachable, else by the root rule's identity with the pane path |
| Edge — standard-properties engines: resting tone only | `@supports not selector(::-webkit-scrollbar)` gates (untouched) | `test` → existing gate pins in `test_design_scrollbars.py` |
| Edge — reduced motion: instant, same triggers | media blocks in the three sheets | `inspection` — `0ms` declarations present; no other motion touched |
| Edge — nested scroller inherits outer active | `--scroll-dim` inheritance (`inherits: true`) | `inspection` — registration + class placement; cosmetic consequence recorded in spec |
| Edge — dock programmatic scroll brightens, position untouched | `scrollbars.js` (scroll events only) | `inspection` — script writes no `scrollTop`; dock modules targeted at push |
| Edge — textarea/field scroll uses shared drawing | universal rule | `inspection` — no per-field rules added (D008) |
| Edge — no server/template surface beyond script tags | changed-file list | `inspection` — `git diff --name-only` shows stylesheets, one JS module, three script tags, tests, pack |

**Verification split**: 28 test · 7 inspection · 0 manual (FR-008 moved to test at revision 10). The full browser suite is deferred to
the push step per the standing owner preference; the targeted modules are the in-between evidence.

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — | — | — |

## Plan exit checks

| Check | Result |
| --- | --- |
| Requirement coverage | pass — FR-001…FR-009 and SC-001…SC-006 all appear above |
| Entity coverage | pass — `data-model.md` names the tones, morph variable, padded/edge classes and activity state |
| Interface coverage | pass — `contracts/README.md` declares `none` with a reason |
| Decision provenance | pass — D001–D013 each carry rationale, alternatives and provenance |
| Constitution conformance | pass — no constitution exists at the repo root |
| Zero unknowns | pass — `research.md` ends with no open item |
| Verification declared + quickstart runnable | pass — 28/7/0 split declared; previews open directly and the targeted commands run with the repo's dev-mode sqlite |

## Project Structure

### Documentation

```
specs/270-softer-scrollbars/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/README.md  checklists/requirements.md  preview/
    README.md  index.html  dock-projector.html
```

### Source

```
static/styles/design/tokens.css        resting tones + @property --scroll-dim
static/styles/design/components.css    universal 3px, morph wiring, padded-pane swaps
static/styles/design/generate.css      generate-form + chooser swaps
static/styles/design/obs-dock.css      dock/keysheet 3px, swaps, morph wiring
static/styles/design/projector.css     sheet/entry-list/find 3px, swaps, morph wiring
static/web/scrollbars.js               NEW: delegated scroll-activity class
multimedia/web/templates/reading/base.html          script tag
multimedia/web/templates/reading/obs_dock.html      script tag
multimedia/web/templates/reading/projector.html     script tag
tests/test_design_scrollbars.py        pins updated + gutter/morph/find assertions
tests/e2e/test_reading.py              spec-087 class: 3px pins + morph + drag scenarios
tests/e2e/test_projector_keys.py       sheet width/thumb pins updated
tests/e2e/test_picker_menu_scrollbar_edge.py   thickness pins (seating unchanged)
```

### Structure Decision

The drawing lives where spec 087 put it — tokens for tones, a universal rule in the shell sheet,
and mirrored blocks in the two standalone sheets (the dock and projector pages load no shell
sheet). The morph belongs in CSS driven by one tiny JS module, because Blink transitions the
registered property on the element but nothing on the scrollbar pseudo-element (measured). The
gutter/padding swaps stay per-pane rules next to each scroller's own declaration, so each pane's
accepted inset arithmetic sits with the pane it describes. No new preview server is needed: the
change is drawing over real markup and stylesheets, so the static pages reproduce every state.
