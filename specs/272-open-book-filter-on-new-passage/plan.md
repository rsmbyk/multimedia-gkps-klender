# Implementation Plan: Open the book filter on a new passage

**Spec**: `specs/272-open-book-filter-on-new-passage/spec.md` — Accepted at gate 1 (2026-12-11).
**Branch**: `feat/272-open-book-filter-on-new-passage` (cut from `develop` at `ae040d2c`).
**Bump**: `minor` — a new initial behaviour for a user-visible form. `VERSION` reads `1.38.3`
at Plan; re-check `origin/develop:VERSION` immediately before the pre-merge stamp, because a
sibling slice may take the next patch while this pack is open.
**Preview**: `specs/272-open-book-filter-on-new-passage/preview/` — live.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | JavaScript (vanilla, ES5-compatible), Django 4.0 templates, Python 3.12; Playwright (Python) E2E |
| Primary dependencies | `static/web/entries.js` (picker wiring), `static/web/editors.js` (form load), `multimedia/web/templates/reading/_entry_form.html`, `_editor_modal.html`; pytest-playwright; Django `LiveServerTestCase` |
| Storage | none — no data-model change; the hidden selects and posted values stay as they are |
| Testing | Playwright E2E in `tests/e2e/test_entry_pickers.py`; `preview/probe.py` for the live state; manual checks for the outside click, the 320 flip and the choose/cascade |
| Target platform | the served Django app (compose/local), desktop and narrow viewports; no new runtime dependency |
| Project type | frontend behaviour change in a Django/DRF app; no server, API, template or design-token change |
| Performance goals | the menu opens with the form render, no extra request; the focus move is immediate; no layout shift beyond the existing menu |
| Constraints | no commit before Fold; no push without the owner; one slice, one branch, one PR; no styling/token change; a 400 re-render must not open the menu; edit must not; the existing picker geometry is unchanged; the 1200×900 drawer-backdrop interception (ITEM-174) is unrelated, so the new E2E use 1440×900 |
| Scale / scope | one form-mode switch, two stories, four new E2E tests, one live preview, one capability (`reading/R59`) modified |

## Constitution Check

No `CONSTITUTION.md` at the repo root — nothing to check. The repo's `AGENTS.md` and `docs/PROCESS.md`
govern; Complexity Tracking stays empty unless a conflict is found.

## Phase 0 — Research

See `research.md`: D001–D010, each with decision, rationale, alternatives and provenance.
**Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — no product data model: the entry form's `data-entry-mode` and the book
  picker menu are client state; no entity is added.
- `contracts/README.md` — `none`, with the reason: no product API or URL contract changes; the
  existing endpoints, forms and hidden selects stay as they are.
- `quickstart.md` — prerequisites, setup, run and verify for the live preview and the E2E.
- The plan follows the spec; the spec was accepted at gate 1 on 2026-12-11.

## Traceability

| Requirement / scenario | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `static/web/entries.js` `focusFirst`, `load` onLoad, `wireScripture` options | `test` → `tests/e2e/test_entry_pickers.py::EntryPickerE2ETests::test_new_passage_opens_with_the_book_filter_open` | menu visible, input focused, input query empty, hidden book/chapter/verse empty, Matius visible |
| FR-001 | same | `inspection` — `preview/probe.py` new state | menuVisible true, inputFocused true, optionCount 66 on the live app |
| FR-002 | `static/web/entries.js` `filterBooks('')` before `bookCombo.show()` | `test` → the new test (Matius visible, input empty) + `inspection` → probe new state | the fixture's list is one book; the full 66/grouped list is the live probe |
| FR-003 | `static/web/entries.js` `focusFirst` guard, `wireScripture` edit guard | `test` → `test_edit_passage_leaves_the_book_filter_closed` | menu hidden, input not focused, stored book in the field |
| FR-003 | same | `inspection` — probe edit state | menu hidden, input not focused, stored book id/name |
| FR-004 | `static/web/entries.js` picker dismissal (existing) | `test` → `test_new_passage_...` (Escape) and `test_outside_click_closes_only_the_book_menu` | menu hidden, one dialog, hidden book value unchanged; the outside click is on the dialog edge |
| FR-005 | `static/web/entries.js` `wireScripture` show/filter order | `test` → the new test (values empty before/after Escape) + `inspection` → probe chosen state | choosing still sets the hidden ids and loads the chapter/verse cascade |
| FR-006 | `static/web/entries.js` picker placement (spec 238) | `test` → `test_narrow_viewport_caps_the_open_book_menu` (320 within viewport) + `manual` — 320 flip/above | the menu caps to the window; the flip is the existing picker behaviour |
| SC-001 | as FR-001/FR-002 | `test` → the new test; `inspection` → probe new | menu open, focus, full list, no click |
| SC-002 | as FR-003 | `test` → the edit test; `inspection` → probe edit | menu hidden, not focused, stored book |
| SC-003 | as FR-004 | `test` → Escape assertions; `manual` → outside click | dialog stays open, values unchanged |
| US1/AC1–AC3 | as FR-001–FR-005 | `test` → the three new/outside tests; `inspection` → probe | the story's independent test is the new-passage test |
| US2/AC1–AC2 | as FR-003 | `test` → the edit test; `inspection` → probe edit | edit stays closed |
| Edge — empty service / add row | `static/web/entries.js` `load` (same path) | `manual` — open `+ Passage` on an empty service and on an add row | the same new form opens the menu |
| Edge — short/narrow viewport | picker placement (spec 238) | `test` → 320 within viewport; `manual` — flip above | the menu stays inside the window |
| Edge — scripture slot add form | `static/web/entries.js` `openSlotForm` → `load` (same flag) | `inspection` — the code path; `manual` if a slot fixture is available | the slot form is a new scripture form and opens the menu |

**Verification split**: 4 test · 3 inspection · 3 manual.

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — | — | — |

## Project Structure

### Documentation

```
specs/272-open-book-filter-on-new-passage/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  analysis.md  converge.md  fold.md
  contracts/README.md  checklists/requirements.md  preview/
```

### Source

```
static/web/entries.js                     focusFirst new-book focus; wire options; show on new
tests/e2e/test_entry_pickers.py           four new E2E tests (new, outside, 320, edit)
docs/spec/reading.md                      R59 modified block + two scenarios (Fold)
backlog/items/ITEM-299-...md              card status/front matter
backlog/board.md                          ITEM-299 row under Speccing
```

### Structure Decision

The behaviour is a client-side initial state on an existing form; the form's own
`data-entry-mode` decides, not which control opened the modal. No server, template,
data-model or design-token change is needed. The preview is live because the change is a
script's initial state, not markup or CSS. The earlier static DOM snapshot is retired: it
showed the result without the script, which is not the code path.

## Plan exit checks

| Check | Result |
| --- | --- |
| Requirement coverage | pass — FR-001…FR-006, SC-001…SC-003, US1/AC1–AC3, US2/AC1–AC2 and the edge rows appear above |
| Entity coverage | pass — `data-model.md` names the entry form, the picker menu and the book option as client state; no product entity |
| Interface coverage | pass — `contracts/README.md` declares `none` with the reason |
| Decision provenance | pass — D001–D010 each carry rationale, alternatives and provenance |
| Constitution conformance | pass — no constitution exists at the repo root |
| Zero unknowns | pass — `research.md` ends with an empty Open section |
| Verification declared + quickstart runnable | pass — 4/3/3 split declared; quickstart records the setup/run/verify commands and marks no step not-yet-runnable for this slice |

The seven checks pass; gate 1 is accepted (2026-12-11), and the later stages are recorded in analysis/converge/fold. The commit/PR remains the owner's gate.