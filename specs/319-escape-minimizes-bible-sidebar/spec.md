# Feature Specification: Escape minimizes the Bible book sidebar

**Slice**: `specs/319-escape-minimizes-bible-sidebar`
**Branch**: `fix/319-escape-minimizes-bible-sidebar`
**Created**: 2026-12-28
**Status**: Accepted (gate 1, 2026-12-28)
**Input**: "pressing esc key on bible book sidebar should minimize it instead of close"
**Demand**: `ITEM-350` (new card, Backlog)
**Capability**: `reading/R20` (modified: the Alkitab first list minimizes on Escape while open; from `mini`, close, owner-confirmed 2026-12-29). `reading/R14` unchanged below 1272px.

## What happens now

Measured on the base build (`f3b55d46`), 1440 × 900, on a Bible chapter page:

| Focused element | Open before | After Escape |
| --- | --- | --- |
| a `#panelBody .book` row | `nav=open`, `ch=open` | `nav=closed`, `ch=open`, focus = Alkitab rail tile |
| `#bookFilter`, empty | `nav=open`, `ch=open` | `nav=closed`, `ch=open`, focus = Alkitab rail tile |
| `#bookFilter`, with text | `nav=open`, `ch=open` | filter cleared, both unchanged |
| `#chList` row / `#chCollapse` | `nav=open`, `ch=open` | `nav=open`, `ch=closed` (the contents list closes itself) |
| `#read` (stage) | `nav=open`, `ch=open` | nothing |

The Bible book sidebar has a three-state machine (`open` → `mini` → `closed`) and a visible
collapse control that maps `open` → `mini`. The document-level Escape handler treats the first
list as a two-state control and sends it straight to `closed`, skipping the `mini` state the
owner expects.

## User Scenarios & Testing

### US1 — Escape on the Bible book sidebar minimizes it (P1)

**Why this priority**: the sidebar is the reading surface's library; closing it throws away the
book list the owner was just in, and the mini rail is one click away. The owner asked for this
directly.

**Independent Test**: open a Bible chapter page at 1440 × 900, focus the first book row, press
Escape, read `data-nav`, `data-ch` and `document.activeElement`.

**Acceptance scenarios**

1. **Given** the book list is `open` and a book row is focused, **When** Escape is pressed,
   **Then** `data-nav` becomes `mini`, the chapter list stays `open`, and focus moves to the
   Alkitab rail tile.
2. **Given** the empty book filter is focused, **When** Escape is pressed, **Then** the
   filter is already empty, `data-nav` becomes `mini`, and the chapter list stays `open`.
3. **Given** the book list is `open` and the book filter holds text, **When** Escape is
   pressed, **Then** the filter clears, and no sidebar minimizes or closes.
4. **Given** the book list is `mini` and a mini book row is focused, **When** Escape is
   pressed, **Then** [NEEDS CLARIFICATION: from `mini`, should Escape close the sidebar
   (`data-nav=closed`) or stay `mini` (no-op)?]

### US2 — The rest of the Escape map is unchanged (P2)

**Why this priority**: the owner's change must not alter the other sidebars or the narrow
layout.

**Acceptance scenarios**

5. **Given** the Kidung or Tata Ibadah first list is focused, **When** Escape is pressed,
   **Then** it closes (`data-nav=closed`) as before; those sections have no mini state.
6. **Given** the contents list (`#chapters`) is focused, **When** Escape is pressed,
   **Then** only the contents list closes (`data-ch=closed`) and the first list stays `open`.
7. **Given** focus is on the stage, the body or a rail tile, **When** Escape is pressed,
   **Then** nothing closes and focus does not move.
8. **Given** the window is ≤1272px with a drawer stack open, **When** Escape is pressed,
   **Then** the whole stack closes, exactly as R14 says today; mini is a desktop state and
   the drawer has no mini control.
9. **Given** a `<dialog>` is open, **When** Escape is pressed, **Then** the dialog closes
   and the sidebars are untouched (the existing `dialog[open]` guard).

### Edge Cases

- **When** the book list is `open`, the chapter list is `closed` (a page that opens no
  contents), and a book row is focused, **Then** Escape minimizes the book list and leaves
  `data-ch=closed`; on a Bible book index or chapter page the chapter list is open and stays
  open.
- **When** the book list is `mini` and focus is on the Alkitab rail tile (not inside
  `#panel`), **Then** Escape does nothing; the next focus inside the sidebar decides.
- **When** the filter holds text and the list is `mini`, **Then** the filter is hidden and
  cannot hold focus, so this case cannot arise from the filter; a focused mini row follows
  the close behavior.
- **When** the window crosses 1272px while a stack is open, **Then** the drawer/column mode
  and the Escape rule follow the width; Escape itself does not change the open levels.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Above 1272px, when Escape is pressed and focus is inside `#panel` on the Alkitab page while `data-nav` is `open`, the panel minimizes to `mini`; the chapter list is untouched and focus moves to the Alkitab rail tile. | `reading/R20` (modified) |
| FR-002 | Above 1272px, when Escape is pressed and focus is inside `#panel` on the Alkitab page while `data-nav` is `mini`, the panel closes to `closed`; the chapter list is untouched and focus moves to the Alkitab rail tile. | `reading/R20` (modified) |
| FR-003 | Above 1272px, when Escape is pressed and focus is inside `#panel` on a Kidung or Tata Ibadah page, the first list closes to `closed` as today; those sections have no mini state. | `reading/R20` (unchanged clause) |
| FR-004 | A filter holding text clears on Escape and closes/minimizes nothing; with no text, Escape minimizes the Alkitab first list (or follows the Clarify answer from `mini`) and leaves the other sidebar open. | `reading/R20` (modified) |
| FR-005 | Escape in the contents list still closes only the contents list and leaves the first list open. | `reading/R20` (unchanged) |
| FR-006 | Escape on the stage, body or a rail tile closes/minimizes nothing. | `reading/R20` (unchanged) |
| FR-007 | An open `<dialog>` owns Escape; the sidebars stay as they are. | `reading/R14` (guard preserved) |
| FR-008 | Below 1272px, Escape closes the whole drawer stack, as R14 says today. | `reading/R14` (unchanged) |

### Key Entities

- **`#panel` (first list)** — `data-nav` = `open` | `mini` | `closed`. On Alkitab the
  three-state machine applies; on other sections only `open` | `closed` is reachable.
- **`#chapters` (contents list)** — `data-ch` = `open` | `closed`. Untouched by the first
  list's Escape branch.
- **`.rail`** — the desktop section strip, or the phone menu drawer (`data-rail`).
  Navigation, not a sidebar, above 1272px.
- **Keyboard focus** — `document.activeElement`. A sidebar "holds focus" when the active
  element is inside it, including its filter, chevrons, list and rows.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | At 1440 × 900 on a Bible chapter page with the book list open and a book row focused, one Escape leaves `data-nav=mini`, `data-ch=open`, and focus on the Alkitab rail tile. | E2E: `test_escape_minimizes_the_bible_book_sidebar` |
| SC-002 | At 1440 × 900 with the empty book filter focused, one Escape leaves `data-nav=mini`, `data-ch=open`. | E2E: `test_escape_with_an_empty_bible_filter_minimizes` |
| SC-003 | At 1440 × 900 with the book list `mini` and a mini book row focused, one Escape leaves `data-nav=closed`, `data-ch=open`. | E2E: `test_escape_closes_a_minimized_bible_sidebar` |
| SC-004 | At 1440 × 900 with a Kidung or Tata Ibadah first list focused, one Escape leaves `data-nav=closed`, `data-ch=open`. | existing `test_escape_closes_the_first_list_and_leaves_contents_open` (Tata Ibadah) |
| SC-005 | At 1440 × 900 with focus on `#read`, one Escape leaves `data-nav=open` and `data-ch=open`, focus still `#read`. | existing `test_escape_does_nothing_when_focus_is_in_the_stage` |
| SC-006 | At 1024 × 900 with the drawer stack open, one Escape closes every level. | existing `test_escape_closes_the_stack` (below 1272px) |

## UI/UX

No visual change: the mini state is the existing one (spec 090 / R98), and the only visible
difference is that the sidebar stops at `mini` instead of sliding out to `closed`. The
keyboard outcomes and the one focus target:

- **Focus after a minimize/close**: the section's Alkitab rail tile (`.rail [data-panel="alkitab"]`),
  the same element the collapse chevron and the whole-stack handler use. The existing 2px
  `--focus` outline at 3px offset paints it. On the Clarify "stay" answer, focus is unchanged.
- **States reachable by hand**: book list `open` with a book row focused; empty book filter;
  book filter with text; book list `mini` with a mini row focused; contents list focused;
  stage/body/rail focused; a `<dialog>` open; ≤1272px drawer stack.
- **Responsive**: the new rule applies above 1272px; below it R14's whole-stack rule is
  unchanged. Mini remains a desktop state (spec 296); no ≤720px control is added.

## Assumptions

- The owner means the Bible's first-level book sidebar, not the contents list; the contents
  list keeps its own Escape behavior (spec 290, owner-confirmed as a separate sidebar).
- "Minimize" means the existing `mini` state, not a new width or visual state.
- From `mini`, Escape closes; the Clarify question was skipped (no answer before the stage
  closed), so the recommendation (close) is recorded and may be reopened by the owner.
- The contents list is a separate sidebar and stays open when the first list changes state
  (spec 290, owner-confirmed).
- When focus is in the stage, body or rail, Escape closes nothing (spec 290, owner-confirmed).
- Above 1272px only. Below 1272px the drawer stack is one layer to the operator and has no
  Tab focus inside it, so R14's whole-stack rule stays.

## Clarifications

### Session 2026-12-28

- Q: From `mini`, should Escape close the sidebar (`data-nav=closed`) or stay `mini` (no-op)?
  → SKIPPED (no answer before the stage closed), assumed: close, per the recommendation.
  Owner confirmed 2026-12-29: close (`data-nav=closed`); the no-op variant remains a
  one-condition change if the owner reverses it.