# Implementation Plan: Escape closes the focused sidebar

**Spec**: `specs/290-escape-closes-focused-sidebar/spec.md`
**Branch**: `feat/290-escape-closes-focused-sidebar`
**Bump**: `patch` — a behaviour fix: Escape no longer closes a sidebar that does not hold focus.
`VERSION` and the changelog line land in the pre-merge delivery commit (C-SDD-VER).
**Preview**: `specs/290-escape-closes-focused-sidebar/preview/index.html` (static keyboard
specimen, gate 1 accepted, 9/9 checks)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | vanilla JS (ES5-style, existing `reading.js` conventions) in `static/web/reading.js`; no build step |
| Primary dependencies | none added; no new package |
| Storage | none; no migration, no model change |
| Testing | Playwright (Python) E2E through Django `StaticLiveServerTestCase`, in `tests/e2e/test_drawer_shell.py`; the static preview for inspection |
| Target platform | reading shell, above 1272px (columns); below 1272px unchanged |
| Project type | server-rendered templates + vanilla JS + CSS |
| Performance goals | none; one `keydown` listener, no layout work beyond the existing close functions |
| Constraints | R14's whole-stack rule stays below 1272px; an open `<dialog>` still owns Escape; the contents list stays open when the first list closes (owner decision); no visual change |
| Scale / scope | one document-level handler replaced, two filter keydown handlers adjusted, four E2E cases, one preview specimen |

## Constitution Check

No `CONSTITUTION.md` exists at the base commit — optional, never auto-created (SDD-01); the
table is empty by absence, not by waiver.

Checked against `docs/PROCESS.md` and ADRs 0001/0002/0006 instead: the change is one JS behaviour
plus E2E, on a slice branch, with the spec pack reviewed at gate 1 and the pack completed before
gate 2. Re-checked after Phase 1: pass — the plan introduces no new dependency, no schema change
and no process deviation.

## Phase 0 — Research

See `research.md` (D001–D003). **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the shell's DOM state and the focus authority; no schema change.
- `contracts/` — `none.md`: no external interface changes.
- `quickstart.md` — dev server, targeted E2E, `manage.py check`.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 (contents focused → contents closes, first stays, focus rail) | `static/web/reading.js` document Escape handler; `#chapters` | `test` → `test_escape_closes_only_the_focused_sidebar` (new) | measured after the fix at 1440 × 900 |
| US1/AC2 (first list focused → first closes, contents stays, focus rail) | same handler; `#panel` | `test` → `test_escape_closes_the_first_list_and_leaves_contents_open` (new) | owner decision: contents is separate |
| US1/AC3 (stage/body/rail → nothing closes) | same handler, `activeElement` not in either list | `test` → `test_escape_does_nothing_when_focus_is_in_the_stage` (new) | `#read` focused |
| US1/AC4 (filter text clears and closes nothing; empty filter closes its list) | `static/web/reading.js` filter keydown handlers + document handler | `test` → `test_escape_with_a_filter_clears_it_first` (new) | both filters, text then empty |
| US1/AC5 (dialog owns Escape) | existing `dialog[open]` guard in the document handler | `inspection` — existing `test_editor.py` Escape-in-modal cases, re-run | no code path changes for dialogs |
| US1/AC6 (below 1272px whole stack) | `mqOverlay` branch of the same handler | `test` → existing `test_escape_closes_the_stack` (1024px) | must stay green unchanged |
| US1/AC7 (rail tile → nothing closes) | same handler, focus in `.rail` | `inspection` — preview specimen's “outside both lists” row and the rail tooltip edge case | the tooltip's own Escape-hides behaviour is unchanged |
| FR-001 | above-1272 `chapters` branch: `closeChapters(false)` + `panelOwner().focus()` | `test` → AC1 test | |
| FR-002 | above-1272 `panel` branch: `closePanel()` + `panelOwner().focus()`; contents untouched | `test` → AC2 test | |
| FR-003 | above-1272 fallback: return without closing | `test` → AC3 test | |
| FR-004 | filter handlers: text branch clears + stops; empty branch stops nothing and lets the document handler close the list that holds the filter | `test` → AC4 test | |
| FR-005 | `dialog[open]` guard stays first | `inspection` → existing modal Escape tests | |
| FR-006 | below-1272 branch keeps `closeAllPanels()` + `closeRail()` + `panelOwner().focus()` | `test` → existing 1024px test | |
| FR-007 | one target per Escape: the branch returns after the first close | `test` → AC1/AC2 assert the other column stays open | |
| SC-001 | AC1 test | `test` → `test_escape_closes_only_the_focused_sidebar` | `data-nav=open`, `data-ch=closed`, focus rail tile |
| SC-002 | AC2 test | `test` → `test_escape_closes_the_first_list_and_leaves_contents_open` | `data-nav=closed`, `data-ch=open`, focus rail tile |
| SC-003 | AC3 test | `test` → `test_escape_does_nothing_when_focus_is_in_the_stage` | both unchanged, focus still `#read` |
| SC-004 | existing 1024px test | `test` → `test_escape_closes_the_stack` | all three state attributes closed |
| SC-005 | AC4 test | `test` → `test_escape_with_a_filter_clears_it_first` | filter value `''`, both lists unchanged after the text press |
| Preview states | `preview/index.html` specimen | `inspection` — 9/9 checks in the slice's preview probe | left/right/stage/body/filter/today |

**Verification split**: 5 test · 3 inspection · 0 manual

## Plan exit gate (SDD-14)

| Check | Result |
| --- | --- |
| Requirement coverage — every FR/SC/story scenario traced | pass — 19 rows above |
| Entity coverage — shell state and focus authority named | pass — `data-model.md` |
| Interface coverage — none declared with reason | pass — `contracts/none.md` |
| Decision provenance — every D has rationale, alternatives, provenance | pass — `research.md` D001–D003 |
| Constitution conformance — no constitution, no violations | pass — both checks above |
| Zero unknowns | pass — `research.md` ends at 0 |
| Verification declared — every row has a method and runnable path | pass — split 5/3/0; `quickstart.md` |

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| | | |

No violations.

## Project Structure

### Documentation

```
specs/290-escape-closes-focused-sidebar/
  spec.md plan.md research.md data-model.md quickstart.md
  contracts/none.md checklists/requirements.md
  preview/README.md preview/index.html
  tasks.md analysis.md converge.md fold.md        (later stages)
```

### Source

```
static/web/reading.js                    # document Escape handler (focus-derived), two filter handlers
tests/e2e/test_drawer_shell.py            # four new E2E cases; existing 1024px case stays
specs/290-escape-closes-focused-sidebar/  # this pack
backlog/board.md, backlog/items/ITEM-312-*  # card moves with the slice
docs/spec/reading.md                       # R20 added at Fold
VERSION, CHANGELOG.md                      # patch bump + line at delivery (pre-merge)
```

### Structure Decision

The rule belongs in the one document-level Escape handler that already owns "Escape closes the
shell": it is the only place that sees the key before any list's own handler, and the filter
handlers can then delegate the empty case to it instead of calling `closeAllPanels()` themselves.
A focus-tracking variable was rejected because every re-render and focus restore would have to
maintain it; `document.activeElement` is already the authority the keyboard navigation uses.