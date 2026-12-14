# Feature Specification: In-place list updates after add/edit/delete

**Slice**: `specs/293-in-place-list-updates`
**Branch**: `feat/293-in-place-list-updates`
**Created**: 2026-12-14
**Status**: Draft
**Input**: "when you add/edit/delete something on a list, for example songs, entries, library files, can you make it so that it does not refresh the whole list (and even showing the placeholder again) and instead just do in-place changes animation?"

## User Scenarios & Testing

### US1 — A sidebar record edits or deletes in place (P1)

**Why this priority**: Editing a song/songbook/service is the daily curation path;
today its save re-fetches the page as a stage-writing `refresh`, so the reading
stage shows the destination placeholder and a bar for a page nobody left, and the
row changes without any cue tying it to the edit that was just made.

**Independent Test**: Edit a song's title, save, and observe the existing row take
the new title in place (flash cue), the stage never showing a placeholder or bar,
and a neighbouring row remaining the same DOM node.

**Acceptance scenarios**

1. **Given** a song list is open **When** a song is edited and saved **Then** that
   row shows the saved values in place with the row flash, no `.pv-placeholder`
   and no stage bar appear at any sampled frame, and the document is not reloaded.
2. **Given** a songbook/service row is deleted off-stage **When** the delete
   confirms **Then** only that row leaves (with the exit motion), its neighbours
   keep their nodes and take its place, and focus lands on a neighbour as today.
3. **Given** the song list is sorted alphabetically (R57) **When** a song is
   edited so its place changes **Then** the row moves to its new place with the
   slide motion and the sort control still agrees with the rows.
4. **Given** the record being edited is the one on the reading stage **When** it
   is saved **Then** the stage reconciles in place (new title/verses) with no
   placeholder frame, and the stage entries keep their nodes where unchanged.

### US2 — A service entry adds, edits and deletes in place (P2)

**Why this priority**: Entries are the other half of the same complaint — adding
or editing an entry in an open Tata Ibadah re-reads the whole service, placeholder
included, even though stage and contents list reconcile by `data-entry-pk` already.

**Independent Test**: Add an entry to an open service; the new entry appears on
both stage and contents list at its place with the enter motion, and no other
entry node is replaced.

**Acceptance scenarios**

1. **Given** a Tata Ibadah is open **When** an entry is added and saved **Then**
   the new entry enters on the stage and in the contents list at its server
   position, and unchanged entries keep their DOM nodes and scroll.
2. **Given** an entry is edited **When** it is saved **Then** that entry updates
   in place with the entry flash on the stage; the contents row updates too.
3. **Given** an entry is deleted **When** the delete confirms **Then** the entry
   leaves both surfaces with the exit motion and the following entries renumber
   in place, as the local-delete path already renumbers them.

### US3 — A Media Library file changes in place (P2)

**Why this priority**: The library's `render()` rebuilds every row on every
refresh, so removing or sharing one file repaints the file list and drops hover
and focus from rows nobody touched — the blink class spec 283 removed from idle
polls, still present on actions.

**Independent Test**: Remove one file; its row leaves with the exit motion, the
rows above and below keep their DOM nodes, and the count drops by one.

**Acceptance scenarios**

1. **Given** the Media Library lists files **When** a file is removed and the
   refresh completes **Then** only that row leaves (exit motion), the rows below
   slide up into its place instead of jumping, the result count updates, and
   surviving rows keep their nodes, focus and hover.
2. **Given** a file is shared online **When** the refresh completes **Then** only
   that row's action area updates to the available state; no other row repaints.
3. **Given** a file arrives by link download or upload poll **When** the library
   learns of it **Then** the new row enters at its sorted/grouped place with the
   enter motion, and a filter hiding its type keeps it out as today.
4. **Given** the first load or a rail-tile arrival **When** the library has no
   rows yet **Then** the R62 loading line/placeholder behaviour is unchanged.

### Edge Cases

- **When** the save's refresh fails **Then** today's fallback stands (local
  delete path for entries; full navigation fallback in `navigate()`), and no row
  is left half-animated.
- **When** the operator clicks another row while a row's enter/exit motion runs
  **Then** the motion is already committed to the DOM by then or is superseded
  cleanly — no stranded class, no row stuck at `opacity: 0`.
- **When** `prefers-reduced-motion: reduce` **Then** enter/exit/move run without
  transform or opacity travel (instant), while the colour flash may remain.
- **When** a create opens a destination on the stage (specs 209/225/234)
  **Then** it keeps its destination navigation and pending state; the
  no-placeholder rule covers same-page refreshes only (Clarify, 2026-12-14).

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A same-page save (sidebar record or service entry) SHALL refresh without a stage placeholder, stage bar or `aria-busy` on the stage, while the fresh server page still reconciles every region exactly as the current `refresh` path does. | `reading/R61` (modified) |
| FR-002 | Rows and entries that are unchanged by a save SHALL keep their live DOM nodes; a changed row SHALL be reconciled in place, not replaced, wherever the reconciler's identity key matches. | `reading/R61` (modified) |
| FR-003 | A row/entry that appears because of the save SHALL enter at its correct sorted/grouped position with the enter motion; a row/entry that leaves SHALL exit and its neighbours SHALL take its place, sliding where they move. This covers sidebar rows, stage entries and Media Library files alike — no list jumps. | new: `reading/R85` |
| FR-004 | An edited row/entry SHALL carry the existing flash cue (`tatibRowFlash` 2.6s for sidebar rows, `tatibFlash` 1.3s for stage entries) so the eye lands on what changed. | new: `reading/R85` |
| FR-005 | The Media Library SHALL reconcile rows by `data-sha` across refreshes: unchanged rows keep their nodes (focus, hover, tab stops survive), a removed row exits, a changed row updates in place, a new row enters, and neighbours of an entered/left file slide as FR-003 requires. The one-draw-with-references rule (no frame without service uses) SHALL NOT regress. | `media-library/R10` (modified) |
| FR-006 | Filter, sort choice, scroll offset and panel state SHALL survive every in-place update exactly as R57/R73 already require; a group/bucket left empty by a delete SHALL retire as R64 requires. | `reading/R57`, `reading/R64` |
| FR-007 | Under `prefers-reduced-motion: reduce` no row SHALL travel or fade out over time; changes apply instantly. | new: `reading/R85` |
| FR-008 | Navigation to a genuinely new destination (rail tile, row click, destination-opening create) SHALL keep its R61/R62 pending state unless Clarify decides otherwise. | `reading/R61`, `reading/R62` |

### Key Entities

- **Row identity** — the reconciler's existing keys (`data-i`, `data-name`,
  `data-entry-pk`, `data-sha` for library files). No new identity is introduced;
  the animation hangs off the same keys the reconciler already matches on.
- **Change kind** — per row, one of `entered`, `edited`, `left`, `moved`, derived
  by diffing the live list against the fresh list inside one refresh. It is a
  presentation fact of that refresh only; nothing is persisted.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | No placeholder frame on a same-page save | E2E frame sampler (spec 150/283 pattern): zero `.pv-placeholder` samples from save to settled, on song edit, entry add/edit/delete |
| SC-002 | Unchanged rows are not repainted | E2E: a marked neighbour node (`data-probe`) is the identical DOM node before and after the save, on sidebar, stage and library |
| SC-003 | The changed row is visibly cued | E2E: the edited row carries `row-flash`/`tatib__flash`; a new row carries the enter class during its motion; a deleted row is gone after its exit |
| SC-004 | Nothing else regresses | The navigation-pending, editor, entries, media-library and reorder E2E modules pass; no full-suite run is claimed from a targeted run |

## UI/UX

Static preview at `preview/index.html` (real design tokens + components CSS, real
row classes). Numbers below are the preview's, reused from the tokens that already
ship; Plan confirms or revises them before Gate 2.

- **Layout / position**: rows do not change box, padding or typography; motion is
  transform/opacity only, plus the deleted row's own collapse at removal.
- **Size / spacing**: none — no row box moves at rest.
- **Colour / typography**: unchanged. The edited cue is the existing
  `--active-flash` background at the existing timings.
- **States**: hover · focus · active · disabled · empty · error · loading — all
  unchanged except loading: a same-page save shows **no** loading state on the
  stage or lists. Destination navigation keeps R61/R62 loading.
- **Motion**:
  - Enter: `freshness-row-in` — opacity 0→1, `translateY(-6px)`→0, **180ms**
    `cubic-bezier(.2,.8,.2,1)` (already shipped, spec 258).
  - Edited: `tatibRowFlash` **2.6s linear** (sidebar rows) / `tatibFlash` **1.3s**
    `var(--ease-timing)` (stage entries), both already shipped.
  - Exit: opacity 1→0 and `scale(.97)`, **150ms** `cubic-bezier(.2,.8,.2,1)`
    (the shipped modal-out/library-out recipe), then removal; neighbours slide
    with the existing `#chList li` 160ms `var(--ease-timing)` transition or a
    FLIP of the same duration/curve where the list has no transition yet —
    the Media Library included, so its files slide exactly like song rows.
  - Reduced motion: no enter/exit travel and no slide; flash colour only.
- **Responsive**: unchanged boxes at every breakpoint; motion only.

## Assumptions

- A create that accepted specs 209/225/234 open on the stage (new song, songbook,
  dated service, template) is a destination navigation and keeps its current
  navigation, including any placeholder (Clarify decision, 2026-12-14). It is
  also the only interpretation under which FR-008 does not contradict R53/R46.
- Neighbours that move because a row entered, left or reordered slide with a
  200ms FLIP rather than jumping (Clarify decision, 2026-12-14).
- The OBS dock/overlay surfaces (`multimedia/obs/`) are out of scope: their lists
  are separate clients with their own specs (276–278); this slice covers the
  reading shell and the Media Library page the request names.
- The legacy management lists (`multimedia/web/templates/tatib/…` index pages)
  are out of scope for the same reason; the reading shell is the surface the
  examples (songs, entries) live on.
- Exit collapse animates the leaving row's height only as part of removal
  (opacity/scale first, then the node goes); neighbours' FLIP/slide covers the
  space-taking, so no layout property is transitioned on surviving rows.

## Clarifications

### Session 2026-12-14

- Q: Which surfaces update in place in this slice?
  → A: Reading shell + Media Library (US1–US3 all ship; media-library/R10 modified).
- Q: Do destination-opening creates also lose their placeholder?
  → A: Same-page saves only. Destination creates keep their navigation (FR-008).
- Q: How much motion around the changed row?
  → A: Full motion — enter, flash, exit, and neighbours slide (FLIP 200ms).
- Q: Why doesn't the Media Library file slide its neighbours like the other rows?
  → A: It shall. The first preview demo omitted the FLIP for library rows and
  US3/FR-005 didn't spell it out; both are revised so library neighbours slide
  the same 200ms as sidebar neighbours (Gate 1 revision, 2026-12-14).

Zero `[NEEDS CLARIFICATION]` markers remain after this session.
