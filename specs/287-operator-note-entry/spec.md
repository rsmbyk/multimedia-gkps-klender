# Feature Specification: Operator note entry

**Slice**: `specs/287-operator-note-entry`
**Branch**: `feat/287-operator-note-entry`
**Created**: 2026-12-13
**Status**: Accepted (Gate 1, 2026-12-13)
**Input**: "i want to add some kind of service entry which only has text which are
supposed to read by the operators" — sometimes operators need to know what is
coming on the next entry, when exactly to display the text, or a part of the
service which does not have anything to display to the congregations or audience
at home, so they can keep track of where they are. Owner rulings 2026-12-13: a
note is a real step; in the editor it behaves like the other entries and a
template note carries into the generated service; the projector stage does not
paint it like a text entry — the corner cue carries it like an untitled text
entry; the congregation glimpsing the cue is acceptable provided operators
write carefully; hover-scroll is enough for a long note.
**Demand**: `ITEM-308` (new card, Speccing at the owner's proceed)
**Capability**: new in `reading`, `dock`, `projector` and `overlay` (numbers
allocated at Fold)
**Preview**: static preview at `specs/287-operator-note-entry/preview/index.html`
(opened directly; states and specimen notes in its `README.md`)

Today a `ServiceEntry` is text, scripture, song, section break, media, or a
template-only fill-in/choice (`multimedia/tatib/models.py`, `ServiceEntryKind`).
Every kind with words projects them: the projector paints the shared screens
onto the room stage and the overlay paints its per-kind caption/card from the
same screen list (`_projector_data` in `multimedia/web/reading/views.py`
builds `screens` plus `entries`, each entry carrying `type`, `label`, `title`,
`start`/`end`). A section break contributes one blank screen and its title as
the label; every other kind ends each entry on a built-in blank rest
(`_blank_screen`). The projector's corner cue names the live entry and the next
entry (`renderCue` in `static/web/projector.js`): an untitled text entry's
label gets the italic running-label treatment — a still copy fitted to the cue
width with `…`, the full text scrolling on hover, still under reduced motion.
There is no entry kind whose text exists only to cue the operator. This slice
adds one: a **note entry** holding a single cue line of operator text.

## User Scenarios & Testing

### US1 — Prepare a service with operator notes (P1)

**Why this priority**: Notes are written while preparing the Tata Ibadah; if
they cannot be added, edited, reordered and deleted like other entries, they
will not exist when the service runs.
**Independent Test**: in the editor, build song → note → song (add the note
between entries, edit its text, reorder, delete, re-add) and generate a dated
service from a template carrying a note; the contents list shows the note in
its order position throughout.

**Acceptance scenarios**

1. **Given** a service open in the editor **When** the operator adds a note
   between two entries and saves one line of text **Then** the note appears in
   the contents at that position, carrying its kind mark like other entries,
   and the order numbers of the entries after it shift by one.
2. **Given** a saved note **When** the operator edits its text, drags it to a
   new position, or deletes it **Then** the change persists exactly as it does
   for a text entry (delete compacts the order numbers).
3. **Given** an empty or whitespace-only note text **When** saving **Then** the
   save is refused and no entry is created or changed.
4. **Given** a template holding a note **When** a dated service is generated
   from it **Then** the generated service carries the note at the same relative
   position among the settled entries.

### US2 — Run a note live as a real step (P1)

**Why this priority**: The note exists for the live moment — the operator at the
dock or at the projector must land on it, read it, and move on, while the
congregation-facing surfaces show nothing for it.
**Independent Test**: with song → note → song on air, step forward from the
song's last screen: the note becomes the live entry everywhere it should, its
blank screen is the step, and the next step lands on the following song's first
screen with the projector and overlay painting it as usual.

**Acceptance scenarios**

1. **Given** the song before the note is live **When** the operator steps
   forward onto the note **Then** the dock marks the note live (centred while
   following), the projector stage is blank, the overlay paints nothing, and
   the projector corner cue's main label is the note's text.
2. **Given** the note is live **When** the operator steps forward again **Then**
   the next entry's first screen is live on every surface as before.
3. **Given** a note is the first or the last entry **When** the service starts
   or the operator steps onto it **Then** the same blank-plus-cue step happens,
   with no next segment after a final note.
4. **Given** consecutive notes **When** stepping through them **Then** each note
   is its own step: blank stage, its own cue label, in order.
5. **Given** the words are hidden (the eye off) **When** a dock item click jumps
   to the note's screen **Then** the hidden flag is kept, as for every other
   entry's item click.

### US3 — See the note coming before stepping onto it (P2)

**Why this priority**: Half the job is timing — knowing *before* advancing that
the next thing is a cue ("display when the prayer ends"), not the next song.
**Independent Test**: with the entry before a note live, read the dock's Next
band and the projector cue: both name the note's text before any step is taken.

**Acceptance scenarios**

1. **Given** the entry before a note is live **When** the surfaces render
   **Then** the dock's Next band shows the note's text (one line, truncated
   with `…` past the band, as today) and the projector cue's next segment
   shows it in the untitled-text running-label treatment.
2. **Given** a note header in the dock **When** its header is clicked **Then**
   only its block toggles and nothing is projected, as for every entry header;
   clicking the note's screen row inside the block jumps live to the note.

### Edge Cases

- **When** a note's text is long **Then** the projector cue still label is
  fitted with a trailing `…`, hovering the cue label scrolls the full text,
  and under reduced motion it stays still; the dock header wraps the text at
  its box with no horizontal scroll and no line clamp (dock R16 today).
- **When** the live note is deleted or its text edited on another surface
  **Then** the live place follows the existing service-transition rules
  (projector R17, dock R21) with the note counting as an entry whose only
  screen is blank.
- **When** the display is off (words hidden) **Then** the note's step is still
  a step: stage and overlay blank, cue behaviour unchanged.
- **When** a template is generated and a fill-in settles beside a note **Then**
  the note keeps its relative position among settled entries.
- **When** a note is written (Clarify 2026-12-13) **Then** the editor field is
  a single-line input, long text allowed, ends trimmed; the whole text is the
  cue label everywhere it is named.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A new entry kind, note, SHALL exist on `ServiceEntry` carrying only operator text in `text`, an order position, and its service; scripture, song, media, slot and screen-mode fields SHALL be unused by it. | new: `reading` |
| FR-002 | A note SHALL be addable and editable from the editor with a form whose only content field is its text, a single-line field (long text allowed, ends trimmed); empty or whitespace-only text SHALL be refused both in the form and by the server. The whole text is the cue label. | new: `reading` |
| FR-003 | A note SHALL behave like other entries in the editor contents: its own kind mark, reorderable, deletable with order compaction, and shown in the contents while preparing the service. | new: `reading`, `dock/R20` modified |
| FR-004 | A note on a template SHALL be carried into a generated dated service at the same relative position among settled entries, as a note. | new: `reading` |
| FR-005 | In the shared projector payload, a note SHALL contribute exactly one blank screen (`blank: true`, empty header and lines) and an entry row of type `note` whose label is the whole note text and whose range covers that one screen. | new: `projector` |
| FR-006 | The projector SHALL paint nothing on the stage for a note's screen, and its corner cue SHALL show the note's label only through the untitled-text running-label treatment — live prefix and next segment alike — including the fitted `…` still and hover scroll, still under reduced motion; the cue's next-entry accessible name SHALL name the note. | new: `projector` |
| FR-007 | The OBS overlay SHALL paint nothing for a note's screen. | new: `overlay` |
| FR-008 | The dock SHALL show the note's full text in its header (wrapping at its box), carry its kind mark, list its one blank screen as its block's item, and treat stepping onto it as a real step: live marking, following/centring, Next band naming it, and item clicks keeping the eye flag, all under the existing dock rules. | new: `dock`, `dock/R14`, `dock/R15`, `dock/R16` modified |
| FR-009 | Template slots SHALL NOT change: a fill-in or choice keeps resolving only to text, passage, song and media; a slot SHALL NOT resolve to a note. Notes on a template are fixed entries carried by FR-004. | `reading` (unchanged) |
| FR-010 | Reading-page search SHALL match a note's text as it matches a text-entry body, so a service carrying a matching note is found and the note is an entry-level match in the service. | new: `reading` |
| FR-011 | Every existing kind SHALL behave as before: text entries still paint their words on projector and overlay, section breaks stay blank divider steps, media rests and slots are unchanged, and retiring a break from creation (spec 131) is untouched. | `projector`, `overlay`, `reading` (unchanged) |

### Key Entities

- **Note entry** — a `ServiceEntry` of the new kind: `tatib`, `order_number`,
  `text` (required, non-blank). No title, no screen breaks, no song/scripture/
  media references. Lifecycle mirrors other entries: created in place,
  reordered, edited, deleted, copied from template to generated service.
- **Entry label (payload)** — for a note, the whole text: the cue line the
  surfaces name it by in the projector cue, the dock Next band and the
  projector entry list.
- **Note screen** — the single blank screen the note contributes to the shared
  screen list, so screen indices on every surface count it as one step.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A note can be prepared entirely in the editor and survives template generation | E2E + view tests: add/edit/reorder/delete in contents; generate from a template holding a note and assert position and text |
| SC-002 | The live step onto a note is blank on stage and overlay, live in the dock, and readably cued on the projector | E2E across dock, projector and overlay on one service: screen sequence, live rows, cue label DOM, overlay emptiness |
| SC-003 | A long note stays readable at the projector cue | E2E: still label truncated with `…` at the fitted limit; hover scrolls the full text; reduced-motion preview (manual) shows the still |
| SC-004 | No existing kind regresses | Targeted existing suites for editor entries, dock, projector and overlay green; the known-red board items unchanged |

## UI/UX

Static preview at `specs/287-operator-note-entry/preview/index.html`, numbers
from its specimens and the components they reuse:

- **Layout / position**: the add row gains `+ Note` as a fifth
  `.entry__add-btn` (13px/500, 5×10px padding, dashed 8px-radius border, as
  today) in the start bar and between-entry rows; the empty-service action row
  gains a fifth 52px tile and widens from 238px to 300px (5 × 52px + 4 × 10px
  gap) so it stays centred, icons 22px as today.
- **Size / spacing**: note form is the existing compact editor dialog with one
  `.editor__field`; corner cue stays one 24px band at 16px/550, `nowrap`,
  overflow hidden; dock header wraps within its box per dock R16, no clamp.
- **Colour / typography**: cue label in the untitled-text italic running-label
  face (fitted still truncated with `…` at the existing 1–50 character fit,
  hover scrolls the full line over `max(4000, distance/45 × 1000)` ms linear,
  still under reduced motion); the note's kind mark is a folded-page glyph
  (page outline, folded corner, two rules) drawn on the 24-unit grid at the
  existing marks' sizes — 20px in the editor heading, 16px in the dock header.
- **States**: hover (add-button fills, cue scroll), focus-visible outlines as
  today, live (dock header=current, its Rest row current; cue prefix on the
  note), next-segment on at the previous entry's rest, hidden-words (dock item
  click keeps the eye flag), empty/error (blank note: Save and Preview
  disabled in the form, server refuses), loading n/a.
- **Motion**: only the cue hover scroll, as today; the cue's own 180ms fade
  and 30s idle chrome rules are unchanged; reduced motion keeps the still.
- **Responsive**: inherited — dock header wrap at 320/456/900px panels
  (dock R16 scenarios), editor acts labels collapse at narrow reading panes,
  preview panels restack below 900px of page width.

## Assumptions

- The note's text is one cue line in the editor UI (single-line field, long
  text allowed, ends trimmed) — decided at Clarify 2026-12-13; the whole text
  is the cue label.
- Slots do not resolve to notes; notes on templates are fixed entries carried
  into generated services — decided at Clarify 2026-12-13.
- Search matches note text like a text-entry body — decided at Clarify
  2026-12-13.
- Congregation visibility is limited to the projector corner cue while its
  chrome is up (revealed by activity, fading after 30 idle seconds, as today);
  operator careful wording is a team agreement, not a UI control. No warning
  copy is added in this slice unless Clarify asks for it.
- `bump` is declared at Plan and shown at gate 2, not fixed here.
- The card is new (`ITEM-308`), in Speccing at the owner's proceed; the owner
  promotes it to `Ready` after gate 1.

## Clarifications

### Session 2026-12-13

- Brainstorming rulings recorded above (real step; stage blank, cue carries
  text like an untitled text entry; overlay blank; hover-scroll enough;
  editor parity and template carry; congregation may glimpse the cue).
- Q: editor field single-line input or textarea (first line cued)? → A:
  single-line field (recommended); the whole text is the cue label.
  - Q: can a template fill-in or choice resolve to a note? → A: no (recommended);
  slots keep resolving only to text, passage, song and media, and notes on a
  template are fixed entries.
  - Q: should reading-page search match note text as it matches text-entry
  bodies? → A: yes (recommended); notes are indexed like text entries.
  No `[NEEDS CLARIFICATION]` markers remain. No question was skipped.
