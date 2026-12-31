# Data Model: the projector remembers where each PDF, deck, text, song, and passage entry was left

**Spec**: `specs/322-projector-entry-position-memory/spec.md` (Accepted — gate 1, 2026-12-31)

**No persisted entity is added or changed.** No model, migration, table, column, cookie,
`localStorage`/`sessionStorage` key, URL parameter or server state is added. The spec's Key
Entities stand: positioned entries and their remembered positions are page-only browser view
state inside the `projector.js` closure; `gkps-display` keeps its exact shape and meaning.

## Page-only view state (not persisted)

### Remembered position store

Nested plain object in the open projector page's closure:

```
positions = {
  <serviceId>: {
    <entry.key>: <record>
  }
}
```

- Created empty on every page load (FR-004, FR-012); never serialised or sent anywhere.
- Keyed by numeric service id and stable entry `key` (`entries[].key`, also `data-entry-key`),
  never by list index (FR-004).
- No record exists for screens that are blank/rest, for unpositioned entries, or for the Go To
  detour.

### Record shapes (FR-002)

| Entry kind | Detection | Record | Meaning | From |
| --- | --- | --- | --- | --- |
| PDF media entry | entry type `media` whose screen host has `[data-media-pdf]` | `{kind: 'page', page: <int>}` | 1-based PDF.js page | FR-002 |
| Converted deck entry | entry type `media` whose screen host has `[data-media-slides]` | `{kind: 'page', page: <int>}` | 1-based slide page | FR-002 |
| Multi-screen text entry | entry type `text` whose content screen has `split_total > 1` | `{kind: 'screen', offset: <int>}` | 0-based content screen offset from `entry.start` | FR-002 |
| Song entry | entry type `song` | `{kind: 'song', verse: <verse pk>, split: <1-based split>}` | screen of that verse; from `data-verse`/`data-split` | FR-002 |
| Passage entry (more than one verse screen) | entry type `passage` with >1 content screen | `{kind: 'verse', verse: <verse number>}` | screen of that verse; from `data-verse` | FR-002 |
| Single-screen text, single-verse passage, image/audio/video/note/break | — | no record | navigation unchanged | FR-009 |

### Derived/transient state

- `entryLanding(index)` / `landingForEntry(entry)` — resolves a target entry to a screen index;
  returns the remembered content screen when it still exists and is non-blank in that entry,
  otherwise `entry.start`. For PDF/deck entries returns `entry.start` and the page is resolved by
  `renderPDFScreen`.
- `rememberedPdfPage(entry)` — returns the remembered page when it exists, else null;
  `renderPDFScreen` applies `remembered page if 1..numPages, else pdfEnterFromEnd ? numPages : 1,
  else 1` and clamps `pdfPage`.
- `rememberCurrent()` — writes the record for the content screen at `current` when the active
  entry is positioned and the screen is non-blank; called from `render()` (when not in a detour)
  and after `moveTo`/`move`/`reflow` landings.
- `rememberPdfPage(entry, page)` — writes the page record on page turns and after a document
  loads/paints.
- `clearEntryPosition(entry)` — deletes the record for an entry; called only when a normal
  forward step moves from its trailing rest (`entry.end`, blank) into the next entry (FR-011).

## Invariants

| # | Invariant | From |
| --- | --- | --- |
| I1 | `positions` lives only in the open page's memory; closing or reloading the window starts a new page with an empty store and no position survives. No `localStorage`, sessionStorage, cookie, IndexedDB, URL or server field carries it. | FR-004, FR-012 |
| I2 | A record is keyed by service id and stable entry key; reorder, insertion elsewhere, service switch and title-only edit keep it; a service switch back resumes its own records. | FR-003, FR-004, US2/AC4, US6/AC3 |
| I3 | Every record is written only from a non-blank content screen (or a PDF page) when shown; page/screen steps and bait jumps update it immediately; a rest screen never writes and never overwrites a record. | FR-002, FR-005 |
| I4 | A missing, blank, wrong-entry or out-of-range remembered screen resolves to the entry's first content position (`entry.start`); a PDF page outside `1..numPages` resolves to page 1. | FR-006, FR-007, US6/AC4 |
| I5 | Advancing normally onto the trailing rest (last page/text screen/song screen/passage verse → `entry.end`) leaves the record unchanged; leaving from the rest and returning restores it. | FR-005, FR-011, US2/AC8, US3/AC7, US4/AC8 |
| I6 | Advancing normally from the trailing rest into the next entry deletes the completed entry's record before landing on the next entry; any later return paints its first position. | FR-011, SC-009 |
| I7 | Direct entry jumps (Ctrl/Cmd+Arrow, Ctrl/Cmd+Home/End, cue controls, Service entries list, Go To, `Home`/`End`) never delete a record and land on the remembered position. | FR-003, FR-011 |
| I8 | A Go To detour leaves the service records unchanged; Back resolves the frozen service entry's remembered position. The detour's own position rules are untouched. | FR-008 |
| I9 | Reflow/adopt reconcile mirrors R17: text/media content change drops the record and title-only edit or reorder keeps it; passage keeps a still-present verse, drops an absent one; song keeps an existing verse with unchanged lyric (split clamped) and drops a changed-lyric or removed verse. `display-transitions.js`'s `decide` stays the authority for the current screen; after it, the current content screen is written back. | FR-007, US6/AC3 |
| I10 | Single-screen text entries, single-verse passages, images, audio, video, notes, breaks and Go To detours have no record and no changed landing. | FR-009, US3/AC6, US6/AC5 |
| I11 | Fit state (`T`), pan, passage translation choice and the Go To detour position are not represented in records. | FR-009, FR-011 (assumptions) |
| I12 | The display state schema (`gkps-display`: `service`, `screen`, `on`, `translation`, `at`, `goto`, `session`) and BroadcastChannel messages keep their exact fields and semantics; no new writes are made by this slice. | FR-009, FR-012 |
| I13 | On a new page, a stored non-blank content screen inside a positioned entry clamps to that entry's first content position; a stored blank/rest screen stays a rest screen, and entering that entry starts at its first position. | FR-012, US5/AC6 |

## Not modelled

- The detour's own song/passage position (FR-009 keeps it unchanged).
- Fit state, pan and passage translation (not remembered).
- Persistence across windows, tabs reloads, browser sessions or devices (FR-012 forbids it).
- A server-side record, version history or audit of positions (not requested; no server change).
