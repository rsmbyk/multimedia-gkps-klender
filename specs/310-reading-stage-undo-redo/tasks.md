# Tasks: Undo and redo on the open service and song reading stage

**Spec**: `specs/310-reading-stage-undo-redo/spec.md` · **Plan**: `plan.md`
(implementation order is sequential in one thread; `[P]` = order-independent)

## Setup

- [X] T001 Verify the lane before touching code: dev server boots from the worktree, `playwright install chromium` present, regression lane (`tests.test_freshness_js`, `multimedia.web.reading.test_verses`) green on the untouched branch — record the baseline in the run log.
- [X] T002 [P] Confirm ignore hygiene for the worktree (`.venv`, coverage, `*.pyc` not staged) — no new ignore entries expected.

## Foundational

- [X] T003 Write the failing JS unit tests (`tests/test_history_js.py`, Node-VM harness): stack append/pointer, redo truncation on new record, rejected/failed saves record nothing (FR-002), cluster render states (hidden/undo-only/both/redo-only), identity-keyed clearing on `shell:page` (same-identity refresh keeps, different identity clears), morph-hide sequencing incl. rapid toggles.
- [X] T004 Make T003 pass: `static/web/history.js` stack + derived cluster render + identity clearing; cluster markup in `reading/base.html` inside `.read__head`; `.reading-history` pill/morph/pressed rules in `components.css` beside the freshness badge (spec UI/UX numbers, reduced-motion off). No replay, no save-site recording yet.

## US1 — Undo/redo an edit on the open service (P1)

- [X] T005 Write the failing E2E service scenarios (`tests/e2e/test_reading_history.py`): text/passage/song/note entry create, edit and delete each undo to the exact prior stage+server snapshot and redo forward; new edit after undo kills redo (US1/AC1–AC4); a forced-409 undo (second-tab edit) keeps stage and pointer and reports failure (FR-008).
- [X] T006 Make T005 pass: capture-at-load + submitted-`FormData` recording in `editors.js` `submit()` (guard fields stripped), delete capture in `entries.js` (edit-form fetch + seam marker), `history.js` replay for form create/edit/delete with fresh-guard injection and in-place stage refresh (research D1/D2).
- [X] T007 Write the failing E2E reorder + old-item scenarios: contents drag and keyboard reorder undo/redo; legacy row edit/delete undo/redo.
- [X] T008 Make T007 pass: `reorder.js` settled→sentOrder recording and reorder replay; old-item save/delete capture and replay through the same form mechanism.
- [X] T009 Write the failing E2E media-entry scenario: create-by-upload and library-pick entries delete → undo recreates at the seam; undo-create → redo recreates (library file untouched by either).
- [X] T010 Make T009 pass: verify capture sees the post-register/import hidden fields at the `editors.js` seam (research D2); fix the media replay path only where the test proves it broken.
- [X] T011 Write the failing E2E screen-breaks scenario: change breaks/mode in the entry Preview, undo restores arrangement, redo reapplies; intervening text edit makes undo refuse cleanly (FR-008).
- [X] T012 Make T011 pass: `preview.js` `saveBreaks` recording; `history.js` screen-breaks replay reading fresh signatures from the stage preview fragment (research D2/R2). If the fragment cannot supply them, stop and re-enter Plan — do not weaken the guard.
- [X] T013 Write the failing E2E choice-group scenario: delete a choice with options → undo restores choice and options in order; redo deletes the recreated group.
- [X] T014 Make T013 pass: choice-group capture (member fields in order) and group replay with parent-marker remapping (research D4).
- [X] T015 Write the failing E2E sidebar scenarios: rename the open service from the sidebar → undo/redo on the stage; rename a *different* record → nothing recorded on the open page (D5).
- [X] T016 Make T015 pass: `record`-kind capture in `editors.js` with the identity match in `history.js` (created-that-navigates records nothing).

## US2 — Undo/redo an edit on the open song (P1)

- [X] T017 Write the failing E2E verse scenarios: add/edit/delete/reorder a verse each undo/redo; assert no full-page reload on verse save (US2/AC1–AC2; retires risk R1).
- [X] T018 Make T017 pass: `songs_verse.js` capture (initial lyric at modal open, full order at delete), success paths reload → `editor:saved` in-place refresh (research D3, fallback `gkpsNavigate` refresh if the handler doesn't repaint — decide from T017's failure, on record), verse replay incl. delete-undo create+reorder splice and id remapping.
- [X] T019 Write the failing E2E hymn-lyric scenario (owner session): hymn verse lyric edit undo/redo; add/delete/reorder stay refused as today.
- [X] T020 Make T019 pass: confirm the same verse capture/replay covers the hymn path (`can_edit_hymn_lyrics`); change only what the test proves broken.

## US3 — At rest invisible, under the freshness badge hidden (P2)

- [X] T021 Write the failing E2E visibility scenarios: at rest no layout/no Tab stop; with history the cluster's two buttons are the stage-order Tab stops; forced stale badge (spec 258 harness) hides a populated cluster and badge-clear restores it (US3/AC1–AC3, SC-002/SC-004).
- [X] T022 Make T021 pass: `#freshnessBadge` `MutationObserver` in `history.js` — fast morph-out (120ms) while shown, re-morph-in on clear with pointer intact (research D7); stale lock untouched.
- [X] T023 Write the page-lifetime scenarios: service→song, song→Bible, service→search, full reload, and Bible-never-paints (FR-001/FR-009, SC-003) — part failing against T004's identity clearing if gaps remain.
- [X] T024 Make T023 pass: close any identity-clearing gaps (incl. list-only swaps preserving the stack, spec 302).
- [X] T025 [P] Write the FR-010 assertion: Ctrl/⌘+Z inside a stage textarea/dialog keeps native behaviour (no handler bound) — green by absence; assert it stays green.

## Polish

- [X] T026 Run the full verification lanes: `tests.test_history_js`, `tests.e2e.test_reading_history`, regression lanes from T001, `manage.py check`, `makemigrations --check --dry-run`. All green, nothing skipped silently.
- [X] T027 Execute the plan's one inspection row on the live page (dark mode hold-press accent #7C9CF0, morph feel at 220/180ms, phone width) and record the outcome for Converge — geometry is already E2E-asserted; this row judges feel only.
