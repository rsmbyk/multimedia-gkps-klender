# Preview: align the mini Bible book and chapter tiles

**Spec**: `specs/317-mini-bible-tile-alignment/spec.md`
**Shape**: `static`
**Open**: `specs/317-mini-bible-tile-alignment/preview/index.html` opened directly

## Run

none: open the file directly. The page assembles the real
`reading/base.html` panel/chapters structure and the Bible partials'
row markup, and links the project's real `tokens.css` / `components.css`
by relative path — no server, no copied styles.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| after (proposal applied, default) | open the page | first book/chapter tile tops coincide; readout delta 0px |
| before (production) | the "See production (before)" button, bottom right | delta +3px (chapter lower), exactly the owner screenshot |
| selected tiles | Kejadian and chapter 3 carry `aria-current` in the markup | both painted tiles share top edges at rest |
| testament seam | scroll the book column a little | seam pitch stays 62px (out of scope, spec §Edge Cases) |
| themes | `data-theme="dark"` on `<html>` (devtools) | same geometry; only colours change |
| responsive | resize ≤720px | mini is a desktop state; the phone chapter grid is a production-rule question, unchanged by this proposal |

## The numbers (Chromium, 1440×900, rest state)

| Measure | Before | After |
| --- | --- | --- |
| First book tile top | 80px | 83px |
| First chapter tile top | 83px | 83px |
| Delta (chapter − book) | +3px | 0px |
| Tile size / pitch | 44×44px / 60px | unchanged |
| `.ch__body` top padding (`reading/R52`) | 3px | unchanged |

The one declaration under review lives in the marked
`<style id="proposed317">` block in `index.html`:
`[data-nav="mini"] .panel__body { padding-top: 3px; }`.
Implementation moves it into `components.css`'s existing mini
`.panel__body` rule and deletes the override.

## Live or static

Static: the change is pure stylesheet geometry on server-rendered
markup; nothing fetches. The preview shows what markup and CSS do;
the E2E test (Plan) measures the same readouts on the real page.
