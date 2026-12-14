# Research: Note entry text limit, note modal preview removal, untruncated reading stage

**Spec**: `specs/292-note-entry-limit-preview/spec.md`
**Date**: 2026-12-14

## Findings

F1 — There is no 64-character cap anywhere in the note path. `NoteEntryForm.text`
is a plain `forms.CharField` with a `TextInput` and no `max_length`; the template's
note input is a bare `<input type="text" name="text">` with no `maxlength`; the
model field is the existing unbounded `TextField`. The only rules are the
whitespace refusal and the strip in `clean_text`.

F2 — The reading-stage clamp is `_clamped_paragraphs` (three paragraphs, not three
lines) in `multimedia/web/reading/views.py`; a single-paragraph note is never
clipped, a four-paragraph note is. The note branch builds the item with a preview
when the clamp fires, which is why the old note row can carry Preview.

F3 — The note's new/edit modal shares the action row with Text/Passage/Song/Media.
The shared row renders the Preview control for every kind; the note modal therefore
has one even though R83 names only Text, Passage, Song and Media. The note row's
Preview comes from the same `preview` value the note branch builds.

F4 — A single-paragraph note is a poor discriminating fixture: it is not clamped on
base. The discriminating case is a note with more than three paragraphs (old data)
and a 64-character single-paragraph note (the limit edge). The E2E fixture's
single-paragraph note passed the stage assertion on base; the four-paragraph fixture
fails on base with the tail missing and a Preview button.

F5 — The focused note modules have their own baseline: 18 unit tests (13 existing +
5 new) and 10 E2E tests (8 existing + 2 new). The separate `test_entry_preview`
module and three unit tests are red on develop for known hover/geometry and UI
contract reasons, identical with this slice's source stashed; they are not note
changes. The live probe is the real-code check at 127.0.0.1:8771.

## Decisions

D001 — Put the 64-character cap in `NoteEntryForm.text` as
`CharField(max_length=64)` and mirror it in the template with
`maxlength="{{ form.text.field.max_length }}"`. The form is the editor's single
source of truth; the template cannot drift from the server cap. The model column
stays unbounded so old notes remain readable (D004).

D002 — Remove Preview from the note's new/edit modal with a note-conditional action
row (`{% if kind != 'note' %}` around the Preview control and its status line).
Remove it from the note row by having the note branch build no `preview`; the
existing `_entry_acts.html` guard then hides the button without a second special
case. The preview endpoint stays for non-UI callers (D006).

D003 — Exempt notes from the reading-stage clamp in the note branch: `clipped:
False`, no `preview`, no `…`. Other kinds keep `_clamped_paragraphs` and their
Preview. The exemption is note-only, not a blanket "never clamp".

D004 — The 64 limit applies to notes entered or edited through the form. A note
stored longer than 64 (before the slice, or through a path that bypasses the form)
still renders whole on the stage; the form limit is not a database constraint.

D005 — Bump is `patch`: a fix to existing behaviour, not a new capability.
`VERSION` and the changelog line land in the pre-merge delivery commit (C-SDD-VER);
no migration is needed.

D006 — The note preview endpoint remains for non-UI callers. No UI path reaches it
for a note after this slice: the modal and the row both stop offering it. Removing
the endpoint is out of scope and would break existing API clients.

D007 — Verify with the focused note modules (18 unit, 10 E2E) plus the live probe
on the four-entry fixture, and keep the known-red modules unchanged. The
six-four-character stage case is a regression guard; the four-paragraph stage case
is the discriminating red-first test.

**Unknowns remaining: 0.**