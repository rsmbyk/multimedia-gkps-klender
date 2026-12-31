# Preview: the projector remembers where each PDF, deck, text, song, and passage entry was left

**Spec**: `specs/322-projector-entry-position-memory/spec.md`
**Shape**: `static`
**Open**: `specs/322-projector-entry-position-memory/preview/index.html` opened directly

## Run

none: open the file directly

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| default | open the file | The three-screen text entry "Doa Syafaat" at screen 1, corner cue `1/3` |
| after fix — text entry | press `Next` to screen 2, then `Entry →` (Ctrl+ArrowRight) away and `← Entry` back | Screen 2 of the text entry returns as `2/3` instead of `1/3` |
| after fix — song entry | jump to "KJ 1" via the entry list, press `Next` to verse 1's second split (`2/2`), leave by `Entry →` or the entry list, then return | The same verse 1 screen returns with bait 1 marked and cue `2/2`; before the fix it returns to verse 1 screen `1/2` |
| after fix — passage entry | jump to "Matius 5:3-5", press `Next` to verse 4 (`4/5`), leave by any in-window path, then return | Verse 4 returns with counter `4/5`; before the fix it returns to verse 3 (`3/5`) |
| after fix — PDF page | jump to "Warta Jemaat" via the entry list, press `Next` to page 2, then leave by an in-window path and return | Page 2 returns with cue `2/3`; before the fix it returns to `1/3` |
| after fix — in-window paths | from the PDF at `2/3`, try the entry list jump, `Go To` then `Back`, `Display off/on` | Each return shows page 2 and `2/3` |
| window close resets | from page 2 of the PDF (or screen 2 of text, song/passage later position), press `Close window`, then `Reopen window` | After fix: each entry opens at its first position (PDF `1/3`, text `1/3`, song bait 1 `1/2`, passage `3/5`). Before fix: PDF resets to `1/3`; text, song and passage stay on the screen that was showing (today's behaviour) |
| before fix | uncheck `After fix`, then repeat the paths above | In-window entry jumps reset the PDF to page 1 (`1/3`) and text/song/passage entries to their first position; display off/on and Go To Back keep a non-PDF entry's current screen, as today |
| trailing rest keeps the position | jump to "Warta Jemaat", press `Next` to page 3 (`3/3`), then `Next` again | The entry's rest screen shows (readout: not complete); `Prev` returns to page 3 (`3/3`), not page 1 |
| advancing past the rest completes | from that rest screen, press `Next` | The preview moves to "Penutup" and the PDF is completed; choosing "Warta Jemaat" again from the entry list shows page 1 (`1/3`), not page 3 |
| completion — text, song, passage | from each entry's last position (text screen 3, song verse 2, passage verse 5), press `Next` to reach its rest (not complete; leaving from the rest and returning keeps that last position), then press `Next` again to enter the next entry and complete it | Returning to the completed entry shows its first position (text `1/3`, song bait 1 `1/2`, passage `3/5`) |
| completion — leaving by jump instead | from the PDF at page 3 (`3/3`) or its rest, use the entry list to go to another entry and back (do not press `Next` at the rest) | It returns to page 3: a direct entry jump is not completion |
| first visit | press `Reset`, then enter an entry that was never visited | First visit starts at position 1 in both modes (existing entry rules) |

## Live or static

**Static** is one HTML page assembled from the product's real projector markup, class names,
`tokens.css` and `projector.css`, opened directly. The canvas is drawn with the page number to
stand in for PDF.js output; the text, song and passage screens are the preview's own sample
lines, and the passage translation is fixed at TB (the flip is not part of the remembered
position).

**What this page cannot show:** the real PDF.js bytes fetch and render from the local companion,
the real display-channel messages, browser storage across real tabs (the memory is page-only, so
there is nothing to persist to show), and an Update re-read changing an entry's content. Those
are verified by the E2E lane after gate 1 and gate 2.
