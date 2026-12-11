# Feature Specification: Open the book filter on a new passage

**Slice**: `specs/272-open-book-filter-on-new-passage`
**Branch**: `feat/272-open-book-filter-on-new-passage`
**Created**: 2026-12-10
**Status**: Accepted
**Input**: "can you make the bible books filter dropdown to open when the new passage modal is opened?"

## User Scenarios & Testing

### US1 — A new passage opens with the book filter open and ready to type (P1)

**Why this priority**: the operator must choose a book before anything else in the form, and the
Book field is a search box. Opening its list with the modal removes a click and makes the field's
purpose obvious the moment the dialog appears.

**Independent Test**: open Add Passage on a service; the book menu is visible with the full book
list, the Book field has focus, and typing filters it.

**Acceptance scenarios**

1. **Given** the Add Passage form for a new entry **When** the modal opens **Then** the book
   picker's menu is visible and the Book input has focus, with an empty query so typing starts
   a fresh filter.
2. **Given** that open menu **When** the operator types a book name or code **Then** only matching
   books remain, grouped by Testament, and clearing the field restores the full list.
3. **Given** the open menu **When** the operator presses Escape **Then** only the menu closes, the
   dialog stays open, and the Book field and hidden selects keep their values.

### US2 — Editing a passage leaves the book filter closed (P1)

**Why this priority**: Edit shows the stored book; opening a list there would cover the form and
hide the values the operator is there to change.

**Independent Test**: open an existing passage's Edit; the book menu is hidden, the Book input is
not focused, and the stored book name is in the field.

**Acceptance scenarios**

1. **Given** an existing passage **When** its Edit modal opens **Then** the book menu is hidden and
   the Book input is not focused.
2. **Given** the edit modal **When** the operator opens the book picker deliberately **Then** the
   menu opens with the full list, as it does today.

### Edge Cases

- **When** a new passage is added from the empty service or from an add row **Then** the same new
  form opens with the book filter open.
- **When** the viewport is short or narrow **Then** the menu caps to the window and flips above the
  field exactly as any picker menu does, so opening it on modal open does not overflow.
- **When** a scripture slot's add form uses the same new scripture form **Then** it opens with the
  book filter open too (the form's mode, not its origin, decides).

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | When a new scripture entry form (`data-entry-mode="new"`) is loaded, its book picker menu is open and the Book search input has focus, with an empty query so typing starts a fresh filter. | `reading/R59` (modified) |
| FR-002 | That menu shows the full book list, unfiltered, in the active translation, grouped by Testament. | `reading/R59` (modified) |
| FR-003 | When the same form is opened for edit (`data-entry-mode="edit"`), the book menu stays hidden and the Book input is not focused; the stored book remains in the field. | `reading/R59` (modified) |
| FR-004 | Escape or an outside click closes the open book menu and leaves the dialog and every form value unchanged. | `reading/R59` (modified) |
| FR-005 | Opening the menu changes no form value and does not run the chapter/verse cascade; choosing a book still sets the hidden ids and loads the chapter's verses. | `reading/R59` (modified) |
| FR-006 | The menu stays viewport-capped, anchored to the Book field and the only open picker menu, as every picker already is. | `reading/R59` (modified) |

### Key Entities

- **Entry form** — the editor dialog's scripture form; its `data-entry-mode` (`new` / `edit`) is the
  only switch this slice reads.
- **Book picker** — the `#entry-book-search` input and its `#entry-book-menu` popover, already
  wired by `wireScripture` / `wireSearchCombo`.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | On a new passage modal, the book menu is visible and the Book input is focused the moment the dialog opens, with no click required. | E2E `test_new_passage_opens_with_the_book_filter_open`: menu visible, input focused, query empty, Matius visible; live `probe.py`: 66 options, grouped by Testament |
| SC-002 | On an edit modal, the book menu is hidden and the Book input is not focused. | E2E `test_edit_passage_leaves_the_book_filter_closed` |
| SC-003 | Escape closes only the book menu; the dialog stays open and the hidden book/chapter/verse values are unchanged. | E2E in SC-001: press Escape, menu hidden, `dialog[open]` still present, values equal before/after |

## UI/UX

The visible change is the menu's initial state; no styling, token or geometry changes.

- **Layout / position**: the menu is the existing book popover — 436px wide, 10px radius, `--canvas`
  on `--divider`, 6px below the Book field, capped to the window and flipped up when below is tight
  (spec 238 measured values, unchanged).
- **Size / spacing**: the Book field stays 38px high, 9px radius; no new spacing.
- **Colour / typography**: unchanged — `500 14px/18.9px ui-sans-serif, system-ui, sans-serif`, the
  existing `--divider` / `--rail-bg` rest and `--canvas` menu surface.
- **States**: open on `new`; closed on `edit`; hover · focus · active · disabled · empty · error ·
  loading unchanged from spec 238. The menu is open at rest for a new passage, so the empty and
  error states appear only after typing.
- **Motion**: the menu's existing show/hide behaviour only; no new animation.
- **Responsive**: the existing viewport cap and flip apply; at 320px the menu narrows to the field
  and stays inside the window.

## Assumptions

- "New passage modal" means the Add Passage form (`data-entry-mode="new"`), not Edit.
- The Book input is focused as well as the menu opening, so typing starts immediately; this
  matches the song picker's new-song behaviour (spec 210).
- The list opens unfiltered (empty query), i.e. the full book list for the active edition.
- Only the book picker opens; the Chapter / From verse / To verse popovers stay closed.
- No server, data-model or design-token change; no new endpoint.

## Clarifications

### Session 2026-12-10

- No questions were needed: the request named the modal and the control. The scope defaults above
  are recorded as assumptions for gate 1.

### Gate 1 — 2026-12-11

- Owner accepted the spec at gate 1. Plan/tasks are complete; the implementation, tests, analysis,
  converge and fold are in the worktree, uncommitted. The next gate/word is the owner's.