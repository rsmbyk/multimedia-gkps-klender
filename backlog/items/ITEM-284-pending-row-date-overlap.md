---
id: ITEM-284
status: done
title: 'Pending sidebar row paints edit/delete over the date'
type: fix
priority: P1
effort: S
created: 2026-11-29
updated: 2026-11-30
spec: 262-pending-row-date-overlap
branch: fix/262-pending-row-date-overlap
pr: 678
issue: 677
closed_at: 2026-11-30
closed_reason: merged into develop (PR #678)
bump: patch
release_version: 1.52.0
---

# ITEM-284: Pending sidebar row paints edit/delete over the date

## Summary

Clicking a service row starts the spec 243 pending lock, which forces the row's edit and delete
controls up at opacity `0.45`. The rule that clears the date and Today badge is keyed on hover and
control focus only, so moving the pointer away mid-fetch brings the marks back under the controls.

## Notes

- Reproduced on the live app at `http://127.0.0.1:63404/tatib/` with a held fetch: pending row,
  pointer off the row — `.row-edit`/`.row-delete` opacity `0.45`, `.book__today` and `.book__s`
  both `display: block`.
- The fix makes the pending lock hide the controls instead of revealing them dimmed: whatever the
  row shows underneath (date, Today badge, name, number, title) stays painted. Applied by one rule
  on `li.gkps-pending-row`, so it covers every sidebar level and section.
- R41's rest/hover/focus behaviour and R61's lock, bar and placeholder are unchanged.

## Acceptance sketch

- During a pending fetch, no row's edit/delete or other locked control paints — date, Today badge,
  name, number and title stay visible.
- The controls stay non-interactive (`pointer-events: none`) for the whole fetch.
- At rest and after settlement, hover and focus reveal the controls exactly as before.

## Links

- Related items: [ITEM-258](ITEM-258-navigation-loading-feedback.md).
