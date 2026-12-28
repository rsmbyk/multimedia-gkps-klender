---
id: ITEM-318
status: done
title: 'Mobile reading layout revamp'
type: feat
priority: P1
effort: L
created: 2026-12-14
updated: 2026-12-16
spec: 296-mobile-reading-layout
branch: feat/296-mobile-reading-layout
pr: 761
issue: 750
closed_at: 2026-12-16
closed_reason: merged into develop (PR #761)
bump: minor
release_version: 1.52.0
---

# ITEM-318: Mobile reading layout revamp

## Summary

Rework the reading pages at phone width (≤720px), walked screen by screen with the owner: the phone toolbar carries the reading identity (Bible book/chapter + translation toggle; Tata Ibadah name/date as header/sub-header) and the stage scrollbar is contained below it; Alkitab's book collapse button goes, the chapter picker gets a full-width labelled back button and a number grid, and its scroll chevrons go; sidebar list rows (Kidung songbooks/songs, Tata Ibadah services) lose their inline edit/delete buttons and open a backdrop sheet on hold; song verses lose gutter buttons (tap edits, hold reorders); Tata Ibadah entries open their sheet on tap and each seam gets an explicit full-width ＋ row opening the add-options sheet; Media Library rows open a Preview/Share/Remove sheet on tap; the Preview dialog's screen-break gaps become two-tap (reveal, then confirm); entry editors get an icon-only Preview button, the large modal and nested modals are repaired to fit phone screens, and every dialog is audited to fit; pickers present as bottom sheets (Book/Song), number grids (Chapter/Verses), and a modal date picker on phone. Search and the Bible/Kidung reading text are unchanged.

## Notes

- Owner walk-through, screen by screen (2026-12-14): Alkitab books fine minus collapse on phone; chapter picker back/grid/chevrons; Bible header + toggle to toolbar; scrollbar past toolbar to fix; Kidung songbooks and songs to hold-sheets; song verses tap-to-edit/hold-to-reorder; Tata Ibadah services to hold-sheets; contents sidebar confirmed never opening on phone (spec 138/R14, kept as guardrail); Tata Ibadah stage header to toolbar, entry tap-to-sheet (corrected from hold during the walk), explicit full-width ＋ add row opening an add-options sheet; Search fine as-is; Media Library (never designed for mobile) gets the tap-to-sheet pattern for consistency; editors: Preview button icon-only on mobile, large modal broken on mobile, nested modals kinda broken; Preview gaps two-tap; Generate fine once large/nested modals are fixed; compact editors get no layout changes but all modals must fit the screen.
- Picker presentation researched against Material 3 (menus, modal bottom sheets, dialogs, date pickers) and Apple HIG pickers, then previewed inline; owner approved the direction (sheets for Book/Song, grids for Chapter/Verses, modal for Date) and will re-review on the built preview at gate 1.
- This modifies `reading/R14` (phone toolbar, drawer rows, contents-on-phone), `reading/R17`/`R19` (stage entry controls and add rows at phone width), `reading/R40` (verse gutter controls on phone), `reading/R41` (sidebar row actions on touch), and `reading/R13` guardrails stay; new requirements are expected for the shared backdrop sheet, phone pickers, and the two-tap gap reveal.
- Desktop above 720px is unchanged by this slice except where a surface's phone pattern replaces a touch-forced-visible state (hover-revealed controls keep their desktop behaviour).

## Acceptance sketch

- At ≤720px no reading surface relies on hover: every action formerly behind hover, a gutter button, or an always-visible touch button is reachable by tap or hold as walked, with touch targets ≥44px.
- The phone toolbar carries the Bible and Tata Ibadah reading identity; the stage scrollbar track starts below the toolbar.
- Every dialog fits the phone viewport (320×568 and 390×844, keyboard open and closed) with its actions reachable; nested stacks keep the parent's state and focus contract.
- Pickers present as bottom sheets / number grids / modal date picker per the approved direction; desktop anchored menus unchanged.
- Search landing centring (R15), text wrapping (R13), and all content/endpoint behaviour are unchanged; Playwright E2E at phone sizes plus real-device checks for keyboard/viewport behaviour.
