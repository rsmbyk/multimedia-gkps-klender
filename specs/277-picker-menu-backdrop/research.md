# Research: Picker menus inside the entry modal get the modal's backdrop

**Spec**: `specs/277-picker-menu-backdrop/spec.md`
**Unknowns remaining**: 0

## D001 — CSS-only `::backdrop` on the existing picker menu

- **Decision**: add `.editor__picker-menu::backdrop { background: var(--backdrop); animation: modal-backdrop-in 190ms ease both; }` in `components.css`, immediately after the picker menu base rule, plus a `prefers-reduced-motion: reduce` override after it.
- **Rationale**: the menu is already a popover in the top layer, so the browser paints a `::backdrop` for it without JS or an extra element. The modal uses the same pseudo-element (`dialog.editor::backdrop`), so the visual language is shared and the change is one rule.
- **Alternatives considered**: a JS/HTML backdrop div behind the menu — rejected, it would need stacking/z-index work in the top layer and duplicate the modal's scrim logic; a new wrapper element around the menu — rejected, it would change the popover's box and the menu positioning in `entries.js`.
- **Provenance**: research (read `components.css` picker/backdrop rules and `entries.js` popover lifecycle); the browser's popover `::backdrop` behaviour.

## D002 — Reuse `--backdrop`, no new token

- **Decision**: the backdrop uses the existing `--backdrop` token: light `rgba(20, 20, 18, .52)`, dark `rgba(0, 0, 0, .68)`.
- **Rationale**: spec 086 defined the modal scrim on that token; a new token would drift from the modal and duplicate the light/dark pairs. The computed menu backdrop equaled the dialog's in both themes (rev. 1); rev. 2 supersedes this with half (D009).
- **Alternatives considered**: hard-coded `rgba(0,0,0,.68)` — rejected, it would ignore the light theme; a new `--picker-backdrop` — rejected, no new token is needed for a visual match.
- **Provenance**: research (spec 086; `components.css` `dialog.editor::backdrop` and the token definitions).

## D003 — Reuse `modal-backdrop-in`, with a reduced-motion override after the base rule

- **Decision**: the backdrop uses the modal's existing `modal-backdrop-in 190ms ease both`; the reduced-motion override is a dedicated block immediately after the base rule.
- **Rationale**: the repo's two existing reduced-motion blocks sit before the picker styles, so appending the selector there would be overridden by the later base rule; placing the override after the base rule makes `animation: none` win. The probe confirmed `animation: none`, `duration: 0s`, colour kept.
- **Alternatives considered**: editing the two existing reduced-motion blocks — rejected, they precede the picker rule and would need reordering; a separate media query elsewhere — unnecessary, the dedicated block is local and auditable.
- **Provenance**: research (read the reduced-motion blocks at ~982 and the picker rule at ~3086; computed-style probes).

## D004 — Scope: every `.editor__picker-menu` in the passage entry modal

- **Decision**: the rule covers all picker menus using that class — Book, Chapter, From verse, To verse and Song — inside the passage entry modal. The date calendar and other popovers are out of scope.
- **Rationale**: the class is the one shared by the entry modal's picker menus, so one rule covers them without a second selector; the date calendar is a different class and a calendar, not a dropdown/filter. The spec states the scope explicitly.
- **Alternatives considered**: a broader `.popover::backdrop` rule — rejected, it would change every popover in the app, including the date calendar and any future popover, beyond the request; a per-menu rule — rejected, duplication and drift.
- **Provenance**: research (read `_entry_form.html` menu ids, `components.css` class rules, `_generate_modal.html` date calendar class).

## D005 — No pointer handling; the browser's popover dismissal stays

- **Decision**: the scrim is visual-only; no `pointer-events` rule and no JS click handler. Outside clicks and Escape still close the menu through the existing popover behaviour, and the modal stays open.
- **Rationale**: adding pointer handling would duplicate the popover's light-dismiss and risk closing the modal; the probe confirmed clicks outside the menu close only the menu, the modal stays, and TB/SIM toggles and book selection still work with the scrim painted.
- **Alternatives considered**: `pointer-events: none` on the backdrop — rejected, the browser already dismisses the popover; the probe showed it made no difference and added a second mechanism.
- **Provenance**: research (probe on 8766 with the injected rule: click left/right/above/below/inside; TB/SIM toggles; book value updates).

## D006 — Verification: computed half, red/green, reduced-motion probe, luminance

- **Decision**: the E2E asserts the menu's computed `::backdrop` is half the dialog's in light and dark for Book and Chapter — alpha half, RGB same; the rule was the full-strength implementation and the test was red with it (`rgba(0,0,0,0)` vs `rgba(20,20,18,.52)`), and is red with the full rule and green with the half rule (`rgba(20,20,18,.26)` / `rgba(0,0,0,.34)`); a Playwright probe covers Song, reduced motion (`none`/`0s`), narrow/flip and outside-click; before/after screenshots give modal-region luminance.
- **Rationale**: the visual claim is a computed half — alpha half, RGB same — not a subjective screenshot; the red/green run proves the test fails for the right reason. The probe covers the menu variants the E2E does not open. The luminance numbers show the scrim's effect on the modal region; the menu panel is unchanged.
- **Alternatives considered**: a screenshot-only check — rejected, the vision tool is unavailable in this environment and a pixel mean is not a color assertion; a full E2E for every picker — deferred to the push step per the user's heavy-suite preference; the probe is targeted.
- **Provenance**: research (Playwright probes on 8766; the new E2E; ImageMagick luminance on the same clip).

## D007 — No server, data, HTML or JS change

- **Decision**: `contracts/none.md`; the slice is CSS plus one E2E. No template, endpoint, schema, storage or JS change.
- **Rationale**: the scrim is painted by the browser from an existing class and pseudo-element; the menu's behaviour is unchanged. No server write or data shape is involved.
- **Alternatives considered**: a JS backdrop state or a data attribute — rejected, it would add a behaviour and a contract for a visual change.
- **Provenance**: research (read `entries.js`, `_entry_form.html`, the templates; diff scope).

## D008 — Date calendar and other popovers unchanged

- **Decision**: the date calendar (`.editor__date-calendar`) and any popover outside `.editor__picker-menu` keep their current transparent backdrop. If the owner wants the same treatment for the calendar, that is a separate slice.
- **Rationale**: the request names dropdowns/filter dropdowns; the calendar is a calendar, and a broader rule would change surfaces the owner did not ask for. The spec records the boundary.
- **Alternatives considered**: including the date calendar in this slice — rejected, it expands the scope and needs its own visual check; a separate follow-up slice — the safer path.
- **Provenance**: research (read `_generate_modal.html`/`_entry_form.html` calendar class; diff scope).

## D009 — Rev 2: half the modal's scrim via color-mix 50%

- **Decision**: the base rule uses `color-mix(in srgb, var(--backdrop) 50%, transparent)`, keeping the dialog's RGB and halving the alpha (dark `0.339216` vs `0.68`; light `0.260784` vs `0.52`; 8-bit quantized).
- **Rationale**: the owner asked for half strength on 2026-12-11; expressing half of the same token keeps the hue matching the modal and lets light/dark follow `--backdrop` without a new pair. A new `--backdrop-half` token would duplicate the two pairs and risk drift; hard-coded values would ignore the theme.
- **Alternatives considered**: a new token — rejected for the current rule, held only as a fallback for browsers without `color-mix`; `rgb(from var(--backdrop) r g b / 0.5)` — rejected, `color-mix` is the simpler expression and the live Chrome probe computes it; a full-strength rule — rejected, the requirement is half.
- **Provenance**: owner request 2026-12-11; the full-strength implementation committed at `d1d07caa` is superseded; the new E2E is red with the full rule and green with the half rule.

## Open

Zero unknowns. The only judgement calls are recorded as findings at Analyze: the visual evidence is numeric because the vision tool is unavailable, and the E2E covers Book/Chapter while Song/From/To are covered by the live probe. The half rule is the current target; the full-strength `d1d07caa` is a superseded revision.