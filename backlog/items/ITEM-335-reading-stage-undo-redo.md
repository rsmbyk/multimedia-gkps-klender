---
id: ITEM-335
status: done
title: 'Undo and redo on the open service and song reading stage'
type: feat
priority: P2
effort: L
created: 2026-12-24
updated: 2026-12-24
spec: 310-reading-stage-undo-redo
branch: feat/310-reading-stage-undo-redo
pr: 985
issue: 983
closed_at: 2026-12-24
closed_reason: merged into develop via #985
bump: minor
release_version: 1.52.0
---

# ITEM-335: Undo and redo on the open service and song reading stage

## Summary

An operator editing the currently open Tata Ibadah service or song on the reading
stage can undo and redo their own edits on that page, from floating controls at the
top centre of the stage, on the same line as the page's action buttons. The controls
are hidden at rest and appear only while the current page has undo/redo history; the
history lives only until the page changes (another service, song, Bible page or any
stage-changing navigation) or the tab is closed, and the controls hide while the
freshness ("edited elsewhere") badge is showing.

## Notes

- Owner request, 2026-12-24. Defaults taken until the owner reprioritises: P2, L.
- The request was read as picking this card into Speccing (BRD-04); Ready still
  requires gate 1.
- Which stage saves join the history is the load-bearing open question for Clarify:
  service entries (create/edit/delete/reorder, all kinds incl. template slots and
  media), song verses, hymn lyric edits, and sidebar-originated edits of the open
  record are all candidates; the recommendation is every successful stage save on
  the current page.
- History is in-memory per page by construction: no storage, nothing survives a
  reload/tab close, and moving to another page discards it.
- The freshness badge (`#freshnessBadge`, spec 258) is the existing top-centre pill;
  while it shows, the stale lock already disables the stage's buttons — the undo/redo
  controls additionally hide instead of sitting under it.

## Acceptance sketch

- Edit an entry (or verse) on the open page, save: the floating Undo/Redo cluster
  appears top-centre on the action line; Undo restores the pre-edit stage and server
  state, Redo reapplies the edit.
- At rest (no history on the page) no cluster is painted.
- Navigate to another service/song/Bible page: history and cluster are gone.
- While the "edited elsewhere" freshness badge shows, the cluster is hidden.

## Links

- Spec: [310](../../specs/310-reading-stage-undo-redo/spec.md)
- Related items: ITEM-272 (spec 258, freshness badge), ITEM-271 (spec 254, entity
  versioning the inverse writes ride on)
