# Feature Specification: Note heading icon overlaps its text

**Slice**: `specs/289-note-heading-icon-overlap`
**Branch**: `fix/289-note-heading-icon-overlap`
**Created**: 2026-12-13
**Status**: Draft
**Input**: "the icon and text overlap each other in reading page" — owner screenshot
2026-12-13 (`/tatib/336/`): the first item, a note entry reading "acara khusus",
has its folded-page kind icon painted over the second letter of the heading.
**Demand**: `ITEM-310` (new card, Speccing at the owner's report)
**Capability**: `reading/R84` (modified)
**Preview**: static preview at `specs/289-note-heading-icon-overlap/preview/index.html`
(opened directly; candidate geometry in its copied stylesheet, per the spec 280 practice)

Spec 287 gave the note stage heading the folded-page kind mark
(`_entry_kind_icon.html`, included for kind `note` in `tatib.html`) without the
geometry the mark needs. Owner revision 2026-12-13: on the reading page the
note should display like an untitled text entry — its text as body
paragraphs, no heading — still carrying the icon. This slice therefore also
changes the note's stage rendering to the untitled-text path (title empty,
paragraphs from the text, contents label from its first lines), keeping the
icon in its reserved column. `.entry__kind-icon` is absolutely positioned
(`left: 24px`, 20px box, `components.css`), and the two kinds that carry it in
the heading — scripture and song — reserve its column on the item itself:
`.tatib__item--scripture, .tatib__item--song { padding-left: 64px; }` (60px
at ≤520px). The note item carries no modifier class (`tatib.html` adds
`--media`, `--scripture`/`--song` and `--slot` classes, nothing for note), so
its heading text starts at the item's 12px padding and runs under the icon.
The Generate dialog's fixed rows repeat the exposure for scriptures, songs
and notes alike (`.g-fixed .tatib__item { padding-left: 24px }` with the same
absolute icon), but only the note row is in this report; this slice repairs
the note's rows and leaves the other kinds' Generate geometry untouched.

## User Scenarios & Testing

### US1 — The note heading reads cleanly on the reading page (P1)

**Why this priority**: The stage heading is how the operator recognises the
note while preparing the service; text painted under an icon is unreadable
and looks broken on the primary surface.
**Independent Test**: open a service whose first item is a note; the icon
sits in its own column left of the heading text at desktop and narrow widths.

**Acceptance scenarios**

1. **Given** a note as a stage item **When** the reading page renders at a
   desktop width **Then** the note shows as body text with no heading (like
   an untitled text entry), and the kind icon's box ends left of the body's
   first glyph, with the item's left padding at the scripture/song column
   (64px).
2. **Given** the same note at a narrow reading width (≤520px stage)
   **When** the page renders **Then** the column is the narrow scripture/song
   column (60px) and the icon still clears the text.
3. **Given** a note settled as a fixed row in the Generate dialog **When** the
   dialog renders **Then** its heading text likewise starts clear of its icon.

### Edge Cases

- **When** a scripture, song, media or text item renders **Then** its
  geometry is unchanged (the fix adds the note to the existing rules; it
  moves no other kind).
- **When** the note heading wraps or the pane is narrow **Then** wrapped
  lines keep the same left column as scripture headings (padding, not
  text-indent, reserves it).

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A note stage item SHALL render like an untitled text entry — no heading, its text as clamped body paragraphs (with the clipped-preview path) and its contents label from the body's first lines — while still carrying its kind icon. The item SHALL carry the `tatib__item--note` modifier class, and `.tatib__item--note` SHALL reserve the same left padding as scripture/song — 64px, 60px at ≤520px — so the absolute kind icon (left 24px, 20px) never overlaps the body text. | `reading/R84` (modified) |
| FR-002 | A note's fixed row in the Generate dialog SHALL render the same untitled-text item and SHALL carry the same modifier class reserving the 64px column over the row's 24px base padding, so its body text clears the icon there too. Other kinds' Generate rows SHALL NOT change geometry in this slice. | `reading/R84` (modified) |
| FR-003 | Scripture, song, media and text items, the sidebar contents marks and the dock marks SHALL be geometrically unchanged. | `reading/R84` (modified) |

### Key Entities

- No entity changes. One CSS class assignment in two templates and its
  padding rules in `components.css` / `generate.css`.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | The note icon never overlaps its body text on the reading stage, and the note renders untitled-style (no heading) | Inspection of the static preview specimen (64px column, 60px at ≤520px) + unit pins: the rendered stage item carries `tatib__item--note`, its title is empty with the text as paragraphs, and `components.css` reserves the column for it (owner directed skipping the browser lane for this fix, 2026-12-13) |
| SC-002 | The Generate dialog's note row clears its icon | Unit pin: `generate.css` reserves the 64px column for the fixed note row; preview specimen shows the row clear of its icon |
| SC-003 | No other kind's heading geometry moves | Existing stage/kind-mark E2E suites green; computed padding for scripture/song unchanged |

## UI/UX

Static preview at `specs/289-note-heading-icon-overlap/preview/index.html`
(candidate rules appended to its copied `components.css`/`generate.css`, the
spec 280 practice):

- **Layout / position**: icon unchanged (absolute, left 24px, 20px box,
  centred on the chip line); the note item renders as untitled-text body
  paragraphs (no heading) in the 64px text column (60px at ≤520px),
  identical to scripture/song.
- **Size / spacing**: item padding-left 12px (base `.tatib__item--acts`)
  becomes 64px/60px for `--note` only; Generate fixed note row 24px → 64px.
- **Colour / typography**: unchanged tokens and faces.
- **States**: rest only — no new state; hover/focus of the item acts column
  unaffected.
- **Motion**: none.
- **Responsive**: the existing ≤520px media query gains the note selector at
  60px, beside scripture/song.

## Assumptions

- The Generate dialog's scripture/song fixed rows share the same latent
  overlap (24px base padding under an absolute icon); repairing them is the
  same one-line selector addition but is not in the owner's report, so this
  slice changes the note row only and leaves that observation recorded here
  for its owner to commission.
- `bump: patch` is expected; declared at Plan, shown at gate 2.
- The card is new (`ITEM-310`), in Speccing at the owner's report; the owner
  promotes it to `Ready` after gate 1.

## Clarifications

### Session 2026-12-13

- Root cause read in code (above); no owner question was needed — the report
  names the surface, the defect and the expected reading. No
  `[NEEDS CLARIFICATION]` markers remain. No question was skipped.
