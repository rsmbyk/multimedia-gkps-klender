# Research: next-screen congregation cue

**Slice**: `specs/288-next-screen-cue` · **Card**: ITEM-311 · **Unknowns remaining**: 0

## D1 — Placement: right-edge control, immediately left of `#keys`, outside the corner cue

Decision: the mark is a sibling of the `#keys` button, inside the right-edge shortcuts cluster, at `right: 74px; bottom: 20px`; it is not inside `#corner-cue` and not inside the `#keys` button.

Rationale: the owner said "put the mark/icon to the left of keyboard icon" and "make it to be part of that right-edge control then"; the keyboard control is already 34×24 at `right: 32px; bottom: 20px`, so the mark gets the same slot geometry at 8px clearance. Keeping the mark outside `#corner-cue` leaves the cue's ellipsis, progress and next button untouched; keeping it outside the button leaves the keyboard shortcut action intact and the mark non-interactive. Provenance: owner decisions at Clarify, measured `.keys` box.

## D2 — Size/treatment: same 34×24 box and 24-unit SVG as the keyboard button, 1:1

Decision: the mark box and its SVG are 34×24 (the keyboard control's own dimensions), with a 24-unit viewBox drawn at 1:1; the painted glyph measures 22×17; effective stroke 1.7 (the keyboard's is also 1.7 for its 24-unit artwork).

Rationale: "make it to be part of that right-edge control" and the owner's earlier note that the size was not the objection ("not fit with the purpose, not the size"). The keyboard's painted glyph is 20×14 inside its 34×24 box; the mark is a different artwork (speech bubble) in the same box/scale/stroke, not a copy of the keyboard icon. Provenance: `gkps_glyph_bounds.py` measured 1332,656 34×24 and painted 22×17; `gkps_icon_compare.py` measured `#kbd` 20×14 painted.

## D3 — Colour: bright `var(--on)`, not the button's muted resting colour

Decision: `.cue-congregation { color: var(--on) }` (`rgb(232,228,220)`); the `#keys` button keeps its muted `#514d47` resting colour.

Rationale: the owner said "keep the bright color" after a muted experiment; the mark is an operator attention cue and the bright colour is the canvas's on-foreground, not a button fill. Provenance: owner decision at Clarify; computed `rgb(232,228,220)` vs `rgb(81,77,71)`.

## D4 — Trigger: immediate next screen in the service's screen list, not the next entry

Decision: evaluate `screenData[current + 1]`; if it exists, is not blank, points to a text entry, and has at least one line with voice `join` or `assembly`, show the mark. The next screen can start a new entry (that entry's first screen); a blank rest never qualifies; a leader-only/ordinary-only text screen never qualifies.

Rationale: "only the screen immediately before such a screen" and "the next screen of the service even when it starts a new entry" (owner decisions at Clarify); spec 059 classifies `join`/`assembly` as congregational, covering `J`, `K`, `Jemaat`, `Kuria`, `Bapa`, `Inang`, `Namaposo`. Provenance: spec 059, `voices.py`; owner decisions; seeded service 336 observed (`1/2` shows, `2/2` hides; new entry's first screen shows).

## D5 — Data source: existing screen list and entry voices; no new field or payload

Decision: compute from `screenData`/`entries` already returned by `/api/reading/state`; no new API, model, view or persistence field.

Rationale: the projector already builds the screen list and lines carry voices; a second heuristic would duplicate spec 059's classifier. Provenance: `voices.py`, `projector.js`, `/api/reading/state`.

## D6 — Re-evaluation: `renderCue()` on move/refresh/initial; no animation

Decision: the mark's `hidden` is re-evaluated inside `renderCue()` at each render; the next-screen rule is recomputed; the cue's `fitRunningCueLabels()` follows. No CSS transition/rotation; hidden/show is immediate.

Rationale: FR-005; the render cycle is the single place the current screen changes; no extra subscription. Provenance: `renderCue` call sites in `projector.js`.

## D7 — DOM/accessibility: non-interactive sibling, `role="img"`, label, `display: none`

Decision: `<span class="cue-congregation" id="cue-congregation" role="img" aria-label="Next screen has a line for the congregation" hidden>` with an inline 24×24 symbol; CSS `.cue-congregation` positions/sizes/colors it; `[hidden]`/`display:none` removes it; no click/hover/focus handlers; no visible text.

Rationale: the owner wants a mark, not a control; the keyboard button keeps its action; screen readers get the label; `hidden` removes it from the accessibility tree when not applicable; no text in the mark. Provenance: spec 059/accessibility conventions; `projector_controls.html`/`projector.css`.

## D8 — Loading spinner shares the mark's slot; recommendation (gate-2 finding F2)

Decision recorded, not yet spec'd: `.cue-loading` is 14×14 at `right: 74px; bottom: 25px` (the same 74px column, 5px lower); the mark is 34×24 at `right: 74px; bottom: 20px`. While a Go To fetch is active and the next screen is congregational, the spinner paints in the same slot and covers/obscures the mark. Recommendation: hide the mark while `gotoBusy` (toggle a body class in begin/end of the Go To load); the spinner is the loading signal. Provenance: measured CSS/JS; not in the accepted spec → gate-2 decision, plan finding F2.

## D9 — Narrow-width collision; recommendation (gate-2 finding F1)

Decision recorded, not yet spec'd: at 375×700 the mark box starts at x267 (width 34) and the cue's right edge is at 271.5 (375 − (66 + 10vw)); the next button's right edge is the cue's right edge, so the mark overlaps the next button's right ~4.5px. Recommendation: when the mark is shown, reserve its width + gap in the cue's right constraint (e.g. `.cue { right: calc(66px + 10vw + 42px) }` under a mark-visible class), or move the mark further left; add FR-006/SC-006. Provenance: measured boxes at 375 (mock probe); not in the accepted spec → gate-2 decision, plan finding F1.

## D10 — Verification

Decision: the mock probe (`specs/288-next-screen-cue/preview/probe.py`) covers the geometry at 1440/900/600/375 and the plain `display:none` state (8/8 rows, no failures); the real-page probe (`/home/rsmbyk/.hermes/cache/scratch/gkps_real_cue_probe.py`) covers the live page at 1440×700 (mark 34×24, bright, 8px gap, shown/hidden, no other change) with failures none; the repo e2e `tests/e2e/test_projector_cue.py` is to be written at Tasks, red-first, before the implementation. Provenance: session runs.