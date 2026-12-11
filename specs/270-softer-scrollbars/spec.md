# Feature Specification: Softer scrollbars

**Slice**: `specs/270-softer-scrollbars`
**Branch**: `feat/270-softer-scrollbars`
**Created**: 2026-12-10
**Status**: Accepted (owner, gate 1 2026-12-10, revision 5)
**Input**: "make the scroll bar across the site/app to be softer (thinner, should take no vertical
space so that the view does not shift when the scrolling state changes, and i want it to dim
slightly when at rest)"
**Capability**: `reading` — this slice creates `reading/R78` (the shared scrollbar drawing; spec
087's drawing was never folded into the capability tree) and modifies
`projector/R9` and the media-library Transfers rule at Fold (their "5px" becomes the shared 3px).

## User Scenarios & Testing

### US1 — The bar is thinner and quieter at rest (P1)

**Why this priority**: this is the request — a softer bar everywhere, dim when nothing is
happening and clear while the operator is using it.
**Independent Test**: on any scrolling pane, read the computed scrollbar width (3px), the resting
thumb colour, then scroll the pane and read the thumb colour inside the scroll-activity window
and again after it expires.

**Acceptance scenarios**

1. **Given** the reading shell in the light theme at rest **When** a sidebar list, dialog body or
   the document overflows **Then** the thumb is a flat 3px bar with stepper buttons suppressed
   and a transparent track, painting the resting tone (`--scroll-thumb` `#E0DBCF`, 1.27:1
   against `--canvas`). On the inventoried padded panes the 3px lane is reserved inside the
   padding (US2), so the thumb paints at the pane's edge with no content shift.
2. **Given** the same pane **When** the operator scrolls it by wheel, keyboard, touch or
   scrollbar drag **Then** its thumb morphs to the stronger tone (`--scroll-thumb-hover`,
   light `#918B82` 3.10:1, dark `#69645A` 3.16:1 since revision 17) over 200 ms while scrolling and for 100 ms after the last scroll
   event, then morphs back to the resting tone over 200 ms (revisions 6–7: window shortened
   1 s → 300 ms → 100 ms at the owner's request on the live preview; the thumb pulses
   part-way bright and is fully dim within ~300 ms of stopping).
3. **Given** the operator hovering the thumb itself **When** the pointer rests on it **Then**
   the thumb paints the stronger tone instantly, as today; moving the pointer elsewhere in
   the pane does not brighten it.
4. **Given** the dark theme **When** the same observations are made **Then** the resting tone is
   `#2A2721` (1.25:1 against the dark canvas) and hover/scroll keep today's dark hover tone.

### US2 — Padded panes never jump when the bar appears (P1)

**Why this priority**: the request's second clause — the view must not shift when the scrolling
state changes. On panes with right padding to borrow, the lane can float over that padding, so
the content box is identical whether or not a bar is painted.
**Independent Test**: on the sidebar list, measure a row's box with content short enough to fit
and again with content overflowing; the boxes are pixel-identical.

**Acceptance scenarios**

1. **Given** the books sidebar list (`.panel__body`, 10px right padding today) **When** its
   content grows from fitting to overflowing **Then** the first row's box does not move by a
   pixel, and the 3px lane paints over the borrowed padding at the pane's right edge.
2. **Given** the editor dialog body (22px), the media chooser list (12px), the generate form
   body (26px), the preview body (22px), the date calendar (12px), the rail menu (12px), the
   dock body (8px), the shortcut sheet body (14px), the projector find list (16px) and the
   projector shortcut sheet (24px) **When** each crosses from fitting to overflowing **Then** its
   content boxes likewise do not move.
3. **Given** a pane whose content fits **When** it is observed in either theme **Then** no bar is
   painted and no extra inset appears beyond the padding swap the lane will use.
4. **Given** an overflowing padded pane in a classic-scrollbar browser **When** the operator
   presses on the flat 3px thumb and drags, **or** presses in the 10px strip beside the pane's
   right edge level with the thumb (away from interactive content) and drags **Then** the pane
   scrolls with the pointer — natively on the painted thumb, and by grab assist in the strip
   (revisions 5–10: flat 3px settled; the assist absorbs the near-misses a 3px target causes,
   which otherwise read as snappy friction from track-click page jumps).

### US3 — Edge-to-edge panes jump by 3px, never 5px; seated bars keep their seats (P2)

**Why this priority**: panes with no padding to borrow cannot float a lane; the honest remainder
is a thinner jump. The two surfaces that already float their bars (picker menus, Transfers list)
must keep their accepted seating while thinning.
**Independent Test**: on an edge-to-edge pane (the projector entry list) the content jump at
overflow is 3px; on a picker menu the option boxes are unchanged from spec 244's numbers.

**Acceptance scenarios**

1. **Given** an edge-to-edge scroller **When** it starts or stops overflowing **Then** its content
   shifts by at most the 3px lane width.
2. **Given** a Book, Chapter or verse picker menu overflowing **When** its scrollport is measured
   **Then** it still ends 1px inside the menu's right and bottom borders, the lane is clipped to
   the corner, and option/filter boxes keep spec 244's boxes.
3. **Given** the Transfers dialog list overflowing **When** measured **Then** the bar still paints
   against the dialog's right and bottom borders, rows and the 22px end-of-scroll inset keep
   their places, and a list that fits reserves no lane.

## Edge Cases

- **When** the mini sidebar or chapter rail is shown **Then** their bars stay hidden (chevrons
  as today), no lane is reserved for them, and the mini tiles stay centred.
- **When** the second sidebar runs in song mode (song lists, tatib service entries) **Then**
  the shared 3px bar paints there and the chevrons stay off (revision 13).
- **When** the dock's bait strip, the preview tabs strip or the edit toasts overflow **Then**
  their bars stay hidden exactly as today.
- **When** a panel is swapped in by fetch after page load **Then** scrolling it still brightens
  its thumb — the one delegated listener lives on `document`, not on panels.
- **When** the document itself scrolls **Then** the page bar brightens the same way.
- **When** the engine has no `::-webkit-scrollbar` (the standard-properties path) **Then** the
  bar paints the resting tone at the platform's thin width; hover/scroll tones do not exist
  there, as today.
- **When** the operator prefers reduced motion **Then** the morph duration is 0 ms: the thumb
  still brightens and dims on the same triggers, instantly.
- **When** a scroller is nested inside another scrolling pane **Then** the inner thumb follows
  the outer pane's active state while the outer scrolls (the morph variable inherits); the
  inner pane's own scroll still brightens it independently.
- **When** the dock's following mode scrolls the body programmatically **Then** the thumb
  brightens while it moves and dims after it settles; the scroll position itself is untouched.
- **When** a form field or textarea scrolls **Then** the shared drawing applies (3px, rested dim,
  bright while scrolling) with no per-field wiring.
- **When** a press lands in the grab-assist strip on interactive content (a row button or link),
  or by touch, or in an RTL pane **Then** no assist engages — the press behaves exactly as
  today (native click/scroll); a press on the painted lane likewise keeps the native drag.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The shared bar — reading shell including dialogs, pickers, textareas and document scrolling, the second sidebar in song mode (song lists and tatib service entries, revision 13), the dock body and shortcut sheet body, and the projector sheet, entry list and find panel — SHALL be a flat 3px lane and thumb with no stepper buttons, a transparent track and corner, and rounded ends. On the inventoried padded scrollers (FR-004) the 3px lane SHALL be reserved inside the pane's padding; elsewhere it SHALL appear only while overflowing. Horizontal lanes SHALL be 3px high. | `reading/R78` (new) |
| FR-002 | The resting thumb SHALL paint a dimmer resting tone in both themes (light `#E0DBCF` 1.27:1, dark `#2A2721` 1.25:1 against `--canvas`). Hovering the thumb itself SHALL paint the hover hexes (light `#918B82` 3.10:1, dark `#69645A` 3.16:1 against `--canvas`, revision 17) instantly, as today; scrolling SHALL morph to the same active hexes over 200 ms (`var(--ease)`) and back — except while a drag is in progress (lane or grab strip), where the thumb SHALL snap to the active tone with morph duration 0 and resume morphing on release (revision 11). Under `prefers-reduced-motion` the morph duration SHALL be 0 ms. Pointer elsewhere in a pane SHALL NOT brighten its thumb. | `reading/R78` (new) |
| FR-003 | While its pane — or the document — scrolls, and for 100 ms after the last scroll event, a pane SHALL be in the active state; this SHALL be driven by one delegated capture-phase scroll listener on `document`, with no per-panel wiring and no custom scrollbar element. The morph SHALL be driven by the registered `--scroll-dim` custom property transitioned on the scroller element (Blink transitions no scrollbar-pseudo property — measured), with an instant-swap `@supports` fallback where `color-mix()` is unavailable. The transition SHALL be scoped to the inventoried scrollers; the document thumb SHALL snap via a direct background rule instead of morphing (revision 12: animating the inherited property at the root restyles the whole document per frame — measured 6.6× drag wall time on the tatib reading page). | `reading/R78` (new) |
| FR-004 | Each padded scroller inventoried in US2 SHALL reserve a stable gutter equal to the flat 3px lane inside its right padding (padding-right = today's padding + 2px — the lane's 5px→3px shrink returned — so today's overflowing content boxes keep their exact places), making its content boxes identical whether or not it overflows. | `reading/R78` (new) |
| FR-005 | Each scroller without right padding to borrow SHALL keep today's lane-only-when-overflowing behaviour at 3px, so its content shift on toggle is at most 3px. | `reading/R78` (new) |
| FR-006 | The picker menus' and Transfers list's edge seating and content boxes SHALL be preserved (specs 244/152), with the lane thinned to 3px under FR-004's swap. | `reading/R59` (modified), media-library Transfers rule (modified) |
| FR-007 | The deliberately hidden bars (mini sidebar, chapter rail in chapter mode, bait strip, preview tabs, edit toasts) SHALL stay hidden and SHALL reserve no lane; in song mode the second sidebar SHALL paint its bar instead (revision 13). | `reading/R78` (new) |
| FR-008 | Scrolling mechanics SHALL NOT change, with one exception: the grab assist (FR-004/US2-AC4) — a primary-button press in the 10px strip beside the thumb, level with it and not on interactive content (mouse/pen only, LTR only), drags proportionally via `scrollbars.js`. On the painted lane the native drag is untouched; wheel, keyboard, touch and programmatic scrolling behave as today everywhere. | `reading/R78` (new) |
| FR-009 | The projector shortcut sheet and entry list SHALL follow the same flat 3px drawing in their own sheet (no shared stylesheet is loaded there), replacing R9's 5px; the find panel, which carried no scrollbar rules and painted the platform bar, SHALL join the shared drawing. | `projector/R9` (modified) |

### Key Entities

- **Shared scrollbar** — the drawing every surface inherits: flat 3px lane and thumb, no
  steppers, transparent track/corner, rounded ends; today it is 5px (spec 087).
- **Resting tone / active tone** — `--scroll-thumb` (dim, at rest) and `--scroll-thumb-hover`
  (today's resting *and* hover values split: hover keeps today's hover hex; the resting hex is
  new and dimmer). Active means the thumb itself is hovered/dragged (instant, as today) or the
  pane is inside its 100ms scroll-activity window (morphing over 200 ms each way).
- **Morph variable** — `--scroll-dim`, a registered percentage custom property (100% = fully
  resting, 0% = fully active) transitioned on the scroller element over `var(--ease)`; the
  thumb paints `color-mix()` of the two tones by it, because Blink animates no property on
  the scrollbar pseudo-element itself (measured).
- **Padded scroller** — a scroll container whose right padding is at least 3px of empty space
  the lane can borrow (inventoried in US2); the gutter/padding swap keeps its content boxes
  fixed while the flat 3px lane paints inside that padding.
- **Grab-assist strip** — the 10px zone at a scroller's right edge (the 3px painted lane plus
  7px beside it): a press there, level with the thumb and off interactive content, drags the
  pane proportionally; on the painted lane itself the native drag handles it.
- **Edge-to-edge scroller** — a scroll container with no borrowable right padding; it keeps a
  lane only while overflowing, now 3px instead of 5px.
- **Scroll-activity state** — a transient marker class a pane (or the root) carries from its last
  scroll event until 100ms of stillness; set by the one delegated listener.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | The bar is a flat 3px lane and thumb everywhere the shared drawing applies, buttonless, transparent-tracked. | Computed `::-webkit-scrollbar` width/height on the components, obs-dock and projector sheets (3px on every probed surface); `tests/test_design_scrollbars.py` updated and green. |
| SC-002 | Padded panes' content boxes do not move when overflow starts or stops (Δ0). | First-row box measured fits vs overflowing on panel list, editor body, chooser and dock body in the preview probe (numbers in UI/UX). |
| SC-003 | Resting thumb is dimmer than today's in both themes; scrolling morphs to today's hover tone and back (never instant, except reduced-motion/no-`color-mix` fallbacks and the snap-while-dragging of revision 11), while hovering the thumb itself paints the active tone instantly as today. | Computed thumb background at rest, ~100 ms into the scroll morph (strictly between the tones), ~350 ms (active), after idle+morph (rest again), with the pointer over the thumb, and 30 ms into a strip drag (already active), light and dark (numbers in UI/UX). |
| SC-004 | Picker-menu and Transfers seating and row boxes are unchanged from specs 244/152. | Same measurements as those specs, thinned lane (numbers in UI/UX). |
| SC-005 | Hidden bars stay hidden and reserve nothing; existing scrollbar-adjacent behaviour stays green. | Computed pseudo display on the FR-007 surfaces; targeted existing E2E scrollbar scenarios at the push step. |
| SC-006 | The thumb drags natively, and its grab-assist strip drags proportionally, in a classic-scrollbar browser. | Simulated 60px drag on the thumb of panel list, editor body, dock body and projector sheet (classic scrollbars forced): `scrollTop` 326/369/312/293 (UI/UX). |

## UI/UX

Static preview at `specs/270-softer-scrollbars/preview/index.html` and
`specs/270-softer-scrollbars/preview/dock-projector.html` (open directly; real classes and
stylesheets, panes toggled Short/Long by hand, wheel-scrollable). Before = develop's 5px drawing
in the same pages, after = this slice; Chromium headless, 1400×1000, dpr 1. Headless paints
overlay bars (lane 0), so the classic-lane geometry is proved by the reserved gutter
(`clientWidth` −3px and constant across both states after, vs today's fits-width) together with
the computed 3px lane; insets below are pane-right-edge to first-row-right-edge.

- **Layout / position**: padded scrollers reserve a stable 3px gutter (the lane) inside their
  right padding, set to today's padding + 2px (the 5→3 shrink returned) — panel list inset
  15px both states (`clientWidth` 580→576 headless), editor body 27 (580→577), chooser 17
  (560→557), picker options 13 (578→575), Transfers 27 (580→577), dock body 13 (363→360),
  keysheet body 19 (363→360), projector sheet 30 border-inclusive (361→358), find panel 22
  border-inclusive (361→358). Every pane's inset is identical Short vs Long; in a classic
  browser those insets equal today's *overflowing* insets exactly (today's padding + 5px lane),
  while a fitting pane sits 5px narrower than today's fitting layout — the reserved lane.
- **Size / spacing**: flat 3px lane and thumb everywhere (computed 3px on all twelve probed
  surfaces, universal rule and both standalone sheets; the find panel computed `auto`/platform
  before). Edge-to-edge panes (service-media list, entry list) keep gutter `auto`: their
  classic-world jump is 5px → 3px. Bottom insets of picker/Transfers unchanged. Grab,
  classic-scrollbar Chromium on the preview panes: a 60px drag on the flat 3px thumb moved
  `scrollTop` by 326 (panel list), 369 (editor body), 312 (dock body) and 293 (projector sheet).
- **Colour / typography**: resting thumb light `#E0DBCF` (1.27:1; was `#B4B0A6`, 1.99:1), dark
  `#2A2721` (1.25:1; was `#45413A`, 1.83:1) — computed by Blink now in `color(srgb …)` form from
  the `color-mix()` (rest light `0.878/0.859/0.812`, rest dark `0.165/0.153/0.129`). Active tone
  is the hover token, slightly brighter since revision 17: light `#918B82` (3.10:1, computed
  `0.569/0.545/0.510`), dark `#69645A` (3.16:1, computed `0.412/0.392/0.353`).
- **States**: rest (dim) · scrolling and 100ms after (bright, morphing) · pointer over the
  thumb itself (bright, instantly, as today) · pointer elsewhere in the pane (unchanged dim) ·
  hidden-bar exceptions (unchanged rules, no lane) · light and dark — all reachable by hand in
  the preview (Short/Long/Scroll per pane, theme toggle).
- **Motion**: scroll-driven dim↔active morphs over 200 ms on `var(--ease)` both ways — suspended while dragging (revision 11: `is-dragging` zeroes the duration, thumb snaps bright on grab, morph resumes on release)
  (owner-requested at gate 1); thumb hover stays instant (owner's second gate-1 revision —
  Blink animates no property on the scrollbar pseudo-element, measured three ways, so a
  thumb-specific morph would need JS hit-testing the owner declined, and pane-wide hover
  brightened too early). Measured on all twelve probed panes: at +100 ms into a scroll the
  thumb is strictly between the tones (red channel between rest `0.878` and active
  `0.569` — the fast ease is most of the way by then); with the 100ms window (revision 7) it
  peaks part-way (~75% toward active at +50–100ms on the live page) and is fully back at rest
  within ~300ms of stopping; the transition runs on the scroller element's
  registered `--scroll-dim` and the thumb's `color-mix()` follows it. Under
  `prefers-reduced-motion` the morph duration is 0 ms. Thumb hover snaps instantly on top of
  any morph (probed mid-morph on the panel list and dock body: `0.705` → `rgb(148,143,133)`
  within 30 ms), and hovering the pane away from the thumb leaves the thumb at rest on every
  probed pane.
- **Responsive**: the 3px lane and padding swaps are width-independent; preview-variants with
  their own padding (audio/video preview bodies, narrow-width forms) take the same compensation
  swap; the mini-sidebar exception keeps its centred tiles and reserves no lane.

## Assumptions

- "Take no vertical space" is read as *the lane takes no content space* — the literal floating
  overlay the owner first picked cannot be forced by CSS in Chrome on Windows/Linux
  (`overflow: overlay` was removed in Chrome 114; overlay is the OS/browser's choice), and a
  hand-rolled JS scrollbar replacing the native one on 21+ surfaces was priced and set aside by
  the owner in Clarify. On panes with padding the lane therefore floats over padding; elsewhere
  it appears only while overflowing.
- 3px is the owner's chosen thickness (gate-1 revision 9: 2px proved too thin to see
  confidently, 4px still hard to grab), down from spec 087's 5px.
- Brightening while scrolling needs the small delegated scroll listener the owner chose; without
  it, wheel/keyboard scrolling would stay at the dim resting tone.
- The morph (owner's gate-1 change) runs 200 ms on the product's `--ease` token, both ways, on
  scroll-activity only. Thumb hover keeps today's instant rule (owner's second gate-1 choice,
  over JS hit-testing for a thumb-specific morph and over the pane-hover revision that
  brightened on entering a pane). Engines without `color-mix()` keep today's instant active
  swap on scroll (fallback gate in FR-003); standard-properties engines keep the resting
  tone only, as today.
- Revisions 3–4 (grab strips: 10px/8px, then 5px with a centred painted 3px) were reverted by
  the owner at revision 5 in favour of a flat 4px thumb with the reserved-space float kept —
  no transparent thumb borders, no hover widening. Edge-to-edge panes stay flat 3px
  lane-only — padded out only if the owner later asks.
- The grab assist (revision 10) is deliberately narrow: LTR, mouse/pen, primary button,
  level with the thumb, never on interactive descendants, never on the painted lane — every
  other press keeps today's behaviour byte-for-byte.
- The resting tone's contrast band drops from spec 087's 1.99/1.83 to 1.27 (light) / 1.25
  (dark) at revision 16 (owner: slightly dimmer again) — still findable at 3px, deliberately quieter;
  hexes `#E0DBCF` / `#2A2721`.
- Pages and sheets that do not load the design tokens (legacy Fomantic surfaces) keep their
  current drawing, as under spec 087.
- The preview's CSS/JS edit is made in this worktree first and measured live; it stays
  uncommitted until Fold (the spec 244 precedent).
- `bump: patch` is expected (user-visible drawing change); the formal declaration is made at
  Plan per VER-03.

## Clarifications

### Session 2026-12-10

- Q: When a scrollbar appears or disappears, what should the content do? → A: The owner first
  picked a true floating overlay (no lane ever), then asked how risky a hand-rolled JS
  replacement would be. After the risk was priced (21+ surfaces, dynamic swaps, a missed surface
  would have no visible bar) and the hybrid elaborated with a drawing, the owner chose the
  hybrid native float: padded panes float the lane over their padding, edge-to-edge panes keep
  a thin lane.
- Q: Bar/lane thickness? → A: 3px (owner slider, today 5px).
- Q: How dim at rest? → A: Also brighten while scrolling — a delegated scroll listener brings
  the thumb to today's hover tone during and briefly after scrolling, not only on hover.
- Q: How high is the risk of replacing native scrollbars with a hand-rolled JS one? → A:
  Answered high with the surface count and failure modes; the owner then approved trying the
  hybrid instead.
- Gate 1 revision 2026-12-10: the owner asked for the dim↔active change to morph rather than
  swap instantly. Probes in Chromium: transitions on the scrollbar pseudo-element snap for
  colour, opacity and pseudo-set custom properties; a registered custom property transitioned
  on the scroller element and read through the thumb's `color-mix()` interpolates smoothly
  both ways. The spec was revised (FR-002/003, SC-003, Motion) and the preview re-measured —
  mid-morph samples strictly between the tones on all twelve panes — before re-presenting
  gate 1. Morph duration is the product `--ease` (200 ms); reduced motion zeroes it.
- Gate 1 revision 2 2026-12-10: the owner asked why the thumb brightened on entering the
  pane rather than on hovering the thumb itself. Answered: Blink transitions nothing on the
  scrollbar pseudo-element (measured), so a morph must be driven from the pane element, and
  CSS hover at element level is the whole pane — there is no selector for element-by-thumb
  hover. Offered JS hit-testing (thumb-specific morph), pane-hover (kept), or today's instant
  thumb-hover rule with morphing scroll. The owner chose instant thumb hover + morphing
  scroll; FR-002/SC-003/UI-UX revised accordingly and the preview re-probed.
- Gate 1 revision 3 2026-12-10: the owner reported they could not grab the 3px scrollbar in
  the preview. Probed in classic-scrollbar Chromium: a 10px (8px dock/picker) reserved strip
  with only 3px painted (transparent thumb border, `background-clip: padding-box`) is
  draggable anywhere across the thumb's length (60px strip drags moved `scrollTop` 293–393px
  on the isolated and preview panes), with insets unchanged. The owner chose the wide grab
  strip over reverting to a flat 5px or keeping flat 3px; FR-001/004, SC-001/002 and UI/UX
  revised, preview rebuilt and re-probed (drag + insets).
- Gate 1 revision 4 2026-12-10: the owner resized the strip to just 5px with the painted 3px
  centred in it (1px clear each side so the capsule does not look clipped), widening to both
  sides on thumb hover. Implemented as 1px transparent thumb borders (0 on hover) with the
  5px give-back on every inventoried pane; re-probed — drags centred in the strip moved
  `scrollTop` 326/369/312/293 (panel/editor/dock/sheet), insets unchanged, lanes compute 5px.
  (Superseded by revision 5.)
- Gate 1 revision 5 2026-12-10: the owner reverted the strip entirely — flat 4px scrollbar,
  painted thumb filling its lane, no transparent borders or hover widening — keeping the
  reserved-space float inside padded panes so content still never shifts (the fork between
  reserved-space and no-reservation was put to the owner explicitly; reserved space chosen).
  Rebuilt and re-probed: lanes compute 4px on all twelve panes, insets unchanged, flat-4px
  drags moved `scrollTop` 326/369/312/293.
- Gate 1 revision 6 2026-12-10 (post-Fold tuning, owner request on the live branch server):
  shorten the dim delay after rest — the scroll-activity window drops from 1000ms to 300ms
  (fully dim ~500ms after scrolling stops: 300ms window + 200ms morph), verified live
  (mid-morph +80ms, active +280ms, rest by +600ms). FR-003, US1/AC2, entities, UI/UX, research
  D005 and folded `reading/R78` updated; morph E2E timings adjusted to the shorter window.
- Gate 1 revision 7 2026-12-10 (post-Fold tuning, owner request on the live branch server):
  shorten the dim delay again — idle window 300ms → 100ms. Live probe: peak ~75% toward the
  active tone at +50–100ms (the 200ms morph is cut short by the window expiring), fully dim
  by ~+250ms. FR-003, US1/AC2, entities, UI/UX, research D005 and folded `reading/R78`
  updated; morph E2E now asserts the pulse peak region and the ~300ms return to rest.
- Gate 1 revision 8 2026-12-10 (post-Fold tuning, owner decision on the live branch server):
  even 4px still could not be grabbed, so the owner spent the thinness instead — flat **2px**
  everywhere, reserved-space float kept with padding-right = today's + 3px (overflowing boxes
  unchanged). Synthetic-precision drags still register in Chromium (326/369/312/293), but the
  owner accepts wheel/keyboard as the practical paths. FR-001/004/005, SC-001/006, UI/UX,
  research D001/D002 and folded `reading/R78` updated.
- Gate 1 revision 9 2026-12-11 (post-Fold tuning, owner decision on the live branch server):
  2px → flat **3px** (2px too thin to see confidently; 4px still hard to grab). Padding
  compensation +3px → +2px keeps today's overflowing boxes exact; re-probed insets unchanged,
  synthetic drags still register (326/369/312/293). FR-001/004/005, SC-001/006, UI/UX,
  research D001/D002 and folded `reading/R78` updated.
- Gate 1 revision 10 2026-12-11 (post-Fold tuning, owner decision): the owner reported the
  grabbed thumb feeling frictional/snappy. Measured: positional lag ≤1px with/without morph
  and JS (classic Chromium), and the owner's browser paints classic always-visible thumbs —
  so the cause is near-misses on the 3px target reading as track-click page jumps. The owner
  chose a JS grab-assist strip (10px beside the painted thumb, level with it, off interactive
  content) over accepting thin-only scrolling or widening back to 5px. Probed: strip drag →
  `scrollTop` 326 (identical to native), strip press-only → 0 (no jump), painted-lane drag →
  326 (native intact). FR-008 amended with the assist exception; `reading/R78` updated.
- Gate 1 revision 11 2026-12-11 (post-Fold tuning, owner decision): the owner reported the
  grabbed thumb still feeling snappy/frictional after the assist. Measured lag is ≤1px in
  every mode (native, assist, morph on/off) and the owner's browser paints classic
  always-visible thumbs, ruling out overlay spring physics; the remaining app-side cause is
  the 200ms colour morph trailing the drag. The owner chose snap-while-dragging: pointerdown
  on lane or strip marks the pane `is-dragging` (morph duration 0) until release. Probed:
  thumb at full active within 30ms of an assist drag start; morph and rest return intact
  after release. FR-002 updated; `reading/R78` updated.
- Gate 1 revision 12 2026-12-11 (post-Fold tuning, owner report: friction persists on the
  tatib sidebar and reading page after revision 11): diagnosed by measurement — tracking lag
  ≤1px everywhere, but a tatib page drag took 6853ms wall for 20 probe steps against 1040ms
  with `scrollbars.js` blocked or transitions killed. Cause: the universal
  `transition: --scroll-dim` plus the class on `<html>` animated an inherited custom property
  across the whole document per frame during the morph. Fix: transition scoped to inventoried
  scrollers (panes still morph), document thumb snaps via a direct rule. Re-probed: 1008ms —
  parity with JS blocked. Class renamed `is-scrolldragging` to avoid the tatib reorder's
  existing `is-dragging` hook in `reading.js`.
- Gate 1 revision 13 2026-12-11 (post-Fold fix, owner report): the service entry sidebar
  showed no scrollbar. Diagnosed live: tatib entries run in the chapters column in song mode,
  where the base `.ch__body` rule hides the bar (chevron design, spec 004) and song mode also
  forces the chevrons off — neither affordance. The owner chose the real bar over restored
  chevrons. Scoped override paints the shared 3px bar in song mode only; chapter mode and
  the mini sidebar are unchanged. Verified live (computed display block/3px, chevrons still
  off) and pinned in the design + E2E suites.
- Gate 1 revision 14 2026-12-11 (post-Fold tuning, owner request): dimmer resting tones —
  light `#C9C3B2` (1.62:1) → `#DAD5C7` (1.35:1), dark `#3A372F` (1.56:1) → `#2F2C26` (1.34:1);
  hover/active tones unchanged. Probed computed rest colours live (light 0.855/0.835/0.780,
  dark 0.184/0.173/0.149); design-band pins and morph E2E updated.
- Gate 1 revision 15 2026-12-11 (post-Fold tuning, owner request): resting tones one notch
  dimmer — light `#DAD5C7` (1.35:1) → `#DDD8CB` (1.31:1), dark `#2F2C26` (1.34:1) →
  `#2C2924` (1.28:1); hover/active unchanged. Probed computed rest colours live (light
  0.867/0.847/0.796, dark 0.173/0.161/0.141); design-band pins and morph E2E updated.
- Gate 1 revision 16 2026-12-11 (post-Fold tuning, owner request): resting tones one notch
  dimmer again — light `#DDD8CB` (1.31:1) → `#E0DBCF` (1.27:1), dark `#2C2924` (1.28:1) →
  `#2A2721` (1.25:1); hover/active unchanged. Probed computed rest colours live (light
  0.878/0.859/0.812, dark 0.165/0.153/0.129); design-band pins and morph E2E updated.
- Gate 1 revision 17 2026-12-11 (post-Fold tuning, owner request): hover/active tones one
  notch brighter — light `#948F85` (2.95:1) → `#918B82` (3.10:1), dark `#65615A` (3.02:1) →
  `#69645A` (3.16:1); resting tones unchanged. Probed computed active colours live (light
  rgb(145,139,130), dark rgb(105,100,90) via thumb hover); design-band pins and morph/snap
  E2E active asserts updated.
- Zero open clarification markers remain; no question was skipped.
