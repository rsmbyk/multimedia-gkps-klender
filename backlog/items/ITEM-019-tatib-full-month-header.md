---
id: ITEM-019
status: done
title: 'Show a full month name in the Tata Ibadah date header'
type: fix
priority: P2
effort: S
created: 2026-10-07
updated: 2026-10-08
spec: specs/017-tatib-full-month-header/spec.md
branch: feat/026-live-projection-editing
pr: https://github.com/rsmbyk/multimedia-gkps-klender/pull/275
issue: 788
closed_at: 2026-10-08
closed_reason: merged into develop (PR #275)
bump: patch
release_version: 1.0.0
---

# ITEM-019: Show a full month name in the Tata Ibadah date header

## Summary

Use a full Indonesian month name in the date eyebrow above a dated Tata Ibadah title.

## Notes

- Example: `23 Agustus 2026`.
- Keep the current label for undated services.

## Acceptance sketch

- Dated service page headers use the full Indonesian month name; undated templates keep their existing label.

## Links

- Spec: [017 — Show a full month name in the Tata Ibadah date header](../../specs/017-tatib-full-month-header/spec.md)
- Related items: ITEM-006 (sidebar editors)
