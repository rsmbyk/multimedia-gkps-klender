# Feature Specification: Only changed rows flash after an in-place update

**Slice**: `specs/311-in-place-changed-row-flash`
**Branch**: `fix/311-in-place-changed-row-flash`
**Created**: 2026-12-24
**Status**: Accepted — gate 1 accepted 2026-12-24
**Input**: Owner report — "when an in-place update happens, it should only highlights/flashes the rows that were changed/edited. but instead, all the rows flash when it happens"

## User Scenarios & Testing

### US1 — Editing a sidebar row flashes only that row (P1)

**Why this priority**: This is the reported defect. Editing a song, songbook or service
reconciles in place, but the flash cue lands on every sidebar row, so the cue no longer
points at the edit. Only the edited row is useful feedback; the rest is noise.

**Independent Test**: Open a songbook with several songs, edit one song and save; only that
song row carries `row-flash`, every other sidebar row carries no flash cue, and the other
rows keep their DOM nodes.

**Acceptance scenarios**

1. **Given** a songbook with several songs open in the default last-modified order
   **When** one song is edited and saved **Then** its row shows the saved values with
   `row-flash`, every other song row is unflashed, and the other rows keep their DOM nodes.
2. **Given** a songbook, song or service row was flashed by an earlier save **When**
   another row is edited and saved **Then** only the newly edited row receives the flash
   cue; the earlier row is not flashed again.
3. **Given** a save reorders or renumbers surrounding rows (for example the edited song
   moves to the top of last-modified order) **When** the save settles **Then** surrounding
   rows slide into place per `reading/R85` without receiving a flash cue.
4. **Given** unchanged sidebar rows carry keyboard or focus state (`tabindex`,
   `data-nav-group`, `focus-restore-quiet`) **When** a save reconciles **Then** that state
   never makes a row flash.

### US2 — Editing a stage entry flashes only that entry (P2)

**Why this priority**: Service entries use the same quiet refresh on the reading stage.
Editing one entry currently flashes every entry in the service, and the contents list
flashes rows whose only change is renumbering. The edited entry must stand out while its
neighbours stay calm.

**Independent Test**: Open a service with several entries, edit one entry and save; only
the edited stage entry carries `tatib__flash`, and the other entries carry no flash cue.

**Acceptance scenarios**

1. **Given** a service with several entries open **When** one entry is edited and saved
   **Then** only the edited stage entry carries `tatib__flash`; other stage entries are
   unflashed and keep their DOM nodes.
2. **Given** an entry is edited so its contents-list label changes **When** the save
   settles **Then** that contents row shows the new label and may flash as a changed
   sidebar row, while rows with unchanged labels do not.
3. **Given** an entry is added or deleted **When** the save settles **Then** the new
   entry and its new contents row enter and then flash with their surface cue (or the
   deleted entry leaves), unchanged entries keep their nodes and are unflashed, and
   contents rows that only renumber are unflashed.
4. **Given** unchanged entries carry focus-restoration, keyboard-navigation or stale cue
   classes **When** the save reconciles **Then** those classes never make an entry flash.

### Edge Cases

- **When** a row's own displayed content changes **Then** it flashes with the cue for its
  surface (`row-flash` for a sidebar row, `tatib__flash` for a stage entry).
- **When** a row only moves position, changes its order index, or renumbers in the
  contents list because a sibling was added, deleted or reordered **Then** it does not
  flash; it keeps its node and slides in place.
- **When** a row leaves **Then** the exit motion is unchanged and does not count as an
  edit flash.
- **When** a row appears (a new sidebar row, contents row or stage entry) **Then** it
  keeps the enter motion (180ms) and then flashes with its surface cue (`row-flash` for a
  sidebar or contents row, `tatib__flash` for a stage entry). Under reduced motion the
  enter motion is skipped and the flash colour still plays.
- **When** focus restoration marks a row quiet or adds a Tab stop during reconciliation
  **Then** the row does not flash.
- **When** `prefers-reduced-motion: reduce` **Then** unchanged rows still never flash; the
  flash colour on a genuinely changed row may remain, as `reading/R85` allows.
- **When** a Media Library file row updates in place **Then** behaviour is unchanged: the
  library has no flash cue.
- **When** a row is filtered out or hidden before the save **Then** its hidden state does
  not add a flash to rows that are visible.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | On a same-page save refresh, a sidebar row SHALL receive `row-flash` only when its own content changed in that save. Sidebar rows unchanged by the save SHALL NOT receive `row-flash`. | `reading/R85` (modified) |
| FR-002 | On a same-page save refresh, a stage entry SHALL receive `tatib__flash` only when its own content changed in that save. Stage entries unchanged by the save SHALL NOT receive `tatib__flash`. | `reading/R85` (modified) |
| FR-003 | Client-only presentation state (focus, keyboard navigation, quiet restoration, hover/selection state, earlier animation classes and inline animation styles) and order/index bookkeeping SHALL NOT count as a row change. A row whose only difference is a renumber in the contents list after an add or delete, or a shifted order index when an edited song moves in last-modified order, SHALL stay unflashed and keep its node. | `reading/R85` (modified) |
| FR-004 | A row whose own displayed content changed SHALL still flash with its surface's existing cue and timing. An added row SHALL play the enter motion of `reading/R85` and then flash with its surface cue; deleted rows and moved neighbours SHALL keep the exit and slide behaviour of `reading/R85`. | `reading/R85` (modified) |
| FR-005 | Earlier flash, enter or exit classes left on a row SHALL NOT cause a flash on a later save when that row did not change; an edited row's cue SHALL play for that save. | `reading/R85` (modified) |
| FR-006 | Row identity, DOM-node reuse, focus restoration, scroll position, filter, sort choice, panels, reduced-motion behaviour and quiet save settling (no placeholder, bar or `aria-busy`) SHALL stay as `reading/R85` and `reading/R61` require. | `reading/R85`, `reading/R61` |

### Key Entities

- **Sidebar row** — a songbook, song, service or contents-list row in the reading shell
  (`#panelBody`, `#chList`). Its identity is the reconciler key (`data-i`, `data-name` or
  anchor); it receives `row-flash` when edited.
- **Stage entry** — a service entry in `#readBody` identified by `data-entry-pk` (or
  `data-old-item-pk` for legacy rows). It receives `tatib__flash` when edited.
- **Content change** — the row's own rendered content (label, title, text, number, date,
  state text, actions) differs between the pre-save snapshot and the settled row after
  excluding client-only presentation state and order/index bookkeeping.
- **Presentation state** — client-added attributes, classes and inline styles that do not
  change what the row is: keyboard tab stops, navigation group markers, quiet-focus
  markers, cue classes from earlier animations and transient FLIP styles.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Editing one song flashes only that song row. | Browser check reads the `row-flash` class on all song rows after save: exactly the edited row carries it; before the fix every song row carried it. |
| SC-002 | Editing one service entry flashes only that stage entry. | Browser check reads `tatib__flash` on all stage entries after save: exactly the edited entry carries it; before the fix every stage entry carried it. |
| SC-003 | Adding an entry flashes the new entry and its new contents row and no unchanged entry or renumbered contents row; deleting an entry flashes no unchanged entry or renumbered contents row. | Browser check after save: the new entry carries the enter class then `tatib__flash`, the new contents row carries the enter class then `row-flash`; unchanged entries keep their DOM nodes and carry no flash cue. |
| SC-004 | Stale cue classes, quiet focus and keyboard tab stops on unchanged rows never trigger a flash. | Browser check performs a second save and inspects previously flashed and focused rows: none carries a flash cue unless its own content changed in that save. |
| SC-005 | Existing in-place behaviour does not regress. | The existing `tests/e2e/test_inplace_updates.py` cases for node identity, enter/exit, reduced motion and Media Library pass unchanged; no broader suite result is claimed from a focused run. |

## UI/UX

Static preview at `specs/311-in-place-changed-row-flash/preview/index.html` (real design
tokens, `components.css` and real row classes). Numbers below reuse the shipped tokens;
Plan confirms or revises them before gate 2.

- **Layout / position**: unchanged — no row box, padding or baseline moves at rest; moving
  neighbours keep the 200ms transform-only FLIP.
- **Size / spacing**: unchanged.
- **Colour / typography**: unchanged. The only flash colour is the existing
  `--active-flash` background on rows whose own content changed.
- **States**: hover · focus · active · disabled · empty · error · loading unchanged; a
  quiet save still shows no placeholder, bar or `aria-busy`. Unchanged rows never enter
  the flashed state.
- **Motion**: flash timings unchanged — sidebar `tatibRowFlash` 2.6s linear, stage entry
  `tatibFlash` 1.3s `var(--ease-timing)`; enter 180ms, exit 150ms and FLIP 200ms unchanged.
  Under `prefers-reduced-motion: reduce`, travel and fade are removed and the flash colour
  remains only on changed rows.
- **Responsive**: unchanged at all breakpoints; motion and cue recipients only.

## Assumptions

- Scope is the reading shell lists covered by `reading/R85`: sidebar songbooks, songs
  (including contents rows), services, and stage entries. The Media Library has no flash
  cue and is not changed.
- A row is "changed" when its own displayed content changed. Keyboard/focus state,
  earlier animation classes and position bookkeeping are presentation state, not edits.
  Per the Clarify answer, a contents row that only renumbers after an add/delete and a
  song row whose order index shifts in last-modified order stay unflashed; they keep
  their node and slide in place.
- Existing flash durations, enter/exit/slide timings, reduced-motion rules and quiet-save
  settling stay as they are; this slice changes only which rows receive the flash cue.
  Added rows count as changed: they keep the enter motion, then flash with their surface
  cue. Existing CSS puts enter and flash on the same `animation` property, so the enter
  runs first and the flash follows; Plan decides the exact trigger.
- The fix is client-side in the reading shell's in-place reconciliation; no server
  endpoint, payload, template output, storage or schema changes.
- Card defaults P2 / S until the owner reprioritises; the review at gate 1 may change
  them.
- No open clarification markers remain after the Clarify session below.

## Clarifications

### Session 2026-12-24

- Q: When an edit changes other rows only by their position or number (a contents row
  renumbering after an add or delete, or a song's order index shifting in last-modified
  order), should those rows flash? A: Only the edited row flashes. Order/number-only
  changes stay unflashed and slide in place. Recorded in FR-003, Edge Cases and
  Assumptions.
- Q: Should added rows also flash, or only enter? A: Added rows also flash. Update FR-004,
  US2 scenario 3, Edge Cases, SC-003 and Assumptions.
