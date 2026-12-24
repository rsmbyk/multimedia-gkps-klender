---
id: ITEM-311
status: done
title: 'The projector cue never says the next screen has a line for the congregation'
type: feat
priority: P2
effort: S
created: 2026-12-13
updated: 2026-12-13
spec: specs/288-next-screen-cue
branch: feat/288-next-screen-cue
pr: 739
issue: 738
closed_at: 2026-12-13
closed_reason: merged into develop via #739
bump: patch
release_version: 1.52.0
---

# ITEM-311: The projector cue never says the next screen has a line for the congregation

## Summary

While running a service, the operator sees the current screen and the next entry in the
corner cue of the projector. Nothing says that the next screen contains a line the
congregation will sing or say, so the operator has to read ahead on the laptop screen. The cue should carry a small speech-bubble mark (talk), with an accessible label, at the bottom right immediately left of the keyboard-shortcuts button, when the next screen has a line classified as spoken by the congregation (`join` or `assembly` per spec 059).
The mark belongs only on the screen immediately before one that does, and it follows the
next screen of the service even when that screen starts a new entry. The congregation-facing
screen is unchanged.

## Notes

- The classifier is the existing spec 059 voice classifier (`multimedia/web/reading/voices.py`);
  the cue must not add a second heuristic for congregation words.
- The projector screen list already carries each screen's voice flags (set when the
  projector builds its screens from a service entry), so the cue reads them instead of
  parsing text again.
- The mark is operator-facing only; it is not part of the projected content and must not
  leak into the congregation view or the exported file.
- The mark is static at rest and does not animate; it is a state indicator, not a transition.

## Acceptance sketch

- Given the next screen has a congregational line, when the projector shows the current
  screen, the cue shows the people mark with the label `Next screen has a line for the
  congregation`.
- Given the next screen has no congregational line, the cue shows no mark (hidden, not
  faded).
- Given the next screen starts a new entry and has a congregational line, the mark shows.
- Given the projector refreshes its screens or moves the current screen, the mark appears or
  disappears with the next screen.
- Given the next screen is a blank rest or the last screen, no mark is shown.

## Links

- Spec: [288](../specs/288-next-screen-cue/spec.md)
- Related: spec 059 (`specs/059-speaker-colors/spec.md`), spec 167
  (`specs/167-tata-ibadah-templates/spec.md`), spec 079
  (`specs/079-unified-text-screen-mode/spec.md`)