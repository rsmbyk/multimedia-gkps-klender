---
id: ITEM-295
status: done
title: 'Discard Use template progress from the leave confirmation'
type: feat
priority: P2
effort: S
created: 2026-12-11
updated: 2026-12-11
spec: specs/274-discard-use-template-progress/spec.md
branch: feat/274-discard-use-template-progress
pr: 705
issue: 704
closed_at: 2026-12-11
closed_reason: merged into develop (PR #705)
bump: patch
release_version: 1.52.0
---

# ITEM-295: Discard Use template progress from the leave confirmation

## Summary

The Use template (Generate) modal's leave confirmation currently offers only **Stay** and
**Leave**, and **Leave** keeps the seven-day saved progress (specs 253/255). There is no way to
throw a draft away short of creating the service or waiting seven days. Add a **Discard** option
to that confirmation: a danger button placed to the left of the cancel button (**Stay**) that
discards the changes instead of keeping them.

## Notes

- Owner request, verbatim: "add an option on the generate modal's leave confirmation dialog to
  discard the changes instead? make it a danger button and put it to the left of cancel button".
- The leave confirmation is `_generate_modal.html`'s `[data-generate-leave]` card; its cancel
  button is **Stay** (`editor__cancel`). Discard goes immediately left of it.
- `reading/R67` (spec 255) is the existing capability this modifies; `reading/R65` (spec 253)
  covers the resume behaviour Discard bypasses.
- A first direct attempt on the `develop` checkout was rejected by the owner for bypassing this
  process and has been reverted; this card/spec is the redo under SDD.

## Acceptance sketch

- Settled slots shown, close attempted: the leave confirmation shows **Discard** (danger face)
  left of **Stay**, then **Leave**.
- **Discard**: the saved record is cleared, the modal closes, reopening starts empty, and the
  Use template button loses its draft mark.
- **Stay** and **Leave** behave exactly as before (specs 253/255 stay green).

## Links

- Spec: [274 — Discard Use template progress](../../specs/274-discard-use-template-progress/spec.md)
- Related items: ITEM-270 (Use template progress survives a close), ITEM-276 (progress persists
  for seven days)
