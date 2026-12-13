# Research: Operator note entry

**Spec**: `specs/287-operator-note-entry/spec.md`
**Unknowns remaining**: 0

## D001 — One shared payload, typed `note`; painters decide per surface

- **Decision**: `_projector_data` gains an explicit note branch contributing
  one blank screen and an entry row of type `note` (label = whole text,
  `untitled: true`, title and content both the text). Projector, dock and
  overlay keep consuming the same screens/entries islands; the projector
  stage paints the blank, the overlay paints nothing for a blank, and only
  the projector cue and dock render the label.
- **Rationale**: The owner ruled the projector operator must read the cue on
  the projector window (corner cue) while the overlay shows nothing — that is
  a per-surface *painting* split, not a data split. The break already travels
  this way (blank screen, label in the payload, overlay blank), and spec 259's
  shared transition function assumes one screen list and one entries list on
  projector and dock. The note's text in the overlay page's data island is
  the same exposure a break's title already has; it is never painted there.
- **Alternatives considered**: Split payloads per audience (projector island
  excludes notes) — rejected: it forks the screen/entry indexing the shared
  transition rules depend on, to protect a surface that paints nothing for
  blanks already. Painting the note's words on the projector stage like a
  text entry — rejected by the owner at brainstorming (corner cue instead).
- **Provenance**: owner decisions 2026-12-13 (cue on projector, blank stage,
  blank overlay); research for the shared-payload mechanics.

## D002 — `resolve()` returns `('', '')` for a note; the stage heading is a builder special case

- **Decision**: `ServiceEntry.resolve()` returns `('', '')` for NOTE, with the
  section breaks and slots — a note never resolves to projectable words. The
  reading stage builder (`_tatib_stage`) special-cases the note: heading title
  is the stripped text, body paragraphs are empty, and the contents label is
  that title with mark `note`.
- **Rationale**: `resolve()` is documented as the `(title, body)` pair *the
  display* renders, and `_projector_data`'s fall-through branch uses it —
  returning the text there would project it everywhere by accident. The stage
  heading is editor furniture, not display output, so it belongs in the
  builder, exactly as breaks take their title from their own branch.
- **Alternatives considered**: `resolve()` returns `(text, '')` so the heading
  needs no builder case — rejected: the same return would feed any future
  fall-through display branch with operator words, the leak this design
  exists to prevent.
- **Provenance**: research (code paths in `models.py`, `views.py`).

## D003 — Register the kind in the existing per-kind registries; one form class, one template branch

- **Decision**: `NOTE = 7` in `ServiceEntryKind`; `'note'` added to `KINDS`,
  `FORMS`, `TITLES` in `entries.py` with a `NoteEntryForm` (`kind`, `text`
  only, `clean_text` strips); a `kind == 'note'` branch in `_entry_form.html`
  (single text input, no title/screen-mode); `+ Note` buttons in `tatib.html`
  at the three existing sites (start bar, between-entry rows, empty tiles);
  `entries.js` gains the note save-guard wiring and a `previewPayload` note
  branch, and `entry_preview` a `kind == 'note'` branch refusing blank text
  with `A note needs its text.`
- **Rationale**: This is the exact path spec 131's break retirement traced in
  reverse: KINDS/FORMS/TITLES are the registry every endpoint consults
  (`Unknown kind.` otherwise), the form template's final `else` today would
  wrongly give a note a Title field, and the save guard is bound per form
  kind (`wireTextSave` — spec 140's bug class). `SLOT_LABELS` and
  `SlotKind` stay at four kinds (Clarify: slots exclude notes).
- **Alternatives considered**: Reuse `TextEntryForm` with the title hidden —
  rejected: it carries screen-mode fields and multi-line semantics a note
  must not have. A generic kind-driven form — rejected: every kind's modal is
  hand-built today; one more branch is the house shape.
- **Provenance**: research; owner Clarify 2026-12-13 (single-line field,
  slots exclude notes).

## D004 — Generation and template copying need no note-specific code

- **Decision**: `_copy_entry` copies kind and text field-for-field, so notes
  carry into generated services and template copies unchanged;
  `_copy_slot` and the slot chooser (`entries.js` kind list) stay untouched.
- **Rationale**: Read at `views.py:1025` — the copy creates from the source's
  own fields with kind passed through, and generation iterates ordinary
  entries in order, settling slots around them. A note's relative position
  among settled entries is therefore already the behaviour FR-004 wants.
- **Alternatives considered**: Special-casing notes in generation — rejected
  unless the generate dialog's settled-row rendering mishandles the kind;
  that is verified by the US1 generation test, not assumed.
- **Provenance**: research.

## D005 — Search matches notes through the page matcher only

- **Decision**: `_page_tatib_rows` includes NOTE entries beside TEXT, and
  `_page_tatib_hits` widens its text-entry criterion to kinds TEXT and NOTE.
  The legacy projector Go To `search()` stays byte-identical.
- **Rationale**: Specs 104/105 split the reading-page matcher (`search_page`)
  from the frozen Go To fallback; FR-010 speaks only of reading-page search.
  Both page paths already iterate non-break entries and filter by kind in
  exactly the two places named.
- **Alternatives considered**: Also indexing notes for Go To — rejected:
  Go To resolves songs and passages, and its freeze was an owner ruling
  (spec 104 correction 4).
- **Provenance**: owner Clarify 2026-12-13 (search matches notes); research
  for the page/Go To split.

## D006 — Dock and projector need branch extensions, not new machinery

- **Decision**: Dock: add the folded-page glyph to `ENTRY_KIND_MARKS`
  (`data-kind="note"`); the rest follows generic paths — `entryRowContent`
  label branch, `screenRow` Rest row for the blank screen, `bandText` via
  `entryLabel`, following/centring over the shared screen list. Projector:
  extend the two untitled-text running-label branches in `renderCue` (live
  prefix and next segment) to type `note`; entry list, verse-counter absence
  and the cue-next `on` state at a blank screen already follow. Sidebar:
  add the `note` elif to `_toc_mark.html`; stage heading icon: add the
  `note` branch to `_entry_kind_icon.html` and its include condition.
- **Rationale**: Every named path was read in the current code. The note is
  an entry with one blank screen, which is the shape breaks and media rests
  already exercise on all three surfaces; transitions (spec 259) key on
  entry key/version/title/content, all of which the payload branch sets.
- **Alternatives considered**: A dedicated note renderer on any surface —
  rejected: the only per-kind rendering the owner asked for is the cue's
  existing untitled-text treatment.
- **Provenance**: research; glyph and tile geometry from the gate-1 preview.

## D007 — Empty-service tiles: fifth tile at the same 52px, row 300px

- **Decision**: `.entry__empty-actions` width becomes `min(100%, 300px)`
  (5 × 52px + 4 × 10px gaps) and its narrow-container rule moves to the
  width five tiles need, wrapping 3 + 2 at the existing 176px (3 × 52 + 2 × 10).
  Tile and icon sizes do not change.
- **Rationale**: Spec 131 shrank five tiles to four by changing the count,
  not the tile: 52px tiles at 10px gaps, centred. Restoring the fifth tile at
  the same geometry keeps the row's centre where the page centre is; the
  176px narrow width already exists for three-across.
- **Alternatives considered**: Shrinking all tiles to keep 238px — rejected
  at the gate-1 preview (the 300px row was the accepted specimen).
- **Provenance**: gate-1 preview (accepted 2026-12-13); research (spec 131
  history in `service-pane`).

## Open

(empty — Phase 0 exits at zero unknowns)
