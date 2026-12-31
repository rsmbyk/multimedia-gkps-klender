---
id: ITEM-355
status: done
title: 'The projector remembers where each PDF, deck, text, song, and passage entry was left'
type: fix
priority: P2
effort: S
created: 2026-12-30
updated: 2026-12-31
spec: specs/322-projector-entry-position-memory
branch: fix/322-projector-entry-position-memory
pr: 1033
issue: 1032
closed_at: 2026-12-31
closed_reason: merged into develop via #1033
bump: patch
release_version: —
---

# ITEM-355: The projector remembers where each PDF, deck, text, song, and passage entry was left

## Summary

Toggling the projector display off and then on while a PDF or PowerPoint deck entry is showing resets the entry to its first page. The same loss happens when the operator leaves the entry by any path and returns — Ctrl+Arrow entry jumps, the Service entries list, a Go To and Back, or closing and reopening the projector window. A multi-screen text entry, a song entry and a passage entry restart at their first screen or verse on those entry jumps too. The projector should resume the last page, screen or verse shown in the entry.

## Notes

- Owner report, 2026-12-30: toggling the display off and then on in the projector does not remember the page position of PDFs/decks/slides before the display is off and goes to the first page.
- Owner scope at gate 1, 2026-12-30: remember the last page position of PDF/slides entries on every leave-and-return path — Ctrl+arrow entry jumps, Service entries list jumps, Go To, closing the projector window, and any other way — and do the same for multi-screen text entries; also "i think we should also do that to the song and passage entries".
- Owner completion rule at gate 1, 2026-12-30: "please note that advancing from the last screen/page/verse to the next normally measn it has completed the entry and the position is reset to the first screen/page/verse when it goes back to that entry". Owner correction at gate 1, 2026-12-31: "Trailing rest stays unfinished — reset only when advancing past the rest to the next entry" — advancing from the last content position onto the entry's trailing rest keeps the last position; advancing normally from the rest into the next entry completes it and resets to first. A direct entry jump is not completion.
- Owner window close rule at gate 1, 2026-12-31: "i think closing the projector window should not remember the position. reset to the first position." The memory lives only in the open projector page; closing or reloading the window starts the entry at its first position even when the display state restores the same screen.
- The request was read as picking this card into Speccing (BRD-04); Ready still requires gate 1.
- Cause: `static/web/projector.js` holds `pdfPage` and the current screen only in page state, entry jumps call `moveTo(entry.start)`, and `renderPDFScreen()` treats `showing=false`, a Go To detour or a replaced stage as leaving the media host and calls `clearPDFScreen()`, which resets `pdfPage` to 1 and releases the document. `data-media-pdf` (PDF) and `data-media-slides` (deck) share that path; multi-screen text, song (`split`/`split_total` per verse, baits, rests between verses) and passage (one verse per screen, verse counter in the cue) entries lose their position on entry jumps.
- Existing first-visit entry rules stay: entering a PDF/deck from before starts page 1, stepping backward from after starts the final page, and a first visit to a text/song entry starts its first screen and a passage its first verse (specs 117, 118).
- Gate 1 accepted by the owner on 2026-12-31 on the corrected spec (trailing rest stays unfinished; reset only when advancing past the rest to the next entry).
- Gate 2 accepted by the owner on 2026-12-31 (plan/research/data-model/contracts/quickstart/tasks/analysis); the owner chose to move the card Ready and implement. Card is In review; spec/branch/bump patch filled.

- Push 2026-12-31: anchor issue #1032 created; PR #1033 opened as a draft on `develop` with `Refs #1032`; the card moves to `In review` with the PR number (C-BOARD-GIT).

## Acceptance sketch

- Show a PDF or deck in the projector, step to page 2 of 3, then turn the display off and on, jump away with Ctrl+Arrow or the entry list and return, use Go To then Back, or switch service and back: page 2 paints again and the corner cue reads 2/3 instead of 1/3. Closing or reloading the projector window resets the entry to page 1.
- Show a three-screen text entry at screen 2 of 3, a song entry at verse 1's second split (`2/2`) or verse 2, and a passage entry at verse 4 of 5: leave by the same paths and return; the same screen/verse paints with the matching cue, bait mark or verse counter.
- Advance normally from an entry's last page/screen/verse onto its trailing rest: the entry is not yet complete and leaving from the rest returns to the last page/screen/verse. Advance normally from that rest into the next entry: the entry is complete and a later return starts at its first page/screen/verse, not the last one.
- Close and reopen, or reload, the projector window while any positioned entry is at a later position: it opens at its first position, not the last one.

## Links

- Spec: [322](../../specs/322-projector-entry-position-memory/spec.md)
- Related items: ITEM-117 (PDF media display), ITEM-118 (PowerPoint media display)
