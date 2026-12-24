---
id: ITEM-309
status: done
title: 'Operator note entry: a service entry that only cues the operator'
type: feat
priority: P1
effort: M
created: 2026-12-13
updated: 2026-12-13
spec: specs/287-operator-note-entry
branch: feat/287-operator-note-entry
pr: 735
issue: 734
closed_at: 2026-12-13
closed_reason: merged into develop via #735
bump: minor
release_version: 1.52.0
---

# ITEM-309: Operator note entry: a service entry that only cues the operator

## Summary

A service entry holding one line of operator text — what comes next, when exactly
to display the following entry, or a stretch of the service with nothing for the
congregation to see. It is a real step in the order: live in the dock, blank on
the projector stage and on the OBS overlay, and its text shown in the projector
corner cue like an untitled text entry, for the operator at the projector who may
not have the dock in front of them.

## Notes

- Owner rulings (2026-12-13): a note is a real stepping step, not a margin
  annotation; in the editor it behaves like the other entries (addable,
  editable, reorderable, deletable, visible) and a template note carries
  into the generated service.
- The projector stage does not paint the note like a text entry. The text
  rides as the entry label in the corner cue's untitled-text running-label
  treatment (fitted still, hover scrolls, reduced-motion still); hover-scroll
  is enough for long notes.
- The congregation may glimpse the cue while the projector chrome is up;
  accepted, with operators expected to write notes carefully. The OBS overlay
  paints nothing for a note.
- Clarify 2026-12-13: editor field is single-line (whole text is the cue
  label); template slots do not resolve to notes; reading search matches
  note text like a text-entry body.

## Acceptance sketch

- Given a service holding song → note → song, when the operator steps onto
  the note, then the dock marks it live and centres it, the projector stage
  is blank with the note text in the corner cue, and the overlay paints nothing.
- Given the previous entry live, then the dock Next band and the projector
  cue's next segment both name the note's text.
- Given a note on a template, when a service is generated from it, then the
  note is carried into the generated service in its order position.
- Given a long note, then the cue still label truncates with `…` and hovering
  the cue label scrolls the full text.

## Links

- Spec: [287](../../specs/287-operator-note-entry/spec.md)
- Related items: ITEM-002 (projection window controls demand, related surface)
