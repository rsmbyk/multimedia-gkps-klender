---
id: ITEM-326
status: done
title: 'Media Library row buttons stay visible after the preview closes'
type: fix
priority: P2
effort: S
created: 2026-12-16
updated: 2026-12-16
spec: 304-media-row-preview-focus
branch: fix/304-media-row-preview-focus
pr: 767
issue: 766
closed_at: 2026-12-16
closed_reason: merged into develop via #767
bump: patch
release_version: 1.52.0
---

# ITEM-326: Media Library row buttons stay visible after the preview closes

## Summary

Closing a Media Library file's Preview dialog leaves that row's Share/Remove
buttons painted with pointer response until something else is clicked. The
dialog is meant to hand focus back without impersonating hover (the
`focus-restore-quiet` contract the Tata Ibadah rows already follow), but a
Media Library row's preview trigger is a hidden button that cannot take
focus, so the browser's own dialog-close restoration lands non-quiet focus
on the row itself — and the row's plain `:focus-within` rule then holds its
buttons open.

## Notes

- Affects `static/web/preview.js` (focus restoration for a row opener) and
  `static/styles/design/components.css` (the row's button reveal rule).
- Must preserve media-library/R9: buttons still appear on hover, on real
  keyboard focus (row, action buttons, service-use links), and outright on
  touch devices; a keyboard-opened preview still returns visible focus to
  the row with its buttons showing.

## Acceptance sketch

- Click a file row, close its Preview, move the pointer away: the row's
  cloud and remove buttons fade back to opacity 0 with no pointer response,
  with no extra click.
- Focus a row by keyboard, open its Preview with Enter, close with Escape:
  focus is back on the row, its buttons are visible, and Arrow keys walk
  rows again.

## Links

- Spec: [304-media-row-preview-focus](../../specs/304-media-row-preview-focus/spec.md)
- Related items: ITEM-305
