# Preview: Day/night theme mode

**Spec**: `specs/267-daynight-theme/spec.md`
**Shape**: `static`
**Open**: `specs/267-daynight-theme/preview/index.html`

## Run

none: open the file directly. It links the repo's real `tokens.css`, `fonts.css` and
`components.css` by relative path, and the rail markup and glyphs are copied from
`multimedia/web/templates/reading/base.html`. The tray at the bottom is preview-only.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| Day/night, day | default; `Sun: Day` | Light palette; `.daynight` glyph at opacity 1, the other three at 0; tooltip and `aria-label` read `Day/night mode` |
| Day/night, night | click `Sun: Night` | Dark palette; same mode, glyph, and label — the label follows the mode, not the palette |
| Light | click `Light` | Sun glyph; light palette even with `Sun: Night` |
| Dark | click `Dark` | Moon glyph; dark palette even with `Sun: Day` |
| System | click `System`, then toggle `OS` | Monitor glyph; palette follows `OS`, not the sun |
| Cycle | click `Next mode` four times, or the rail button four times | `daynight → system → dark → light → daynight` |
| Tooltip, hover | hover the rail button and wait 600 ms | `Day/night mode` pill to the right of the button, linked by `aria-describedby` |
| Tooltip, keyboard | `Tab` to the button | Same pill immediately; 2px `--focus` ring, 3px offset |
| Phone toolbar | resize to 720 px or narrower | Button moves from the rail foot into the topbar's right end; the pill flips to its left |
| Short desktop | resize to 1440×360 | Button stays in the rail foot, 16px below the menu's last tile |
| Reduced motion | emulate `prefers-reduced-motion: reduce` | Glyph swaps with no visible rotation or fade |
| Pressed | press and hold the button | No separate pressed style exists; the hover fill stays until release, matching today's control |

## What is not a preview

A static page cannot run the real resolver: there is no clock, sun position, 60-second boundary
check, Monday reset, geolocation permission, IP coordinates, or `localStorage`. The tray stands in
for them, and the root attributes are set by its script. The page also omits the pre-paint inline
script; in the product the same resolution runs in the document head before the first stylesheet,
and the palette can correct once when a granted fix arrives. The server-side coordinate payload and
the native permission prompt add no project-drawn surface, so they are specified and tested rather
than drawn here.

The markup, class names, tokens, glyph geometry, hover fill, and tooltip timing are the product's
own. Two candidate rules shown here are not in `components.css` yet:

- `:root[data-theme-mode="daynight"] .rail__theme .daynight` — the fourth glyph's selected state.
- `.rail__theme:focus-visible` — the theme button currently gets only the browser's default ring,
  because the `--focus` rule is scoped to `.rail__menu .rail__btn`; this slice gives it the menu
  tiles' ring.
- At 720 px and below, the topbar puts the button at the right edge, so the rail tooltip flips to the
  button's left instead of overflowing the viewport. Today the tooltip always opens rightward.

## Measured with the repo's Playwright

`probe.py` (run with the main checkout's `.venv/bin/python`) writes `shots/probe.json` and the
screenshots. At 1440×900 the button is 44×44 at (17.5, 836); the glyph is 24×24 and centred. At
1280×800 the button sits at y 736–780.

| Width | Button box | Placement | Tooltip box |
| --- | --- | --- | --- |
| 1440 | (17.5, 836) 44×44 | rail foot | x 89.5–211.4 |
| 1280 | (17.5, 736) 44×44 | rail foot | x 89.5–211.4 |
| 720 | (668, 7) 44×44 | topbar, 8px from the right | x 536.1–658 |
| 560 | (512, 9) 40×40 | topbar, 8px from the right | x 380.1–502 |
| 500 | (452, 9) 40×40 | topbar, 8px from the right | x 320.1–442 |
| 320 | (272, 9) 40×40 | topbar, 8px from the right | x 140.1–262 |

- Tooltip: 121.9px wide, 13px/1.25, 7×11 padding; fully on screen at every width.
- Topbar: 58px tall at 720 px and below; the button is vertically centred in it.
- Glyph crossfade: 200ms `--ease`; after settling, exactly one glyph has opacity 1 at every mode.
- Focus: 2px solid `rgb(28, 92, 60)` (the `--focus` token in the light palette), offset 3px; the
  tooltip opens on keyboard focus and not on pointer focus.
- 1440×360: menu ends at 280, the button runs 296–340; `scrollWidth` equals the viewport at every
  tested size, so no horizontal scrolling.
