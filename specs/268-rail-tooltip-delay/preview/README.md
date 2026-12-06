# Preview: Rail tooltip delay

**Spec**: `specs/268-rail-tooltip-delay/spec.md`
**Shape**: `static`
**Open**: `specs/268-rail-tooltip-delay/preview/index.html` opened directly

## Run

```sh
none: open the file directly
```

The page links the repo's real `tokens.css`, `fonts.css` and `components.css`, and copies the rail
markup from `reading/base.html` and the book-tile markup from `reading/_books_panel.html`. Its script
is the tooltip logic from `static/web/reading.js` (`bindTip`, `showTip`, `hideTip`, `bindFloatTip`)
with the candidate `HOVER_DELAY = 150`; the tray switches between 600 ms and 150 ms to compare.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| before | press `Before · 600 ms`, then hover a rail tile or press `Replay hover` | the label opens at ~600 ms; the readout counts up while waiting |
| after | press `After · 150 ms` (the default), then hover a rail tile or press `Replay hover` | the label opens at ~150 ms, with the same 130 ms fade |
| mini book tip | hover a tile in the mini strip | the floating `#ftip` opens at the same 150 ms |
| focus | Tab to a rail tile | the label opens immediately, no delay |
| touch | tap a rail tile on a touch device | no hover tooltip is raised |
| dismissed | move the pointer off before the delay, or press Escape | no label appears / the open label closes |
| responsive | resize to 720 px and below | the rail-foot tooltip still flips to the button's left |

## Live or static

**Static** — one HTML page assembled from the project's real templates, class names, stylesheets,
tokens and assets, opened directly. No server of its own; a static page cannot show server-rendered
context, the API or uploaded media, and this slice changes none of those.

## What is not a preview

A screenshot, a static image and a recording are not previews.
