# Tasks: Dock item click keeps hidden words

**Spec**: `specs/275-dock-item-click-keeps-hidden/spec.md`
**Plan**: `specs/275-dock-item-click-keeps-hidden/plan.md`
**Verification split**: 12 test · 2 inspection · 0 manual

## Phase 1 — Setup

- [X] T001 [P] Inspect the ignore files; no new entry is needed for `specs/275-dock-item-click-keeps-hidden/preview/`.

## Phase 2 — Foundational

- [X] T002 Inspect the existing item-click suites (`tests/e2e/test_obs_dock.py` jump scenario, `test_obs_dock_follow.py` item-click and Next-band scenarios) and confirm they are the unchanged regression baseline; the new module reuses their fixture shape (a service with several text entries, projected through `gkpsDisplay.show`).

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: with the words hidden, clicking a screen row (or the Next band) moves the live screen and keeps them hidden.
**Independent test**: project a service, press the eye, expand another entry, click a screen row; read the stored state, the eye and a projector page in the same browser.

- [X] T003 [US1] Write failing `test_hidden_words_stay_hidden_on_screen_row_click` and `test_shown_words_stay_shown_on_screen_row_click` in `tests/e2e/test_dock_item_click_keeps_hidden.py` for FR-001, FR-004, SC-001, SC-002, US1/AC1, US1/AC2. Run them; the hidden one must fail on the stored `on` and the projector's `data-showing`.
- [X] T004 [US1] Add the optional `shown` argument to `show`/`screen` in `static/web/display.js`, carry `on` on the `show` broadcast, and honour `message.on` in its channel handler, so T003 passes.
- [X] T005 [US1] In `static/web/obs-dock.js`, pass the keep-flag from the screen-row click branch through `projectScreen` (idle still shows), so T003 passes end to end.
- [X] T006 [US1] In `static/web/projector.js`, set `showing` from `message.on !== false` in both `show` branches, so the projector assertion in T003 passes.
- [X] T007 [US1] Write failing `test_hidden_words_stay_hidden_on_next_band_click` for FR-002 and US1/AC3; pass the keep-flag from the band branch so it passes.
- [X] T008 [US1] Write failing `test_hidden_words_stay_hidden_when_item_switches_service` for US1/AC4; confirm the same code path passes it (browsed service clicked while another service is on air hidden).

## Phase 4 — US2 (P2)

**Goal**: starting a display from idle still shows the words.
**Independent test**: with no display state, expand an entry and click a screen row; the service goes on air shown.

- [X] T009 [US2] Write `test_idle_item_click_still_shows_words` for FR-003, SC-002 and US2/AC1; it passes on today's code and must still pass after T004–T008 (the idle rule guards it).
- [X] T010 [US2] Inspect the `blankBtn` handler and the omitted-argument default for US2/AC2 and FR-005; no edit.

## Phase 5 — Edge and Polish

- [X] T011 [P] Run the unchanged sibling suites: `tests.e2e.test_obs_dock`, `test_obs_dock_follow`, `test_dock_open_reset`, `test_dock_goto`, `test_display_session` (SC-003, FR-005).
- [X] T012 [P] Inspect `git diff --name-only`: only `display.js`, `obs-dock.js`, `projector.js`, the new test module, the spec pack, card and board row change.

## Phase 6 — Delivery (each step waits for its own owner word)

- [X] T013 Converge against the traceability table and Fold the `dock/R14`, `dock/R15` and `display-state/R2` modifications; write `converge.md` and `fold.md`; make the first commit only when green.
- [X] T014 Pre-merge delivery commit: re-read `origin/develop:VERSION`, stamp the next patch (retake if taken), add the `CHANGELOG.md` line, set the card's `bump: patch`, close `ITEM-300` and move its board row.
- [X] T015 On the `push` word: open the PR as a draft, write the card's `pr:` and move it to `In review` in its own commit.
- [ ] T016 On the `merge` word: update the PR body to the card's `Done` state and squash-merge with the explicit body.

## Phase 7 — Convergence

Pass 1 on 2026-12-11 converged with no gaps in slice scope; see `converge.md`. Folded the same day; see `fold.md`.
