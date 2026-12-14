# Tasks: Note entry text limit, note modal preview removal, untruncated reading stage

**Spec**: `specs/292-note-entry-limit-preview/spec.md`
**Plan**: `specs/292-note-entry-limit-preview/plan.md`
**Verification split**: 18 unit · 2 E2E · 1 live probe · 1 inspection

## Phase 1 — Setup

- [x] T001 [P] Verify the worktree, branch `feat/292-note-entry-limit-preview`, the
      main checkout's venv, the 8771 dev server and the `gkps292_dev` fixture; add
      `specs/292-note-entry-limit-preview/tests_env.py` (reads the dev server's
      `DATABASE_URL`, changes only the DB path, never echoes it) —
      `specs/292-note-entry-limit-preview/quickstart.md`
- [x] T002 [P] Record the focused baseline on the untouched base: 13 unit /
      8 E2E before the new cases, and the known-red modules (`test_entry_preview`,
      three unit tests) with the source stashed. Paths: `multimedia/web/tests.py`,
      `tests/e2e/test_operator_note.py`

## Phase 2 — Foundational

- [x] T003 [P] Write failing tests: the 64 cap pair (64 accepted / 65 refused with
      the field message and no row), the form maxlength, the four-paragraph and
      64-character stage items (full/no Preview; Edit/Delete), the new/edit modal
      Preview count 0 and Save/Cancel, and the probe's stage/text/modal checks.
      Red with the source stashed: the stage unit, the 65-refuse unit, the stage
      E2E and the modal E2E fail (tail missing / Preview count 1); the 64-stage
      unit is a regression guard and stays green. Paths: `multimedia/web/tests.py`,
      `tests/e2e/test_operator_note.py`, `preview/probe.py`

## Phase 3 — Implementation

- [x] T004 [P] Implement `NoteEntryForm.text` with `max_length=64`; mirror it in
      the note input with `maxlength="{{ form.text.field.max_length }}"`; gate the
      shared Preview control/status on `kind != 'note'`; give the note branch
      `clipped: False` and `preview: None` with no `_clamped_paragraphs` call.
      Paths: `multimedia/web/reading/entries.py`,
      `multimedia/web/templates/reading/_entry_form.html`,
      `multimedia/web/reading/views.py`
- [x] T005 [P] Run the focused lanes and the live probe: 18 unit OK, 10 E2E OK,
      probe `failures: []` (stage pk6 full/no Preview, text pk4 Preview/clamped,
      new/edit modals maxlength 64 / 0 Preview / Save-Cancel / 64 cap / pk5 value
      loaded); `manage.py check` clean; `makemigrations --check --dry-run` no
      changes. No source fixes needed.

## Phase 4 — Converge

- [x] T006 [P] Assess the code against the plan's traceability table (18 rows):
      every FR/SC/story row has a test, E2E or probe; the note-only scope holds;
      the known-reds are unchanged; the analysis records 0 CRITICAL / 0 HIGH and
      the LOW/INFO findings. Paths: this pack's `analysis.md`, `spec.md`,
      `checklists/requirements.md`

## Phase 5 — Polish

- [x] T007 [P] Run the live probe on the 8771 four-entry fixture (pk4 long text,
      pk5 long single-paragraph note, pk6 four-paragraph note, pk7 short text);
      update `preview/README.md`/spec with the pk5/pk6 cases and the probe output;
      the probe passes with `text_entry` and `edit_note_modal.value_matches`.
      Paths: `preview/README.md`, `preview/probe.py`, `spec.md`

## Phase 6 — Fold

- [x] T008 Fold prep (executed at Fold): `docs/spec/reading.md` R84
      update, `backlog/items/ITEM-313-...` status `Done` with `pr: 742`,
      `closed_at`/`closed_reason: merged into develop via #742`, board Done row,
      `VERSION` `1.45.4` + `CHANGELOG.md` line; commits 33ed535c (code/spec/docs),
      0086078d (In review), d8820bc9 (Done/VERSION/changelog) and the T008 record
      here; PR #742 draft, awaiting the second push word. No branch deletion, no
      worktree removal, no prune. Paths: `docs/spec/reading.md`, `backlog/`,
      `VERSION`, `CHANGELOG.md`