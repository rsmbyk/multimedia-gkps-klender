---
id: ITEM-314
status: done
title: 'List add/edit/delete updates the row in place instead of refreshing the whole list'
type: feat
priority: P1
effort: M
created: 2026-12-14
updated: 2026-12-14
spec: specs/293-in-place-list-updates
branch: feat/293-in-place-list-updates
pr: 744
issue: 743
closed_at: 2026-12-14
closed_reason: merged into develop via #744
bump: patch
release_version: 1.52.0
---

# ITEM-314: List add/edit/delete updates the row in place instead of refreshing the whole list

## Summary

After adding, editing or deleting on a list — songs and songbooks, service entries,
Media Library files — the page re-fetches and repaints the whole region, and on the
reading stage a save even brings the destination placeholder back, as if the operator
had navigated somewhere new. The change should land in place instead: the affected row
updates where it stands (an edit flashes, a new row enters at its sorted place, a
deleted row leaves and its neighbours take the space), unchanged rows keep their DOM
nodes, focus, hover and scroll, and no placeholder or loading bar appears for a
same-page save.

## Notes

- The shell already reconciles by identity (`reconcileChildren` in
  `static/web/reading.js`): matching live nodes survive a refresh. The visible flash
  comes from `navigate()` treating a post-save `refresh` as a stage-writing
  navigation (stage placeholder + bar, spec 243/R61) and from the Media Library's
  `render()` rebuilding every row (`media-library.js`).
- Existing motion vocabulary to reuse, not fork: `freshness-row-in` 180ms
  (`components.css:698`, spec 258), `tatibFlash` 1.3s / `tatibRowFlash` 2.6s
  (`components.css:1798`), `--ease` 200ms / `--ease-timing`
  (`tokens.css:68`), and the drag FLIP transitions on `#chList li`
  (`components.css:3632`).
- R73 (spec 258) already requires external sidebar changes to reconcile by id with
  an animated insert; this card is the same-page, own-save counterpart. ITEM-273
  covers the external poll's own gaps.
- A create that accepted specs 209/225/234 open on the stage is a destination
  navigation, not a list refresh; whether its placeholder stays is a Clarify
  question, not an assumption to bury.

## Acceptance sketch

- Given a song is edited and saved, when the editor closes, then its row shows the
  new title in place with the flash cue, no stage placeholder or bar appeared, and
  neighbouring row nodes are the same DOM nodes as before the save.
- Given a service entry is added, edited or deleted, when the editor closes, then
  only that entry (stage and contents list) changes, entering/leaving with the
  row motion, and the rest of the stage is untouched.
- Given a Media Library file is removed or shared, when the refresh completes, then
  only that row leaves or updates; other rows keep their nodes, focus and hover.
- Given reduced motion, when any of the above happens, then the change is instant
  with no transform motion.

## Links

- Spec: [293](../specs/293-in-place-list-updates/spec.md)
- Related items: ITEM-273 (external sidebar sync), ITEM-306 (library poll blink)
- Related specs: 243 (pending state, R61), 245 (R62), 258 (R73), 283 (R10 media library)
