# Tasks: Operator note entry

**Spec**: `specs/287-operator-note-entry/spec.md`
**Plan**: `specs/287-operator-note-entry/plan.md`
**Verification split**: 25 test · 1 inspection · 1 manual

## Phase 1 — Setup

- [x] T001 Verify the slice worktree, branch `feat/287-operator-note-entry` and the main checkout's venv; run the quickstart setup (dev-mode migrate) — `../multimedia-gkps-klender-287`, `specs/287-operator-note-entry/quickstart.md`
- [x] T002 Record the targeted unit lane green/red on the untouched base (known-red board items noted, not fixed) — commands in `quickstart.md`

## Phase 2 — Foundational

- [x] T003 [P] Write failing tests: note kind value, blank-text refusal, `resolve()` empty — `multimedia/tatib/tests.py` (`NoteEntryModelTests`)
- [x] T004 Add `NOTE = 7`, the clean() text rule for TEXT+NOTE and the resolve branch; generate migration 0016 (choices only) — `multimedia/tatib/models.py`, `multimedia/tatib/migrations/0016_*.py`
- [x] T005 [P] Write failing test: the note payload is one blank screen with the text as label/title/content, first/last/consecutive positions — `multimedia/web/tests.py` (`OperatorNoteEntryTests`)
- [x] T006 Add the NOTE branch to `_projector_data` (one blank screen, type `note`, untitled) — `multimedia/web/reading/views.py`

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: Notes can be prepared in the editor like other entries and carried by generation.
**Independent test**: song → note → song built in the editor (add/edit/reorder/delete), blank refused, template generation carries the note.

- [x] T007 [US1] Write failing tests: blank note refused (form + server), add/edit/reorder/delete lifecycle, stage/toc rendering with mark — `multimedia/web/tests.py`
- [x] T008 [US1] Implement `NoteEntryForm` + KINDS/FORMS/TITLES, the `_entry_form.html` note branch, `+ Note` buttons at the three `tatib.html` sites, the stage-builder note case, `_toc_mark.html`/`_entry_kind_icon.html` glyphs, and the 300px empty-actions row — `multimedia/web/reading/entries.py`, `multimedia/web/reading/views.py`, templates, `static/styles/design/components.css`
- [x] T009 [US1] Write failing tests: note preview endpoint (filled 200, blank 400), save-guard enable/disable in the form — `multimedia/web/reading/test_entry_preview.py`
- [x] T010 [US1] Implement the `entry_preview` note branch, the note `previewPayload` and save-guard wiring — `multimedia/web/reading/views.py`, `static/web/entries.js`
- [x] T011 [US1] Write the failing generation test (template note carried at relative position) — `multimedia/web/tests.py` / template suites; expected no code change (D004), fix `_copy_entry` callers only if the test exposes a gap
- [x] T012 [US1] Write failing search tests: page search matches a distinctive note phrase — `multimedia/web/tests.py`
- [x] T013 [US1] Widen `_page_tatib_rows`/`_page_tatib_hits` to NOTE; Go To untouched — `multimedia/web/reading/search.py`

## Phase 4 — US2 (P1)

**Goal**: Stepping onto a note is a real step: live in the dock, blank stage and overlay, text in the projector cue.
**Independent test**: the three-surface E2E step sequence in `tests/e2e/test_operator_note.py`.

- [x] T014 [US2] Write failing E2E: step onto the note (dock live + Rest row, projector blank + cue label, overlay empty), next step, first/last and consecutive notes, hidden-words item click; overlay-empty pins — `tests/e2e/test_operator_note.py`
- [x] T015 [US2] Extend `renderCue`'s untitled-text running-label branches to `note` (live prefix and next segment) — `static/web/projector.js`
- [x] T016 [US2] Add the folded-page glyph to `ENTRY_KIND_MARKS` — `static/web/obs-dock.js`

## Phase 5 — US3 (P2)

**Goal**: The note is visible coming, in the dock Next band and the projector cue's next segment; the header toggles, the item jumps.
**Independent test**: with the previous entry live, both next surfaces name the note before any step.

- [x] T017 [US3] Write failing E2E: Next band and cue-next name the note; header click projects nothing; screen-row click jumps live — `tests/e2e/test_operator_note.py`
- [x] T018 [US3] Close any label-plumbing gap the test exposes (expected: none beyond T015 — `bandText`/`entryLabel` are generic); fix in `static/web/obs-dock.js` / `static/web/projector.js` only if red

## Phase 6 — Polish

- [x] T019 Add the **Note entry** term to the glossary's Service item row — `docs/GLOSSARY.md`
- [x] T020 Run the targeted unit lane and the existing dock/projector/overlay/template suites named in `quickstart.md`; record known-reds unchanged — commands in `quickstart.md`
- [x] T021 Manual reduced-motion check (SC-003): OS reduced motion on, step onto a long note in the projector window, cue still only — `specs/287-operator-note-entry/quickstart.md`
- [ ] T022 Fold preparation (executed at Fold): capability deltas for reading/dock/projector/overlay, card + board moves, `minor` bump and changelog line in the pre-merge delivery commit — `docs/spec/`, `backlog/`, `VERSION`, `CHANGELOG.md`

## Phase 7 — Convergence

<!-- written by Converge only; absent until it runs -->
