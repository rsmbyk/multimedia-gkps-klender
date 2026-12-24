---
id: ITEM-308
status: done
title: 'Re-picking the same song resets verses; new song Save stays disabled after verse 1 auto-selects'
type: fix
priority: P2
effort: S
created: 2026-12-13
updated: 2026-12-13
spec: specs/286-song-verse-picker-reset-and-save-gate
branch: fix/286-song-verse-picker-reset-and-save-gate
pr: 732
issue: 731
closed_at: 2026-12-13
closed_reason: merged into develop (PR #732)
bump: patch
release_version: 1.52.0
---

# ITEM-308: Re-picking the same song resets verses; new song Save stays disabled after verse 1 auto-selects

## Summary

In the song entry modal, choosing the same song again in the song picker rebuilds the
verse grid from the server and ticks only verse 1, dropping the verses the operator had
selected. Separately, a new song entry leaves its Save button disabled immediately after
a song is picked, even though the picker already ticks verse 1: the async verse fetch
replaces the checkboxes without re-running the Save gate, so the operator must tick
another verse or clear and re-add verse 1 before Save enables. Editing a stored entry
does not show either fault because its checkboxes arrive server-rendered and the gate
runs on wiring.

## Notes

- Both faults are in `static/web/entries.js`: `wireSongPicker`'s `choose` →
  `loadVerses` → `renderVerses` always renders with `verses[0].id` and never re-dispatches
  a change, so `wireSongSave`'s gate is not re-evaluated. The verse checkboxes are the
  form's only verse carriers; a pick that writes them must look like a pick that did.
- The fix keeps the selected verse IDs when the newly chosen song is the song already
  selected, and re-runs the Save gate after a fresh render so an auto-ticked verse 1
  counts as a valid selection (spec 210 FR-008).
- `renderVerses` compares the kept IDs as strings against the verse IDs it renders; the
  checkbox values are strings and the API IDs are numbers, so an untyped comparison
  would drop every kept verse even when the filter kept it.

## Acceptance sketch

- Given a new song entry with a multi-verse song picked and verses 1, 2 and 4 ticked,
  when the operator picks that same song again, then 1, 2 and 4 remain ticked and the
  summary still reads `Bait 1–2, 4`.
- Given an Edit entry with saved verses 1, 3 and 5, when the operator picks that same
  song again, then 1, 3 and 5 remain ticked and the summary reads `Bait 1, 3, 5`.
- Given a new song entry with no song, when a song is picked, then Save is enabled
  immediately because verse 1 is ticked, with no second action.
- Given a new song entry where the operator cleared every verse, when a song is picked,
  then verse 1 is ticked and Save is enabled; clearing every verse still disables Save.
- Given an Edit entry with saved verses, when it opens, then the saved verses stay ticked
  and Save is enabled; re-picking a different song still starts at verse 1.

## Links

- Spec: [286](../specs/286-song-verse-picker-reset-and-save-gate/spec.md)
- Related: spec 210 (`specs/210-song-verse-picker/spec.md`), spec 235
  (`specs/235-empty-song-verse-summary/spec.md`)