# Implementation Plan: Discard Use template progress from the leave confirmation

**Spec**: `specs/274-discard-use-template-progress/spec.md`
**Branch**: `feat/274-discard-use-template-progress`
**Bump**: `patch`
**Preview**: `specs/274-discard-use-template-progress/preview/index.html` (static preview of the
existing leave screen with the change)
**Gate 1**: Accepted, 2026-12-11

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 server-rendered templates; ES5-style vanilla JS |
| Primary dependencies | None new — the existing `clearSaved()` seam in `static/web/generate.js`, Playwright (Python) for E2E |
| Storage | Browser `localStorage` record `gkps:generate:<templateId>` (spec 255), removed via `clearSaved()` |
| Testing | Playwright E2E through Django `LiveServerTestCase` (`tests/e2e/`), classicist TDD per the repo's tdd block |
| Target platform | The reading pages that include `_generate_modal.html` (template pages) |
| Project type | Existing Django app; one template card + one JS click branch |
| Performance goals | None beyond the existing modal behaviours |
| Constraints | No server write, no new endpoint, no new colour (spec 266 danger tokens), Enter contract unchanged (Clarify) |
| Scale / scope | One button in one card; `generate.js` and its two E2E modules |

**Bump rationale**: `patch` — a small user-visible addition inside the existing Use template
flow, no new capability area, matching spec 255's patch declaration for the same surface.
Applied in the pre-merge delivery commit (C-SDD-VER), with one `### Added` line in
`## [Unreleased]`.

## Constitution Check

No `CONSTITUTION.md` exists (`ls` confirms); SDD-01 says it is never auto-created. The check
passes by absence. The repo bars that matter here — no new dependency, no template write, no
new endpoint, danger colour from tokens with AA contrast — are held by research D002/D006.

Re-checked after Phase 1: still passes. Phase 1 adds no dependency, endpoint or stored shape;
the only new state is the absence of a record that already had a removal seam.

## Phase 0 — Research

See `research.md` (D001–D007: reuse `clearSaved()`, filled danger face, DOM order, Enter
unchanged, copy sentence, no interface, verification incl. the unnamed abandoned-attempt
failure). **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the unchanged spec 255 record plus Discard's `live → absent` transition and
  the derived draft mark.
- `contracts/` — `none.md`: no external interface, stated explicitly (SDD-12).
- `quickstart.md` — preview path and the two E2E commands; the new tests are marked
  not-yet-runnable until Implement's red step.

## Traceability

New tests are named here so Implement writes them red first (TDD-01):
`test_discard_clears_the_saved_progress_and_closes` and
`test_discard_leaves_another_templates_progress_untouched`, both in
`tests/e2e/test_use_template_progress.py`.

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 — confirmation offers Discard left of Stay | `_generate_modal.html` `[data-generate-leave]` | `test` — `test_discard_clears_the_saved_progress_and_closes` (visibility, order, box left of Stay) | |
| US1/AC2 — Discard clears record, closes, reopens empty, mark gone | `generate.js` (discard branch → `clearSaved()`, `paintMark`) | `test` — same | record `None`, modal hidden, 0 settled on reopen |
| US1/AC3 — another template's record untouched | `generate.js` (`storageKey`) | `test` — `test_discard_leaves_another_templates_progress_untouched` | |
| US1/AC4 — template byte-identical after discard | no write path (D006) | `inspection` — the slice diff touches only the card markup and a localStorage removal; no request fires on Discard | |
| US2/AC1 — Stay unchanged | `generate.js` (`data-leave-stay`) | `test` — existing `test_stay_keeps_the_modal_and_the_settled_rows` | |
| US2/AC2 — Leave unchanged | `generate.js` (`data-leave-accept`) | `test` — existing `test_leave_closes_and_the_progress_survives` | |
| US2/AC3 — clean modal closes silently | `generate.js` (`attemptClose`/`dirty`) | `test` — existing `test_a_clean_modal_closes_without_a_confirm` | |
| FR-001 — Discard offered whenever the confirmation appears | `_generate_modal.html` | `test` — the new Discard test via Cancel; backdrop/Escape routes covered by existing `test_cancel_backdrop_and_escape_each_show_the_leave_confirm` | |
| FR-002 — danger face, left of cancel, Leave last | `_generate_modal.html`, `generate.css` P2 tokens | `test` — new Discard test asserts filled `--danger` background and box order | |
| FR-003 — whole record cleared, mark lost | `generate.js` discard branch | `test` — new Discard tests | |
| FR-004 — Stay/Leave behaviour kept; copy gains the sentence | `_generate_modal.html` copy | `test` — new Discard test asserts "Discard clears the saved progress"; existing seven-day tests stay green | |
| FR-005 — only this template affected, template unchanged | `generate.js`, no write path | `test` (isolation) + `inspection` (no write path, as US1/AC4) | counted under US1/AC3–AC4 rows |
| FR-006 — clean close silent | `generate.js` | `test` — existing clean-close test | |
| SC-001 — record gone, reopen empty | E2E | `test` — new Discard test | |
| SC-002 — danger face, left of cancel | E2E computed style + geometry | `test` — new Discard test | |
| SC-003 — 253/255 suites green, baseline named if not | both progress modules | `test` — both modules run at Converge | per D007 |
| SC-004 — template untouched | no write path | `inspection` — as US1/AC4 | |

**Verification split**: 14 test · 3 inspection · 0 manual (rows above; FR-005's inspection is
the same check as US1/AC4 and SC-004, counted once per row it evidences).

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — none — | | |

## Project Structure

### Documentation

```
specs/274-discard-use-template-progress/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/none.md  checklists/requirements.md  preview/index.html
```

### Source

```
multimedia/web/templates/reading/_generate_modal.html   one button + one sentence
static/web/generate.js                                  one click branch in bindModal()
tests/e2e/test_use_template_progress.py                 two new tests
docs/spec/reading.md                                    R67 modified at Fold
CHANGELOG.md                                            one Unreleased line at delivery
backlog/                                                ITEM-293 card + board row (this slice)
```

### Structure Decision

The card lives inside the Generate `<dialog>` like today's leave layer, so the existing
delegated click handler in `bindModal()` gains one branch beside `data-leave-stay` /
`data-leave-accept`. No new module, listener scope or CSS file: the danger face already exists
in `generate.css` (spec 266 P2) and is loaded with the Generate styles.

## Exit gate (SDD-14)

| Check | Evidence |
| --- | --- |
| Requirement coverage | FR-001…FR-006, SC-001…SC-004 and every US scenario in the traceability table |
| Entity coverage | Record + derived mark in `data-model.md` |
| Interface coverage | `contracts/none.md` states none explicitly |
| Decision provenance | `research.md` D001–D007, each Decision/Rationale/Alternatives/Provenance |
| Constitution conformance | No constitution exists; repo bars checked before and after Phase 1 |
| Zero unknowns | `research.md` ends with zero unknowns |
| Verification declared | Every row names `test` (with its file/function) or `inspection` (what to look for); quickstart commands run, new tests marked not-yet-runnable with the reason |

Plan exit passes. No code is written and `tasks.md` is not created in this stage (SDD-14);
Tasks follows as its own stage before Analyze and Gate 2.
