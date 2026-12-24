---
id: ITEM-287
status: done
title: 'Day/night theme mode'
type: feat
priority: P2
effort: M
created: 2026-12-05
updated: 2026-12-06
spec: 267-daynight-theme
branch: feat/267-daynight-theme
pr: 687
issue: 955
closed_at: 2026-12-06
closed_reason: merged
bump: minor
release_version: 1.38.0
---

# ITEM-287: Day/night theme mode

## Summary

The appearance control offers System, Light, and Dark. A new **Day/night** mode follows the sun at
the reader's position: light while it is above the horizon, dark otherwise. The position comes from
browser geolocation when granted, from coarse coordinates derived from the reader's public IP
otherwise, and from the device timezone as the last resort. It becomes the default, joins the
button's cycle, and every Monday at 00:00 the saved preference returns to it.

## Notes

- The owner chose **Day/night** as the name in Clarify (2026-12-05); the mode id is `daynight` and
  the label is `Day/night mode`.
- The mode resolves before first paint from the sync chain — cached fix, then the page's IP
  coordinates, then the timezone baseline — and the head script and the runtime share one resolver.
  A granted browser fix may repaint once, within about 5 s.
- The prompt appears only while Day/night is selected and after the first paint; denial, timeout, and
  unsupported browsers fall back silently. The fix is cached client-side, rounded to one decimal
  degree for 30 days; coordinates never reach the server and no third-party lookup is added.
- The Monday reset needs a stored week marker, so a reload later that day does not undo a choice
  made after 00:00.
- The preview surfaced two pre-existing gaps in the same control, now in FR-019: at 720 px and
  below the tooltip opens past the viewport edge, and the theme button never gets the menu tiles'
  `--focus` ring.
- The public reading site and the OBS dock share `gkps-theme`; the dock keeps its dark default,
  three-mode cycle, and palettes, and ignores a stored `daynight` on load without overwriting it.

## Acceptance sketch

- No saved preference at 10:00 → Day/night mode, light palette; at 22:00 → Day/night mode, dark
  palette, at the mocked position.
- Four clicks: Day/night → Light → Dark → System → Day/night.
- Monday 00:00 → Day/night; a choice made later that Monday survives reloads until the next Monday.
- A page held open across sunrise or sunset changes within 60 s without a reload.
- A denied permission leaves the IP or baseline palette with no error; Light, Dark, and System never
  prompt.

## Links

- Spec: [267-daynight-theme](../../specs/267-daynight-theme/spec.md)
- Related: specs 062 and 063 (the existing System/Light/Dark behaviour)
