---
id: ITEM-339
status: done
title: 'Editing a settled fill-in reopens its form filled with its settled values'
type: fix
priority: P2
effort: M
created: 2026-12-12
updated: 2026-12-12
spec: specs/280-edit-fill-in-prefill
branch: fix/280-edit-fill-in-prefill
pr: 719
issue: 718
closed_at: 2026-12-12
closed_reason: merged into develop (PR #719)
bump: patch
release_version: 1.52.0
---

# ITEM-304: Editing a settled fill-in reopens its form filled with its settled values

## Summary

In the Generate (Use template) modal, a settled fill-in's button reads **Edit**, but Edit opens
that kind's blank New form: the words, song, passage or file the operator just settled with have
to be chosen all over again, with nothing on screen showing what the row currently holds beyond
its one-line label. Edit should reopen the form filled with the fill-in's current settled values
for every kind a fill-in resolves to — text, passage, song and media — so revising a value starts
from the value.

## Notes

- A slot is settled by validation only (spec 167): the validated form data lives in the dialog
  (`generate.js`'s `settled`, echoed by the validate endpoint and persisted in the seven-day
  draft, specs 253/255). Nothing about a settled slot is stored server-side, so the reopened
  form must be rendered from what the dialog already holds.
- The first **Set** is unchanged: it opens blank, except the locked Title a text/media fill-in
  already carries (spec 260).
- A choice's **Change** is out of scope: the chooser already marks and focuses the chosen option.
- Media's file selection is companion-backed: reopening filled means the settled file is the
  preselected library selection, and re-saving it unchanged settles it again without
  re-uploading or re-registering it.

## Acceptance sketch

- Given a text fill-in settled with words and a screen mode, when **Edit** opens, the Text field
  holds those words, the screen mode shows the settled choice, and Save is enabled.
- Given a song fill-in settled with a hymn and picked verses, when **Edit** opens, the Song field
  names that song, exactly those verses are ticked, and the summary reads their numbers.
- Given a passage fill-in settled with a book, chapter and verse range, when **Edit** opens, the
  Book, Chapter, From verse and To verse controls show the settled passage.
- Given a media fill-in settled with a file, when **Edit** opens, the settled file is shown as
  the current selection and preselected, and Save is enabled.
- Given a fill-in that was never settled, when **Set** opens, the form is blank as before.
- Given a draft restored from the seven-day record, when a settled fill-in is edited, the form
  is filled from the restored values.

## Links

- Spec: [280](../specs/280-edit-fill-in-prefill/spec.md)
- Related: spec 167 (`specs/167-tata-ibadah-templates/spec.md`), spec 260
  (`specs/260-slot-entry-titles/spec.md`), spec 253/255 (progress persistence)
