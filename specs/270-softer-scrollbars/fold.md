# Fold: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md`
**Date**: 2026-12-10

## Capabilities touched

| Capability | Operation | Detail |
| --- | --- | --- |
| `reading` | **added** `R78` | The shared scrollbar drawing (flat 4px, dim resting tones, 200ms scroll morph, instant thumb hover, reserved-lane float on padded panes, hidden-bar exceptions). Spec 087's drawing was never folded; R78 is its first capability record, at the new thickness. |
| `projector` | **modified** `R9` | Sheet scrollbar 5px → flat 4px shared drawing; provenance appended `(specs 187, 158; modified 2026-12-10 by 270-softer-scrollbars)`. |
| `media-library` | **modified** `R1` | Transfers bar 5px → flat 4px; the fitting-list sentence now says the lane stays reserved inside its padding (boxes unchanged) instead of "reserve no lane". Seating, insets and scenarios unchanged. |
| `reading/R59` | unchanged text | Picker-menu seating text names no thickness; the lane follows R78's 4px under the same swap. Recorded here, not edited. |

## Counts

- reading: R1–R76 → R1–R78 (76 → 78 requirements after merging sibling spec 271, which took
  R77 while this slice tuned; ours renumbered R77 → R78 at merge, and the card ITEM-291 →
  ITEM-292 for the same collision). The table above records the fold as first made.
- projector: R9 modified in place; no count change.
- media-library: R1 modified in place; no count change.

## Revision 6 (post-Fold tuning, 2026-12-10)

Owner request on the live branch server: shorten the dim delay. `reading/R78`'s
scroll-activity window changed from ~1s to 300ms (fully dim ~500ms after scrolling stops);
`scrollbars.js` `IDLE_MS` and the morph E2E timings updated with it. No other folded text
changes.

## Revision 7 (post-Fold tuning, 2026-12-10)

Owner request on the live branch server: shorten again, to 100ms. `reading/R78`'s window is
now 100ms (thumb pulses part-way bright, fully dim ~300ms after scrolling stops);
`scrollbars.js` `IDLE_MS` and the morph E2E updated with it.

## Revision 8 (post-Fold tuning, 2026-12-10)

Owner decision on the live branch server: even the flat 4px thumb could not be grabbed, so
spend the thinness instead — flat **2px** everywhere, reserved-space float kept with
padding-right = today's + 3px (overflowing boxes unchanged). `reading/R78`, `projector/R9`
and media-library `R1` thicknesses updated; synthetic-precision drags still register
(326/369/312/293) but wheel/keyboard are the practical paths.

## Revision 9 (post-Fold tuning, 2026-12-11)

Owner decision on the live branch server: 2px → flat **3px** (too thin to see confidently at
2px; 4px still hard to grab). Padding compensation +3px → +2px keeps today's overflowing
boxes exact; `reading/R78`, `projector/R9` and media-library `R1` thicknesses updated;
synthetic drags still register (326/369/312/293).

## Revision 10 (post-Fold tuning, 2026-12-11)

Owner decision after reporting snappy grab friction on the live preview (measured: positional
lag ≤1px; classic always-visible thumbs; cause = 3px-target misses reading as track-click
jumps): `reading/R78` gains the grab assist — a press in the 10px strip beside the painted
thumb, level with it and off interactive content, drags proportionally; the painted lane
keeps its native drag. `scrollbars.js` implements it; E2E covers strip drag + no-jump press.

## Revision 11 (post-Fold tuning, 2026-12-11)

Owner decision after reporting persistent drag friction (measured lag ≤1px in every mode;
classic painting confirmed): while dragging — lane or grab strip — the thumb snaps bright
(morph duration 0 via `is-dragging`) instead of morphing; morph resumes on release.
`reading/R78` updated; E2E snap scenario added.

## Revision 12 (post-Fold tuning, 2026-12-11)

Owner reported friction persisting on the tatib sidebar and reading page. Measured: tracking
lag ≤1px everywhere, but a tatib page drag took 6853ms wall vs ~1040ms with our JS blocked or
transitions killed — the universal `--scroll-dim` transition plus the morph at `<html>`
restyled the whole document per frame. Fix: transition scoped to inventoried scrollers;
document thumb snaps via a direct background rule (no morph at the root). Re-probed: 1008ms
(parity with JS blocked). Drag class renamed `is-scrolldragging` to avoid the tatib reorder's
`is-dragging` hook. `reading/R78` amended accordingly.

## Revision 13 (post-Fold fix, 2026-12-11)

Owner report: the service entry sidebar has no scrollbar. Diagnosed live: tatib entries run
in the chapters column in song mode, where the spec-004 base rule hides the bar (chevron
design) and song mode also forces chevrons off — neither affordance (3158px of entries behind
a 720px pane, computed `display: none`, chevrons `show` but suppressed). Owner chose the real
bar: scoped song-mode override paints the shared 3px bar there; chapter mode unchanged.
`reading/R78` amended; design pin + E2E scenario added.

## Revision 14 (post-Fold tuning, 2026-12-11)

Owner request: dimmer resting tones. Light `#C9C3B2` (1.62:1) → `#DAD5C7` (1.35:1); dark
`#3A372F` (1.56:1) → `#2F2C26` (1.34:1); hover/active tones unchanged. `reading/R78` hexes and
ratios updated; design-band pins and morph E2E updated (computed rest probed live:
light 0.855/0.835/0.780, dark 0.184/0.173/0.149).

## Revision 15 (post-Fold tuning, 2026-12-11)

Owner request: slightly dimmer resting tones. Light `#DAD5C7` (1.35:1) → `#DDD8CB` (1.31:1);
dark `#2F2C26` (1.34:1) → `#2C2924` (1.28:1); hover/active unchanged. `reading/R78` hexes and
ratios updated; design-band pins and morph E2E updated.

## Revision 16 (post-Fold tuning, 2026-12-11)

Owner request: slightly dimmer again. Light `#DDD8CB` (1.31:1) → `#E0DBCF` (1.27:1); dark
`#2C2924` (1.28:1) → `#2A2721` (1.25:1); hover/active unchanged. `reading/R78` hexes and
ratios updated; design-band pins and morph E2E updated.

## Revision 17 (post-Fold tuning, 2026-12-11)

Owner request: hover/active slightly brighter. Light `#948F85` (2.95:1) → `#918B82` (3.10:1);
dark `#65615A` (3.02:1) → `#69645A` (3.16:1); resting tones unchanged. `reading/R78` active
hexes updated; design-band pins and morph/snap E2E active asserts updated (probed live via
thumb hover: rgb(145,139,130) / rgb(105,100,90)).

## Not folded — accepted gaps

- Four E2E pixel pins in the picker-edge and song-modal modules fail identically on unmodified
  `develop` in this environment (converge.md F2). They belong to specs 244/236, whose folded
  text this slice does not change; listed here so the gap is visible, not silently carried.
- The F1 give-back correction (padding = today's + 1px) is folded into R78's wording above;
  the spec pack's FR-004/UI-UX were corrected at Converge to match.
