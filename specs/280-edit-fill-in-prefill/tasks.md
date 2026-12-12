# Tasks: Editing a settled fill-in reopens its form filled

**Spec**: `specs/280-edit-fill-in-prefill/spec.md`
**Plan**: `specs/280-edit-fill-in-prefill/plan.md`
**Verification split**: 14 test · 3 inspection · 0 manual

Run order actually used is stated in the closing report per SDD-16 (`[P]` = order-independent).

## Phase 1 — Setup

- [x] T001 Confirm the lane from `quickstart.md` runs on the base (`32bd7909`): the generate-contract tests pass and the live preview seed serves the template page.

## Phase 2 — Foundational

- [x] T002 [US1] Write the failing server tests first in `multimedia/web/test_tatib_templates.py` (`SlotEndpointTests`): bound text (words, mode, `Edit text` heading), song (label, checked verses), scripture (selected book, verse initials), media (hidden fields, strip) and the cross-template guard; run and watch them fail on blank forms.
- [x] T003 [US1] Make them pass in `multimedia/web/reading/views.py` (`_settled_slot_form`: `initial__*` binding guarded to the slot's own fill-in, `Edit <kind>` heading for bound slot forms) and the media strip in `multimedia/web/templates/reading/_entry_form.html`.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: text, song and passage fill-ins reopen filled in the browser.
**Independent test**: `tests/e2e/test_generate_fill_in_edit_prefill.py` text, song and scripture tests.

- [x] T004 [P] [US1] Write the failing e2e tests in `tests/e2e/test_generate_fill_in_edit_prefill.py`: settle-then-Edit for text (words, Single-screen, revise), preseeded song (label, ticked verses, unchanged re-save), preseeded passage (`Matius` 5:13–14).
- [x] T005 [US1] Wire the client in `static/web/generate.js` (pass settled data), `static/web/entries.js` (`openSlotForm` initial POST, slot mark before wiring, edit mode, loading title) and `static/web/editors.js` (loader POST body support).

## Phase 4 — US2 (P2)

**Goal**: a settled media fill-in reopens with its file preselected; unchanged re-save sends no upload/register.
**Independent test**: the e2e media test (companion mocked at the loopback boundary).

- [x] T006 [P] [US2] Write the failing e2e media test (preseeded settled file; assert strip, selected library row, enabled Save, unchanged re-save).
- [x] T007 [US2] Implement in `static/web/media-entry.js`: seed the library selection from the slot form's hidden fields (replaced by the companion record when it answers) and bypass upload/register for the unchanged seeded item only.

## Phase 5 — US3 (P2)

**Goal**: blank where it was blank, untouched where it was untouched — first Set blank, restored drafts filled, cancelling a filled Edit changes nothing.
**Independent test**: the e2e first-Set and preseed assertions, the server guard test, and the filled-form cancel assertion.

- [x] T008 [P] [US3] Write the remaining failing assertions: first-Set blank (in the text e2e), restored-draft fills (the preseeded e2e tests), filled-form cancel leaving the settled record unchanged (in the text e2e); the cross-template guard is already T002's.
- [x] T009 [US3] Verify the no-initial-data path is byte-identical behaviour (plain GET, blank form) and the guard from T003 holds; fix only what those assertions expose.

## Phase 6 — Polish

- [x] T010 Run the neighbours from `quickstart.md` (generate contract, progress, template e2e neighbours) and the base comparison (new tests red on `32bd7909`, green here); record the evidence for Converge.
- [x] T011 Re-run the live preview click-through (settle → Edit per kind) and confirm every `quickstart.md` command runs as written.
