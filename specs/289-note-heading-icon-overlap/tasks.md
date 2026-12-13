# Tasks: Note heading icon overlap

**Spec**: `specs/289-note-heading-icon-overlap/spec.md`
**Plan**: `specs/289-note-heading-icon-overlap/plan.md`
**Verification split**: 4 test · 5 inspection · 0 manual

## Phase 1 — Setup

- [x] T001 Verify the slice worktree/branch and collect static for the unit lane — `../multimedia-gkps-klender-289`, `specs/289-note-heading-icon-overlap/quickstart.md`

## Phase 2 — Foundational

- [x] T002 [P] Failing pins (written in the candidate tree): modifier class on the rendered note item, stylesheet column rules, updated untitled-shape rendering pin — `multimedia/web/tests.py` (`OperatorNoteEntryTests`)

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: The note reads as untitled body text with its icon clear on the stage, Generate row included.
**Independent test**: preview panels 1–2 against the implemented surfaces; pins green.

- [x] T003 [US1] Revise the builder note branch to the untitled-text shape (title empty, clamped paras + clipped, toc from body lines, titled False) — `multimedia/web/reading/views.py`
- [x] T004 [US1] Add `tatib__item--note` to the stage section and move the icon include out of the heading block; add the class to the Generate fixed-row section — `multimedia/web/templates/reading/tatib.html`, `multimedia/web/templates/reading/_generate_modal.html`
- [x] T005 [US1] Add `.tatib__item--note` to the 64px/60px padding rules — `static/styles/design/components.css`
- [x] T006 [US1] Add the fixed-row 64px column for `--note` — `static/styles/design/generate.css`

## Phase 4 — Polish

- [x] T007 Run the targeted lane from `quickstart.md` (pins + neighbouring stage suites); record known-reds unchanged
- [ ] T008 Fold preparation (executed at Fold): `reading/R84` modified wording, card/board moves, patch bump + changelog in the pre-merge delivery commit — `docs/spec/reading.md`, `backlog/`, `VERSION`, `CHANGELOG.md`

## Phase 5 — Convergence

<!-- written by Converge only; absent until it runs -->
