# Convergence: align the mini Bible book and chapter tiles

**Spec**: `specs/317-mini-bible-tile-alignment/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-28

Checked every traceability row by the method it declared. Test evidence:
`tests.e2e.test_bible_mini_tile_alignment` ran red on the base rule with
exactly the reported fault (first tops 80 vs 83, delta +3px, padding-top
0px vs 3px; tile sizes and pitches already correct in the same readout),
then 3/3 green after the one-line CSS change. Neighbours sharing
`.panel__body` ran green: `tests.e2e.test_sidebar_keyboard` plus the
mini/sidebar cases of `test_reading` (13 tests total). Inspection
evidence: the CSS diff is one declaration inside the mini rule (no
`.ch__body` or ≤720px lines); a throwaway live-page probe (deleted
after capture) read open-state `#panelBody` padding-top 0px and phone
`.ch-num` height 48px.

| Requirement | Method | Evidence | Result |
| --- | --- | --- | --- |
| US1/AC1 | test | `test_first_tops_coincide_and_pitches_hold_at_rest` — delta 0px, 60px pitches, 62px seam step asserted as-is | met |
| US1/AC2 | test | `test_dark_theme_keeps_the_same_alignment` — delta 0px under `data-theme=dark` | met |
| US2/AC1 | test | `test_chapter_list_keeps_its_top_reserve` — `.ch__body` padding-top 3px, first tile focused at scrollTop 0 | met |
| US2/AC2 | inspection | diff touches no `.ch__body` line; song mode shares that untouched declaration | met |
| US3/AC1 | inspection | probe readout: open-state `#panelBody` padding-top 0px (3px lives only under `[data-nav="mini"]`) | met |
| US3/AC2 | inspection | probe readout: 390px `.ch-num` computed height 48px; no phone-rule lines in diff | met |
| FR-001 | test | first-top delta 0px at rest, both themes | met |
| FR-002 | test | both tile sets read 44×44px in the same readout | met |
| FR-003 | test | reserve test green; `reading/R52` text and rule untouched | met |
| FR-004 | inspection | one declaration in the mini rule; no template/script/phone lines | met |
| SC-001 | test | red at +3px on base; green at 0px | met |
| SC-002 | test | chapter pitches all 60px; book pitches 60/60/62(seam)/60 | met |
| SC-003 | test | computed `.ch__body` padding-top = 3px | met |
| SC-004 | inspection | open padding-top 0px and phone height 48px probe readouts; diff scope | met |

**Outcome**: Converged — nothing remains. 0 gaps (missing / partial /
contradicts / unrequested). The testament seam's 62px step and
scrolled-state offsets are the spec's declared out-of-scope behaviours,
asserted as-is, not gaps.

## Accepted gaps

(none)

## Cap reached

Not reached — converged on pass 1.
