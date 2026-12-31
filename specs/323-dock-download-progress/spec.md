# Feature Specification: The dock tells whether each media entry's file is here, shows its download, and updates its list in place

**Slice**: `specs/323-dock-download-progress`
**Branch**: `feat/323-dock-download-progress`
**Created**: 2026-12-31
**Status**: Accepted at gate 1, 2026-12-31 (after three gate-1 rounds: the screen-break report, the preview fix, the stale-screen audit)
**Input**: "i want to fix and revamp some of the in-place update behavior in the dock. but, before we start, i want you to read the whole repo including the docs and processes. i want the dock to display the download indicator/progress for media entries so that i know if a file is available or not, and its download progress" — owner, 2026-12-31
**Demand**: `ITEM-356`, `ITEM-357`, `ITEM-358` (new cards)
**Capability**: `dock` — new `dock/R23`, modified `dock/R21`

The OBS dock's runner lists a service's entries and follows the live one (dock/R14, R15, R21).
Three concerns arrive in one request — the third added at gate 1 (2026-12-31):

1. **A media entry's file state is invisible in the dock.** The runner draws a media entry as its
   filename with its kind mark (dock/R20); its block carries one `.screenerow--media` row reading
   `Image`, `Video`, `Audio`, `PDF` or `Slides` and nothing about bytes. Whether the file is on
   this computer, only shared online, or nowhere; whether a download is running and how far it has
   got — none of it shows. The dock already fetches this data for the live media entry only:
   `refreshCompanion276()` reads the companion's `/v1/files` and `/v1/transfers`,
   `maybeReconcile276()` reads `/media-library/cloud/manifest/`, starts the silent auto-download
   (spec 314 FR-006) for that one entry, and `startMediaBytePoll276()` polls `/v1/transfers`
   every 2 s while the live file is not local. Spec 314 deliberately kept the transport row free
   of byte-state text ("the transport row narrates no byte state" — owner call), so the only hint
   the operator has is the disabled play button (`bytesReady`) on a video — hence "i don't know if
   the file is available or not". The owner also asked (Clarify, 2026-12-31) that **every** media
   entry's file of the open service downloads automatically — not only the live entry's — and
   keeps retrying until it is downloaded or the file is no longer available online.
2. **Every change rebuilds the whole runner.** A version change arriving on the 10 s re-read
   (`applyFreshData`) or on the same-browser `update` message runs `renderList()`, which calls
   `entryList.replaceChildren()`: every `li.entryli`, every header row, every block and the three
   pinned slots are new DOM nodes. Hover and pointer state are lost, hand-opened blocks are
   rebuilt, the scroll position is re-clamped, and one edited entry repaints every row of the
   service. `dock/R21` already says "Only rows that changed SHALL be repainted"; the code does
   not. The owner calls this "the in-place update behavior in the dock" and wants both the
   whole-list rebuild and the jumping/lost-block/lost-hover behaviour fixed (Clarify, 2026-12-31).

The slice changes the dock only. The picker (service list), the projector, the media source, the
overlay, the reading shell and the Media Library page are untouched.

## User Scenarios & Testing

### US1 — A media entry tells whether its file is available (P1)

**Why this priority**: the operator decides whether a media entry is safe to step onto, and
today the row cannot say.

**Independent Test**: a dock open on a service with three media entries — one whose bytes are in
the companion's library, one whose bytes are not local but are shared online, one whose bytes are
neither — shows three different marks on the three header rows before any step, with no page
reload as the companion's file list changes.

**Acceptance scenarios**

1. **Given** a media entry whose file is in the local companion library, **When** the dock runner
   paints, **Then** that entry's header row carries the available mark (a glyph with the state in
   words as its accessible name and tooltip).
2. **Given** a media entry whose file is not local but is listed by `/media-library/cloud/manifest/`,
   **When** the rows paint, **Then** its mark reads available online; for a file in neither, the
   mark reads not available.
3. **Given** the companion cannot be reached, **When** the rows paint, **Then** the mark reads
   local library unavailable, never not available.
4. **Given** two media entries name the same file (same SHA-256), **Then** both rows show the
   same state.
5. **Given** a service with text, song and media entries, **When** the runner paints, **Then**
   only media entries carry the mark — the mark sits in the header row, trailing beside the kind
   mark, on every media entry, live or not.

### US2 — Every media entry's file downloads automatically and shows its progress in the row (P1)

**Why this priority**: the owner's answer (Clarify, 2026-12-31): "i want it to automatically
downloads all media entry's files regardless of it being the live-entry or not. and keep trying
to download until it is downloaded (or the file being unavailable elsewhere)"; and "available
online" without a progress answer leaves "is it coming, and how far" unanswered.

**Independent Test**: hold the companion's `/v1/transfers` moving `bytes_done` for an entry's
file from 0 % through 25 % and 60 % to the transfer completing, and watch the mark's progress and
label move in place on the same row, the available mark arriving on completion — on a media entry
that is **not** the live one.

**Acceptance scenarios**

1. **Given** the open service holds three media entries, none local and all listed in the cloud
   manifest, and the dock reads the manifest, **When** the reconcile runs, **Then** the dock asks
   the companion to auto-download all three files (the live entry's and the others'), and the
   marks of the non-live entries read downloading with progress.
2. **Given** an active download transfer for a media entry's file whose `size` is known, **When**
   the poll reads `bytes_done`, **Then** the mark reads downloading with that percentage and its
   ring shows it; a poll that advances `bytes_done` moves the mark in place — the header row is
   the same DOM node, no rebuild, no flash.
3. **Given** the transfer's `size` is 0, **When** the download is active, **Then** the mark shows
   the indeterminate downloading state with no percentage.
4. **Given** the transfer completed and the file is in `/v1/files`, **Then** the mark for that
   entry reads available without a page refresh.
5. **Given** a download fails while the file is still available online, **Then** the mark keeps
   reading downloading (retrying) while the companion's auto-download row is still pending, and
   the companion retries with its backoff until the file is downloaded; **Given** the file stops
   being available online (its share expired or its service date passed), **Then** the mark
   reads not available (or available if the last attempt had already saved it) and no retry
   continues; **Given** a transfer failed with no retry pending, **Then** the mark reads failed
   with the transfer's error as its tooltip.
6. **Given** the live media entry's bytes are not local, **Then** its mark moves from available
   online to downloading and then to available, following that same transfer (the existing
   spec 314 behaviour, now on every media entry).

### US3 — A changed service updates the dock's list in place (P1)

**Why this priority**: the owner's first half — "fix and revamp some of the in-place update
behavior in the dock" — and their Clarify answer: "i dont know if they are actually happen, but
make sure both of those are fixed" (both the whole-list rebuild and the jump/lost block/lost
hover).

**Independent Test**: with the dock on a service, edit one entry's title elsewhere; within a poll
the changed header row flashes in place, every other row is the same DOM node, the expanded block
stays open, the scroll offset is unchanged and the live row and its pinned strips are unchanged.

**Acceptance scenarios**

1. **Given** the dock runner shows a service and one entry's title is edited elsewhere, **When**
   the fresh data lands, **Then** that header row updates in place and carries the shared soft
   flash cue (`targetFlash`), every other row keeps its DOM node, and no unchanged row flashes.
2. **Given** an entry is added elsewhere, **When** the fresh data lands, **Then** the new row
   enters at its ordered position, its neighbours slide, the other rows keep their nodes, and the
   live row and hand-opened blocks are kept.
3. **Given** an entry is deleted elsewhere, **When** the fresh data lands, **Then** its row
   leaves, the rest keep their nodes, the list's scroll offset is unchanged beyond the removed
   row's height, and the live place moves as `GKPSDisplayTransitions.decide` already decides
   (spec 259).
4. **Given** a row is hovered or holds a hand-opened block, **When** a re-read brings the same
   service data, **Then** the row keeps its hover and its block stays open, and the list's scroll
   position is exactly where it was.
5. **Given** a Go To block is up, **When** the dock re-reads the open service, **Then** the go to
   block and its rows are untouched.
6. **Given** the picker is the view, **When** the dock re-reads the open service, **Then** nothing
   on the picker moves.
7. **Given** `prefers-reduced-motion: reduce`, **Then** the change lands with no enter or exit
   travel and no slide; only the flash colour remains.

### US4 — A changed text-entry screen arrangement reaches every surface that shows its screens (P1)

**Why this priority**: the owner's gate-1 report (2026-12-31): "when a text entry screen breaks are
changed, the screens do not reflect the changes. like, for example, screen 1 and 2 are merged. the
screen 1 is indeed becomes the merged texts, but the screen 2 stays and not removed. i want you to
look for that kind of behaviors and fix them."

**Independent Test**: with the dock runner open on a service holding one text entry in two screens
and that entry's block open, merge screen 1 and 2 from Preview; within a poll the dock shows one
screen row with the merged text and no screen-2 row, and the projector on air on that entry shows
a screen of the entry that exists — never a screen the edit removed.

**Acceptance scenarios**

1. **Given** a text entry whose screens are two and whose block the dock runner shows (screen rows), **When** a break between the two is removed (merged) and the dock re-reads the service, **Then** the dock shows the entry's one content screen with the merged text and its trailing rest, and the old second screen's row is gone.
2. **Given** the same entry, **When** a break is added (split) or the screen mode changes (multi-line ↔ single-screen), **Then** the dock's screen rows for the entry count equals the new screens, each row carrying its own lines.
3. **Given** the dock shows the service while nothing is on air (the browsing state), **When** the breaks are saved, **Then** the dock list still picks up the fresh service data on its next re-read in place (its screen rows follow the new set), and nothing is written to the display state.
4. **Given** the projector is on air on that text entry at a screen that the merge removes, **When** the projector re-reads the service, **Then** its live screen is a screen of that entry that still exists (the shared decision of spec 259 lands it on a screen that is present), and its corner cue's screen count equals the new screen count.
5. **Given** the overlay is on air on that entry, **Then** the same: it paints a screen that still exists and never the removed one.
6. **Given** the dock's in-place reconciliation of US3 is in force, **When** the fresh data changes one text entry's screen count, **Then** that entry's block is reconciled to the new screen set (its removed screen rows are removed, new ones added) while the other entries keep their nodes.
7. **Given** the overlay is on air on a screen the change removes, **When** its re-read lands, **Then** it paints through the shared decision (`decide`) — the screen of that entry that holds the lines that were on air — never the screen that now sits at the old raw index (another entry's screen, a rest or nothing).
8. **Given** the media source holds a media entry and its re-read lands after an earlier entry's screens changed, **Then** the source resolves its held entry by identity through the same decision and keeps painting that entry — never a screen the old index now names.
9. **Given** the projector is on air on the second screen of a text entry (offset 1) and the operator merges screens 1 and 2, **When** the projector re-reads, **Then** it stays on the screen that holds those lines (the merged screen, now screen 1), not the trailing rest.
10. **Given** the reading page in the same browser as the projector saved a change to the on-air service (an entry edit, a screen-break save, a verse edit), **Then** the same-browser `update` message is broadcast at once (today only the reorder drag sends it) so the projector re-reads without waiting for the 10 s poll.
11. **Given** a surface's re-read corrects the live screen (the decision returns a different index), **Then** that surface writes the corrected screen to the browser-local display state so every reader in that browser agrees (the projector's silent re-read today does not).

### Edge Cases

- **When** the companion has not answered yet (`/files` slow), **Then** a media row shows its mark
  once the answer lands, never a "not available" guess before it.
- **When** an entry's file is replaced mid-service (a new SHA), **Then** the mark re-evaluates for
  the new file and the old transfer no longer counts for it.
- **When** the dock's page is hidden, **Then** no poll runs (as today) and the marks stay as they
  were; on returning visible the next poll catches up.
- **When** the pointer hovers or focuses a row whose data changed, **Then** the row updates in
  place and keeps its hover or focus.
- **When** a change lands while a crossing morph is running, **Then** the morph finishes over its
  own two nodes and the settled list is the reconciled one (no stranded node).
- **When** a media entry has trailing rest screens or a section break beside it, **Then** only the
  media entry's header row carries the mark; breaks and other kinds carry none.
- **When** a transfer for the file is `cancelled`, **Then** the mark returns to its previous state
  (available online), not failed.
- **When** a service has no media entries, **Then** the dock starts no auto-download and the
  marks' poll does not run (as today).
- **When** a text entry's screen arrangement changes while its entry is live on the air and the display was on a screen the change removes, **Then** the display lands on a screen of the entry that exists (never blank-by-stale-index, never the removed screen).
- **When** any change alters the number of screens of an entry — a text entry's breaks or mode, a song's selected verses, a passage's verse range — **Then** every surface re-reads the new screen set; no surface keeps a row, count or screen that the change removed (the sweep the owner asked for).
- **When** the dock shows a service that is not the one on air, **Then** a re-read of that service still lands in place: the list, its screen rows and the marks follow the fresh data, and nothing is written to the display state.
- **When** a media entry's file is neither local nor in the manifest, **Then** no auto-download is
  asked for it and the mark reads not available (or unknown while the companion is unreachable).

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Every media entry in the dock runner SHALL carry a download-state mark in its header row, trailing beside its 16 px kind mark and left of the chevron (live or not): available (the file is in this computer's companion library), available online (not local, listed by `/media-library/cloud/manifest/`), not available (neither), downloading (an active transfer or a pending automatic download for the file), and failed (the file's last transfer failed with no retry pending); the glyph SHALL be `aria-hidden` and the mark SHALL carry its state in words as its accessible name and tooltip. Text entries, songs, passages, breaks and notes carry no mark. | `new: dock/R23` |
| FR-002 | The state SHALL come from the data the dock already fetches — the companion's `/v1/files` and `/v1/transfers` (with its `retrying` list), and the server's `/media-library/cloud/manifest/` — and when the companion is unreachable or has not answered yet the mark SHALL read local library unavailable (unknown), never not available. | `new: dock/R23` |
| FR-003 | While an active download transfer exists for the file, the mark SHALL show determinate progress from `bytes_done` against the transfer's `size` (as a percentage and a ring), and an indeterminate downloading state when `size` is 0; a poll that advances `bytes_done` SHALL move the mark in place without rebuilding the row. | `new: dock/R23` |
| FR-004 | On completion the mark SHALL become available on the next poll without a page refresh; while an automatic download is pending a retry the mark SHALL keep reading downloading (retrying); on a failure with no retry pending it SHALL read failed with the transfer's error as its tooltip; a cancelled transfer SHALL return the mark to its previous state. | `new: dock/R23` |
| FR-005 | The dock SHALL auto-download every media entry's file of the open service, regardless of which entry is live: for each media entry of the open service whose file is not in the companion's `/v1/files` and is listed in `/media-library/cloud/manifest/`, the dock SHALL sync the manifest's hashes to the companion (`/v1/auto-downloads/sync`), obtain the file's download permission from the server (`/media-library/cloud/<sha>/download/`) and start it as a companion automatic download (`/v1/transfers` with `direction: 'download'`, `automatic: true`); the companion's auto-download scheduler SHALL keep retrying with its backoff until the file is in the library or it is no longer available online. The live-entry auto-download (spec 314 FR-006) becomes the same reconcile applied to every media entry. | `new: dock/R23`, `overlay/R9` (unchanged) |
| FR-006 | The dock SHALL refresh the marks' data on the existing cadences: the 2 s companion poll while any media entry of the open service is unsettled (a download active or retrying, or a state unknown), and the 10 s service re-read as today; the picker SHALL carry no mark. | `new: dock/R23` |
| FR-007 | On fresh data for the open service (the 10 s version poll or the same-browser `update` message), the dock SHALL reconcile the runner list by entry key in place: unchanged rows keep their DOM nodes, their hover/focus and no flash; a changed row updates in place and flashes with the shared soft flash cue (`targetFlash`, 1.8 s, reading/R100); added rows enter at their ordered position; removed rows leave; neighbours slide — while the live row, hand-opened blocks, the scroll offset, the pinned strips and the go to block stay as they were. The list SHALL NOT jump, lose a hand-opened block or lose a row's hover on a re-read that brings the same service data. The fresh data SHALL be applied in place whether or not the service the dock shows is the one on air (the browsing state today drops every re-read). An entry whose screens changed SHALL reconcile its block's screen rows to the new set (a removed screen's row is removed, a new screen's row is added) while the entry's own header row and every other row keep their nodes. | `dock/R21` (modified) |
| FR-008 | Existing dock rules SHALL hold: the live place follows `GKPSDisplayTransitions.decide` (spec 259); an explicit service open still starts every block shut except the live entry's; reduced motion lands changes instantly. | `dock/R21`, `dock/R14` |
| FR-009 | The reconciliation SHALL key on the identity the dock already has — the entry key the projector island carries (`li[data-entry-key]`) and the screen rows' `data-screen` — and SHALL NOT introduce a new identifier. | `dock/R21` (modified) |
| FR-010 | When a text entry's screen arrangement changes — a break merged or split, or the screen mode changed — every surface that shows that entry's screens SHALL reflect the new screen set on its next re-read: the dock runner's screen rows for the entry show exactly the new screens (a merged screen's row is gone, a split screen's row appears at its place), and the projector and the overlay paint a screen of the entry that exists, never a screen the change removed; the projector's corner cue screen count SHALL equal the new count. | `new: dock/R23` |
| FR-011 | The dock SHALL apply a re-read of the service it shows in place in the browsing state too (the dock showing a service that is not the one on air): its list, screen rows and marks follow the fresh data, and the display state is written only when the service shown is the one on air (the existing rule). | `new: dock/R23` |
| FR-012 | Any change that alters the number of screens of an entry — a text entry's breaks or mode, a song's selected verses, a passage's verse range, an entry's deletion — SHALL reach every surface that lists or counts screens (the dock runner, the projector's screens and cue, the overlay); no surface SHALL keep a row, count or screen that the change removed. | `new: dock/R23` |
| FR-013 | After a re-read whose screen set changed, the overlay and the media source SHALL resolve what they paint through the shared decision (`GKPSDisplayTransitions.decide`) against the payload they held, never by indexing the fresh screens with the stored screen number: the overlay paints the screen of the entry that holds the lines that were on air; the media source resolves its held entry by identity. (Today both index `data.screens[state.screen]`, so a shrunk screen set paints the next entry's screen, a rest, or nothing.) | `new: dock/R23` |
| FR-014 | The shared decision SHALL treat a change of a text entry's screen layout (same text, different screen breaks or mode) as a layout change, not a title-only edit: the live place SHALL land on the screen that holds the first line of the screen that was on air (so merging screens 1 and 2 from screen 2 lands on the merged screen), never on the trailing rest or on a screen the change removed. (Today `decide` compares only `content` and `title`, sees them equal, and keeps the old offset into the new, shorter layout.) | `dock/R21` (modified) |
| FR-015 | A saved change to the on-air service made in the reading shell (an entry save or delete, a screen-break or mode save, a verse edit) SHALL broadcast the same-browser `update` message (`gkpsDisplay.changed()`), as dock/R13 and spec 195 state; today only the reorder drag sends it, so same-browser surfaces wait for the 10 s poll. | `new: dock/R23` |
| FR-016 | When a surface's re-read corrects the live screen (the decision returns a different index), that surface SHALL write the corrected screen to the browser-local display state so every reader in that browser agrees; the projector's silent re-read today updates `current` locally without writing it. | `new: dock/R23` |

### Key Entities

- **Download-state mark** — the per-row element in a media entry's header; one of available,
  available online, not available, downloading (with progress), failed, or unknown (local library
  unavailable). Presentation only; never persisted.
- **Media file state** — what a mark is derived from: local (the companion's `/v1/files` carries
  the SHA), online (the cloud manifest lists the SHA with its `eligible_until`), transfer state
  (the SHA's transfer in `/v1/transfers`: `status`, `bytes_done`, `size`, `error`), and a pending
  automatic download (the SHA in the companion's `/v1/transfers` response `retrying` list).
- **Entry key** — `li.dataset.entryKey`, the projector island's stable entry key (spec 259), plus
  `data-index` as today; the reconciliation key for FR-007.
- **Screen row** — one `.screenerow` inside an entry's block in the dock runner, keyed by its
  `data-screen` index into the fresh screen island; a text entry's screens come from its
  `screen_breaks` (merged/split breaks or a screen-mode change give a different count).
- **Screen arrangement** — a text entry's screen breaks and mode; a song's selected verses and a
  passage's verse range — whatever decides how many screens an entry has.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A media entry's header row tells available, available online, not available, downloading and failed at rest, and unknown when the companion is unreachable | New Playwright e2e module (`tests/e2e/test_dock_download_state.py`) with the companion routes held and answered |
| SC-002 | Advancing `bytes_done` moves the mark in place: the same row node, the ring's `--progress` and the label follow | Same module: a 0 → 25 → 60 → complete transfer sequence on a non-live media entry |
| SC-003 | Every media entry of the open service starts its auto-download with no entry live | Same module: three media entries, none local, all online → three automatic download requests, marks downloading |
| SC-004 | A service change updates one row in place: that row flashes with `targetFlash`, every other row keeps its DOM node, the open block stays open and the scroll offset is unchanged | Same module, node-identity probe after the spec 293 pattern |
| SC-005 | Neighbouring dock suites stay green | `tests/e2e/test_dock_*.py`, `test_media_play_states.py`, `test_live_display_transitions.py` |
| SC-006 | After merging two screens of a text entry, the dock runner shows one screen row with the merged text and the old second screen's row is gone; a split adds its row; the projector's cue count and screen set agree | New Playwright e2e module (`tests/e2e/test_dock_screen_breaks.py`) plus the existing `test_text_screen_breaks.py` patterns |
| SC-007 | The dock's browsing state picks up a re-read in place; its screen rows follow the fresh set | Same module: service shown but not on air, edit breaks elsewhere, next poll updates rows without a reload |
| SC-008 | After a screen-count change, the overlay and the media source paint through the shared decision (never the raw-index screen), and the projector from screen 2 of a merged pair lands on the merged screen, not a rest | New Playwright e2e module (`tests/e2e/test_stale_screen_sweep.py`) with the spec 259 transition fixtures |
| SC-009 | A reading-shell save to the on-air service broadcasts `update` at once and the projector re-reads without waiting for the poll; a corrected screen is written back to the state | Same module: broadcast observed on the display channel, projector screen corrected within one animation frame after a break save |

## UI/UX

Static preview at `specs/323-dock-download-progress/preview/index.html` (the dock's real head —
`tokens.css` + `obs-dock.css` — and the real runner markup, one specimen per state). Numbers
below are the preview's; Plan confirms them at gate 2.

- **Layout / position**: the mark sits in the media entry's header row at the trailing edge, left
  of the kind mark and chevron, centred on the row; it adds no new row, no panel and no text line.
- **Size / spacing**: a **16 × 16 px** glyph in a **20 × 20 px** box (measured in the preview),
  **10 px** clear of the kind mark — the row's own gap, since the mark takes the one auto margin —
  and the row's height stays **38 px** with the number column unchanged; the chevron keeps its
  trailing offset.
- **Colour / typography**: existing tokens only — the mark takes the header's `--quiet` ink at
  rest, the live ink on the live header; downloading uses the accent ring treatment; failed uses
  `--danger`; no new colour literal, no text label.
- **States**: available · available online · not available · downloading (indeterminate and
  determinate with `--progress`) · failed · unknown (local library unavailable); hover and focus
  follow the header row's existing faces; reduced motion keeps the ring static.
- **Motion**: the mark appears with the row's own enter (180 ms `freshness-row-in`); a changed row
  flashes with `targetFlash` (1.8 s, `var(--ease-timing)`, full tint at 8 %, held to 40 %,
  transparent by 100 % — reading/R100); exit 150 ms; neighbours slide with the 200 ms FLIP.
- **Responsive**: the mark is centred in its box at every panel width; no breakpoint; a header that
  wraps to several lines keeps mark and chevron centred on the whole row (dock/R20).

## Assumptions

- The mark is for the operator only: no new picker entry, no new panel, no new section, and the
  transport row still narrates no byte state (spec 314's owner call) — the mark replaces nothing
  in the transport.
- The mark reflects the dock's existing data sources (`/v1/files`, `/v1/transfers` including
  `retrying`, `/media-library/cloud/manifest/`, `/media-library/cloud/<sha>/download/`); no new
  endpoint, model field or companion route is added.
- All five media families (image, audio, video, PDF, slides) carry the mark; a media entry with
  several media screens (rare) takes the state of its first media screen's file.
- A template's fill-in media slot never appears in the dock (dock lists dated services only), so
  the mark applies to media entries only.
- The in-place reconciliation covers the runner list and its pinned strips; the picker, the go to
  block and the transport are outside it.
- The automatic download is asked for the **open service's** media entries (the dock knows only
  what it lists); the manifest itself is server-wide (all active dated services today or later),
  so the sync keeps the whole manifest's hashes.
- The mark's accessible name and tooltip carry the state's words; the glyph stays `aria-hidden`
  (assumed at Clarify close — the owner answered placement only).
- Two cards land on this one spec: ITEM-356 is the download state, ITEM-357 the in-place revamp;
  ITEM-358 is the gate-1 addition — a screen-break change must reach every surface that shows the
  entry's screens.
- The gate-1 sweep covers the surfaces that list or count screens — the dock runner's screen
  rows, the projector's screens and corner cue, the overlay. Screens the server builds are
  already the fresh ones (the islands are computed per request from `screen_breaks`); the fix is
  the client-side reconciliation and the dock's dropped re-read, assumed at Specify and pinned
  at Plan/Phase 0.

## Clarifications

### Session 2026-12-31

- Q: Dock in-place updates — what bothers the owner today: the whole list rebuilding, or the list
  jumping / losing an open block or hover? → A: "i dont know if they are actually happen, but
  make sure both of those are fixed" — the slice fixes both (FR-007).
- Q: Where should the download-state mark sit? → A: Entry header row, trailing beside the kind
  mark (owner selected).
- Q: Should the operator be able to start a download from the mark for a non-live media entry, or
  does downloading stay automatic for the live entry only? → A: automatic download of all media
  entries' files regardless of live state, keeping trying until downloaded or the file is
  unavailable elsewhere (FR-005; the mark itself stays report-only).
- Q: Which media entries carry the mark? → A: every media entry in the open service (US1/AC5,
  FR-001).

Zero `[NEEDS CLARIFICATION]` markers remain; no question was skipped.

### Gate 1 feedback — 2026-12-31

- Gate 1 answered **Changes needed** with a new concern added to the slice: "also when a text entry
  screen breaks are changed, the screens do not reflect the changes. like, for example, screen 1
  and 2 are merged. the screen 1 is indeed becomes the merged texts, but the screen 2 stays and
  not removed. i want you to look for that kind of behaviors and fix them." The spec re-enters at
  Specify: US4, FR-010–FR-012, SC-006–SC-007 and card ITEM-358 are added; Gate 1 re-opens.

### Gate 1 feedback — round 2, 2026-12-31

- Gate 1 answered **Changes needed** with a question: "are you sure the is no other stale
  screen/entry cases aside from that merge thing?" — followed by a code audit (next section).
  The audit found four more stale-screen/entry cases beyond the dock's dropped re-read: the
  overlay and media source index fresh screens with the stored screen number (FR-013); the shared
  decision keeps the old offset into a re-laid-out text entry and lands on the trailing rest
  (FR-014); only the reorder drag broadcasts the same-browser `update` message (FR-015); and a
  silent projector re-read corrects its own place without writing it to the state (FR-016).
  US4 gained scenarios 7–11, SC-008–SC-009, and FR-013–FR-016 were added.

## Audit — stale screen and entry cases (answer to the gate-1 question)

Read from the code on 2026-12-31 (`static/web/obs-dock.js`, `projector.js`, `obs-overlay.js`,
`obs-media.js`, `display-transitions.js`, `display.js`, `preview.js`, `entries.js`, `reading.js`,
`multimedia/web/reading/views.py`). The screens are always built fresh by the server from
`screen_breaks`; every stale case is a client that keeps or indexes an old screen set.

| # | Case | Where | Status |
| --- | --- | --- | --- |
| A | **The dock in the browsing state drops every re-read**: `applyFreshData` returns at once when `state.service !== id`, so a dock showing a service that is not on air in its browser never applies the 10 s poll, the `update` message or a fresh cache — its whole list and its screen rows stay stale (an old screen 2 row after a merge, an edited title, an added or deleted entry). | `obs-dock.js` `applyFreshData` line 552; `wireReread` | covered by FR-011 / FR-007 (US3, US4/AC3) |
| B | **The overlay and the media source paint by the raw stored screen number**: `data.screens[Math.max(0, latest.screen)]` — after any screen-count change (text breaks/mode, song verses, passage range, deletion) the index names a different screen: the next entry's first screen, a rest, or nothing (`null` → blank while on air). Neither uses `decide`. | `obs-overlay.js` `sync`; `obs-media.js` `sync` | new — FR-013 (US4/AC7–8) |
| C | **The shared decision keeps the old offset into a re-laid-out text entry**: for a text entry `content` is its text, unchanged by breaks or mode, so `decide` finds content and title equal and returns `min(newEnd, newStart + offset)` — merging screens 1+2 from screen 2 (offset 1) lands on the trailing rest, not the merged screen. | `display-transitions.js` `decide` line 115–116 | new — FR-014 (US4/AC9) |
| D | **Same-browser `update` is broadcast only by the reorder drag**: `gkpsDisplay.changed()` is called only from `reorder.js`; an entry save/delete, a screen-break save and a verse edit in the reading shell never send `{type: 'update'}`, so same-browser surfaces wait for the 10 s poll (dock/R13 and spec 195 say the message covers the immediate case). | `display.js` `changed`/`update`; only caller `reorder.js:284` | new — FR-015 (US4/AC10) |
| E | **A silent projector re-read corrects its own place but does not write it back**: `render(true)` is silent, so after `decide` returns a different screen the browser-local state still holds the old number for any other reader in that browser (another projector tab, a same-browser layout). | `projector.js` `reflow` → `render(true)`; `render` writes only when `!silent` (line 769) | new — FR-016 (US4/AC11) |
| F | The dock's in-place reconciler (this slice) must rebuild an entry's screen rows when its count changed instead of keeping the old rows — the mechanism the owner's merge report needs. | `obs-dock.js` `renderList` (full rebuild today) | covered by FR-007 (US3) / FR-010 (US4/AC1, 6) |

Not stale (checked): the projector's fetch-and-swap re-read (fresh `stage.innerHTML` + `decide`, versionpoll and `update` message); the dock's on-air re-read (fresh list through `decide`); the overlay's 10 s poll drops its cache and re-reads the islands; the reading shell's same-page refresh reconciles line rows (it never lists screens); the preview modal's gap list redraws after a save.

