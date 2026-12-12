# Implementation Plan: the Media Library list must not redraw on an unchanged poll

**Spec**: `specs/283-library-poll-blink/spec.md`
**Branch**: `fix/283-library-poll-blink`
**Bump**: `patch` — a bugfix with no new surface; `VERSION` is `1.43.0` at Plan, re-checked
before the pre-merge delivery commit
**Preview**: `specs/283-library-poll-blink/preview/probe.py` (live worktree page, gate 1 accepted)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 server; vanilla JS, one listener guard |
| Primary dependencies | none added; Playwright (Python) for E2E |
| Storage | none; no model, migration, endpoint or companion change |
| Testing | Django runner; Playwright E2E through `StaticLiveServerTestCase`, companion mocked at the route layer |
| Target platform | Media Library page (`reading` shell), idle and transferring states |
| Project type | One guard in `static/web/media-library.js`'s `media:status` listener |
| Performance goals | Removes a full list rebuild every 2 idle seconds |
| Constraints | Handoff poll/dispatch untouched (other consumers keep their cadence); spec 148 draw-once preserved; no new event or payload shape |
| Scale / scope | One listener; spec 282's rows, hover and keyboard model unchanged |

## Constitution Check

No `CONSTITUTION.md` exists at the base commit — optional, never auto-created (SDD-01).

Re-checked after Phase 1: pass — no new component, dependency, interface or persisted shape.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the two compared payloads and the shown-state variables they compare against.
- `contracts/README.md` — `none`: event shape and producer untouched.
- `quickstart.md` — live preview, probe, targeted tests.

## Traceability

New E2E module `tests/e2e/test_media_library_poll.py`. Neighbours: spec 148 cases in
`test_media_library.py` (drawn once / never moves), spec 282's `test_media_row_actions.py`.

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 | listener guard in `static/web/media-library.js` | `test` → `test_an_unchanged_status_poll_does_not_redraw_the_rows` | node identity across two identical dispatches |
| US1/AC2 | same (no rebuild ⇒ focus node survives) | `test` → same fn (focus assertion) | focused row still `activeElement` |
| US1/AC3 | same | `test` → same fn | list drawn (rows present) throughout |
| US2/AC1 | changed-payload path | `test` → `test_a_changed_status_still_redraws_the_rows` | glyph appears on new `online` entry |
| US2/AC2 | changed-payload path (bytes advance) | `inspection` — probe/manual: transfer payloads differ by construction (`bytes_done`), guard falls through to today's render; no live transfer in E2E harness | ring cadence unchanged by design |
| US2/AC3 | spec 148 paths untouched | `test` → `test_a_library_refresh_never_moves_a_row` + `test_the_library_list_is_drawn_once_per_refresh` (existing, must stay green) | draw-once preserved |
| FR-001 | guard in listener | `test` → unchanged-poll fn | serialized equality on `online`+`transfers` |
| FR-002 | fall-through render | `test` → changed-payload fn | new glyph state drawn |
| FR-003 | no other path touched | `test` → spec 148 fns above | initial/action draws unchanged |
| FR-004 | one-file diff | `inspection` — diff confined to the listener in `media-library.js` (+ tests/docs); `media-handoff.js` untouched | producer cadence intact |
| SC-001 | guard | `test` → unchanged fn + probe 4→0 replacements/5s | node identity is the blink observable |
| SC-002 | guard | `test` → both fns | red proven pre-fix (nodes replaced) |
| SC-003 | no-rebuild consequence | `test` → focus assertion in unchanged fn | activeElement survives |
| SC-004 | untouched refresh paths | `test` → spec 148 fns | still green |

**Verification split**: 12 test · 2 inspection · 0 manual

## Plan exit gate (SDD-14)

| Check | Result |
| --- | --- |
| Requirement coverage — every FR/SC/story scenario traced | pass — 14 rows above |
| Entity coverage — compared payloads named | pass — `data-model.md` |
| Interface coverage — explicit `none` | pass — `contracts/README.md` |
| Decision provenance — rationale, alternatives, provenance | pass — `research.md` D1–D2 |
| Constitution conformance — no constitution, no violations | pass — both checks above |
| Zero unknowns | pass — `research.md` ends at 0 |
| Verification declared — every row has a method and runnable path | pass — split 12/2/0; `quickstart.md` |

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| | | |

No violations.

## Project Structure

### Documentation

```
specs/283-library-poll-blink/
  spec.md plan.md research.md data-model.md quickstart.md
  contracts/README.md checklists/requirements.md
  preview/probe.py
  tasks.md analysis.md converge.md fold.md        (later stages)
```

### Source

```
static/web/media-library.js                       # the guard in the media:status listener
tests/e2e/test_media_library_poll.py              # new E2E module (red proven pre-fix)
docs/spec/media-library.md                        # R10 added at Fold
backlog/board.md, backlog/items/ITEM-306-*        # card moves with the slice
VERSION, CHANGELOG.md                             # patch line at delivery
```

### Structure Decision

The guard lives in the consumer because the producer's dispatch is a shared heartbeat for
three surfaces and only the library rebuilds user-visible rows from it wholesale. Equality
is serialized JSON over the two consumed payloads — the same shapes already held in
`cloud`/`jobs`, so no new state is introduced.
