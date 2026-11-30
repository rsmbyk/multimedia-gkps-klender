# Feature Specification: hide pending sidebar controls, keep the row content

**Slice**: `specs/262-pending-row-date-overlap`
**Branch**: `fix/262-pending-row-date-overlap`
**Created**: 2026-11-29
**Status**: Accepted
**Input**: "when you click a row in service sidebar (which trigger the fetching effect) and move the cursor away from the row while fetching, the edit and delete button stays there on top of the dates" · "i prefer the buttons to be hidden and instead display whatever underneath it (also apply to all other sidebars)"
**Demand**: `ITEM-284` (opened in Backlog at Specify; no owner promotion yet)
**Capability**: `reading/R41` modified — the pending-state lock in `reading/R61` must hide controls instead of revealing them

## Scope

### In scope

- Every sidebar row that enters the spec 243 pending lock: first-level `#panelBody` rows
  (Tata Ibadah services and templates, songbooks, songs) and second-level `#chList` rows.
- The controls the lock already disables: `.row-edit`, `.row-delete`, `[data-editor-open]`,
  `[data-editor-delete]`, `.entry__ctrl`, `.entry__add-btn`, `.verse-add__btn`.
- Whatever the row paints underneath: the service date `.book__s`, the Today badge `.book__today`,
  the row name, the song number and title.

### Out of scope

- The pending bar, stage placeholder, status announcement and supersede rules (spec 243 / R61).
- The row's `opacity: 0.58` dim, the rail icon's `0.45` dim, and the rest/hover/focus reveal rules
  for controls and marks (specs 190/195/201/214 / R41). Those still apply when nothing is pending.
- The drag grip `.toc__grip`: it is not one of the controls the pending lock disables, and its
  own reserved 30px seat means it never covers row content.
- Server endpoints, schema and permissions.

## User Scenarios & Testing

### US1 — A locked row hides its controls and shows its content (P1)

**Why this priority**: the overlap is what the operator sees; the fix is to remove the controls
from the pending state entirely.

**Independent Test**: open `/tatib/`, click a service row with a held fetch, move the pointer off
the row. The edit and delete controls are gone; the Today badge and date stay painted. Repeat on a
songbook row and a song row. After settlement the controls behave exactly as before.

**Acceptance scenarios**

1. **Given** a dated service row **When** nothing is pending **Then** the date and Today badge
   paint and the edit/delete controls are hidden, as today.
2. **Given** that row **When** it is clicked and its fetch is in flight, pointer anywhere **Then**
   no control paints on it: every locked control has `opacity: 0` and `pointer-events: none`.
3. **Given** that pending row **When** the pointer leaves or enters it **Then** nothing about the
   controls changes — the lock, not hover, decides.
4. **Given** that pending row **When** the date, Today badge and row name are read **Then** all
   three paint as they did at rest, with no layout shift.
5. **Given** a songbook row or a song row **When** its fetch is pending **Then** the same rule
   holds: controls gone, name/number/title painted.
6. **Given** a pending row **When** the fetch settles **Then** hover and focus reveal the controls
   again exactly as before; the row's accessible label was unchanged throughout.

### Edge Cases

- **When** a second click cancels the first fetch **Then** the row unlocks and hover/focus behaves
  normally again.
- **When** a row has no controls (hymn songbook, hymn song, non-editable session) **Then** nothing
  changes beyond the existing row dim.
- **When** the fetch fails into a full page load **Then** the controls stay hidden until unload.

## Requirements

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | While any sidebar row carries the pending lock, none of the lock's controls SHALL paint: each carries `opacity: 0` and `pointer-events: none`. | `reading/R61` |
| FR-002 | Whatever the row paints beneath those controls SHALL remain painted for the whole pending window — date, Today badge, name, number and title. | `reading/R41` |
| FR-003 | The controls SHALL return to their existing rest, hover and `:focus-visible` behaviour as soon as the pending lock clears. | `reading/R41` |
| FR-004 | The row's accessible label SHALL keep the name, date and Today wording at every state. | `reading/R41` |

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | No pending sidebar row paints any locked control. | `getComputedStyle` returns `opacity: 0` and `pointerEvents: none` on every locked control, on service, songbook and song rows. |
| SC-002 | The underlying content stays visible. | `.book__today`, `.book__s`, `.book__n` and `.songrow__t` keep their rest `display` values while the row is pending. |
| SC-003 | Rest and settled states are unchanged. | Before activation and after settlement the controls follow hover/focus as before and the row's dim is gone. |

## UI/UX

Live preview at `http://127.0.0.1:8792/` (worktree server). Measured in Chromium at 1440×900 with
a held fetch and the pointer moved off the row:

| State | edit / delete opacity | pointer-events | Today badge | date | row name |
| --- | --- | --- | --- | --- | --- |
| Rest | `0` / `0` | `none` | `block` | `block` | `block` |
| Pending, before fix | `0.45` / `0.45` | `none` | `block` | `block` | `block` |
| Pending, after fix | `0` / `0` | `none` | `block` | `block` | `block` |
| Settled | `0` / `0` | `none` | `block` | `block` | `block` |

Same result on a non-hymn songbook row and a song row in the second-level sidebar: pending controls
`opacity: 0`, song title `display: -webkit-box` as at rest. No geometry, colour or type value changes.

## Assumptions

- "All other sidebars" means the same pending rule on every `#panelBody` and `#chList` row the
  lock touches; the selector is already generic to `li.gkps-pending-row`, so one rule covers them.
- The lock's visual is still the row's `0.58` dim and the section bars; only the control reveal
  changes. This keeps FR-002 of spec 243 ("dim only") closer than the previous `0.45` reveal.
- The drag grip is left alone because it is not a locked control and has its own reserved seat;
  say so if it should hide during a fetch too.

## Clarifications

### Session 2026-11-29

- Q: Should the pending buttons stop showing when the pointer leaves, or should the date step aside?
  → A: "i prefer the buttons to be hidden and instead display whatever underneath it (also apply to
  all other sidebars)". FR-001/FR-002 rewritten accordingly; the earlier date-clearing approach was
  removed before Gate 1.

No `[NEEDS CLARIFICATION: …]` markers remain (0).
