# Research: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md` (Accepted at gate 1, 2026-12-10, revision 5)
**Unknowns remaining**: 0

## D001 — Flat 3px everywhere; the grab-strip revisions are reverted (revisions 5–9)

- **Decision**: the lane and the painted thumb are one flat 3px on every surface the shared
  drawing covers. No transparent thumb borders, no centred painted strip, no hover widening.
  (Originally flat 4px at revision 5; 2px at revision 8 after finding even 4px hard to grab;
  3px at revision 9 — 2px too thin to see confidently, wheel/keyboard the practical paths.)
- **Rationale**: the owner iterated at gate 1 — 3px flat (ungrabbable in the preview), a 10px
  grab strip, a centred 3px-in-5px strip, then flat 4px — and at revision 8 chose flat 2px
  with the reserved-space float kept, accepting that a 2px thumb is effectively ungrabbable
  (synthetic-precision drags still register in Chromium: 60px drags moved `scrollTop`
  326/369/312/293, but a real pointer needs wheel/keyboard) in exchange for the softness
  originally asked for. Revision 9 moderated that to 3px (2px too thin to see confidently).
- **Alternatives considered**: flat 3px — rejected by the owner after hitting the grab problem
  in the preview; 10px/8px and centred-5px strips — probed and reverted by the owner; flat 5px
  (today) and flat 4px — rejected as not soft enough once grabbing was given up.
- **Provenance**: `owner decision` at gate 1 revisions 3–8; classic-mode drag probes on the
  preview panes.

## D002 — Reserved-space float stays on padded panes (3px lane, +2px padding)

- **Decision**: each inventoried padded scroller reserves a stable 3px gutter inside its right
  padding, set to today's padding + 2px (the lane's 5px→3px shrink returned): panel list
  10→12px, editor body 22→24 (loading 24→26), date calendar 12→14, preview body 22→24 (audio
  26→28, video 22→24; narrow 20→22 and 16→18), picker options right padding 8→10 (boxes per
  spec 244), Transfers 22→24, rail menu 12→14, generate form 26→28 (narrow 16→18), chooser
  12→14, dock body 8→10, keysheet 14→16, projector sheet 24→26, find panel 16→18. (At
  revision 5 these were today's +1px for a 4px lane; revision 8's 2px lane made it +3px;
  revision 9's 3px lane makes it +2px.) The large-editor and generate-dialog `.editor__content` variants
  (`overflow: hidden`) override the gutter back to `auto` so they reserve nothing.
- **Rationale**: with the lane reserved inside existing padding, content boxes are identical
  whether or not a bar paints (probed: every pane's first-row inset Short vs Long is unchanged
  in both states; `clientWidth` is before−4 and constant). The +1 (not −4) arithmetic keeps
  today's *overflowing* boxes pixel-identical in classic browsers — today's padding + 5px lane
  equals the new padding +2 + 3px lane — which is the geometry specs 152/244 and the existing
  E2E pins measure; a fitting pane sits 5px narrower than today's fitting layout, the reserved
  lane. (Corrected during Implement: the first build gave back only the new 4px, which widened
  overflowing panes by 5px against those pins — see converge.md F1.) This is the owner's
  original "view does not shift" requirement, kept after the explicit fork at revision 5.
- **Alternatives considered**: no reservation (restore today's paddings) — put to the owner at
  revision 5 and not chosen, since it reintroduces the 4px toggle jump; negative-margin
  widening per pane — the spec 152/244 pattern, unnecessary where the scroller's own padding
  can carry the gutter.
- **Provenance**: `owner decision` at the revision-5 fork; preview probes (insets + client
  widths on twelve panes); spec 152/244 precedent for the already-floated surfaces.

## D003 — Resting tones: `#E0DBCF` (1.27:1) light, `#2A2721` (1.25:1) dark; hover unchanged (revision 16)

- **Decision**: `--scroll-thumb` becomes `#E0DBCF` / `#2A2721` (revision 16; originally
  `#C9C3B2` / `#3A372F` at revision 1); `--scroll-thumb-hover` becomes `#918B82` / `#69645A` at revision 17 (was kept at
  `#948F85` / `#65615A` until then).
- **Rationale**: spec 087's resting band (1.99/1.83) was "softer, but still visible"; the owner
  asked for dimmer at rest, and 1.62/1.56 (later 1.35/1.34 at revision 14, 1.31/1.28 at revision 15 and 1.27/1.25 at revision 16,
  owner-requested dimmer still) keeps the capsule clearly readable against canvas
  while visibly quieter. Ratios computed from the tokens (WCAG luminance, same formula as
  `tests/test_design_scrollbars.py`).
- **Alternatives considered**: keeping today's resting hex and dimming by opacity — rejected
  because Blink does not transition thumb opacity (measured) and a translucent thumb over the
  track would vary with what's beneath it; a still-dimmer band (~1.3:1) — rejected as no
  longer clearly visible at 4px.
- **Provenance**: owner request ("dim slightly when at rest"); contrast computation at Plan.

## D004 — The morph runs on the scroller element via a registered custom property

- **Decision**: `@property --scroll-dim` (`<percentage>`, initial 100%, inherits) is registered
  in `tokens.css`; the thumb paints `color-mix(in srgb, var(--scroll-thumb) var(--scroll-dim,
  100%), var(--scroll-thumb-hover))` (with a plain-token fallback line before it); a
  `transition: --scroll-dim var(--ease)` on the scroller elements morphs it over 200ms both
  ways; `prefers-reduced-motion` zeroes the duration; an `@supports not (background:
  color-mix(...))` gate restores today's instant on/off swap where `color-mix()` is missing.
- **Rationale**: measured in Chromium — transitions on the scrollbar pseudo-element snap for
  `background-color`, `opacity` and pseudo-set custom properties alike, while the same
  property transitioned on the originating element interpolates the thumb smoothly (linear
  probe: 0.788 → 0.731 → 0.673 → 0.580 over 300ms; product ease on the preview panes: strictly
  between the tones at +100ms, active at +350ms, rest again after idle+morph). No inventoried
  scroller carries its own `transition` declaration (grepped), so the universal declaration in
  the shell sheet is not overridden where it matters; dock/projector sheets declare it on their
  three scrollers explicitly.
- **Alternatives considered**: JS rAF colour interpolation — rejected as needless machinery
  once the CSS path proved out; transition on the pseudo — measured snap, rejected.
- **Provenance**: research probes (morph270 series, Chromium 158 headless + locator hover).

## D005 — Scroll-activity marking: one delegated capture listener, 100ms window (D005 as revised at revisions 6–7)

- **Decision**: `static/web/scrollbars.js` adds `is-scrolling` to the scrolling element (or
  `documentElement` for document scroll) on capture-phase `scroll` at `document`, refreshing a
  per-element `WeakMap` timer that removes the class after 100ms (shortened 1000ms → 300ms → 100ms at revisions 6–7 on the owner's live-preview requests; the thumb pulses part-way bright and is fully dim ~300ms after scrolling stops). Loaded in the reading base,
  the dock page and the projector page.
- **Rationale**: `scroll` does not bubble, but capture listeners on ancestors receive every
  pane's scroll (probed: capture fired, bubble did not), so one wiring serves panels swapped
  in by fetch with no per-panel init — the failure mode the frontend rules warn about. The
  class carries `--scroll-dim: 0%`; removing it morphs back.
- **Alternatives considered**: per-scroller listeners — rejected (dynamic swaps); `wheel`/
  `touchmove` listeners — rejected (keyboard and programmatic scrolling fire `scroll` but not
  wheel; the dock's following mode scrolls programmatically and should brighten too).
- **Provenance**: research probe (capture listener count); owner choice at Clarify ("also
  brighten while scrolling").

## D006 — Thumb hover stays instant and thumb-specific; pane hover does not brighten

- **Decision**: `:hover` on the thumb pseudo paints `--scroll-thumb-hover` directly, as today.
  No pane-level `:hover` rule sets the morph variable.
- **Rationale**: the owner asked why entering a pane brightened its thumb (revision 2's
  pane-hover design) and chose instant thumb hover + morphing scroll over JS hit-testing a
  thumb-specific morph. Probed: mid-morph, thumb hover snaps the thumb to `rgb(148,143,133)`
  within 30ms (panel list, dock body); hovering the pane away from the thumb leaves it at rest
  on every probed pane.
- **Alternatives considered**: JS pointer hit-testing against the computed thumb rect —
  declined by the owner (calculated zone can drift from the painted thumb in overlay-painted
  browsers); pane hover — declined by the owner after seeing it in the preview.
- **Provenance**: `owner decision` at gate 1 revision 2; hover probes.

## D007 — Deliberately hidden bars stay hidden and reserve nothing

- **Decision**: mini sidebar (`.panel__body` in mini mode: explicit `scrollbar-gutter: auto`),
  chapter rail, bait strip, edit toasts and the preview tabs keep today's hidden-bar rules
  untouched.
- **Rationale**: folded behaviour (vault ui-contract: mini/chapter exceptions hold; spec 243
  chevrons). The stable gutter on `.panel__body` would otherwise reserve 4px in mini mode
  where the bar is display-none, shifting the centred tiles.
- **Alternatives considered**: letting the gutter reserve in mini — rejected (tiles must stay
  centred; the mini bar is hidden by design, not absent).
- **Provenance**: research (mini rule read at Plan; existing design test pins the hidden
  rules); preview probe of mini state is by inspection of the unchanged declarations.

## D008 — Textareas and unlisted scrollers are edge cases (FR-005), lane-only at 4px

- **Decision**: textareas (`.editor__field textarea`, 10px right padding) and any scroller not
  inventoried (Fomantic menus, the legacy `.scrolling.fillRemaining`) keep the universal flat
  4px lane with no gutter reservation; their toggle shift is at most 4px.
- **Rationale**: textareas are replaced elements whose gutter behaviour was not probed, and
  their padding is text inset, not pane padding to borrow; unlisted scrollers have no padding
  contract to swap against. Both still get the dim/morph/active drawing from the universal
  rule and the delegated listener.
- **Alternatives considered**: swapping textarea padding too — rejected as unprobed surface
  for a contained ≤4px shift inside a field.
- **Provenance**: research (textarea rule read at Plan; inventory sweep of overflow rules).

## D009 — The projector find panel joins the shared drawing

- **Decision**: `.projector-find` gains the same scrollbar block as `.entry-list` (4px lane,
  transparent track, no steppers, gated standard properties, morph/active rules) plus the
  stable-gutter padding swap (16→12px).
- **Rationale**: probed before-state: the find panel computed lane `auto` with a transparent
  computed thumb — it painted the platform bar, the only inventoried surface doing so. FR-009
  already names it; the probe confirmed the gap and the fix (after: lane 4px, inset 17px
  border-inclusive unchanged).
- **Alternatives considered**: leaving it platform-drawn — rejected (FR-001 covers the
  projector page's surfaces; a platform bar there undercuts the shared drawing).
- **Provenance**: research probe (before/after computed lane on the preview's find demo).

## D010 — Tests: design-contract pins updated, E2E pins updated, morph/drag proven in browser

- **Decision**: `tests/test_design_scrollbars.py` pins move to the new drawing (4px, new resting
  hexes and ratios 1.27/1.25) and gain assertions for the gutter swaps, the morph wiring
  (`@property`, element transition, `color-mix`, `is-scrolling`, no pane-hover rule) and the
  find panel's rules. E2E updates: the spec-087 scrollbar class in `test_reading.py` (occupied
  width 5→4, surface-probe column 5px→4px), the projector sheet assertions in
  `test_projector_keys.py` (width `4px`, thumb computed colour in the harness's format), and a
  run of the picker-menu and song-modal scrollbar modules to confirm their seating numbers with
  the thinner lane. New browser evidence: a morph scenario (thumb between tones mid-scroll,
  active after, rest after idle) and a thumb-drag scenario in the reading scrollbar class.
- **Rationale**: the repo declares user-visible acceptance as Playwright E2E through
  `LiveServerTestCase` (classic scrollbars forced there), while stylesheet contracts are pinned
  by parsing tests. The preview probes already proved the geometry numbers; the E2E rows make
  them durable. Three design tests are red right now by design (the width pin and two resting
  pins) — Implement turns them green with the new values, per TDD (failing test first for the
  behaviour rows; the CSS itself is the preview material already measured).
- **Alternatives considered**: leaving E2E pins at 5px — impossible, they assert the old
  drawing; screenshot comparison — not a verification method here (computed geometry is).
- **Provenance**: research (test inventory grepped at Plan; repo TDD scope note in
  `docs/PROCESS.md`).

## D011 — Static preview remains sufficient; no live route added

- **Decision**: the two static preview pages (real classes/sheets, hand-toggleable states) stay
  the preview of record; no Django route is added for preview.
- **Rationale**: SDD-06 static tier fits — the slice changes CSS/JS drawing over existing
  markup and fetches nothing server-rendered. Live-path evidence comes from the targeted E2E
  scenarios against the real shell at Implement.
- **Alternatives considered**: a live preview route — rejected as a duplicate surface for a
  change a static page reproduces state-for-state.
- **Provenance**: research (SDD-06; the accepted gate-1 preview).

## D012 — Patch bump, stamped at delivery

- **Decision**: `bump: patch`; `VERSION` reads `1.38.3` at Plan, so the target is `1.38.4`,
  re-checked against `origin/develop:VERSION` immediately before the pre-merge stamp (a sibling
  slice may take 1.38.4 while this pack is open).
- **Rationale**: a user-visible drawing change to existing behaviour maps to patch (VER-10);
  no capability is added (R78 records existing surfaces' drawing). The grammar applies the bump
  in the pre-merge commit, not at Plan (C-SDD-VER).
- **Alternatives considered**: `bump: none` — rejected because the bar's width, tones and
  motion are user-visible; `minor` — rejected because no new capability ships.
- **Provenance**: research (`VERSION` read at Plan; spec Assumptions already expected patch).

## D013 — Delivery chronology and the board move stay with the owner

- **Decision**: no commit before Fold; the first commit carries pack, code, card and capability
  delta together; merge follows the closing report; nothing is pushed without a separate word.
  The card stays in Speccing until the owner promotes it to Ready (BRD-04, per spec 268's
  D008); its GitHub anchor issue is created when it enters Ready (BRD-10).
- **Rationale**: C-SDD-GIT, GIT-06/07 and BRD-04/10 bind this repo.
- **Alternatives considered**: committing at gate 1 — rejected by the no-commit-before-Fold
  rule; moving the card to Ready at gate 1 — rejected because only the owner promotes it.
- **Provenance**: research (`docs/PROCESS.md`, C-SDD-GIT, C-SDD-BOARD; spec 268 D008).

## D014 — Grab assist: a 10px strip beside the thumb drags proportionally (revision 10)

- **Decision**: `scrollbars.js` also handles primary-button pointerdowns in the 10px strip at a
  scroller's right edge (left of the painted lane), level with the thumb, not on interactive
  descendants, mouse/pen only, LTR only: it captures the pointer on the scroller and maps
  pointer travel through the thumb's travel range to `scrollTop`. Presses on the painted lane
  are left to the native drag; a `mousedown` guard suppresses the native track-click under an
  assisted grab.
- **Rationale**: the owner reported snappy friction when grabbing/moving the 3px thumb on the
  live preview. Measured: positional tracking is exact (≤1px lag at 15px steps, with/without
  morph and JS), and the owner's browser paints classic (always-visible) thumbs, ruling out
  Fluent overlay spring physics — leaving near-misses on the 3px target (track-click page
  jumps) as the cause. Probed on the preview: strip drag → `scrollTop` 326 (identical to the
  native lane drag), press-only in the strip → 0 (no jump), painted-lane drag → 326 (native
  intact). On padded panes the strip sits in padding clear of row buttons.
- **Alternatives considered**: widening the painted thumb — rejected repeatedly by the owner
  (3px settled at revision 9); accepting wheel/keyboard only — the owner's fallback, declined
  in favour of the assist when offered at revision 10; full custom scrollbar — priced at
  Clarify, rejected.
- **Provenance**: `owner decision` at revision 10; lag/assist probes on preview + live shell.

## D016 — Snap bright while dragging (revision 11)

- **Decision**: a pointerdown on the painted lane or in the grab strip marks the scroller
  `is-dragging`; CSS zeroes `--scroll-dim`'s transition duration under that class, so the
  thumb is instantly at the active tone for the drag's length. Release/cancel/blur clears it;
  wheel/keyboard scrolling keeps the 200ms morph.
- **Rationale**: the owner reported persistent snappy friction when grabbing/moving the thumb
  even with the assist. Measured exhaustively: positional lag ≤1px at 16ms sampling in every
  mode (native/assist × morph on/off/no-JS), zero spring drift after release, and the owner's
  browser confirmed classic always-visible thumbs (no Fluent overlay physics). The remaining
  app-side effect is the 200ms colour morph trailing the movement, which reads as resistance.
  Probed: thumb at full active (`rgb(148,143,133)`) within 30ms of an assist drag start,
  `is-dragging` cleared on release, resting tone restored after idle+morph.
- **Alternatives considered**: shortening the morph globally to 120ms — offered, not chosen
  (trail remains, just shorter); accepting measured-exact mechanics — declined by the owner.
  Residual feel after this change, if any, is pointer amplification (long-list thumb travel)
  and OS pointer acceleration, neither stylesheet-addressable.
- **Provenance**: `owner decision` at revision 11; lag probes (draglag270, dragfine270,
  assistfine270, snap270) + owner's classic-painting confirmation.

## D017 — Scope the morph transition to scrollers; document thumb snaps (revision 12)

- **Decision**: `transition: --scroll-dim` is declared only on the inventoried scrollers
  (shell list in `components.css`, dock pair, projector trio), never universally and never on
  `:root`. The document thumb brightens via a direct `background` rule under
  `:root.is-scrolling` (snap, no animated inherited property at the root).
- **Rationale**: measured on the tatib reading page (16008px document, 2134 stage elements):
  a 20-step thumb drag took 6853ms wall with the universal transition + root morph, vs 1040ms
  with `scrollbars.js` blocked and 1037ms with all transitions killed — the inherited
  property animated on `<html>` restyled the entire document every frame of the 200ms morph.
  After scoping: 1008ms (parity with blocked). Panes keep the morph (their transition lives
  on the scroller element, subtree-sized restyle only). This, plus 20× amplification on the
  page (40px thumb over 15208px range) and 6× on the tatib panel, is the localised friction
  the owner reported; tracking lag itself measured ≤1px in all modes.
- **Alternatives considered**: keeping document morph with a cheaper trigger — none exists:
  any inherited-property animation at the root has whole-document subtree scope; a
  JS-rAF colour lerp for the document thumb only — rejected as machinery for one bar that
  snaps acceptably (it brightens on scroll and dims after the window, just instantly).
- **Provenance**: research probes page270f (wall-time isolation), dragfine270/assistfine270
  (lag exoneration); owner report localising friction to tatib sidebar + page.

## D018 — Song-mode second sidebar paints its bar (revision 13)

- **Decision**: scoped override `:root[data-ch-mode="song"] .ch__body` shows the shared 3px
  bar (`display: block` + `scrollbar-width: thin` for the standard-properties path); chapter
  mode keeps the hidden bar + chevron buttons; song-mode chevrons stay off as today.
- **Rationale**: measured live on a tatib service: the entries list (`.ch__body`, song mode)
  scrolls 3158px behind a 720px pane with computed scrollbar `display: none` and both
  chevrons `display: none !important` despite carrying `show` — the spec-004 combination of
  chapter-rail bar suppression + song-mode chevron suppression left no affordance. Both rules
  date to spec 004 (#261); not a spec-270 regression. The owner chose the real bar (matching
  the first sidebar) over restored chevrons.
- **Alternatives considered**: chevrons in song mode — declined by the owner; leaving
  wheel-only — declined (the report that prompted this).
- **Provenance**: `owner decision` at revision 13; live computed-style probe (chbar270).

## Open

None. Thickness (4px), reserved-space float, morph, thumb-hover trigger and the strip revert
were all closed by owner answers at Clarify and gate-1 revisions 1–5; the remaining
per-pane padding/gutter arithmetic is inventoried in D002 and probe-verified, so no question
is deferred to Tasks.
