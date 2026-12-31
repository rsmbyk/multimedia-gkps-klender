# Research: the projector remembers where each PDF, deck, text, song, and passage entry was left

**Spec**: `specs/322-projector-entry-position-memory/spec.md` (Accepted — gate 1, 2026-12-31)
**Unknowns remaining**: 0

## D001 — Page-only position store in the projector closure

- **Decision**: keep a plain object `positions` inside the `static/web/projector.js` closure,
  keyed first by service id and then by the entry's stable `key` (`entries[].key`, rendered as
  `data-entry-key`), with the value a small semantic position record (D002). The store is created
  fresh on every page load and is never written to `localStorage`, `sessionStorage`, cookies,
  IndexedDB or the server.
- **Rationale**: FR-004 and FR-012 require positions to survive every in-page path and to reset
  when the window closes or reloads. Page memory costs nothing, adds no storage key, and survives
  display off/on, Go To, entry jumps, service switches, reflow and Stop/Project inside the open
  page because none of those reload the document. The display state (`gkps-display`) already
  carries only service/screen/on/translation/goto/session; changing its schema is unnecessary and
  forbidden by FR-009.
- **Alternatives considered**: `localStorage`/sessionStorage keyed by service and entry (rejected:
  would restore after window close/reload, which the owner's gate 1 answer forbids, and would
  leave stale memory to clear); clearing storage on `pagehide` (rejected: unreliable on crashes,
  multi-tab races, and still persists during the unload window); adding position to the display
  state (rejected: changes a shared schema and lets another surface's screen write overwrite or
  revive a position).
- **Provenance**: owner decision (gate 1, 2026-12-31: window close resets); research for the
  page-memory mechanism.

## D002 — Semantic position record per entry kind

- **Decision**: store one of four records per positioned entry:

  | Entry kind | Position record | Resolve to |
  | --- | --- | --- |
  | PDF media entry (`data-media-pdf`) or converted deck (`data-media-slides`) | `{kind: 'page', page}` | page number in the loaded PDF.js document |
  | Multi-screen text entry (`type: 'text'`, `split_total > 1`) | `{kind: 'screen', offset}` (0-based content screen offset from `entry.start`) | `entry.start + offset` when that screen is still a non-blank screen of that entry |
  | Song entry (`type: 'song'`) | `{kind: 'song', verse, split}` using the screen's `data-verse` (verse pk) and `data-split` | the non-blank screen of that entry with the same verse id and split; first song screen when absent |
  | Passage entry (`type: 'passage'`, more than one verse screen) | `{kind: 'verse', verse}` using `data-verse` (verse number) | the screen of that entry with that verse number; first verse when absent |

  Single-screen text entries (`split_total` absent or 1), single-verse passages (one verse screen),
  and all other kinds get no record.
- **Rationale**: semantic records survive reorder and insertion (key and relative position or
  verse identity stay), make rest screens impossible to store (every record is written only from a
  non-blank content screen or a PDF page), and let `entryLanding` verify the target still exists
  (FR-007 fallback). Song `data-verse`/`data-split`/`data-split-total` and passage `data-verse` are
  already rendered by `projector.html` and present in `projectorScreenData`; no server change is
  needed.
- **Alternatives considered**: absolute screen index (rejected: breaks on reorder/insertion and on
  reflow shifting `entry.start`); `entry.version`-stamped records gated on exact version equality
  (rejected: R17 keeps the place on title-only edits and some saves bump the entry version, so
  raw version mismatch would wrongly reset a title-only edit); storing raw `split` for text
  (rejected: text `split` is 1-based within the entry and equal to `offset + 1`, but offset is
  explicit and type-neutral with the scheduler).
- **Provenance**: research (`_projector_data` screen fields, `projector.html` data attributes,
  `docs/spec/projector.md` R17).

## D003 — One landing resolver on every entry path

- **Decision**: add `entryLanding(index)` / `landingForEntry(entry)` in `projector.js` that returns
  the remembered content screen index (or `entry.start` when none is valid) for text/song/passage
  entries; for PDF/deck entries it returns `entry.start` and a separate
  `rememberedPdfPage(entry)` feeds `renderPDFScreen` before loading the document. Apply the
  resolver on every path that lands on an entry content screen from outside the entry:
  `moveTo` (used by `moveEntry`, Ctrl+Home/End `unitBoundary`, `chooseEntryList`, cue entry
  controls, `moveToBait`), the ordinary `move(step)` when `entryAt(next) !== entryAt(current)`,
  boot/settle and adopted service settles, `rereadSession` (focus/visibility/pageshow/storage
  `show`), the `rereadSession`-style remap after `reflow` / `applyGoto`, and channel `show`
  handling. Never redirect a plain step inside the same entry (the operator's step already updates
  memory on arrival).
- **Rationale**: the code has several entry paths (`moveEntry` line ~929, `unitBoundary` ~949,
  `chooseEntryList` ~1259, cue next ~1298, channel show ~1980, boot `settle` ~2260,
  `rereadSession` ~2300, `reflow`/`adoptService` ~2140–2250). Centralising resolution prevents a
  missed path. Forordinary backward stepping from the next entry, the first backward step lands on
  the previous entry's trailing rest (existing model; the rest stays active and a second
  backward step reaches content), so `move` resolves memory only when the target screen is a
  content screen of a different positioned entry; from the trailing rest, stepping backward into
  the content screen resolves the remembered position (D005 trailing rest is unfinished).
- **Alternatives considered**: patching each call site to `entry.start` (rejected: drift and easy
  misses); changing `entries[].start` on memory (rejected: mutates the server payload and breaks
  transitions/offsets).
- **Provenance**: research (navigation call sites in `static/web/projector.js`).

## D004 — R17 reconciliation follows content rules, not raw version numbers

- **Decision**: after `reflow`/`adoptService` builds the fresh `entries`/`screenData` and
  `GKPSDisplayTransitions.decide` returns the next screen index, reconcile `positions` for that
  service:
  - delete records whose entry key no longer exists;
  - text and media entries: keep when the new entry's `content` equals the old entry's `content`
    (title-only edit keeps); drop when `content` changed (R17 content change restarts first);
  - passage record: keep when the remembered verse is present in the new entry's screens; drop
    when absent;
  - song record: keep when the verse id exists in the new entry and its lyric lines are unchanged
    (clamp the split to the verse's new screen range); drop when the lyric changed or the verse is
    gone;
  - after `current = next`, write `rememberCurrent()` so the live screen and memory agree; for a
    PDF/deck entry whose `content` (media id) changed the record is gone, so `decide`'s first
    screen and page 1 apply; for an unchanged PDF the record keeps the page across the reloaded
    document.
  `display-transitions.js` remains untouched; memory never overrides `decide` for the current
  screen.
- **Rationale**: FR-007 says "as `projector/R17` requires"; R17 and
  `test_live_display_transitions.py` keep a title-only edit and a reorder, restart changed
  content, keep a surviving passage verse and restart an out-of-range one, and restart a changed
  song verse. Gating on the numeric `entry.version` would contradict R17 because title edits and
  other saves can bump it. `entries[]` carries `key`, `version`, `title`, `content` and
  `screenData[]` carries `verse`/`lines`, enough to mirror those rules locally.
- **Alternatives considered**: drop every record whose `entry.version` differs (rejected: breaks
  title-only keep and disagrees with R17); keep records until landing and rely only on bounds
  checks (rejected: changed text content with same screen count would wrongly resume mid-entry
  and violate R17).
- **Provenance**: research (`docs/spec/projector.md` R17,
  `tests/e2e/test_live_display_transitions.py`, `static/web/display-transitions.js`).

## D005 — Trailing rest is not completion; completion happens on rest → next entry

- **Decision**: on a normal forward `move(+1)`:
  - from a positioned entry's last content screen (last PDF/deck page via the PDF page branch
    falling through; last text screen; last non-blank song screen of the last verse; last passage
    verse) the move lands on the trailing rest screen (`entry.end`) and does **not** touch the
    remembered position;
  - from a positioned entry's trailing rest (`current === entry.end`, `screenData[current].blank`,
    entry has a record) into the next screen (the next entry) the move deletes that entry's record
    before moving, so the next return starts at its first position;
  - stepping onto or from an inter-verse song rest (`data-bait-rest` / blank between verses, not
    `entry.end`) never completes and never writes;
  - direct jumps (`moveTo`, `moveEntry`, entry list, cue controls, Go To, `Home`/`End`) never
    complete, even from the last content or the trailing rest.
  For a PDF/deck, page turns are handled by `move` before the screen step; when the last page has
  no next page the function falls through to the screen step to the trailing rest.
- **Rationale**: owner gate 1 (2026-12-31) resolved the spec clash: "Trailing rest stays
  unfinished — reset only when advancing past the rest to the next entry." This also preserves
  existing `tests/e2e/test_pdf_display.py::test_projector_steps_within_pdf_before_adjacent_entry`
  and `tests/e2e/test_powerpoint_display.py::test_projector_steps_within_slides_before_adjacent_entry`
  (page 3 → ArrowRight rest → ArrowLeft page 3) with no test rewrite.
- **Alternatives considered**: complete on last content → rest (rejected by the owner's answer);
  complete on any forward step from the last screen including jump chords (rejected: owner said
  "advancing ... normally", direct jumps leave and come back per US2/US3/US4).
- **Provenance**: owner decision (gate 1, 2026-12-31).

## D006 — PDF/deck remembered page through the existing PDF renderer

- **Decision**: add `rememberedPdfPage(entry)` and `rememberPdfPage(entry, page)` beside `pdfPage`.
  In `renderPDFScreen(active)`, when the document resolves: choose the remembered page when it is
  within `1..numPages`, else `pdfEnterFromEnd ? numPages : 1`, else `1`; set `pdfPage`, clear
  `pdfEnterFromEnd`, paint, and remember the effective page for the entry. In `move(step)`'s PDF
  page branch (`pdfPage + step` in range), update `pdfPage` and remember it before painting. Keep
  `clearPDFScreen()` resetting the local `pdfPage` to 1 and destroying the document; the memory is
  separate and survives off/on, Go To and entry reloads. Completion from the rest (D005) deletes
  the record; an invalid remembered page falls back to 1 and records 1. Unavailable documents keep
  today's missing mark and the record is untouched.
- **Rationale**: FR-001/FR-003/FR-010 centralise page choice in one load handler where the token
  and signal guards already live, so a late load still cannot paint over off, another entry or Go
  To. No `GKPSMediaPDF` API change is needed (`paint` already takes the page number).
- **Alternatives considered**: storing page on the DOM host (lost on reflow/reload); keeping a
  second document instance per entry (memory cost, outside the smallest honest thing); changing
  the media PDF loader (unnecessary, no server change allowed).
- **Provenance**: research (`renderPDFScreen`, `clearPDFScreen`, `paintPDFScreen`, `move`).

## D007 — Window close and reload reset by page memory plus boot clamp

- **Decision**: no persistence code is added. On a newly opened projector page `positions` is
  empty. In `settle(screenIndex, on)` and the boot adopt/stored branches, if the stored screen is a
  **non-blank content screen** inside a positioned entry, clamp `current` to that entry's
  `entry.start` (for PDFs that is the PDF screen and page 1; for text/song/passage the first
  content screen) before `render`; a stored blank/rest screen (including the trailing rest) is
  kept as it is (owner assumption: a stored rest stays a rest screen; entering the entry starts
  at its first position). `rereadSession()` while the same page stays open resolves through the
  in-page positions (D003) rather than clamping to first, so another tab's show/hide and focus
  changes preserve remembered positions. The display state (`gkps-display`) is read and written
  unchanged.
- **Rationale**: FR-012 says closing/reloading keeps no position and the newly opened page paints
  the entry's first position even when the display state restores the same service and screen.
  Existing `tests/e2e/test_projector.py::test_reopening_returns_the_window_to_the_screen_on_air`
  uses stored screen 4, which is the trailing rest of the "Salam" entry in that fixture; keeping
  stored rests keeps that test green. `settle` is used only at boot/adopt boot; `rereadSession`
  runs on focus/visibility/storage while the page is open.
- **Alternatives considered**: clearing `gkps-display.screen` on reopen (rejected: changes
  display-state contract and the stored screen ownership); adding a `pagehide` reset (rejected:
  page memory already dies with the page); clamping stored rest too (rejected: would change the
  existing reopen test and the owner's stored-rest assumption).
- **Provenance**: owner decision (gate 1, 2026-12-31 window close rule); research (`settle`,
  `rereadSession`, `test_projector.py` fixture screen 4).

## D008 — Go To, service switch and entry jumps share the resolver without touching the detour

- **Decision**: `applyGoto()`/`leaveDetour()` keep their own detour state; when Back removes the
  detour and calls `render()`, the service screen is `current`, which is resolved through
  `entryLanding` before render (or already carries the remembered page via `renderPDFScreen`).
  `openGoto()`/`writeGoto` freeze `current` as today, so the frozen place is the entry screen,
  not a page number; `renderPDFScreen` restores the remembered page when Back reloads the document.
  `adoptService(id, screenIndex, done)` clears position records for the left service? No — records
  are keyed per service and kept for the open page, so switching back resumes them; when the
  adopted service's stored screen is a content screen, `entryLanding` resolves it to that service's
  record (or first position if none). The `show` channel message path uses the same landing.
- **Rationale**: FR-002/FR-003/FR-008/US2-AC4 require service-specific memory and Go To Back
  restoration. Keeping records per service is already a property of D001.
- **Alternatives considered**: clearing records on service adoption (rejected: switching back must
  resume the first service's page 2); recording detour positions (rejected: FR-009 keeps Go To's
  own rules).
- **Provenance**: research (`applyGoto`, `leaveDetour`, `adoptService`, channel handlers).

## D009 — No server, template, CSS, URL or dependency change

- **Decision**: change only `static/web/projector.js` and add
  `tests/e2e/test_projector_entry_position.py`; update spec pack/card docs. No migration, view,
  URL, template, cache buster, style token, CSS rule, dependency or storage schema changes. The
  existing `projector.html` script tag has no `?v=` parameter to bump.
- **Rationale**: all data needed for memory (entry key, type, version, content, start/end; screen
  key, blank, verse, split, split_total, bait_rest; PDF/deck host attributes) is already rendered
  and in the JSON islands. UI/UX keeps every number; the preview is the accepted design entry.
- **Alternatives considered**: server-side position persistence (rejected: owner says closing
  window resets and browser-local page memory is enough); template data attributes for memory
  (rejected: none needed); cache-busting change (rejected: script is served unversioned).
- **Provenance**: research (`projector.html`, `_projector_data`, `projector.js`).

## D010 — Verification lanes and existing guards

- **Decision**: add one E2E module with 37 test functions built on the existing harness
  (`StaticLiveServerTestCase`, `sync_playwright`, inline three-page PDF stub for `/v1/files/<sha>`
  and `/v1/slides/<sha>` like `tests/e2e/test_pdf_display.py`, `wait_for_goto`/freshness harness
  pieces as needed). Assert painted canvas geometry for PDF/deck, active screen text/verse and cue
  text for text/song/passage. Update cards/docs only. Run focused guard suites named in
  `quickstart.md`. The local workspace has no Playwright-enabled venv, so the E2E lane is marked
  not-yet-runnable until Implement's environment step; no test result is claimed before then.
- **Rationale**: repo TDD rule makes user-visible acceptance Playwright (Python) E2E; existing
  suites establish the fixtures/routes; the chosen trailing-rest rule keeps existing PDF/deck
  navigation tests unchanged.
- **Alternatives considered**: JS unit tests (rejected: repo has no JS test runner; user-visible
  acceptance is Playwright E2E per `docs/PROCESS.md` repo block); rewriting existing PDF tests
  (rejected: behaviour under the owner's rule matches them).
- **Provenance**: research (`tests/e2e/test_pdf_display.py`, `test_powerpoint_display.py`,
  `test_live_display_transitions.py`, `docs/PROCESS.md` TDD repo block, local environment check).

## Open

<!-- empty — Phase 0 finished -->
