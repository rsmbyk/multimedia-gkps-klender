# Implementation Plan: Picker menus inside the entry modal get the modal's backdrop

**Spec**: `specs/277-picker-menu-backdrop/spec.md`
**Branch**: `feat/277-picker-menu-backdrop`
**Bump**: `patch`
**Preview**: live at `http://127.0.0.1:8766/tatib/332/` (the worktree with the patch and a fresh
`collectstatic`); steps and states in `specs/277-picker-menu-backdrop/preview/README.md`
**Gate 1**: Accepted, 2026-12-11
**Gate 2**: Accepted, 2026-12-11; rev. 2 half-strength

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 server-rendered templates; CSS in the existing design stylesheet; vanilla JS already handles the popover |
| Primary dependencies | None new — the existing `components.css`, the `--backdrop` / `modal-backdrop-in` tokens and keyframes, Playwright (Python) for E2E |
| Storage | None — no data, no server, no localStorage; the menu is a browser top-layer popover |
| Testing | Playwright E2E through Django `LiveServerTestCase` (`tests/e2e/`), classicist TDD per the repo's tdd block |
| Target platform | The passage entry modal on the Tata Ibadah / reading pages (`_entry_form.html`, `entries.js`) |
| Project type | Existing Django app; one CSS pseudo-element rule plus its reduced-motion override, and one E2E assertion |
| Performance goals | None beyond the existing modal behaviour; the scrim is a painted pseudo-element with no layout impact |
| Constraints | No new token, component, dependency, endpoint, HTML or JS change; visual-only; the date calendar and other popovers are out of scope; menu geometry and dismissal unchanged |
| Scale / scope | One `.editor__picker-menu::backdrop` rule + one reduced-motion override; one E2E test; one preview README |

**Bump rationale**: `patch` — a user-visible visual consistency fix on an existing surface, no
new capability area and no behaviour change; VER-10 maps a fix to patch. Applied in the pre-merge
delivery commit (C-SDD-VER), with one `### Fixed` line in `## [Unreleased]`.

## Constitution Check

No `CONSTITUTION.md` exists (`ls` confirms); SDD-01 says it is never auto-created. The check
passes by absence. The repo bars that matter here — no new dependency, no new token or component,
no JS/HTML change, no server write, no visual-only scope creep — are held by research
D001–D009.

Re-checked after Phase 1: still passes. Phase 1 adds no dependency, endpoint, entity or stored
shape; the only new state is a painted pseudo-element and an override in the existing reduced-motion
block.

## Phase 0 — Research

See `research.md` (D001–D009: CSS-only `::backdrop`, reuse `--backdrop`, reuse
`modal-backdrop-in`, dedicated reduced-motion placement because the existing blocks precede the
picker rule, scope, no pointer handling, verification, no interface; D009 adds the half via `color-mix` 50%). **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — no entity changes: the slice changes no data, storage, schema or DOM state
  beyond the browser's existing popover open/close.
- `contracts/none.md` — no external interface, stated explicitly (SDD-12).
- `quickstart.md` — the live preview, the new E2E command, the collectstatic/runserver restart,
  and the known ITEM-174 red at 1200×900.

## Traceability

New test: `tests/e2e/test_entry_pickers.py::EntryPickerE2ETests::test_picker_menu_backdrop_is_half_the_modal_scrim` (the full-strength `matches_the_modal_scrim` test was removed with the revision).

| Requirement / scenario | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1, FR-001/002/003, SC-001 — Book light + dark | `components.css` `.editor__picker-menu::backdrop` | `test` — new E2E (Book, light/dark) | computed `::backdrop` is half the dialog's — alpha half, RGB same; red with the full-strength rule (`rgba(20,20,18,.52)` vs `rgba(20,20,18,.26)`), green with the half rule |
| US1/AC2, FR-001/002/003, SC-001 — Chapter light + dark | same rule | `test` — new E2E (Chapter, light/dark) | same half rule; plain dropdown |
| US1/AC3, FR-001/002/003, SC-001 — Song | same rule (same class) | `inspection` — live probe on 8766 | Song opens with `rgba(0,0,0,.339216)` in dark (half of `.68`); the E2E does not open Song, so this row is probe evidence, not a test |
| US1/AC4, FR-001 — closed menu | same rule | `inspection` — probe | closed menu paints no picker backdrop; the dialog scrim is unchanged |
| US2/AC1, FR-004/006, SC-002 — Escape | `entries.js` + popover dismissal | `test` — existing `test_outside_click_closes_only_the_book_menu`, new test | menu closes, one dialog remains, draft unchanged |
| US2/AC2, FR-004/006, SC-002 — outside click | same | `test` — existing outside-click test + new test | outside click closes only the menu; modal stays; no new pointer handler |
| US2/AC3, FR-004, SC-002 — option chosen | `entries.js` | `test` — existing `test_new_passage_opens_with_the_book_filter_open` | menu closes, field updates as before |
| US3/AC1, FR-003, SC-003 — reduced motion | `components.css` reduced-motion override | `inspection` — Playwright `reduced_motion="reduce"` probe | `animation: none`, `duration: 0s`, scrim colour kept |
| US3/AC2, FR-003 — no preference | same rule | `inspection` — computed style | `modal-backdrop-in 190ms ease both` |
| Edge narrow/flip, FR-004/005, SC-002/004 | same rule; existing menu cap | `inspection` — live probe | menu box unchanged (`431 × 462.125` at `(502, 429.875)`); scrim full viewport; date calendar untouched by the diff |
| SC-004, FR-004 — visual region / menu unchanged | `components.css` | `inspection` + `manual` — before/after screenshots and luminance; owner visual check of the preview | dark `7812.6` (none) → `2638.93` (full, d1d07caa) → `3443.08` (half, rev. 2), light `59765.6` → `33115.9` → `39667.3`; no vision tool in this environment, so numeric inspection stands until the owner looks |

**Verification split**: 4 test · 6 inspection · 1 manual (rows above; the manual row is the
owner's visual check of the live preview, since the vision tool is unavailable here).

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — none — | | |

## Project Structure

### Documentation

```
specs/277-picker-menu-backdrop/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/none.md  checklists/requirements.md  preview/README.md
```

### Source

```
static/styles/design/components.css                       the ::backdrop rule + reduced-motion override
tests/e2e/test_entry_pickers.py                           the new E2E
docs/spec/reading.md                                      R59 modified at Fold
CHANGELOG.md                                             one Unreleased line at delivery
backlog/                                                 ITEM-301 card + board row (this slice)
```

### Structure Decision

The menu is already a popover in the top layer; the browser paints its `::backdrop` when it is
open. The rule therefore attaches to the existing `.editor__picker-menu::backdrop` pseudo-element
and reuses the modal's two declarations (`--backdrop`, `modal-backdrop-in`). No new element,
listener, module or CSS file. The dedicated reduced-motion block is placed immediately after the
base rule because the repo's existing reduced-motion blocks precede the picker styles; placing it
after the base rule is what makes `animation: none` win. The change is scoped by the existing
`.editor__picker-menu` class, so the Song picker is covered without a second rule; the date
calendar is not that class.

## Exit gate (SDD-14)

| Check | Evidence |
| --- | --- |
| Requirement coverage | FR-001…FR-006, SC-001…SC-004 and every US scenario in the traceability table |
| Entity coverage | `data-model.md` states no entity changes |
| Interface coverage | `contracts/none.md` states none explicitly |
| Decision provenance | `research.md` D001–D009, each Decision/Rationale/Alternatives/Provenance |
| Constitution conformance | No constitution exists; repo bars checked before and after Phase 1 |
| Zero unknowns | `research.md` ends with zero unknowns |
| Verification declared | Every row names `test` (with its file/function) or `inspection` (what to look for); quickstart commands run, no not-yet-runnable claims |

Plan exit passed at Gate 1; rev. 2 passes the same exit gate with the half rule, and the full-strength d1d07caa is superseded. The worktree carries the preview implementation (committed in rev. 2, not pushed; the live preview requires it); `tasks.md` is created in the Tasks stage, not here (SDD-14). Tasks follows as
its own stage before Analyze and Gate 2.