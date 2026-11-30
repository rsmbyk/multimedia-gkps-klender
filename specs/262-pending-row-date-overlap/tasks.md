# Tasks: Hide pending sidebar controls, keep the row content

**Spec**: `specs/262-pending-row-date-overlap/spec.md`
**Plan**: `specs/262-pending-row-date-overlap/plan.md`
**Verification split**: 5 test · 3 inspection · 0 manual

## Phase 1 — Setup

- [x] T001 Read the process rules, the accepted spec and the base pending block; confirm the claimed
  spec number 262, card ITEM-284 and the next patch number — no file change.

## Phase 2 — Foundational

- [x] T002 Create `tests/e2e/test_pending_sidebar_controls.py` with the in-page held-fetch helper and
  the three row locators (service, songbook, song), no assertions yet.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: a locked sidebar row shows its own content and no edit/delete controls, in every sidebar.
**Independent test**: hold a service fetch, move the pointer off the row, read the computed styles.

- [x] T003 [P] [US1] Red: assert pending service row's `.row-edit`/`.row-delete` are `opacity: 0` with
  `pointer-events: none` (AC1/AC2, FR-001, SC-001) — fails on the base `.45` rule.
- [x] T004 [US1] Change the declaration in the `li.gkps-pending-row` block of
  `static/styles/design/components.css` from `opacity: .45 !important` to `opacity: 0 !important`
  with the spec 262 comment (FR-001); the preview worktree already carries this value.
- [x] T005 [P] [US1] Red/green: assert `.book__today`, `.book__s` and `.book__n` keep their rest
  `display` while pending (AC4, FR-002, SC-002).
- [x] T006 [P] [US1] Red/green: assert controls follow hover/focus again after settlement with the
  row dim cleared (AC6, FR-003, SC-003).
- [x] T007 [P] [US1] Red/green: assert pointer enter and leave during the fetch do not change the
  controls (AC3).
- [x] T008 [P] [US1] Red/green: assert a non-hymn songbook row and a second-level song row hide
  their controls while their name/number/title stay painted (AC5).
- [x] T009 [US1] Inspection: the template's `aria-label` expression is untouched and the probe
  reports the same label at rest and pending (FR-004).
- [x] T010 [US1] Inspection: `unlockItem` and the supersede path in `reading.js` are untouched, so a
  cancelled fetch still unlocks at once (edge case).
- [x] T011 [US1] Inspection: `editor_enabled` guards are untouched, so hymn rows and read-only
  sessions have no controls to hide (edge case).

## Phase 4 — Polish

- [x] T012 Place the held-fetch verification script at `specs/262-pending-row-date-overlap/preview/probe.py`
  and keep `preview-after.png` as the frozen gate-1 screenshot; no source change.
- [x] T013 Run only `tests.e2e.test_pending_sidebar_controls` with `DBNAME=gkps262`; leave the full
  browser suite for the push step.

## Phase 5 — Delivery

- [x] T014 Re-read `VERSION` and `origin/develop`; stamp the declared `patch`, add the changelog line,
  and recheck that no sibling slice took the number.
- [ ] T015 Move ITEM-284 to `In review`, then to `Done` before the merge, with `closed_reason` citing
  the PR; board row and card frontmatter stay in step.
- [x] T016 At Converged, Fold the modified `reading/R41` block into `docs/spec/reading.md` with the
  full replacement text and the slice ID in the header.
