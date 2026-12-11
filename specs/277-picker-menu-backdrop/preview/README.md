# Preview — picker menu backdrop

Live preview: `http://127.0.0.1:8766/tatib/332/` — the worktree `feat/277-picker-menu-backdrop`
served with the patch and a fresh `collectstatic`. The page is the real Tata Ibadah service page
with the real entry modal and picker code; the change is the only difference from `develop`.

## How to drive it

1. Open the URL above. The service is on the dark rail by default.
2. Click **Add Passage** to open the entry modal; the Book filter is already open for a new
   passage (spec 272).
3. **Book** — the filter menu opens with half the modal's scrim behind it.
4. Choose **Matius** (or type in the filter), then open **Chapter** — the plain dropdown carries
   the same half scrim.
5. Open **Song** — the same component and scrim.
6. Click the rail **Day/night mode** button to compare light. In light the menu scrim is
   `rgba(20, 20, 18, .26)`; in dark it is `rgba(0, 0, 0, .34)` — half the modal's `.52`/`.68`,
   same RGB.
7. For reduced motion, set the OS/browser to reduce motion and reopen a picker: the scrim appears
   with no fade.
8. Press **Escape** or click outside a menu: only the menu closes; the modal stays open. Click
   an option: the menu closes and the field updates.

## States in this preview

- Book filter (search) — open and closed.
- Chapter dropdown — open and closed.
- Song picker — open and closed.
- Light theme and dark theme.
- Reduced motion (`animation: none` on the scrim; the scrim colour is unchanged).
- Narrow viewport (the menu is capped to the viewport by the existing rule; the scrim covers the
  viewport).
- Menu flipped above the trigger (the scrim still covers the viewport).

The menu's own hover / active / focus / selected states are the picker's existing states; this
slice does not change them.

## Measured numbers

At 1440×900, before/after (same clip, modal region):

- Light: mean luminance `59765.6` (no backdrop) → `33115.9` (full, d1d07caa) → `39667.3` (half, rev. 2).
- Dark: mean luminance `7812.6` → `2638.93` → `3443.08`.
- The book menu box is unchanged: `431 × 462.125` at `(502, 429.875)`; the dialog is
  `480 × 388.75` at `(480, 255.625)`.
- The menu's computed `::backdrop` is half the dialog's in both themes — light
  `rgba(20, 20, 18, 0.260784)` vs dialog `rgba(20, 20, 18, 0.52)`; dark
  `rgba(0, 0, 0, 0.339216)` vs `rgba(0, 0, 0, 0.68)` — same RGB, half alpha (8-bit quantized);
  reduced motion reports `animation: none`, `duration: 0s` and keeps the half colour.

## Files

- `static/styles/design/components.css` — `.editor__picker-menu::backdrop` uses
  `color-mix(in srgb, var(--backdrop) 50%, transparent)` with the 190ms animation, plus the
  reduced-motion override.
- `tests/e2e/test_entry_pickers.py` — `test_picker_menu_backdrop_is_half_the_modal_scrim`.

The preview is live, so it shows the real fetch/render path; nothing here is a static replica.