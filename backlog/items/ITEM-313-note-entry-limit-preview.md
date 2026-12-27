---
id: ITEM-313
status: done
title: 'Note entry text limit, note modal preview removal, untruncated reading stage'
type: fix
priority: P2
effort: S
created: 2026-12-14
updated: 2026-12-14
spec: specs/292-note-entry-limit-preview
branch: feat/292-note-entry-limit-preview
pr: 742
issue: 963
closed_at: 2026-12-14
closed_reason: merged into develop via #742
bump: patch
release_version: 1.52.0
---

# ITEM-313: Note entry text limit, note modal preview removal, untruncated reading stage

## Summary

The note entry added by spec 287 has no character limit, its new/edit modal carries
the shared Preview control even though R83 names only Text, Passage, Song and Media,
and its reading-stage item is hard-clamped to three body lines with a preview when
the clamp fires. The note is a single cue line, so the operator is asked to preview
text the form will not allow anyway. This slice caps the note at 64 characters
(client and server), removes the Preview control from the note's new/edit modal, and
stops the reading stage from clamping or previewing a note. Other entry kinds keep
their existing controls and clamp behaviour.

## Notes

- The 64-character cap is expressed once in `NoteEntryForm.text` as
  `max_length=64`; the widget mirrors it with
  `maxlength="{{ form.text.field.max_length }}"`, so the client cap cannot drift
  from the server cap.
- The preview endpoint stays for non-UI callers; no UI path reaches it for a note.
  The removal is scoped to the note modal and the note row, not a blanket removal.
- A stored note longer than 64 characters (created before this slice) still renders
  whole on the reading stage; the form limit applies to new and edited entries.
- Bump is `patch`: a fix to existing behaviour. The card closes with the spec pack,
  VERSION bump and changelog line in the pre-merge delivery commit.
- No commit exists before Fold. The live preview runs the worktree's working tree
  at `127.0.0.1:8771` with a throwaway database and a four-entry fixture.

## Acceptance sketch

- A note of exactly 64 characters saves; 65 is refused with the field's validation
  message and creates no entry; typing 65 in the new-note input holds 64.
- The new-note and edit-note modals have no Preview control and Save/Cancel only,
  with Save disabled while the text is empty and enabled with text.
- A four-paragraph note (old data, longer than the stage clamp) renders whole with
  no trailing `…` and no Preview; Edit and Delete remain. A 64-character note also
  renders whole with no Preview.
- A text, scripture, song, media or section-break item keeps its Preview control and
  its existing clamp/preview behaviour.

## Links

- Spec: `specs/292-note-entry-limit-preview/`
- Related: spec 287 (note entry), spec 289 (note heading icon column), spec 281
  (entry-modal Preview), `multimedia/web/tests.py`,
  `tests/e2e/test_operator_note.py`