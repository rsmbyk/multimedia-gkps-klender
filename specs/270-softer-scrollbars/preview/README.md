# Preview: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md`
**Shape**: `static`
**Open**: `specs/270-softer-scrollbars/preview/index.html` and
`specs/270-softer-scrollbars/preview/dock-projector.html`, opened directly

## Run

```sh
none: open the files directly
```

Both pages link the repo's real `tokens.css`, `fonts.css` and design sheets and load the real
`static/web/scrollbars.js`; demo panes use the product's own scroller classes (panel list,
editor body, chooser, picker menu, Transfers list, dock body, keysheet body, projector sheet,
entry list, find panel). Each demo toggles Short (fits) / Long (overflows) / Scroll by hand;
the tray toggles the dark theme. Panes are the existing surfaces with the change — no invented
state appears.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| rest, fits | Short on any pane | no bar; rows at their usual inset |
| rest, overflowing | Long, then wait ~1.3s | dim 4px thumb; rows unmoved vs Short |
| scrolling | Scroll ↓, or wheel over the pane | thumb morphs bright over ~200ms, holds ~1s, morphs back |
| thumb hover | pointer onto the painted thumb | snaps bright instantly; off the thumb, back to dim |
| drag | press on the thumb and drag | pane scrolls with the pointer (flat 4px target) |
| edge-to-edge | Long on the service-media / entry-list demos | 4px jump only, at the overflow toggle |
| dark | tray theme toggle, then the scrolling states | resting `#3A372F`, active `#65615A` family |

## Live or static

**Static** — two HTML pages assembled from the project's real class names, stylesheets, tokens
and the real scroll-activity script, opened directly. No server of its own; a static page
cannot show server-rendered context, the API or uploaded media, and this slice changes none of
those (live evidence is the targeted E2E at Implement).

## What is not a preview

A screenshot, a static image and a recording are not previews.
