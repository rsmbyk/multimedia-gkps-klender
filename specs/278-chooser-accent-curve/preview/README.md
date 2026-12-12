# Preview — Generate chooser accent curve

Preview: `specs/278-chooser-accent-curve/preview/index.html` — a static page built from the
real spec 266 modal markup and the slice's `generate.css` rule. Ops A is chosen (accent),
Ops B is the pending selection, Ops C is unchosen. The live `/tatib/332/` in this database
opens the service list, not the Generate modal, so the preview is static; the e2e drives the
real page.

## How to drive it

1. Open the file above. The modal shows three rows: Ops A chosen, Ops B pending, Ops C unchosen.
2. Use the dark/light picker to compare both themes. Only Ops A draws the accent.
3. The accent is a 3px left border on a full-size layer, so it curves with the row's 10px
   corner at the top and bottom; Ops B/C draw nothing.
4. The e2e (`tests/e2e/test_tatib_templates.py`) drives the real page: choose an option,
   confirm, reopen, and read the chosen row's `::before` geometry.

## States in this preview

- Ops A chosen — accent on, name in the accent ink at weight 700.
- Ops B pending selection — accent off, own accent tint/border.
- Ops C unchosen — accent off, neutral row.
- Dark and light themes; the token values change, the construction does not.

## Measured numbers

At 1440×900, preview row `440 × 63.40625` at `(540, 191.3906)`; before border box
`440 × 63.4062`, border `[0,0,0,3]px`, radius `10px`, background `rgba(0, 0, 0, 0)`:
- Ops A: opacity 1, accent `rgb(28, 92, 60)` light / `rgb(124, 156, 240)` dark.
- Ops B: opacity 0, no painted accent; pending tint/border unchanged.
- Ops C: opacity 0, no painted accent.

The live modal row is `531 × 80.2031`; the before box equals the row box within 0.5px. The
notification toast is `560 × 65.38` with the same 3px/10px construction; the left-edge
profile matches within 1px at both corners (preview pixel profile: accent starts at x+4 at
the row top and reaches x+0 by y+10, then tapers at the bottom).

## Files

- `static/styles/design/generate.css` — the new `.choose__item` / `::before` rule
  (uncommitted in the slice worktree).
- `tests/e2e/test_tatib_templates.py` — `test_chooser_accent_curves_with_the_row_corner`.
- `preview/index.html` — this static preview (real modal markup + the slice rule).
- `spec.md` / `plan.md` / `tasks.md` / `analysis.md` / `checklists/requirements.md`.

The preview is static because the live route in this database opens the service list; the
e2e is the real-page evidence.
