# Data model — mobile reading layout revamp (296)

No database, API, or saved-value change (FR-018). This model is the UI state the slice introduces or redefines; names follow `docs/GLOSSARY.md` (panel, reading stage).

## Reading identity (toolbar)

| Field | Source | Presentation |
| --- | --- | --- |
| Bible header | `read_name` + `read_no` (`#readName`/`#readNo`) | one line, ellipsised |
| Bible toggle | `.read__lang` (TB/SIM) | existing control, relocated |
| Tata Ibadah header | `service.name` | toolbar line 1 |
| Tata Ibadah sub-header | `read_eyebrow` (long date, or `Tata Ibadah` for templates) | toolbar line 2 |
| Song header | song title (`read_name`) | toolbar line 1 |
| Song sub-header | `read_eyebrow` (songbook citation, R1 rules) | toolbar line 2 |
| Template action | Use template button (`.read__project` group) | in toolbar at ≤720px |
| Hidden at ≤720px | Media files button; Project (existing, R42) | not drawn |

Identity pages draw no toolbar logo; pages without an identity keep it.

## Backdrop sheet (shared)

- **Subject**: type (`songbook` | `song` | `tatib` | `entry` | `media-file` | add-seam), record/entry/file identity, display name/subtitle.
- **Actions**: ordered labelled actions, each bound to the existing handler the row button used (`data-editor-open`, `data-editor-delete`, `data-preview-open`, `data-entry-edit/delete`, legacy old-item handlers, media share/remove flows). Danger styling only on Delete/Remove.
- **State**: closed | open(subject). Invariants: one open at a time; opening gesture never fires the row's tap; close returns focus to the opener row/control; dismiss by scrim, Escape, or choosing an action.
- **Media exception**: the cloud control is *not* a sheet action — it stays on its row (share / available-days / cancel-upload).

## Add seam (Tata Ibadah stage)

- **Seam**: insertion marker (`data-entry-after` / start), available kinds for the record (Text, Song, Passage, Media, Note; + Fill-in, Choice on templates).
- **Phone presentation**: one full-width dashed ＋ row per seam; press opens the sheet listing the seam's kinds; choosing a kind opens the existing editor form for that kind at that seam (today's `data-entry-open` + insertion contract unchanged).

## Verse row (song page, phone)

- **Gestures**: tap → edit modal (today's pencil target); hold+drag → today's reorder transaction (compact collapse, ghost, single write on drop, cancel restores). No gutter buttons at ≤720px; number never swaps out.

## Preview gap reveal

- **State per gap**: `armed | not armed`, at most one armed at a time, coarse pointers only.
- **Transitions**: first tap arms (paint only); second tap on the armed gap saves via today's flow; tap elsewhere / tap another gap / body scroll / close disarms without saving. Unset gap shows "Add break"; set gap shows "Remove break".

## Picker presentation (per field, ≤720px)

| Picker | Presentation | Committed value |
| --- | --- | --- |
| Book | bottom sheet, pinned search (lifted input node), grouped list | hidden select value (unchanged) |
| Song | bottom sheet, pinned search (lifted input node), grouped results | hidden song id input (unchanged) |
| Chapter | sheet number grid | hidden select (unchanged) |
| From/To verse | sheet number grid, range preview | hidden selects (unchanged) |
| Date | modal dialog, pending selection until OK | hidden date input (unchanged) |

## Modal fit (per dialog)

- **Fit box**: viewport minus 16px inline margins (32px wide margins today) and inside the visual viewport height; content scrolls inside the dialog; action row reachable with keyboard open. Nested child inherits the same box rules independently of its parent.
