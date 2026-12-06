# Implementation Plan: Rail tooltip delay

**Spec**: `specs/268-rail-tooltip-delay/spec.md` — Accepted at gate 1, 2026-12-06.
**Branch**: `fix/268-rail-tooltip-delay` (cut from `develop` at `fadef72f`).
**Bump**: `patch` — `VERSION` reads `1.38.0` at Plan, so the target is `1.38.1`. Re-check
`origin/develop:VERSION` immediately before the pre-merge stamp; a sibling slice may take the next
patch while this pack is open.
**Preview**: static at `specs/268-rail-tooltip-delay/preview/index.html`; its numbers were frozen in
the spec's `## UI/UX` before gate 1 and re-stated after the owner's 150 ms revision.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0; ES5-style vanilla JS in `reading.js` |
| Primary dependencies | none added — existing `components.css`, `tokens.css`, `reading/base.html` |
| Change surface | one constant in `static/web/reading.js`; new browser assertions in `tests/e2e/test_reading.py` |
| Storage | no migration, model, route, API, `localStorage` key or display-state field |
| Testing | two new targeted E2E assertions in `tests/e2e/test_reading.py`; existing tooltip scenario unchanged; full suite deferred to push |
| Target platform | public reading pages in Chromium; local Django dev server (`DJANGO_DEVELOPMENT_MODE=True`, sqlite) and Vercel `@vercel/python` |
| Performance goals | unchanged — one `setTimeout` per hover, same timer count, no new fetch |
| Constraints | shared `HOVER_DELAY` for rail and mini tips; no style change; no new setting; no commit before Fold; no push without a separate word |
| Scale / scope | one numeric constant, two E2E assertions, five inspection checks |

## Constitution Check (before Phase 0)

No `CONSTITUTION.md` at the repo root — nothing to check. Complexity Tracking stays empty.

## Phase 0 — Research

See `research.md`: D001–D008, each with decision, rationale, alternatives and provenance.
**Unknowns remaining: 0.** The 150 ms value and the shared scope were both closed at gate 1, so no
later stage changes the accepted spec.

## Phase 1 — Design

- `data-model.md` — no new entity; the hover delay and the two tooltip states are the only objects
  this slice writes, and both already exist in `reading.js`.
- `contracts/README.md` — `none`, with the reason written down.
- `quickstart.md` — static preview path plus the targeted E2E command; both run from this worktree.
- `preview/README.md` — static shape and every state reachable by hand.

The design follows the accepted preview: one constant feeds `bindTip` and `bindFloatTip`, and the
CSS tooltip block is left byte-identical.

## Constitution Check (after Phase 1)

Unchanged: still no constitution; no Complexity Tracking entry added.

## Traceability

| Requirement / scenario | Component | Verified by |
| --- | --- | --- |
| FR-001 — rail tooltip opens at 150 ms | `static/web/reading.js` (`HOVER_DELAY`) | `test` → `test_rail_tooltip_opens_at_150ms_and_not_at_75ms` |
| FR-002 — mini book tip opens at 150 ms | `static/web/reading.js` (same constant, `bindFloatTip`) | `test` → `test_mini_book_tip_opens_at_150ms` |
| FR-003 — leave, blur and Escape still dismiss | `bindTip`, `hideTip`, `hideTileTip` in `reading.js` | `inspection` — the three handlers are unchanged; no new timer write site |
| FR-004 — focus immediate, touch raises none | `bindTip` `:focus-visible` branch and `pointerType === 'touch'` guard | `inspection` — both branches unchanged in the diff |
| FR-005 — position, size, colour and fade unchanged | `static/styles/design/components.css` tooltip block | `inspection` — `git diff --name-only` contains no stylesheet |
| SC-001 — open at 150 ms, closed at 75 ms | rail tooltip timer | `test` → `test_rail_tooltip_opens_at_150ms_and_not_at_75ms` |
| SC-002 — mini tip open at 150 ms | floating `#ftip` timer | `test` → `test_mini_book_tip_opens_at_150ms` |
| SC-003 — existing 650 ms E2E assertion still passes | `tests/e2e/test_reading.py` tooltip scenario | `test` → existing scenario run unchanged |
| US1/AC1 — label open at 150 ms after pointer entry | `bindTip` | `test` → `test_rail_tooltip_opens_at_150ms_and_not_at_75ms` |
| US1/AC2 — label still closed at 75 ms | `bindTip` | `test` → `test_rail_tooltip_opens_at_150ms_and_not_at_75ms` |
| US2/AC1 — mini tip open at 150 ms in mini mode | `bindFloatTip` | `test` → `test_mini_book_tip_opens_at_150ms` |
| US2/AC2 — expanded panel raises no floating tip | `showTileTip` `nav !== 'mini'` guard | `inspection` — the guard is unchanged |
| Edge — touch, focus, pointerleave/blur, Escape, reduced motion | `reading.js` tooltip block and CSS transition | `inspection` — no branch or declaration changes |
| Edge — no server or template surface | changed-file list | `inspection` — `git diff --name-only` has no model, route, migration or template |

**Verification split**: 8 test · 6 inspection · 0 manual. The full browser suite is deferred to the
push step per the standing owner preference; the targeted E2E assertions are the in-between evidence.

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — | — | — |

## Plan exit checks

| Check | Result |
| --- | --- |
| Requirement coverage | pass — FR-001…FR-005 and SC-001…SC-003 all appear above |
| Entity coverage | pass — `data-model.md` names the delay constant and both tooltip states |
| Interface coverage | pass — `contracts/README.md` declares `none` with a reason |
| Decision provenance | pass — D001–D008 each carry rationale, alternatives and provenance |
| Constitution conformance | pass — no constitution exists at the repo root |
| Zero unknowns | pass — `research.md` ends with no open item |
| Verification declared + quickstart runnable | pass — 8/6/0 split declared; preview opens directly and the targeted test command runs with the repo's dev-mode sqlite |

## Project Structure

### Documentation

```
specs/268-rail-tooltip-delay/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/README.md  checklists/requirements.md  preview/
    README.md  index.html
```

### Source

```
static/web/reading.js              HOVER_DELAY: 600 → 150
tests/e2e/test_reading.py          two new timing assertions
```

### Structure Decision

The delay belongs in the constant the two tooltip binders already read, not in a new config, CSS
variable or per-surface setting; a single edit keeps the two surfaces identical by construction. The
assertions belong beside the existing reading tooltip scenario in `test_reading.py`, so the baseline
and the new timing check run in one module. No new preview server is needed: the change is a JS
constant over the real rail markup and stylesheet, so the static page reproduces every state.
