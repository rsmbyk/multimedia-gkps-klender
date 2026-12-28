---
id: ITEM-067
status: done
title: 'Center the Tata Ibadah date and Project button'
type: chore
priority: P2
effort: S
created: 2026-10-12
updated: 2026-10-12
spec: 064
branch: chore/064-tatib-date-project-alignment
pr: https://github.com/rsmbyk/multimedia-gkps-klender/pull/320
closed_at: 2026-10-12
issue: 836
closed_reason: merged into develop (PR #320)
bump: patch
release_version: 1.6.5
---

# ITEM-067: Center the Tata Ibadah date and Project button

## Summary

Vertically center the Tata Ibadah date label with the Project button in their existing header row. Preserve their current positions and styling, along with the service title below.

## Notes

- The approved preview shows the date on the left and the existing Project button on the right, centered vertically in one row; the service title stays below.
- Scope the spacing adjustment to Tata Ibadah so other reading headers do not change.

## Acceptance sketch

- At desktop and 390 px viewport widths, the date and Project button share a row and their vertical centers align within 1 px without overlap.
- The service title remains on the next row; button styling and behavior are unchanged.

## Links

- Spec: [064 — Center the Tata Ibadah date and Project button](../../specs/064-tatib-date-project-alignment/spec.md)
- Related items: none
