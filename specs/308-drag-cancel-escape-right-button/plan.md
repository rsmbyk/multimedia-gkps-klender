# Implementation Plan: Escape or right-click cancels a reorder drag

**Spec**: `specs/308-drag-cancel-escape-right-button/spec.md`
**Branch**: `feat/308-drag-cancel-escape-right-button`
**Card**: [ITEM-332](../../backlog/items/ITEM-332-drag-cancel-escape-right-button.md) · anchor issue #977
**Bump**: `patch`
**Preview**: `specs/308-drag-cancel-escape-right-button/preview/` — live at a dev-server service page (`/tatib/<id>/`) and song page (`/songs/<id>/`); before/after numbers in `spec.md` §UI/UX.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 server (unchanged); vanilla ES5-style browser JavaScript |
| Primary dependencies | none added — the existing `reading.js` shell, `reorder.js`, `songs_verse.js` |
| Storage | no schema change; both reorder endpoints and payloads unchanged, and a cancel posts nothing |
| Testing | Playwright (Python) E2E through Django's `StaticLiveServerTestCase` (repo TDD block: user-visible acceptance is E2E) |
| Target platform | the reading pages in a desktop browser (review viewport 1440×900); phone hold (R90) unchanged |
| Project type | server-rendered Django templates with an in-place JS shell |
| Performance goals | cancel restores in the same frame via the existing slot-move + morph; no fetch |
| Constraints | writes stay drop-only (spec 026/R40/R60); Escape keeps today's owners when nothing is grabbed (R14, R20, dialogs); keyboard moves unchanged |
| Scale / scope | two client files, five new E2E cases, two capability blocks modified |

## Constitution Check

- **Each document has one job** — pass: behaviour lands in `reading/R40`+`R60` at
  Fold; this pack is the slice record; no rule is duplicated into the constitution.
- **The owner approves; the agent never grants itself an approval** — pass: gate 1
  presented and accepted by the owner (2026-12-23); gate 2 is this plan's
  presentation point; the card moved to Ready only with gate 1 (anchor #977).
- **Evidence beats assertion** — pass: every traceability row names a Playwright
  E2E case at the real seam (real mouse/keyboard, real endpoints), and the
  no-write claim is asserted by listening for the absence of the reorder request
  plus a reload read of the server order.
- **The record keeps what it retracts** — pass: R40/R60 are modified in place at
  Fold with their scenario histories kept; spec 241's Escape promise is corrected
  from assumption to tested behaviour in the delta, not rewritten silently.
- **Reversible by default** — pass: `feat/308-…` worktree off `develop`; no push,
  no version/tag action in this slice (bump applies pre-merge).
- **No names, no secrets** — pass: pack, board and card carry roles and paths only.
- **The smallest honest thing** — pass: no new file, listener channel or
  abstraction; the entries engine reuses its `cancelDrag()`, the verse engine
  gains the same-shaped one, and the slot-restore mirrors the proven `place()`.

Re-checked after Phase 1: all principles pass; no violation to justify.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

- `D001` explicit capture-phase Escape/right-button listeners, inert without a grab.
- `D002` cancel = restore the grab-time order locally; verses gain `drag.order` + compact undo.
- `D003` verse `pointercancel` restores instead of writing.
- `D004` right-button release is never a drop.
- `D005` keyboard moves out of scope (owner decision, gate-1 assumption).

## Phase 1 — Design

- `data-model.md` — no persisted entity; the two client grab states and their transitions.
- `contracts/` — `none` (contracts/README.md says so explicitly).
- `quickstart.md` — venv + Playwright prerequisites, the exact test commands, the live-preview server.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `static/web/reorder.js` — Escape listener → `cancelDrag()` | `test` → `tests/e2e/test_reorder.py::test_escape_cancels_a_row_drag_and_posts_nothing` | sidebar + stage order, numbers, ghost 0, no request, reload agrees |
| FR-002 | `static/web/reorder.js` — right-press/`contextmenu`/release guards | `test` → `tests/e2e/test_reorder.py::test_right_button_cancels_a_row_drag_and_posts_nothing` | same restore; releases afterwards post nothing and do not navigate |
| FR-003 | `static/web/songs_verse.js` — Escape listener → new `cancelDrag()` | `test` → `tests/e2e/test_verse_reorder.py::test_escape_cancels_a_verse_drag_and_posts_nothing` | full lines + add row restored, no request |
| FR-004 | `static/web/songs_verse.js` — right-press/`contextmenu` guards | `test` → `tests/e2e/test_verse_reorder.py::test_right_button_cancels_a_verse_drag_and_posts_nothing` | same restore |
| FR-005 | `static/web/songs_verse.js` — `pointercancel` → `cancelDrag()` | `test` → `tests/e2e/test_verse_reorder.py::test_pointercancel_restores_a_verse_drag_and_posts_nothing` | server order untouched |
| FR-006 | both engines — listeners inert while `drag` is null | `test` → `tests/e2e/test_drawer_shell.py` (Escape ownership cases, existing) | re-run green; no new case needed |
| FR-007 | both engines — drop/keyboard paths untouched | `test` → `tests/e2e/test_reorder.py`, `tests/e2e/test_stage_keyboard.py`, `tests/e2e/test_mobile_verses.py` (existing) | re-run green |
| SC-001 | `tests/e2e/test_reorder.py` (the two new cases) | `test` | subset of FR-001/FR-002 rows |
| SC-002 | `tests/e2e/test_verse_reorder.py` (the two new cases) | `test` | subset of FR-003/FR-004 rows |
| SC-003 | `tests/e2e/test_verse_reorder.py` (`pointercancel` case) | `test` | subset of FR-005 row |
| SC-004 | the four existing suites above | `test` | subset of FR-006/FR-007 rows |

**Verification split**: 11 test · 0 inspection · 0 manual

Scenarios US1/AC1–AC4, US2/AC1–AC4 and US3/AC1–AC2 map onto the FR rows above in
order (AC1→FR-001/003's case, AC2→FR-002/004's case, AC3→FR-006/007 existing
suites + the new-drag-after-cancel assertion inside the FR-001 case, AC4→FR-006).

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — none — | | |

## Project Structure

### Documentation

```
specs/308-drag-cancel-escape-right-button/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/README.md  checklists/requirements.md  preview/README.md
```

### Source

```
static/web/reorder.js          (Escape/right listeners, swallow on cancel, release guard)
static/web/songs_verse.js      (drag.order capture, cancelDrag(), Escape/right listeners, pointercancel reroute)
tests/e2e/test_reorder.py      (two new cancel cases beside the existing pointercancel cases)
tests/e2e/test_verse_reorder.py (new: desktop grip drag suite — drop sanity + three cancel cases)
docs/spec/reading.md           (Fold: R40 + R60 modified, slices header gains 308)
backlog/                       (card ITEM-332 moves with the work)
```

### Structure Decision

Both engines already own their grab state and their capture listeners, so the
cancel lives in the same two files — no shared helper is introduced for two
callers whose restore shapes differ (entries re-place pks across sidebar+stage;
verses re-place elements and un-compact). The new verse suite is desktop-only
because the phone hold already has spec 296's suite; the desktop grip drag had
no E2E home before this slice.
