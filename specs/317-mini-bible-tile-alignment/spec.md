# Feature Specification: align the mini Bible book and chapter tiles

**Slice**: `specs/317-mini-bible-tile-alignment`
**Branch**: `fix/317-mini-bible-tile-alignment`
**Created**: 2026-12-28
**Status**: Accepted (gate 1, 2026-12-28)
**Input**: owner's screenshot of the production reading shell (mini book
panel beside the chapter rail) with the note "the bible chapter row is
slightly lower than the bible book's. they should be on the same
position if they have the same height", followed by "proceed" on the
proposed fix (give the mini book list the same 3px top reserve).
**Demand**: `ITEM-348` (new card; owner picked it into Speccing by
instructing the fix to proceed)
**Capability**: `reading` — new `R98` at Fold; `reading/R52` preserved
(as a guard), `reading/R89` phone chapter grid untouched
**Preview**: static preview at `specs/317-mini-bible-tile-alignment/preview/index.html`
(real templates' structure, real stylesheets; the proposed declaration
is in one marked override block the preview page can toggle off for the
"before" state)

With the books panel mini (`data-nav="mini"`) and the chapter rail open,
both columns paint 44×44px tiles on a 60px pitch — but the columns start
3px apart. The chapter list's scrollport reserves 3px above its first
row so that row's focus ring paints in full (spec 223, `reading/R52`);
the mini book list's scrollport reserves 0px. Every chapter tile
therefore sits 3px below the book tile beside it, visibly, from the
first pair down (owner screenshot, 2026-12-28).

The change gives the mini book list the same 3px top reserve. No tile
size, pitch, colour, markup or behaviour changes, and the chapter
list's reserve — the thing spec 223 actually required — stays exactly
as it is.

## User Scenarios & Testing

### US1 — Mini book and chapter tiles share their row tops (P1)

**Why this priority**: this is the reported surface. Two same-size tile
rails standing side by side are read as one grid; a constant 3px step
between them reads as broken alignment, however it originated.

**Independent Test**: at rest (both scrollports at top, no scroll
chevrons shown), read the first tile tops in the two columns and the
pitch down each column: tops equal, pitches equal.

**Acceptance scenarios**

1. **Given** the mini book panel and an open chapter rail on a desktop
   viewport **When** both lists are at rest **Then** the first book
   tile top and the first chapter tile top coincide (delta 0px; measured
   3px before), and each column keeps its 60px pitch, so row *n* aligns
   with row *n* in both columns up to the testament seam.
2. **Given** the same page in light or dark theme, with a book selected
   and a chapter hovered or selected **When** the tiles are measured
   **Then** the alignment is unchanged; only the existing fills differ.

### US2 — The chapter list's focus-ring reserve is untouched (P2)

**Why this priority**: the 3px chapter reserve exists for spec 223
(`reading/R52`): the first second-level row's ring needs 2px outside
its box. Aligning by deleting it would trade this fix for a clipped
ring — the exact regression spec 223 closed.

**Independent Test**: read the chapter scrollport's computed top padding
and focus its first tile by keyboard; the padding is still 3px and the
ring paints in full with no list scroll.

**Acceptance scenarios**

1. **Given** the chapter rail open **When** its scrollport padding and
   first tile are inspected **Then** `padding-top` is still 3px and the
   first row's focus ring is complete at rest, per `reading/R52`.
2. **Given** the song second-level list (the same `.ch__body` scrollport
   in song mode) **When** it is shown **Then** its first row, reserve and
   pitch are unchanged.

### US3 — Nothing outside the mini book list moves (P2)

**Why this priority**: the mini rule is scoped to one state of one
panel. The expanded book list, the other sections' first panels and the
phone layouts must not inherit a 3px shift they never asked for.

**Independent Test**: measure the expanded book list's first row top and
the phone chapter tile height before and after; both unchanged.

**Acceptance scenarios**

1. **Given** the books panel open (not mini) **When** its first row top
   is measured **Then** it is unchanged (the base `.panel__body` padding
   still applies; the 3px lives only in the `[data-nav="mini"]` rule).
2. **Given** a ≤720px viewport **When** the chapter drawer is shown
   **Then** the number grid and its 48px tiles are unchanged
   (`reading/R89`); mini remains a desktop state.

### Edge Cases

- **Testament seam**: the mini book column keeps its one-off 62px pitch
  where the groups meet (8px margin + 2px border + 8px padding replaces
  the 16px gap). Below the seam the columns are 1px out instead of 3px;
  the seam itself is out of scope for this slice.
- **Scrolled lists**: alignment is judged at rest. Each list scrolls
  independently, and a top scroll chevron (26px) appears in a column
  only after that column scrolls — deliberately not aligned here.
- **First mini book tile focused**: the added reserve also gives the
  first book tile the same outline room the chapter tile already had;
  no ring changes shape.
- **Empty/filter states**: the mini book list's hidden empty block and
  the chapter list's empty copy are untouched.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | At rest, the first mini book tile top SHALL coincide with the first chapter tile top (delta 0px), and both columns SHALL keep the 60px tile pitch (44px tile + 16px gap; 40px token below 560px viewport width). | `new: reading/R98` |
| FR-002 | Tile size, gap, radius, typography, fills and selected/hover behaviour SHALL NOT change in either column. | `new: reading/R98` |
| FR-003 | The second-level list's 3px top reserve SHALL NOT change (`reading/R52` preserved, including first-row ring and song mode). | `reading/R52` (guard) |
| FR-004 | The expanded book list, other sections' panels and all ≤720px phone layouts SHALL NOT change. | `new: reading/R98` |

### Key Entities

- **`[data-nav="mini"] .book`** — the 44×44px abbreviation tile in the
  collapsed Bible panel (`_books_panel.html`), shown only in mini state.
- **`.ch-num`** — the 44×44px chapter number tile in the always-rail-width
  chapter column (`_chapters.html`).
- **`.panel__body` / `.ch__body`** — the two scrollports whose top
  paddings (0px mini vs 3px) are the whole difference.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | First tile tops coincide at rest | browser readout: chapter first-tile top minus book first-tile top = 0px (was +3px), 1440×900, both themes |
| SC-002 | Pitches unchanged | row-to-row tops increase by 60px in both columns (one 62px step at the book column's testament seam, as today) |
| SC-003 | `reading/R52` reserve intact | computed `padding-top` of `.ch__body` still 3px; first chapter tile ring complete on keyboard focus |
| SC-004 | Out-of-scope surfaces unchanged | expanded book first-row top and ≤720px chapter tile height (48px) readouts identical to base |

## UI/UX

Measured in Chromium (Playwright, local Chrome) against the real
stylesheets and the real base-template structure, 1440×900,
`device_scale_factor: 1`. "Before" is production CSS; "after" is the
same page with the proposed declaration applied (the preview's marked
override block; toggling it off reproduces "before" on the same page).
Rest state: both scrollports at top, no scroll chevrons shown — the
owner screenshot's state.

| Measure | Before | After |
| --- | --- | --- |
| First book tile top (from panel top) | 80px | 83px |
| First chapter tile top (from panel top) | 83px | 83px |
| Top delta (chapter − book) | +3px | 0px |
| Tile size, both columns | 44×44px | 44×44px (unchanged) |
| Pitch, both columns | 60px | 60px (unchanged; seam step 62px in the book column, unchanged) |
| `.ch__body` top padding (`reading/R52`) | 3px | 3px (unchanged) |

- **Layout / position**: only the mini book list's first tile moves,
  3px down. Everything else — headers (both 80px), tile columns, stage —
  stays put, so the stage does not shift.
- **Size / spacing**: `--btn` 44px tiles, 16px gaps and 60px pitch in
  both columns; the mini rule's `padding-top` goes 0 → 3px, matching
  `.ch__body`.
- **Colour / typography**: unchanged tokens and type (book abbreviation
  12px, chapter numeral 13px tabular); both themes read the same
  geometry.
- **States**: selected book tile and hovered/selected chapter tile
  (the screenshot's comparable edges) align at rest; focus ring of the
  first chapter tile still paints in full (`reading/R52`); no-data
  chapter tiles keep their quiet look at the new register.
- **Motion**: none added; existing panel transitions untouched.
- **Responsive**: mini is a desktop state (>720px, where `--btn` is
  always 44px). At ≤720px the chapter grid's 48px tiles and the books
  drawer are unchanged (`reading/R89`); at ≤560px the shared `--btn`
  token is 40px in both tile rules, as today.

## Assumptions

- The 3px goes on the mini book list, not off the chapter list: spec
  223's reserve is a requirement (`reading/R52`), and removing it is
  the regression that slice closed. The mini book list gaining the same
  reserve is also harmless for its own first tile's outline.
- `reading/R52`'s "neither shall the first sidebar change" clause is
  scoped to spec 223's song-list fix; this slice does not touch the
  second-level list at all, and mini state exists only for the Bible
  panel, so no songbook/Kidung panel can inherit the reserve.
- Alignment is judged at rest. Independent scrolling and the 26px top
  chevrons are existing behaviours in both columns and out of scope.
- The testament seam's 62px pitch step is out of scope (see Edge
  Cases); widening this slice to it was not asked for.
- `bump: patch` is expected for a user-visible fix; the level is
  declared at Plan and reviewed at gate 2, not fixed here.
- No `[NEEDS CLARIFICATION]` markers: every default above is recorded
  here for the owner to strike at gate 1.

## Clarifications

### Session 2026-12-28

- No questions were needed: the owner report, the screenshot, and the
  measured geometry decide every open point; defaults are in
  Assumptions for gate-1 review.
