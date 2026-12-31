# Feature Specification: The projector remembers where each PDF, deck, text, song, and passage entry was left

**Slice**: `specs/322-projector-entry-position-memory`
**Branch**: `fix/322-projector-entry-position-memory`
**Created**: 2026-12-30
**Status**: Accepted (gate 1, 2026-12-31)
**Revised**: 2026-12-31 — gate 1: memory lives only while the projector page stays open; closing or reloading the projector window does not remember the position and starts the entry at its first position. Earlier gate 1 revisions: remember each position on every leave-and-return path inside the open page (display off/on, Ctrl+Arrow, entry list, Go To + Back, cue controls, Update, service switch), not only display off/on; cover PDF, deck, multi-screen text, song and passage entries; the entry completes and resets to its first position only when the operator advances normally past the entry's trailing rest into the next entry (advancing from the last page/screen/verse onto the trailing rest is not completion).
**Input**: owner message (2026-12-30), verbatim: "when you toggle the display off and then on in the projector, it does not remember the page position of pdfs/decks/slides before the display is off and go to the first page."
**Input (scope, gate 1 a)**: owner message (2026-12-30), verbatim: "i want you to make sure that everytime the operators leave the pdf/slides entries (either by jumping to the next/previous entry directly using ctl+arrows, jumping to a particular entry using entry list, opening a go to, or closing the projector window (or any other ways that i havent mentioned), it return to the last page position when it comes back. also do that for the multi-screen text entries"
**Input (scope, gate 1 b)**: owner message (2026-12-30), verbatim: "i think we should also do that to the song and passage entries"
**Input (completion rule, gate 1 c)**: owner message (2026-12-30), verbatim: "please note that advancing from the last screen/page/verse to the next normally measn it has completed the entry and the position is reset to the first screen/page/verse when it goes back to that entry"
**Input (window close rule, gate 1 d)**: owner message (2026-12-31), verbatim: "i think closing the projector window should not remember the position. reset to the first position."
**Input (completion correction, gate 1 e)**: owner answer (2026-12-31), verbatim: "Trailing rest stays unfinished — reset only when advancing past the rest to the next entry"
**Demand**: card `ITEM-355` (Speccing)
**Capability**: new requirement in `projector` (`R24` allocated at Fold)
**Preview**: static preview at `specs/322-projector-entry-position-memory/preview/index.html`
**Gate 1**: accepted by the owner on 2026-12-31 after the trailing-rest correction (the earlier rev 5 acceptance was re-confirmed on the corrected wording); gate 2 stays pending

A PDF entry or a converted PowerPoint deck shows one page at a time, and `ArrowRight`/`ArrowLeft`
turn its pages before moving to the next or previous service screen (specs 117, 118). Other
entries show several screens too: a text entry split over several screens (`split_total > 1`), a
song entry (each selected verse split into line-pair screens, with a rest between verses), and a
passage entry (one verse per screen, with the verse counter in the cue). The operator moves
between entries with Ctrl/Cmd+Arrow (`moveEntry`), the corner cue's next/previous entry control,
the Service entries list, or a Go To and Back; and may close and reopen the projector window or
reload the page.

Today the position inside such an entry is not remembered across display off/on, Go To, or entry
jumps. The projector holds `pdfPage` and the current screen index only as page state, and every
entry jump calls `moveTo(entry.start)`. `renderPDFScreen()` treats `showing=false` (display off), a
Go To detour, or a replaced stage as leaving the media host, calls `clearPDFScreen()`, resets
`pdfPage` to 1 and destroys the document. So turning the display off and on, opening and closing a
Go To, jumping away and back with Ctrl+Arrow or the entry list, or switching entries all start the
PDF or deck again at page 1. A multi-screen text entry, a song entry or a passage entry starts
again at its first screen/verse on the same entry jumps, while its screen index survives a display
off/on. Closing and reopening the projector window already restores the stored display screen
index for text/song/passage entries (and page 1 for PDFs); the owner now asks that closing or
reloading the window start the entry at its first position instead.

The fix is client-side in the projector page: keep, in the open page's memory only, per service
and stable entry key, the last position shown in each PDF entry (its page), each converted deck
entry (its page), each multi-screen text entry (its text screen), each song entry (its verse
screen), and each passage entry (its verse). Update it on every page/screen step; restore it
whenever the entry is entered again inside the open page; reset it when the operator advances
normally past the entry's last position (entry completed); and reset it when the projector window
is closed or the page is reloaded — the reopened page paints the entry's first position. No
storage across windows, no server, template, URL, dependency or style change, and the display
state stays as it is.

## User Scenarios & Testing

### US1 — Turning the display off and on resumes the same PDF or deck page (P1)

**Why this priority**: the reported defect; every operator who blanks the screen during a PDF or
slide deck and turns the display back on loses the page.

**Independent Test**: show a three-page PDF on the projector, step to page 2 (`2/3` in the corner
cue), toggle the display off and on; page 2 paints again and the cue reads `2/3`.

**Acceptance scenarios**

1. **Given** a three-page PDF entry showing at page 2 (`2/3`), **When** the display is turned off
   and then on, **Then** page 2 paints again and the corner cue reads `2/3`.
2. **Given** a converted PowerPoint deck showing at page 3 of 3, **When** the display is turned
   off and then on, **Then** page 3 paints again and the cue reads `3/3`.
3. **Given** repeated off/on toggles on a PDF at page 2, **Then** page 2 paints again each time
   and stepping forward still goes to page 3 and then the next entry.
4. **Given** a PDF unavailable on this computer, **When** the display is turned off and on,
   **Then** the unavailable mark stays as today.

### US2 — Leaving and returning to a PDF or deck entry inside the open window resumes its last page (P1)

**Why this priority**: the owner's scope — every way of leaving the entry inside the open window
must return to the last page shown.

**Independent Test**: put a three-page PDF at page 2, leave by each in-window path (Ctrl+Arrow to
the next entry and back, the Service entries list to another entry and back, Go To then Back,
the cue's entry control), and each return paints page 2 with cue `2/3`, not page 1 and not page 3.

**Acceptance scenarios**

1. **Given** a PDF at page 2, **When** the operator presses Ctrl/Cmd+ArrowRight to the next entry
   and then Ctrl/Cmd+ArrowLeft back, **Then** page 2 paints with cue `2/3`; the same holds for
   Ctrl/Cmd+ArrowLeft away and Ctrl/Cmd+ArrowRight back, and for Ctrl/Cmd+Home/End entry jumps.
2. **Given** a PDF at page 2, **When** the operator jumps to another entry from the Service
   entries list (or the cue's entry controls) and then chooses the PDF again, **Then** page 2
   paints with cue `2/3`.
3. **Given** a PDF at page 2, **When** the operator opens Go To, paints a passage or song, and
   then goes Back (or presses Escape), **Then** page 2 paints with cue `2/3`.
4. **Given** a PDF at page 2, **When** the operator adopts another service and later adopts the
   first service again in the same open window, **Then** page 2 paints with cue `2/3`.
5. **Given** a PDF at page 2, **When** a stage Update keeps the entry at the same version, or the
   stage reflows, **Then** page 2 stays and paints after the render with cue `2/3`.
6. **Given** a PDF at page 2, **When** the operator steps out with the cue's next-entry control
   and returns, **Then** page 2 paints with cue `2/3`.
7. **Given** a converted PowerPoint deck at page 3 of 3, **When** it is left by any in-window path
   above and entered again, **Then** page 3 paints with cue `3/3`.
8. **Given** a PDF or deck at its last page, **When** the operator advances normally to its
   trailing rest, **Then** the entry is not yet complete: leaving from the rest and returning
   paints the last page. **When** the operator advances normally from that rest into the next
   entry, **Then** the entry is complete and a later return to it inside the open window paints
   page 1, not its last page. Leaving from the last page or the rest by a direct entry jump
   (Ctrl/Cmd+Arrow, entry list, Go To) is not completion and keeps the last page.

### US3 — Leaving and returning to a multi-screen text entry inside the open window resumes its last screen (P1)

**Why this priority**: the owner's second request — a text entry split over several screens
should resume the screen it was left on.

**Independent Test**: show a three-screen text entry, step to screen 2 (`2/3` in the cue), leave by
each in-window path (Ctrl+Arrow, Service entries list, Go To then Back, cue controls), and each
return paints screen 2 with cue `2/3`; a first visit still starts on screen 1.

**Acceptance scenarios**

1. **Given** a text entry with three text screens at screen 2 (`2/3`), **When** the operator
   leaves with Ctrl/Cmd+Arrow and returns, **Then** screen 2 paints with cue `2/3`.
2. **Given** the same entry at screen 2, **When** the operator jumps away through the Service
   entries list or the cue's entry controls and chooses the entry again, **Then** screen 2 paints
   with cue `2/3`.
3. **Given** the same entry at screen 2, **When** the operator opens Go To and goes Back, **Then**
   screen 2 paints with cue `2/3`.
4. **Given** the same entry at screen 2, **When** the operator adopts another service and back,
   or a stage Update keeps the entry, **Then** screen 2 paints with cue `2/3`.
5. **Given** the operator returns to the entry from its blank rest screen (the built-in screen
   after the text screens), **Then** the last text screen shown is what resumes, not the rest
   screen as a remembered position.
6. **Given** a text entry with only one text screen (or a single-screen text entry), **Then** its
   behaviour is unchanged: it has no inner position to remember.
7. **Given** a multi-screen text entry at its last text screen, **When** the operator advances
   normally onto its trailing rest, **Then** the entry is not yet complete and leaving from the
   rest returns to the last text screen; **When** the operator advances normally from that rest
   into the next entry, **Then** the entry is complete and a later return paints its first text
   screen, not its last one.

### US4 — Leaving and returning to a song or passage entry inside the open window resumes its last verse screen (P1)

**Why this priority**: the owner's third request — song and passage entries must resume their
last position too.

**Independent Test**: show a song entry at verse 1's second split (`2/2` in the cue) and a
three-verse passage at verse 4 (`4/5` verse counter in the cue), leave by each in-window path and
return; the song resumes that verse screen with the right bait marked and split cue, and the
passage resumes that verse with its verse counter.

**Acceptance scenarios**

1. **Given** a song entry with two verses showing verse 1's second split (`2/2`), **When** the
   operator leaves with Ctrl/Cmd+Arrow, the Service entries list, the cue controls or Go To then
   Back, and returns, **Then** that same verse screen paints with its split cue `2/2` and its bait
   marked, not the first screen of verse 1.
2. **Given** the same song entry at verse 2's screen, **When** the operator adopts another
   service and back, or a stage Update keeps the entry, **Then** verse 2's screen paints again
   with its cue and bait mark.
3. **Given** a song entry, **When** the operator selects verse 2 with the cue's bait button and
   later leaves and returns, **Then** the last song screen shown (in verse 2) is what resumes.
4. **Given** a passage entry with verses 3 to 5 showing verse 4 (`4/5` in the cue), **When** the
   operator leaves by an in-window path (Ctrl/Cmd+Arrow, the Service entries list, the cue
   controls, Go To then Back, adopting another service and back), **Then** verse 4 paints with the
   verse counter `4/5`, not verse 3.
5. **Given** a song entry left from a rest screen (between verses or after the last verse), **Then**
   the last non-blank song screen shown resumes, not the rest as a remembered position.
6. **Given** a passage whose translation was flipped while verse 4 was showing, **When** it is left
   and re-entered, **Then** verse 4 resumes with the existing default translation rule (translation
   choice is not part of the remembered position).
7. **Given** a song or passage entry never shown in the open window, **When** the operator enters
   it, **Then** it starts at its first screen/verse as today.
8. **Given** a song entry at its last non-blank song screen (the last split of its last verse)
   or a passage entry at its last verse, **When** the operator advances normally onto the
   trailing rest, **Then** the entry is not yet complete and leaving from the rest returns to the
   last song screen or verse; **When** the operator advances normally from that rest into the
   next entry, **Then** the entry is complete and a later return paints its first song screen or
   first verse, not the last one. Advancing from a verse's last split into a rest between song
   verses does not complete the song entry either.

### US5 — Closing or reloading the projector window starts the entry at its first position (P1)

**Why this priority**: the owner's gate 1 rule — closing the window must not remember the inner
position, even though the display state still restores the same service and screen.

**Independent Test**: for each of a PDF at page 2, a multi-screen text at screen 2, a song at
verse 2, and a passage at verse 4, close and reopen the projector window (or reload it): the same
service and entry screen open at the entry's first position (page 1, text screen 1, song's first
screen, passage's first verse), not the last position.

**Acceptance scenarios**

1. **Given** a PDF at page 2, **When** the operator closes and reopens the projector window,
   **Then** the PDF's entry opens at page 1 (`1/3`), not page 2.
2. **Given** a multi-screen text entry at screen 2 (`2/3`), **When** the operator closes and
   reopens the projector window, **Then** the text entry opens at screen 1 (`1/3`), not screen 2.
3. **Given** a song entry at verse 1's second split or verse 2, or a passage at verse 4, **When**
   the operator closes and reopens the projector window, **Then** the song opens at its first
   content screen (bait 1, first split) and the passage at its first verse (`3/5`), not the last
   position.
4. **Given** any of those entries at a later position, **When** the projector page is reloaded,
   **Then** it opens at the entry's first position, the same as closing and reopening.
5. **Given** the display was off when the window was closed, **When** the window is reopened and
   the display is turned on, **Then** the entry shows its first position.
6. **Given** the projector state stored a rest screen (the built-in blank after an entry) when
   the window closed, **When** the window is reopened, **Then** that rest screen shows as before
   and entering the entry starts at its first position.

### US6 — Guards: first visits, changed content, and other entry kinds stay as they are (P2)

**Why this priority**: the memory must not break the existing page-entry contract, the live
content rule, or other entry kinds.

**Independent Test**: with the fix, a first visit to a PDF from before still paints page 1; an
entry whose content changed by an Update restarts at its first position; and other entry kinds
are unchanged.

**Acceptance scenarios**

1. **Given** a PDF entry never shown or completed in this open window, **When** the operator
   enters it from before (or jumps to it directly), **Then** it paints page 1, as today;
   entering it by stepping backward from after still paints its final page. After the entry has
   been completed by advancing past its last page, a later backward step into it paints page 1
   (FR-011).
2. **Given** a multi-screen text entry never shown in this open window, **When** the operator
   enters it, **Then** it paints its first text screen, as today.
3. **Given** a PDF at page 2, a text entry at screen 2, a song at verse 2, or a passage at verse 4,
   **When** an Update re-read brings a changed version for that entry (`projector/R17`), **Then**
   the remembered position for it is dropped and it restarts at its first position as R17
   requires; a title-only edit, reorder or insertion elsewhere keeps the remembered position.
4. **Given** a PDF whose remembered page no longer exists in the document (fewer pages), a text
   entry or song whose remembered screen no longer exists, or a passage whose remembered verse is
   no longer in its range, **Then** the entry starts at its first position rather than failing.
5. **Given** an image, audio, video, note, section break or single-screen text entry, **Then** its
   navigation is unchanged by this slice; a single-verse passage has one verse screen, so it has no
   inner position to remember.
6. **Given** a PDF at page 2, **When** the display is turned off and on, **Then** the fit state,
   pan, loading ring, cue wording and every other projector rule behave as today.

### Edge Cases

- **When** the display is turned off while the PDF is still loading and then on, **Then** the
  document loads normally and paints page 1 (no page was reached yet).
- **When** the operator steps to page 3 (last page) and leaves by Ctrl+Arrow, **When** returning,
  **Then** page 3 paints, and the next forward step enters the next entry as today.
- **When** the operator steps to the last page/screen/verse and advances normally onto the
  entry's trailing rest, **Then** the entry is not complete and the remembered position stays
  the last page/screen/verse; leaving from the rest and returning resumes it. **When** the
  operator advances normally from that trailing rest into the next entry, **Then** the entry is
  completed and its remembered position resets to the first position; any later return inside the
  open window (Ctrl+Arrow, entry list, Go To + Back, stepping back) starts at the first position.
- **When** the operator is on a song verse's last split and advances into the rest between verses,
  **Then** the entry is not complete; the remembered screen becomes the next verse's first
  content screen when stepped into, or stays on that verse's last split if the operator leaves
  from the rest.
- **When** the operator leaves from the trailing rest after a PDF, multi-screen text entry, song
  or passage by a direct jump or by stepping backward, **Then** the remembered position is the
  last PDF page, text screen, song screen or passage verse shown, not the rest. Leaping over
  the rest completes the entry only by advancing normally from the rest into the next entry.
- **When** a song's remembered screen was a split that no longer exists after a content edit,
  **Then** the entry restarts at its first song screen (changed content rule).
- **When** a passage's translation is flipped, **Then** the verse stays the same and is remembered;
  returning uses the entry's default translation as today.
- **When** the projector window is closed or reloaded while an entry is at a later position, **Then**
  the new projector page has no remembered positions; the display state may restore the same
  service and screen, and the positioned entry opens at its first position. A stored rest screen
  stays a rest screen; entering the entry starts at its first position.
- **When** a different service is adopted and later the first service is adopted again in the
  same open window, **Then** each service's entries resume their own remembered positions.
- **When** the entry is a PDF or deck and its file becomes unavailable, **Then** the unavailable
  mark shows as today; the remembered page stays until the document can be read again within the
  open window.
- **When** the operator is on a Go To detour, **Then** the detour's own position follows its own
  existing rules; only the service entry under it gains the remembered position.
- **When** the operator toggles the display off/on while on a multi-screen text, song or passage
  entry, **Then** the same screen/verse stays shown as today (guard).

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | When the projector display is turned off and then on while the current screen is a PDF entry (`data-media-pdf`) or converted deck entry (`data-media-slides`), the projector SHALL paint the same page that was showing before the display went off, and the corner cue SHALL read that page as `N/M`; it SHALL NOT go to page 1. | new: `projector` |
| FR-002 | The projector SHALL remember a last position for every positioned entry — a PDF entry (page number), a converted deck entry (page number), a multi-screen text entry (`split_total > 1`; its text screen number), a song entry (its non-blank song screen: verse and line-pair split), and a passage entry (its verse screen). Every page step, screen step or bait jump SHALL update it immediately. | new: `projector` |
| FR-003 | Whenever the operator enters an entry with a remembered position inside the open projector page — by Ctrl/Cmd+Arrow previous/next entry, Ctrl/Cmd+Home/End, the corner cue's next/previous entry controls, the Service entries list, Go To then Back/Escape, display off/on, ordinary stepping into the entry, a service switch and back, or a stage Update/reflow that keeps the entry — the projector SHALL paint that remembered position (page N for PDF/deck; text screen N; song verse/split screen; passage verse) with its matching cue (page/split `N/M`, bait mark, or passage verse counter). It SHALL NOT restart the entry at its first position. | new: `projector` |
| FR-004 | The position SHALL be remembered per service and stable entry key (`entries[].key`), not by list index, so a reorder, insertion or title-only edit keeps each entry's position. It SHALL live only in the memory of the open projector page: no browser storage, cookie or server state SHALL carry it across a closed, reopened or reloaded projector window; all entries start each newly opened projector page with no remembered position. | new: `projector` |
| FR-005 | The memory SHALL be written on the page/screen step itself, so display off/on, Go To, a service switch or an entry jump at any moment keeps the last position shown. Leaving an entry by any in-page jump SHALL NOT clear its position. Built-in rest screens (the trailing rest after PDF/deck/text/passage/song entries and the rests between song verses) SHALL NOT overwrite the remembered page/screen/verse; a trailing rest is not a remembered position (FR-011). | new: `projector` |
| FR-006 | When there is no remembered position for an entry (first visit in the open page, after it was dropped/completed, or after a window close/reload), the existing entry rules SHALL apply unchanged: entering a PDF/deck from before or by direct jump starts page 1; stepping backward into a PDF/deck from after starts its final page (unless the entry was completed, FR-011); a multi-screen text or song entry starts at its first screen; a passage starts at its first verse. | new: `projector` |
| FR-007 | When an Update/re-read gives an entry a changed version (`projector/R17`) or its content changed such that the remembered position no longer exists (PDF page beyond the document's page count, text/song screen beyond the entry, passage verse outside its range), the projector SHALL drop that entry's remembered position and start at the existing first position. If the entry was deleted, its memory is ignored. | new: `projector` |
| FR-008 | A Go To detour SHALL keep its existing own behaviour; opening it and going Back (or Escape) SHALL restore the service's entry, screen and its remembered PDF page, text screen, song screen or passage verse rather than restarting the entry. | new: `projector` |
| FR-009 | Every other projector rule SHALL stay unchanged: page turning and entry boundaries, fit and pan (`projector/R6`–`R10`), the loading ring (`projector/R20`), unavailable states, cue wording, selection (`projector/R23`), the display state and its channel messages, the passage translation flip (not part of the remembered position), and the navigation of images, audio, video, notes, section breaks and single-screen text entries. A single-verse passage has one verse screen and no inner position. | `projector/R6`–`R10`, `R20`, `R23` |
| FR-010 | While the display is off no page SHALL be painted; the PDF document may be released as spec 117 requires and reloaded on resume (the loading ring of `projector/R20` shows while pending). A late load from before the display went off or from a left entry SHALL NOT paint over the off screen, another entry, or a Go To. | new: `projector` |
| FR-011 | Advancing normally (a plain forward step) from the entry's trailing rest into the next entry SHALL complete the entry and reset its remembered position to the first position (page 1, first text/song screen, or first verse). A later return to that entry by any in-page path (including stepping backward into it) SHALL start at its first position, not at its last position. Advancing normally from the entry's last content position (last PDF/deck page, last text screen, last non-blank song screen of the last verse, last passage verse) onto its trailing rest SHALL NOT complete the entry: the remembered last position stays, and leaving from the rest and returning resumes it. Leaving from the last content position or the trailing rest by a direct entry jump (Ctrl/Cmd+Arrow, Ctrl/Cmd+Home/End, entry list, cue control, Go To) SHALL NOT complete the entry and SHALL keep the last position. Advancing from a song verse's last split into a rest between verses SHALL NOT complete the song entry. | new: `projector` |
| FR-012 | Closing or reloading the projector window SHALL NOT keep any remembered position. When a newly opened projector page restores a screen inside a positioned entry from the existing display state (or from its URL), the projector SHALL paint that entry's first position (page 1, first text/song screen, or first passage verse), not the position it had when the window closed. A stored rest screen stays a rest screen; entering the entry starts at its first position. Every other display-state rule (service, on/off, channel sync) stays as it is. | new: `projector` |

### Key Entities

- **Positioned entry** — a service entry whose inner position is remembered while the projector
  page stays open: a PDF media entry (`data-media-pdf`), a converted PowerPoint deck entry
  (`data-media-slides`), a multi-screen text entry (`type: 'text'`, `split_total > 1`), a song
  entry (`type: 'song'`), or a passage entry (`type: 'passage'` with more than one verse screen).
- **Remembered position** — a 1-based page number for a PDF/deck entry, a 1-based text screen
  number for a multi-screen text entry, a non-blank song screen (verse and split) for a song
  entry, or a verse number for a passage entry, held per service id and stable `entries[].key` in
  the open projector page's memory only (no persisted storage).
- No persisted server entity is added or changed.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A PDF at page 2 of 3 resumes on page 2 after the display is turned off and on | E2E: projector on a three-page PDF, `ArrowRight` to `2/3`, `Space` twice; the painted page and cue read `2/3` and page 2's canvas size; before the fix they read `1/3` |
| SC-002 | A deck at page 3 of 3 resumes on page 3 after the display is turned off and on | E2E: three-slide deck, two `ArrowRight` presses to `3/3`, `Space` twice; cue and painted slide read `3/3` |
| SC-003 | Leaving and returning to a PDF or deck inside the open window resumes its last page | E2E: from `2/3` leave and return by Ctrl+Arrow next/back, Service entries list jump and return, Go To then Back, cue next-entry then back, and service switch and back; each return reads `2/3` with page 2 painted (not `1/3`, not `3/3`) |
| SC-004 | Leaving and returning to a multi-screen text entry inside the open window resumes its last text screen | E2E: three-screen text entry at `2/3`; leave and return by Ctrl+Arrow, Service entries list, Go To + Back, cue controls, and service switch and back; each return reads `2/3` |
| SC-005 | Leaving and returning to song and passage entries inside the open window resumes their last position | E2E: song at verse 1's second split (`2/2`) and at verse 2; passage 3–5 at verse 4 (`4/5`); leave and return by Ctrl+Arrow, Service entries list, Go To + Back, cue controls, and service switch and back; each return paints the same song screen with its bait mark and split cue, or the same passage verse with counter `4/5` |
| SC-006 | First visits keep the existing entry rules | E2E: a PDF never shown in the open window entered from before paints `1/3`; stepping backward into it from after paints `3/3`; a multi-screen text or song entry never shown starts at its first screen; a passage never shown starts at its first verse |
| SC-007 | Changed content drops the memory; reorder/title-only edit keeps it | E2E: at `2/3`, an Update that changes the entry's version restarts it at `1/3`; a title-only edit or a reorder keeps it at `2/3`; same check for a song screen and a passage verse |
| SC-008 | Other entry kinds and projector rules do not regress | Existing focused E2E suites for projector navigation, PDF/deck display, media loading and display state stay green; a targeted probe confirms image, audio, video, note, section break and single-screen text navigation is unchanged, and a single-verse passage has no inner position |
| SC-009 | Advancing past the trailing rest into the next entry completes the entry and resets it to the first position; the last content and its rest keep the last position | E2E: for each of PDF (page 3 → rest), text (last screen → rest), song (last verse's last split → rest), and passage (last verse → rest), advancing onto the rest keeps the last position and leaving/returning resumes it; advancing from the rest into the next entry completes it, and a later return paints the first position with its first cue; leaving the last position or rest by Ctrl+Arrow keeps the last position |
| SC-010 | Closing or reloading the projector window starts each positioned entry at its first position | E2E: for PDF (page 2), text (screen 2), song (verse 1 split 2 / verse 2), and passage (verse 4), close and reopen the projector tab (same browser context) and separately reload it: the restored service/entry opens at its first position (page 1, text screen 1, song's first screen, passage's first verse), not the last position; a stored rest screen stays a rest screen |

## UI/UX

Static preview at `specs/322-projector-entry-position-memory/preview/index.html` — a dark-theme
projector stage built from the real `projector.html` screen, text screen, PDF box, canvas and
corner-cue markup with `tokens.css` and `projector.css`, shown with five entries: a three-screen
text entry ("Doa Syafaat"), a two-verse song entry ("KJ 1", verse 1 split into `2/2`), a
three-verse passage entry ("Matius 5:3-5 · TB"), a three-page PDF ("Warta Jemaat"), and a
single-screen closing text ("Penutup"). Its controls step screens/pages, leave and return by
Ctrl+Arrow-style entry jumps, Service entries list, Go To then Back, display off/on, advance onto
an entry's trailing rest (not complete) and from the rest into the next entry (complete), and
close/reopen the projector window, with an "after fix" switch (unchecked shows the reported
defects). Numbers below are the values the preview renders with; the measured checks named
beside them are for the E2E lane.

- **Layout / position**: no layout, box or cue position change. Text, song and passage screens
  use the existing `.screen__head` and `.screen__lines`; the PDF page sits centred in
  `.screen__pdf-box`; the corner cue stays at the projector bottom band (`left: 32px`,
  `right: calc(66px + 10vw)`, `bottom: 20px`, height `24px`). Only the position painted and the
  cue's `N/M`, bait mark or `N/end` verse counter on return differ from today.
- **Size / spacing**: the page keeps the existing fit (`projector/R7`; e.g. a 612×792 pt page on
  an 1856×1104 stage paints 853×1104); the loading ring stays 44×44 px centred in the box
  (`projector/R20`); the cue progress text stays 16px in the 24px band.
- **Colour / typography**: existing tokens only; the page canvas is `#fff` with the existing
  shadow, the projector canvas stays `--canvas`, the cue keeps its existing colours; no new
  colour or face.
- **States**: entry at position N (page/text/song split `N/M`, passage verse `N/end`, song bait
  marked) → leave by any in-window path → return shows the same N and matching cue; from the last
  position, advancing normally (`Next`) shows the entry's trailing rest and keeps N, so `Prev`
  (or any return from the rest) paints N again; advancing normally (or pressing `Next`) from the
  trailing rest into the next entry completes the entry, and a later return shows the first
  position and first cue; closing and reopening the window (after fix) shows the entry's first
  position (`1/3`, bait 1 `1/2`, first verse `3/5`, page `1/3`), while before the fix a
  text/song/passage entry stays on its screen and a PDF resets to page 1; a first visit shows the
  first position (or the final page when entering a PDF from after by a plain backward step
  without completion); display off fades the screen over 200 ms and empties the cue progress; an
  unavailable PDF/deck keeps its missing mark. Reduced motion keeps instant transitions as today.
- **Motion**: unchanged — the 200 ms display-off fade, the 240 ms screen morph (`projector/R15`)
  and the loading ring spin follow existing rules; no new animation.
- **Responsive**: unchanged — the page fits the stage at every window size as `projector/R7`
  requires, and the cue keeps its existing responsive rules.

## Assumptions

- "Leave and come back" covers every path that moves off the entry and every path that lands on
  it again **inside the same open projector page**: Ctrl/Cmd+Arrow previous/next entry,
  Ctrl/Cmd+Home/End, the cue's next/previous entry controls, the Service entries list, Go To then
  Back/Escape, display off/on, ordinary stepping into the entry, a stage Update/reflow that keeps
  the entry, and a service readopted in that page. Closing or reloading the projector window is
  not a "come back" path: it starts the entry at its first position (FR-012).
- The memory lives only in the open projector page's memory (plain page state, like `pdfPage`
  today): no `localStorage`, cookie, sessionStorage or server storage. Stopping/reprojecting or
  switching services inside the open page keeps it; closing or reloading the window clears it. A
  reopened window gets the same service and screen from the existing display state, but the
  positioned entry paints its first position.
- Closing/reopening the window while the display was off restores the same entry at its first
  position when the display comes on. A stored rest screen stays a rest screen; entering the entry
  starts at its first position.
- "Advancing normally" means a plain forward step, not a direct entry jump. Advancing from the
  last page/screen/verse onto the entry's trailing rest is not completion and keeps the last
  position (the rest is not remembered). Advancing normally from that trailing rest into the
  next entry completes the entry and resets its remembered position to the first position; a
  later return starts at the first position, including stepping backward into a completed
  entry. Leaving the last content position or the trailing rest by Ctrl/Cmd+Arrow, the cue's
  entry controls, the entry list, Go To or closing the window is not completion and keeps the
  last position (while the window stays open). Advancing into a rest between song verses is not
  completion.
- "Multi-screen text entries" means text entries with more than one text screen (`split_total >
  1`, produced by blank-line pairs or manual screen breaks). Their built-in blank rest screen is
  not a remembered position; if the operator leaves from it, returning resumes the last text
  screen. Single-screen text entries are unchanged.
- Song entries remember the last non-blank song screen (verse and line-pair split). Rests between
  verses and after the last verse are not remembered positions; leaving from a rest resumes the
  last non-blank song screen. Selecting a bait updates the remembered screen. A song entry with
  only one non-blank screen has no inner position to change.
- Passage entries remember the last verse shown (one verse per screen). A single-verse passage has
  one verse screen and no inner position. A flipped translation is not part of the remembered
  position: returning follows the existing default translation rule, while the verse is restored.
- The memory is keyed by service id and stable entry `key`, so reorder/add/title-only edits keep
  it and a content-changed entry (`projector/R17`) drops it and restarts at its first position.
  If a remembered page/screen/verse no longer exists, the entry starts at its first position.
- First visits (no memory yet) keep the existing entry rules of specs 117 and 118: entering a
  PDF/deck from before or directly starts page 1; stepping backward into it from after starts its
  final page (unless completed); a text or song entry starts at its first screen; a passage
  starts at its first verse.
- The fit state (`T`), pan, and passage translation choice are not remembered; only the position
  inside the entry. The PDF document may be released while the display is off or the entry is
  left, and reloaded on return.
- The Go To detour keeps its own position rules; only the service entry under it gains memory.
- The card defaults to P2 / S until the owner reprioritises; gate 1 may change it.
- No server, template, URL, storage schema, dependency or style change is needed.

## Clarifications

### Session 2026-12-30

- Q: Should the page survive moving to another entry and back, not only display off/on? → A:
  owner gate 1: yes — every leave-and-return path must restore the last page position for
  PDFs/decks/slides, and the same must be done for multi-screen text entries. Recorded in US2,
  US3 and FR-002–FR-003; display off/on stays in US1.
- Q: Should song and passage entries also resume their last position? → A: owner gate 1: yes —
  "i think we should also do that to the song and passage entries". Recorded in US4, FR-002,
  FR-003, SC-005 and the preview.
- Q: Does an entry whose last screen/page/verse was passed by normal advancing keep that last
  position when the operator comes back? → A: owner gate 1: "advancing from the last
  screen/page/verse to the next normally measn it has completed the entry and the position is
  reset to the first screen/page/verse when it goes back to that entry". The first reading
  (completion on advancing from the last content onto its trailing rest) contradicted the
  comment with the rest screen; the owner resolved the clash at gate 1 (2026-12-31):
  "Trailing rest stays unfinished — reset only when advancing past the rest to the next entry".
  Recorded in US2/AC8, US3/AC7, US4/AC8, FR-005, FR-011, SC-009, the Edge Cases and the preview.
  Leaving the last content position or the trailing rest by a direct entry jump was not named;
  SKIPPED, assumed it does not complete the entry and keeps the last position.
- Q: Should closing the projector window remember the entry position for next time? → A: owner
  gate 1 (2026-12-31): no — "i think closing the projector window should not remember the
  position. reset to the first position." Recorded in US5, FR-004, FR-012, SC-010 and the
  preview. Memory now lives only in the open projector page; no browser storage is used.
- Q: Should a reload behave the same as closing and reopening the window? → SKIPPED, assumed
  yes: reload opens a new projector page, so it starts with no remembered position and paints the
  entry's first position; every other path inside the open page keeps the position.
- Q: Should the fit (`T`), pan, or a passage's flipped translation also survive leave-and-return
  and entry jumps? → SKIPPED, assumed no: not requested; `projector/R8`, `R10` and the translation
  flip stay as they are; only the verse is remembered for a passage.
- Q: Does the same fix apply to PowerPoint decks? → SKIPPED, assumed yes: the owner named
  "pdfs/decks/slides" and both use the same renderer path.
- Q: What does "multi-screen text entries" cover? → SKIPPED, assumed text entries with more than
  one text screen (`split_total > 1`); their rest screen is not a remembered position, and
  single-screen text entries are unchanged.
- Q: What happens when content changes or the remembered page/screen/verse disappears? → SKIPPED,
  assumed the entry starts at its first position, matching `projector/R17`.
- **Accepted (gate 1, 2026-12-31)**: the owner accepted this corrected spec pack (trailing rest stays unfinished; reset only when advancing past the rest to the next entry) after the gate 1 questions; Plan may start, Implement waits for gate 2.
- All defaults are recorded in Assumptions; no open clarification marker remains.
