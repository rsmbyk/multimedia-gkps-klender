# Feature Specification: Escape closes the sidebar that has keyboard focus

**Slice**: `specs/290-escape-closes-focused-sidebar`
**Branch**: `feat/290-escape-closes-focused-sidebar`
**Created**: 2026-12-14
**Status**: Draft
**Input**: "currently, when you press esc key when you are in reading page, it would close all the
sidebar currently being open (CMIIW). can you make it so that it only close the sidebar currently
being focused by keyboard (the one you navigate with tab key)?"
**Demand**: `ITEM-312` (new card, Backlog)
**Capability**: `reading/R20` (new, above 1272px); `reading/R14` stays as it is below 1272px.

## What happens now

Measured on the live build (compose web, `/tatib/100/`, 1440 × 900), by focusing an element and
pressing Escape:

| Focused element | Open before | After Escape |
| --- | --- | --- |
| `#bookFilter`, empty | `nav=open`, `ch=closed` | `nav=closed`, `ch=closed`, focus = section rail tile |
| `#bookFilter`, with text | `nav=open`, `ch=closed` | filter cleared, both unchanged |
| a `#chList` row / `#chCollapse` | `nav=open`, `ch=open` | `nav=closed`, `ch=closed`, focus = section rail tile |
| a `#panelBody` row | `nav=open`, `ch=open` | `nav=closed`, `ch=closed`, focus = section rail tile |
| `#read` (the stage article) | `nav=open`, `ch=open` | `nav=closed`, `ch=closed`, focus = section rail tile |
| a rail tile, keyboard focus | `nav=open`, `ch=open` | nothing (the rail's tooltip handler stops Escape) |

The single document-level handler in `static/web/reading.js` treats Escape as "close the whole
stack": it calls `closeAllPanels()` + `closeRail()` and moves focus to the section's rail tile.
Spec 276 then made each list one Tab stop, so the operator can legitimately be in one sidebar while
the other is also open. Escape no longer means "back out of what I am in"; it means "discard every
sidebar".

## User Scenarios & Testing

### US1 — Escape closes the sidebar that holds keyboard focus, and only that one (P1)

**Why this priority**: the operator tabs into a sidebar to work in it; Escape is the key they use to
get out of it. Closing the other sidebar too throws away their place in it, which is the reported
defect.
**Independent Test**: open both lists on a reading page, put the ring on a contents row, press Escape,
and read `data-nav`, `data-ch` and `document.activeElement` — the first list must still be open.

**Acceptance scenarios**

1. **Given** both lists open and the ring on a contents row (or the contents chevron), **When**
   Escape is pressed, **Then** the contents list closes, the first list stays open, and focus moves
   to the first list's rail tile.
2. **Given** both lists open and the ring on a first-list row, filter or chevron, **When** Escape is
   pressed, **Then** the first list closes and the contents list stays open — it is a separate
   sidebar — and focus moves to the section's rail tile.
3. **Given** the ring is in the stage (or on the body), **When** Escape is pressed, **Then** no
   sidebar closes and the stage keeps its content and scroll position.
4. **Given** the ring is on a filter that holds text, **When** Escape is pressed, **Then** the filter
   clears and no sidebar closes. **Given** the filter is empty, **Then** Escape closes the list that
   holds it (the first list, when the filter is the first list's; the contents list, when it is the
   contents filter) and focus moves to that sidebar's rail tile.
5. **Given** a `<dialog>` (an entry form, the leave prompt) is open, **When** Escape is pressed,
   **Then** the dialog closes as it does today and the sidebars are untouched.
6. **Given** the window is below 1272px with a drawer stack open, **When** Escape is pressed,
   **Then** the whole stack closes, exactly as R14 says today.
7. **Given** the ring is on a rail tile (the desktop section strip), **When** Escape is pressed,
   **Then** no sidebar closes — the rail is navigation, not a sidebar.

### Edge Cases

- **When** focus is on `body` or on an element that has just been removed, **Then** Escape closes
  nothing; the next focus decides.
- **When** the contents list is open but the first list is closed, **Then** Escape in the contents
  list closes the contents list; there is no first list to keep open.
- **When** Escape is pressed twice in a row after the first close, **Then** the second press finds
  focus on the rail tile and closes nothing (no double-close, no focus jump back into a list).
- **When** the focused sidebar is closed by another control first (a chevron click), **Then** Escape
  has no sidebar to close and does nothing.
- **When** the window crosses 1272px while a stack is open, **Then** the drawer/column mode and the
  Escape rule follow the width; the open levels are unchanged by Escape itself.
- **When** the ring is on a rail tile whose tooltip is open, **Then** Escape hides the tooltip as
  it does today and still closes nothing.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Above 1272px, when Escape is pressed and `document.activeElement` is inside `#chapters`, the contents list closes and the first list stays open; focus moves to the first list's rail tile. | `reading/R20` (new) |
| FR-002 | Above 1272px, when Escape is pressed and `document.activeElement` is inside `#panel`, the first list closes and the contents list stays open (it is a separate sidebar); focus moves to the section's rail tile (`panelOwner()`). | `reading/R20` (new) |
| FR-003 | Above 1272px, when Escape is pressed and focus is not inside either list (stage, body, rail), no sidebar closes. | `reading/R20` (new) |
| FR-004 | A filter holding focus with text clears on Escape and closes nothing; with no text, Escape closes the list that holds the filter and moves focus to its rail tile. | `reading/R20` (new) |
| FR-005 | An open `<dialog>` still owns Escape; the sidebars stay as they are. | `reading/R14` (existing guard preserved) |
| FR-006 | Below 1272px, Escape closes the whole drawer stack, as R14 already says. | `reading/R14` (unchanged) |
| FR-007 | One Escape closes exactly one sidebar: the one that holds focus. It never closes a list that does not hold focus, and it never closes both. | `reading/R20` (new) |

### Key Entities

- **`#panel` (first list)** — `data-nav` = `open` | `mini` | `closed`. The sidebar that holds books,
  songbooks or services.
- **`#chapters` (contents list)** — `data-ch` = `open` | `closed`. The second level of the same
  sidebar; only meaningful while the first list is open.
- **`.rail`** — the desktop section strip, or the phone menu drawer (`data-rail`). Navigation, not a
  sidebar, above 1272px.
- **Keyboard focus** — `document.activeElement`. A sidebar "holds focus" when the active element is
  inside it, including its filter, chevrons, list and rows.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | At 1440 × 900 with both lists open and the ring on a contents row, one Escape leaves the first list open. | `data-nav === 'open'` and `data-ch === 'closed'` after Escape; active element is the section rail tile |
| SC-002 | At 1440 × 900 with both lists open and the ring on a first-list row, one Escape closes the first list and leaves the contents list open. | `data-nav === 'closed'` and `data-ch === 'open'`; active element is the section rail tile |
| SC-003 | At 1440 × 900 with both lists open and the ring on `#read`, one Escape closes neither. | `data-nav === 'open'` and `data-ch === 'open'`; active element is still `#read` |
| SC-004 | At 1024 × 900 with the drawer stack open, one Escape closes every level. | `rail`, `nav` and `ch` all `closed` (existing R14 behaviour) |
| SC-005 | With a non-empty filter in focus, one Escape clears the filter and leaves both lists open. | filter value `''`, `data-nav`/`data-ch` unchanged |

## UI/UX

No visual change: no colour, size, spacing or motion differs. The keyboard outcomes and the one
focus target:

- **Focus after a close**: the section's rail tile (`.rail [data-panel="<section"]`), the same
  element the close chevrons and the whole-stack handler already use. The existing 2px `--focus`
  outline at 3px offset paints it.
- **States reachable by hand**: ring on a left-list row / left filter / left chevron; ring on a
  right-list row / right chevron; ring on the stage, body or a rail tile; filter with text and
  empty filter; an open `<dialog>`; below 1272px with the drawer stack open.
- **Responsive**: the focus-based rule applies above 1272px; below it, R14's whole-stack rule is
  unchanged.

## Assumptions

- Above 1272px only. Below 1272px the drawer stack is one layer to the operator and has no Tab
  focus inside it, so R14's whole-stack rule stays; applying the new rule there would make the
  phone close the wrong level.
- The rail is navigation, not a sidebar; Escape on a rail tile closes nothing.
- After a close, focus moves to the section's rail tile — the same target the close chevrons and
  the whole-stack handler already use.
- The contents list is a separate sidebar and stays open when the first list closes (owner
  confirmed 2026-12-14).
- When focus is in the stage, body or rail, Escape closes nothing (owner confirmed 2026-12-14).

## Clarifications

### Session 2026-12-14

- Q: Escape with focus outside both lists (stage, body, rail) — close nothing, or close the whole
  stack as today? → A: close nothing; the sidebars stay open (owner, 2026-12-14).
- Q: When the first list holds focus and the contents list is also open, is the contents list part
  of the first list (closes with it), or a separate sidebar that stays open? → A: a separate
  sidebar; it stays open when the first list closes (owner, 2026-12-14).