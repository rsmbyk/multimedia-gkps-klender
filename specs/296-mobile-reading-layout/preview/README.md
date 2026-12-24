# Preview — mobile reading layout revamp (296)

Static preview built from the reading shell's markup/classes and `tokens.css` values; proposal-only rules are marked `PREVIEW` in the stylesheet comments. Open `index.html` over `file://`; no network, no build. Frames are 390px-wide phone surfaces cropped to 620px tall.

## Frames

| # | Frame | What it shows |
| --- | --- | --- |
| 1 | Bible stage toolbar | Book+chapter header and TB/SIM toggle in the 58px toolbar; scrollbar lane starting below the toolbar (right edge). |
| 2 | Chapter picker | Full-width labelled back bar ("Back to books" — assumed wording, see spec Clarifications) and a 5-column number grid; no chevrons. |
| 3 | Songbook hold sheet | Clean list rows (no pencil/trash) with the shared backdrop sheet open for a held non-hymn songbook: Edit / Delete songbook. |
| 4 | Song verses | No gutter buttons; annotations mark tap-to-edit and hold-to-reorder on the verse rows themselves. |
| 5 | Tata Ibadah stage | Two-line toolbar (name header, long-date sub-header), clean entry rows, full-width dashed ＋ seam rows. |
| 6 | Tata Ibadah entry sheet | Tap-on-entry result: Preview / Edit / Delete for that entry. |
| 7 | Media Library sheet | Tap-on-row result: Preview file / Remove from this computer; the cloud control stays on the row (share / available-days / cancel-upload states). |
| 8 | Preview gaps | Mid-reveal states: dotted "Add break" on an unset gap, danger "Remove break" on a set gap; mode switch in the footer. |
| 9 | Large modal fit | Phone-fit target for the repaired large frame: fields and action row reachable with the keyboard open; modal Preview button icon-only. |
| 10 | Pickers | Book bottom sheet (pinned 16px search, grouped rows, checked selection) and the modal date dialog variant. |

The preview shows presentation and gesture annotations only; fetch/save/cascade behaviour is verified by probes and E2E after gate 1. Measurements in the spec's UI/UX section are taken from these frames and re-measured in the app at Plan.
