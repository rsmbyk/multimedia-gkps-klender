# Fold — mobile reading layout revamp (296)

**Folded**: 2026-12-15 · **Capability**: `reading` · **Slice**: `296-mobile-reading-layout`

## Operations

| Operation | Requirement | Summary |
| --- | --- | --- |
| modified | `reading/R10` | Large frame at ≤720px scrolls internally at short heights; editor text 16px (R95). |
| modified | `reading/R14` | Phone: no books collapse control; labelled back bar + chapter grid + no chevrons (R89); row edit controls replaced by hold sheet (R87); toolbar identity (R88). Contents-on-phone unchanged. |
| modified | `reading/R17` | At ≤720px the floating entry cluster is replaced by tap-to-sheet (R91); narrow-pane icon collapse still governs wider windows. |
| modified | `reading/R19` | At ≤720px seam bars become explicit ＋ rows opening the add sheet (R91). |
| modified | `reading/R40` | At ≤720px verse grip/edit buttons retire; tap edits, hold reorders (R90). |
| modified | `reading/R41` | At ≤720px sidebar row controls retire; hold opens the sheet with the same Edit/confirmation flows (R87). |
| added | `reading/R87` | Shared backdrop sheet + hold contract for sidebar rows. |
| added | `reading/R88` | Toolbar reading identity (Bible/Song/Tata Ibadah), logo yielding, stage-as-scroller below the toolbar. |
| added | `reading/R89` | Alkitab phone books/chapters (back bar, number grid, no chevrons). |
| added | `reading/R90` | Song verse phone gestures. |
| added | `reading/R91` | Tata Ibadah stage phone grammar (entry sheet, ＋ seam rows). |
| added | `reading/R92` | Media Library phone sheet (cloud control stays on the row). |
| added | `reading/R93` | Two-tap Preview screen-break gaps on coarse pointers. |
| added | `reading/R94` | Phone pickers: Book/Song sheets, Chapter/Verse grids, modal date dialog. |
| added | `reading/R95` | Dialog fit at phone sizes + nested-stack contracts + icon-only editor Preview. |

Guardrails confirmed unchanged: R13 (text wrap), R15 (landing centre), R36 (Generate layout), R44 (desktop idle-mini), R50 (landing focus).

## Counts

- `docs/spec/reading.md` `### R` headings: 88 before → 97 after (9 added: R87–R95; pre-existing duplicate-number headings untouched).
- Header `last folded` → 2026-12-15; slice prepended to both `**slices**` lines.

## Not folded — accepted gaps

- C2 (converge.md): FR-013/SC-006 hardware aspects (software keyboard over the large modal, dynamic viewport on a real phone) — emulation probes pass; folded as specified behaviour in R95, verification on a real device still owed by the owner.
- C5 (converge.md): Generate chooser-over-Generate at phone width not probed; inherits R95's fit rules as written.

## Behaviour change declaration

Not a no-behaviour-change refactor: phone gestures and presentations change intentionally per spec 296; every endpoint, save flow, and outcome is preserved (FR-018).
