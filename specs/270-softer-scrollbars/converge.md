# Converge: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md`
**Plan**: `specs/270-softer-scrollbars/plan.md`

## Pass 1 — 2026-12-10

**Checked**: every traceability row by its declared method, against the working tree.
Run evidence: `tests.test_design_scrollbars` 12/12 green; `ScrollbarE2ETests` 4/4 green
(occupied 4px, stepper-free ends, morph samples rest→mid→active→rest, thumb drag);
picker-edge + song-modal modules 7/11 (F2 below); projector sheet scenario green (4px,
dark resting thumb); Transfers six scenarios green; dock text-wrap module green (14 tests
with the scrollbar class). Preview probes re-run after the final CSS: insets Δ0 Short vs
Long on twelve panes, lanes compute 4px, morph samples between tones at +100ms.

### Findings

| ID | Type | Finding | Disposition |
| --- | --- | --- | --- |
| F1 | `contradicts` (spec wording) | FR-004/D002 as accepted said "give the 4px lane width back from padding" (padding = today's −4). That keeps boxes fixed *across* the toggle but shifts every overflowing pane 5px wider than today in classic browsers, breaking the folded absolute pins (Transfers right inset 27px, picker boxes). Found by `test_the_transfer_content_keeps_its_insets` at Implement. | Corrected spec-at-fault wording: padding-right = today's + 1px (the 5→4 shrink returned), preserving today's overflowing boxes exactly; FR-004, §UI/UX and research D002 updated to the implemented arithmetic, fitting panes noted as 5px narrower than today's fitting layout. Intent (no shift + folded boxes preserved) unchanged; owner-visible in the closing report. |
| F2 | `partial` (accepted gap) | Four E2E assertions fail identically on unmodified `develop` in this environment: picker `test_option_and_filter_boxes_are_unchanged` (x 507≠511), song-modal dialog width 478/471≠480 (×2) and results-menu height 210≠206. Font-metric pins; verified by running both modules on the untouched main checkout (same 4 failures, same values). | Accepted gap, not folded behaviour: these pins belong to specs 236/244 and are unchanged by this slice (the picker one-option and Transfers scenarios this slice touched are green). Recorded here so the closing report does not claim them. |
| F3 | `missing` → fixed in pass | Three panes' left padding had been changed along with the right (shorthand horizontal value edited instead of a `padding-right` override): panel list, picker options, Transfers rows sat 4px left of design. Found by the Transfers insets E2E at Implement. | Fixed in the slice CSS (explicit `padding-right` overrides; left paddings restored to today's values) and pinned by the design tests. No spec change. |

No `unrequested` work found: the diff is the five stylesheets, tokens, `scrollbars.js`, three
script tags, the named test files and this pack (T013 inspection).

**Outcome**: Converged, with one accepted gap (F2, pre-existing and identical on `develop`).
F1's wording correction is folded below as part of this slice; F3 is closed in code.

## Post-Fold revision 6 — 2026-12-10

Owner-requested tuning on the live branch server: scroll-activity idle window 1000ms → 300ms.
Re-probed live (mid-morph +80ms, active ~+280ms, fully dim by ~+600ms); morph E2E timings and
the design pin updated; spec/research/plan and folded `reading/R77` wording updated. No other
traceability row changes method or outcome.

## Post-Fold revision 7 — 2026-12-10

Owner-requested again on the live server: idle window 300ms → 100ms. Live probe: peak ~75%
toward active at +50–100ms, fully dim by ~+250ms. Morph E2E asserts the pulse region and the
return to rest; spec/research/plan/`reading/R77` updated. No other row changes.

## Post-Fold revision 8 — 2026-12-10

Owner decision on the live server: flat 2px (4px still ungrabbable in practice). Padding
compensation +1px → +3px keeps today's overflowing boxes exact; insets re-probed unchanged
Short vs Long, lanes compute 2px, synthetic drags still register (326/369/312/293).
Spec/research/plan/`reading/R77` updated; no other row changes method or outcome.
## Post-Fold revision 9 — 2026-12-11

Owner decision on the live server: 2px → flat 3px. Padding compensation +3px → +2px; insets
re-probed unchanged Short vs Long, lanes compute 3px, synthetic drags register
(326/369/312/293). Spec/research/plan/`reading/R77` updated; no other row changes.

## Post-Fold revision 10 — 2026-12-11

Owner reported snappy friction when grabbing/moving the thumb. Diagnosis measured: drag
tracking lag ≤1px in all conditions (morph on/off, JS on/off) on the preview; owner's browser
paints classic always-visible thumbs (their answer), ruling out overlay spring physics — the
remaining cause is 3px-target misses resolving as track-click page jumps. Fix chosen by the
owner: JS grab-assist strip (10px beside the painted lane, level with thumb, off interactive
content, mouse/pen, LTR). Probed: strip drag 326 = native drag, strip press-only 0 (no jump),
painted-lane drag 326 (native intact). FR-008 amended with the exception; verification split
moves FR-008 inspection → test (28 test · 7 inspection).

## Post-Fold diagnosis — drag friction on tatib surfaces (2026-12-11, no code change)

Owner reported snap/friction when grabbing the thumb, localised to the Tata Ibadah (service)
sidebar and reading page. Measured on the branch server (classic forced): tatib panel thumb
drag lag ≤1px at 16ms sampling (identical to songbook/native/assist modes); ramp frame times
tatib panel 20.3ms avg / 0 over 34ms vs songbooks 16.3ms (software rendering). The
differentiator is amplification: tatib panel thumb 105px of travel maps 3612px of range
(6×, vs songbooks 3×), worse on long service pages — thumb-length geometry, identical at any
thumb width, with no CSS remedy (no minimum-thumb-length or drag-gain property; assist gain
reduction would detach thumb from pointer). Owner confirmed classic always-visible painting
(no Fluent overlay physics). Disposition by owner decision: leave as is — wheel/keyboard are
the smooth paths on long tatib lists. No code change.

## Post-Fold revision 11 — 2026-12-11

Owner reported persistent grab friction. Diagnosis: tracking lag ≤1px at 16ms sampling in all
modes (native/assist × morph on/off/no-JS), zero post-release drift, classic always-visible
thumbs confirmed by the owner — leaving the 200ms colour trail plus inherent amplification
(long-list thumb travel) and OS pointer acceleration. Fix chosen: snap bright while dragging
(`is-dragging` zeroes morph duration). Probed: full active within 30ms of drag start, class
cleared on release, rest restored after idle+morph. Spec/research/`reading/R77` updated.

## Post-Fold revision 12 — 2026-12-11

Owner: friction persists on tatib sidebar + page after revision 11. Isolation probes on the
tatib reading page (16008px document): 20-step thumb drag wall time 6853ms normal vs 1040ms
with `scrollbars.js` blocked vs 1037ms with all transitions killed. Cause: universal
`transition: --scroll-dim` + morph at `<html>` animating the inherited property restyled the
entire document per frame. Fix: transition scoped to inventoried scrollers; document thumb
snaps via direct background rule. Re-probed: 1008ms (parity with blocked). Class renamed
`is-scrolldragging` (reorder's `is-dragging` untouched, verified by specificity/order).
Spec/research/`reading/R77` updated; panemorph E2E still green (scoped transition).

## Post-Fold revision 13 — 2026-12-11

Owner: service entry sidebar has no scrollbar. Live probe: entries list is `.ch__body` in
song mode (3158px/720px), computed bar `display: none`, chevrons carry `show` but are forced
off in song mode — both rules from spec 004 (#261), not a slice regression. Owner chose the
real bar: scoped song-mode override (`display: block`; the `scrollbar-width: none` suppression
scoped to non-song mode so Blink keeps the custom path), verified
live (block/3px painted pixels differ from beside-clips, chevrons still off).
Spec/research/`reading/R77` updated; FR-007 exception recorded for song mode.

## Post-Fold revision 14 — 2026-12-11

Owner request: dimmer resting state. Light `#C9C3B2` (1.62:1) → `#DAD5C7` (1.35:1); dark
`#3A372F` (1.56:1) → `#2F2C26` (1.34:1). Probed computed rest colours live (light
0.855/0.835/0.780, dark 0.184/0.173/0.149); design-band pins + morph E2E updated.
Spec/research/plan/`reading/R77` updated; no other row changes.

## Post-Fold revision 15 — 2026-12-11

Owner request: slightly dimmer still. Light `#DAD5C7` (1.35:1) → `#DDD8CB` (1.31:1); dark
`#2F2C26` (1.34:1) → `#2C2924` (1.28:1). Probed computed rest colours live (light
0.867/0.847/0.796, dark 0.173/0.161/0.141); design-band pins + morph E2E updated.
Spec/research/plan/`reading/R77` updated; no other row changes.

## Post-Fold revision 16 — 2026-12-11

Owner request: slightly dimmer again. Light `#DDD8CB` (1.31:1) → `#E0DBCF` (1.27:1); dark
`#2C2924` (1.28:1) → `#2A2721` (1.25:1). Probed computed rest colours live (light
0.878/0.859/0.812, dark 0.165/0.153/0.129); design-band pins + morph E2E updated.
Spec/research/plan/`reading/R77` updated; no other row changes.


## Post-Fold revision 17 — 2026-12-11

Owner request: hover/active slightly brighter. Light `#948F85` (2.95:1) → `#918B82` (3.10:1);
dark `#65615A` (3.02:1) → `#69645A` (3.16:1). Probed computed active colours via thumb hover
(light rgb(145,139,130), dark rgb(105,100,90)); design-band pins + morph/snap E2E updated.
Spec/research/plan/`reading/R77` updated; no other row changes.
