---
id: ITEM-351
status: done
title: 'One consistent target highlight cue for chosen entries and contents'
type: feat
priority: P2
effort: M
created: 2026-12-29
updated: 2026-12-29
spec: 320-consistent-target-cue
branch: feat/320-consistent-target-cue
pr: 1026
issue: 1025
closed_at: 2026-12-29
closed_reason: merged into develop via #1026
bump: minor
release_version: —
---

# ITEM-351: One consistent target highlight cue for chosen entries and contents

## Summary

Choosing a target in the reading shell cues it in different ways: a Tata Ibadah
contents row scrolls the stage entry into view and flashes it for 1.3s, a Bible
passage opened from an entry header leaves a permanent highlight on the verse
range, and a song opened from an entry header only selects its sidebar row. One
consistent destination cue should mark every such target.

## Notes

- Owner request, 2026-12-29: fix or revamp the highlight flash when selecting an
  entry in the service contents sidebar and when opening a Bible passage or song
  from an entry header; the owner chose one consistent behavior for all these cues.
- The request was read as picking this card into Speccing (BRD-04); Ready still
  requires gate 1.
- Current behavior mapped in the reading shell: contents quicklink uses
  `tatib__flash` (`tatibFlash` 1.3s) on the stage entry; entry header Bible links
  mark the target verses `data-search-target="true"` with a persistent
  `--active-flash` background; song entry header links carry no target; search
  results reuse the same target URLs.
- The in-place save flash (`reading/R85`, spec 311) is a different cue: it marks
  what changed, not where the operator went.
- Gate 1 accepted by the owner 2026-12-29; owner promoted the card to Ready.
- Plan declared `bump: minor` (one new `reading` requirement plus `reading/R85`
  modified); `VERSION` moves in the pre-merge delivery commit (C-SDD-VER).
- GitHub anchor issue: #1025.
- Delivery renumber 2026-12-29: card ITEM-339 → ITEM-351, spec 312 → 320 and
  requirement R97 → R100, because `develop` already carries spec 312
  (`312-undo-legacy-row-delete`), card ITEM-339
  (`ITEM-339-emf-table-cell-backgrounds`) and reading R97–R99; the slice was
  rebased onto `origin/develop` (`VERSION` 1.53.3, next minor 1.54.0).
- Push 2026-12-29: PR #1026 opened as a draft on `develop` with `Refs #1025`; the card
  moves to `In review` with the PR number (C-BOARD-GIT).
- Done 2026-12-29: the pre-merge commit sets `Done` and the board's `Merged` cell;
  the owner asked to merge PR #1026. CI jobs (dependency audit, PR anchor check)
  failed to start because GitHub reported the account locked on a billing issue.

## Acceptance sketch

- Clicking a Tata Ibadah contents row, opening a Bible passage or song from an
  entry header, and opening a target from a search result all reveal the target
  the same way and flash it once with the same tint and timing, then return it
  to rest.

## Links

- Spec: [320](../../specs/320-consistent-target-cue/spec.md)
- Related items: ITEM-338 (spec 311, the separate in-place save flash)
