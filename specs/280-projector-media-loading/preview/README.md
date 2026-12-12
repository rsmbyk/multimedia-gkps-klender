# Preview — projector media loading indicator

Preview: `specs/280-projector-media-loading/preview/index.html` — six static stage panels
built from the real projector screens markup (`projector.html` media boxes),
`static/styles/design/tokens.css` and `static/styles/design/projector.css`, with the
proposed ring rules appended to the copied sheet in `preview/assets/projector.css` as the
slice specimen. It is a static comparison page, not a second app; the e2e drives the real
projector with held companion responses.

## Panels

1. **Image loading** — ring centred in the image box; picture and glyph hidden.
2. **PDF / slides loading** — the same ring in the PDF box.
3. **Audio loading** — ring in place of the hidden player.
4. **Video loading** — ring centred on the play button's seat; the button is hidden with
   its 58px box preserved (`.is-loading`).
5. **Missing file** — the existing 80px glyph alone; the ring span is `hidden`.
6. **Image ready** — the fitted picture; the ring span is `hidden`.

## How to drive it

1. Open `preview/index.html` directly.
2. Read each panel's caption. Panels 1–4 show the pending state; 5–6 show the settled
   replacements with no ring.
3. Press **Reduced-motion specimen**: every ring stops rotating (the real page does this
   under `prefers-reduced-motion`, per the appended rule).

## Measured numbers (specimen values, measured live by the e2e at the same numbers)

- Ring: **44 × 44 px**, **3 px** border, track `var(--whisper)`, arc `var(--quiet)`,
  radius 50% — the `.cue-loading` treatment at stage size.
- Spin: `goto-load-spin`, **800 ms linear infinite**; `animation: none` under
  `prefers-reduced-motion`.
- Seat: `position: absolute; inset: 0; margin: auto` in a `position: relative` media
  box — centred on the box's middle, the same seat as the missing glyph. No transform
  centring, which the spin would override.
- Video play button while loading: `visibility: hidden`, 58 × 58 px box preserved.

## Files

- `preview/index.html` — this static preview.
- `preview/assets/projector.css` — copy of the projector sheet plus the appended slice
  specimen rules (the implementation adds the same rules to
  `static/styles/design/projector.css`).
- `preview/assets/tokens.css` — copy of the design tokens.
