# Implementation Plan: align the mini Bible book and chapter tiles

**Spec**: `specs/317-mini-bible-tile-alignment/spec.md`
**Branch**: `fix/317-mini-bible-tile-alignment`
**Bump**: `patch` — user-visible fix; applied pre-merge per VER-04, declared here per VER-03
**Preview**: `specs/317-mini-bible-tile-alignment/preview/` (static, gate-1 approved numbers)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django server for fixtures/E2E; the change itself is vanilla CSS, no JS |
| Primary dependencies | none added; Playwright (Python) + local Chrome already supply user-visible E2E |
| Storage | none; throwaway SQLite test DB via `scripts/run_e2e.py` |
| Testing | Playwright E2E through `StaticLiveServerTestCase`, spec 237 module shape; runner `scripts/run_e2e.py` |
| Target platform | Public reading shell (`reading/base.html`), desktop widths where mini exists (>720px), light and dark themes |
| Project type | Server-rendered Django templates; stylesheet `static/styles/design/components.css` |
| Performance goals | none; no runtime work added |
| Constraints | One padding value in the existing `[data-nav="mini"] .panel__body` rule; `.ch__body` untouched (`reading/R52`); no template/script/endpoint edits |
| Scale / scope | Every mini Bible book tile moves 3px down at rest; no other surface |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | Behaviour lands in `reading/R98` at Fold; this plan carries no capability text |
| 2. The owner approves; the agent never grants itself an approval | pass | Gate 1 accepted by owner 2026-12-28 before Plan; Ready promotion is that acceptance's board consequence; gate 2 precedes Implement |
| 3. Evidence beats assertion | pass | Headline row is `test` (red-first E2E geometry); every row names a readout |
| 4. The record keeps what it retracts | pass | `reading/R52` preserved verbatim; nothing superseded |
| 5. Reversible by default | pass | One-line CSS change; no push/commit before Fold; no branch deletion |
| 6. No names, no secrets | pass | Artifacts carry roles only; anchor issue #1016 already created under BRD-10 |
| 7. The smallest honest thing | pass | Single declaration; seam/chevron behaviours deliberately untouched (research D002) |

Re-checked after Phase 1: pass — no new component, dependency, interface or runtime behaviour.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — n/a, invariants recorded.
- `contracts/README.md` — `none`: no external interface changes.
- `quickstart.md` — preview + targeted E2E run/verify commands.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 | `[data-nav="mini"] .panel__body` in `components.css`; `tests/e2e/test_bible_mini_tile_alignment.py` | `test` → `test_first_tops_coincide_and_pitches_hold_at_rest` | delta 0px; was +3px (red proof) |
| US1/AC2 | same rule; same module | `test` → `test_dark_theme_keeps_the_same_alignment` | `data-theme=dark` readout, delta 0px |
| US2/AC1 | `.ch__body` (untouched); same module | `test` → `test_chapter_list_keeps_its_top_reserve` | computed padding-top 3px, first tile focus, scrollTop 0 |
| US2/AC2 | `.ch__body` shared rule; diff | `inspection` — the diff touches no `.ch__body` line, so song mode's scrollport (same declaration) is unchanged by construction | guard row |
| US3/AC1 | base `.panel__body` (untouched); E2E session readout | `inspection` — computed padding-top of `#panelBody` in open state reads 0px before collapsing | the 3px lives only under `[data-nav="mini"]` |
| US3/AC2 | ≤720px block in `components.css` (untouched); spec 296 phone E2E | `inspection` — no diff in the phone chapter-grid rules; existing phone tests stay the evidence | `reading/R89` |
| FR-001 | mini `.panel__body` rule | `test` → `test_first_tops_coincide_and_pitches_hold_at_rest` | tops + 60px pitches |
| FR-002 | same rule, `.book`, `.ch-num` | `test` → `test_first_tops_coincide_and_pitches_hold_at_rest` | both tiles read 44×44px |
| FR-003 | `.ch__body` (guard) | `test` → `test_chapter_list_keeps_its_top_reserve` | `reading/R52` scenarios preserved |
| FR-004 | diff scope | `inspection` — one declaration inside the mini rule; no template, script or phone-rule lines | |
| SC-001 | E2E module | `test` → `test_first_tops_coincide_and_pitches_hold_at_rest` | base fails at +3px |
| SC-002 | E2E module | `test` → `test_first_tops_coincide_and_pitches_hold_at_rest` | 60px pitches; 62px seam step asserted as-is |
| SC-003 | E2E module | `test` → `test_chapter_list_keeps_its_top_reserve` | padding-top 3px |
| SC-004 | probe readouts + diff | `inspection` — open-state padding-top 0px; phone grid rules untouched | |

**Verification split**: 9 test · 5 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| | | |

No violations.

## Project Structure

### Documentation

```
specs/317-mini-bible-tile-alignment/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md  analysis.md
  contracts/README.md  checklists/requirements.md  preview/index.html  preview/README.md
backlog/items/ITEM-348-mini-bible-tile-alignment.md  backlog/board.md
```

### Source

```
static/styles/design/components.css        # [data-nav="mini"] .panel__body: padding 0 0 8px → 3px 0 8px
tests/e2e/test_bible_mini_tile_alignment.py  # new geometry module (spec 237 shape)
docs/spec/reading.md                       # R98 added at Fold; R52 preserved
VERSION, CHANGELOG.md                      # patch applied pre-merge only (VER-04), not in this slice's Fold commit
```

### Structure Decision

The declaration belongs in the existing mini `.panel__body` rule: it is
the one place that already owns mini-mode book-list padding
(`components.css:455`), statement of the mirror reserve beside the
chapter rule it mirrors (`:2169`). The E2E module follows spec 237's
self-contained shape (own fixtures, explicit local Chrome) because it
measures rendered boxes on the real chapter page.
