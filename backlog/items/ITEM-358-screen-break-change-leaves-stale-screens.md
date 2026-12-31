---
id: ITEM-358
status: done
title: 'A changed text-entry screen arrangement reaches every surface that shows its screens'
type: fix
priority: P2
effort: M
created: 2026-12-31
updated: 2026-12-31
spec: specs/323-dock-download-progress
branch: feat/323-dock-download-progress
pr: 1037
issue: 1036
closed_at: 2026-12-31
closed_reason: merged into develop via #1037
bump: patch
release_version:
---

# ITEM-358: A changed text-entry screen arrangement reaches every surface that shows its screens

## Summary

When a text entry's screen breaks change — two screens merged, a screen split, the
screen mode switched — the server builds the new screens, but the surfaces that
show them do not follow: screen 1 becomes the merged text while the old screen 2
stays, not removed. Every surface that lists or counts an entry's screens (the
dock runner's screen rows, the projector and its corner cue, the overlay) should
pick up the new screen set on its next re-read, and no removed screen should
remain anywhere — the same kind of stale-derived-row behaviour looked for and
fixed across the dock.

## Notes

- Owner report at gate 1 (2026-12-31): "also when a text entry screen breaks are
  changed, the screens do not reflect the changes. like, for example, screen 1 and
  2 are merged. the screen 1 is indeed becomes the merged texts, but the screen 2
  stays and not removed. i want you to look for that kind of behaviors and fix
  them."
- Today: `entry_screen_breaks` (`multimedia/web/reading/views.py`) saves breaks
  and mode and bumps the entry and service versions; `_projector_data` builds the
  screens per request with `_line_pairs(..., breaks=row.screen_breaks)`. The dock
  re-read (`wireReread` → `applyFreshData` in `static/web/obs-dock.js`) returns
  early when the service shown is not the one on air (`state.service !== id`), so
  a browsing dock never applies a re-read; and the in-place reconciliation of spec
  323 must reconcile an entry's screen rows (its `start`..`end`) when the screen
  count changes rather than keep the old rows.
- The sweep: any change that alters the number of screens of an entry — text
  breaks or mode, a song's selected verses, a passage's verse range, an entry's
  deletion — reaches every surface that lists or counts screens.
- Audit (owner's gate-1 follow-up question, 2026-12-31): four more stale cases found
  beyond the merge — the overlay and media source index fresh screens with the
  stored screen number; the shared decision keeps the old offset into a re-laid-out
  text entry and lands on the trailing rest; only the reorder drag broadcasts the
  same-browser `update` message; a silent projector re-read corrects its place
  without writing it to the state. Plus the dock's browsing re-read drop. See
  specs/323-dock-download-progress/spec.md § Audit and FR-013–FR-016.

- Push 2026-12-31: PR #1037 opened as a draft on `develop` with `Refs #1036`; the card moves to `In review` with the PR number (C-BOARD-GIT).

## Acceptance sketch

- Merge two screens of a text entry: the dock runner shows one screen row with
  the merged text plus its trailing rest; the old second screen's row is gone.
- Split a screen or switch multi-line ↔ single-screen: the dock's screen rows for
  the entry match the new screens.
- The dock showing a service that is not on air still applies the re-read in
  place (its screen rows follow the fresh set); the display state is not written.
- The projector on air on a removed screen lands on a screen of the entry that
  exists, and its cue's screen count equals the new count.
- Reduced motion lands the change with no travel.

## Links

- Spec: specs/323-dock-download-progress/spec.md
- Related items: ITEM-356, ITEM-357
