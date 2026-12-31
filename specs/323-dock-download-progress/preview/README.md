# Preview: dock download state and in-place list updates (spec 323)

**Spec**: `specs/323-dock-download-progress/spec.md`
**Shape**: `static`
**Open**: `specs/323-dock-download-progress/preview/index.html` opened directly

## Run

none: open the file directly.

## What the preview shows

Built from the dock's real head, stylesheets and runner markup (`obs_dock.html`'s
runner section and transport row verbatim — `tokens.css` and `obs-dock.css` by
relative path), the real `.entryrow` / `.entryicon` / `.entrychev` /
`.entryinner` / `.screenerow--media` markup and the dock's own kind-mark SVGs.
The specimen list is seven entries of one service (text, song, four media, text)
with a live row, one open block, and the new mark CSS appended as the specimen
(`#proposed323`). The bar at the top is preview chrome only.

`Spec 323` state buttons apply the chosen download state to the **Sekolah Minggu.png**
row (`e3`):

| State | How to reach it | What to look for |
| --- | --- | --- |
| available | open the file | a checked circle in the header row at the trailing edge, 20×20 box, 10 px left of the 16 px kind mark, centred on the row; no new row or text |
| available online | **Online** | a cloud glyph |
| not available | **Not available** | a cloud struck through |
| downloading 0/25/60 % | the three buttons | a ring whose arc is the transfer's progress, same seat; `data-progress` and `title` read `Downloading N%` |
| downloading, size unknown | **indeterminate** | a quarter arc spinning (800 ms linear; static under reduced motion) |
| failed | **Failed** | a warning triangle in `--danger`; `title` reads `Download failed` |
| companion unreachable | **Companion unreachable** | a question-mark circle (unknown), never "not available" |
| the live download runs | **Run a download (0 → 100 %)** | the ring's arc climbs in place on the same row node, then becomes the available check; the readout line says `same row node: yes` |
| in-place edit | **Edit entry (in place, flash)** | one row's text changes in place and wears the shared soft flash (`targetFlash`, 1.8 s); the readout says how many rows kept their DOM node |
| add / remove | **Add entry**, **Remove entry** | a row enters at its ordered position with the 180 ms enter, leaves with the 150 ms exit; the other rows keep their nodes |
| merge / split a text entry's screens | **Merge screens 2 → 1** | the text entry `Doa Pembuka` (`e1`) starts as two screen rows inside its block; the click opens `e1`'s block and merges them into one row with both lines, removing the old second screen's row on the same row node (a second click splits it back) — the gate-1 addition of US4, shown here on the dock's screen rows |
| open a block | click an entry header (not the live song) | the block toggles open/closed, as the dock's headers do; the live entry's block stays open |
| light theme | **Theme** | same seats and states in light tokens |

Row `Ibadah Minggu.mp4` shows *available*, the long PDF row shows *online*, and
`Rekaman Pujian.m4a` shows a 64 % ring at rest, so several states are visible at
once.

## What a static page cannot show

Anything that fetches: the companion's `/v1/files` and `/v1/transfers`, and the
server's `/media-library/cloud/manifest/`. The preview drives the states by hand;
the real derivation and the polling cadence are verified by the slice's Playwright
module at Implement/Converge.

## What is not a preview

A screenshot, a static image and a recording are not previews.
