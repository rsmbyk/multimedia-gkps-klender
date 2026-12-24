---
id: ITEM-305
status: done
title: 'Media Library file rows: fix the action buttons, reveal them on hover, click a row to preview'
type: feat
priority: P1
effort: S
created: 2026-12-12
updated: 2026-12-13
spec: specs/282-media-row-hover-preview
branch: feat/282-media-row-hover-preview
pr: 725
issue: 724
closed_at: 2026-12-13
closed_reason: merged into develop (PR #725)
bump: minor
release_version: 1.52.0
---

# ITEM-305: Media Library file rows: fix the action buttons, reveal them on hover, click a row to preview

## Summary

The Media Library file rows' action buttons are mislaid: the row grid still reserves separate
66px and 42px columns for the cloud control and the remove button, but the script now wraps both
in one `.media-library__acts` group, and that class has no styles at all — so the two buttons
stack inside the cloud column instead of sitting side by side. While the row is being repaired,
the owner asks for the row's hover treatment to match the rest of the app: the row takes the
shared hover fill, the action buttons show only while the row is hovered (or holds focus, or has
no hover to reveal them with), and clicking a row opens the file's preview in the existing
entry Preview dialog.

## Notes

- Root cause: `static/web/media-library.js` `row()` appends icon, main and one
  `.media-library__acts` group (cloud control + remove), while
  `static/styles/design/components.css` still grids the row as
  `42px minmax(0,1fr) 66px 42px` (and `40px … 44px 38px` under 600px). No `.media-library__acts`
  rule exists in the stylesheet.
- Hover-reveal precedent: `.entry__acts` on Tata Ibadah entries (opacity 0 at rest, shown on
  item hover / `:has(:focus…)`, always shown under `@media (hover: none) and (pointer: coarse)`).
- Preview precedent: `#previewModal` + `static/web/preview.js` already ship on this page via
  `reading/base.html`; the dialog opens by copying a `.entry__preview-src` payload into
  `#previewContent`. A library file can supply the same media payloads the entry preview uses
  (`reading/_preview_src.html`, families image/audio/video/pdf/slides).
- The row's service-use links and its existing buttons (share online, cancel upload, remove)
  keep their behaviour; a click on any of them must not open the preview.
- Keyboard model decided at Clarify (2026-12-12): the list is one Tab stop on the focused
  row (Up/Down between rows, Enter/Space previews), Tab again enters that row's buttons
  (Left/Right inside) — superseding spec 276's per-row actions stop for this list only.

## Acceptance sketch

- Given the Media Library with files listed, when a row is measured, then its cloud button and
  remove button sit side by side at the row's right, 36×36px each, and the row takes no extra
  height from them.
- Given a row at rest, when the pointer leaves it, then its action buttons are not painted and
  do not answer the pointer; when the pointer hovers the row, then the row takes the shared
  hover fill and its buttons appear in place, with no box moving.
- Given a row reached by Tab, when one of its buttons takes focus, then the buttons appear.
- Given a touch device with no hover, then the row's buttons are shown outright.
- Given a file row, when its icon or text area is clicked, then the Preview dialog opens showing
  that file (image, audio player, video, PDF pages or slides by family), and Escape or a
  backdrop click closes it.
- Given a row, when its share, cancel-upload or remove button — or a service-use link — is
  clicked, then that control acts and the Preview dialog does not open.

## Links

- Spec: [282](../specs/282-media-row-hover-preview/spec.md)
- Related: spec 239 (`specs/239-media-filter-pill-hover/spec.md`), spec 276 (reading keyboard
  navigation), spec 032/085 (entry preview)
