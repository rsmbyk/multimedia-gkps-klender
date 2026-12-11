# Feature Specification: Keyboard navigation in the reading surface

**Slice**: `specs/273-reading-keyboard-navigation`
**Branch**: `feat/273-reading-keyboard-navigation`
**Created**: 2026-12-11
**Status**: Draft — Clarify open. The behaviour is being defined with the owner one surface at a
time; US1 (the rail) is settled and built, the rest is listed under *Not yet specified*.
**Input**: "i wanna revamp the behavior when navigating with keyboards (tab) in forms" — then, on
the rail: "it should be one stop, and then you can use arrow up and down to navigate in it", and
"Arrow only moves the focus ring; Enter (or Space on a button) opens the item".
**Capability**: `reading` — this slice creates `reading/R79` (the rail as one keyboard stop). The
remaining stories will modify the entries they touch at Fold.

## What Tab costs today

Measured on the live build (compose web, `/tatib/100/`, 1440 × 900), by listing every painted
tabbable element in DOM order and by pressing the key:

| Observation | Value |
| --- | --- |
| Tab stops on the page | **1037** |
| Stops in the sidebars before the reading stage's first control | **873** |
| …of those, sidebar row buttons that paint nothing at rest (`opacity: 0`, revealed by `:focus-visible`) | **556** |
| Stops in the rail | **7** |
| Stops per sidebar service row | 3 (link, Edit, Delete) |
| Stops per stage entry row | 6 (four add tiles, Edit, Delete) |
| Entry modal cycle | first control … `Cancel` → **`<body>`** (nothing painted) → first control |

The rail's seven are the cheapest of these to remove and the first surface the owner named, so
US1 addresses them. The sidebars are the next: they sit between the rail and the stage, so every
press spent inside them is a press between the operator and the service they are reading.

## User Scenarios & Testing

### US1 — The rail is one stop, and the arrows move inside it (P1)

**Why this priority**: it is the owner's first named surface. Seven presses to cross a navigation
rail that never receives typed input, on a page whose stage begins 874 presses in, is the tabbing
cost in its plainest form.
**Independent Test**: from a fresh load of a Tata Ibadah page at 1440 × 900, press Tab and count
how many presses land inside `.rail`; then Tab into it and press Arrow Down three times, reading
`document.activeElement` after each.

**Acceptance scenarios**

1. **Given** any reading page at 1440 × 900 **When** the operator presses Tab from the top of the
   document **Then** exactly one press lands inside `.rail`, and the next press leaves it. On
   `/tatib/100/` the page's tabbable total falls from 1037 to 1031.
2. **Given** a page whose rail marks a tile `aria-current="page"` (the landing page marks Search)
   **When** the rail takes the stop **Then** that tile holds it.
3. **Given** a page that marks no tile current (a saved service shows its section through the
   panel, not `aria-current`) **When** the rail takes the stop **Then** the rail's first tile —
   the home tile — holds it.
4. **Given** the ring is in the rail **When** the operator presses Arrow Down or Arrow Up **Then**
   the ring moves to the next or previous painted tile and the Tab stop moves with it, so a Tab
   away and back returns to the tile they left; exactly one tile is ever a stop.
5. **Given** the ring is on the rail's first or last tile **When** the operator presses the arrow
   that would leave the rail **Then** the ring holds at that tile — the rail does not wrap.
6. **Given** the ring is anywhere in the rail **When** the operator presses Home or End **Then**
   the ring is on the first or last tile.
7. **Given** the ring is on a tile **When** the operator presses Enter (a link or a button) or
   Space (a button) **Then** the tile opens exactly as a pointer click opens it — the rail's own
   in-place fetch on a reading page, or the route itself elsewhere — and the arrows never open,
   select or fetch anything.
8. **Given** any tile that can hold the ring **When** it is focused by the keyboard **Then** it
   paints the rail's focus ring — a 2px `--focus` outline at 3px offset (`#1C5C3C` in the light
   theme) — including the home tile and the day/night tile, which had none before.
9. **Given** the transfer tile while no transfer runs (`hidden`) **When** the operator arrows
   through the rail **Then** it takes no place in the ring; **when** it shows, it takes its place
   in DOM order between the section tiles and the day/night tile.

## Edge Cases

- **When** the rail is a closed drawer (below 1272px) **Then** the same rule applies unchanged:
  one stop, arrows inside it. Today all seven tiles are tabbable while the drawer is off-canvas;
  this slice does not change whether the closed drawer's stop should exist at all — that would be
  a change to reachability, not to grouping, and is not in this story.
- **When** a tile is unavailable in the current Bible edition (a `data-panel` tile with its text
  edition missing) **Then** it stays in the ring and stays inert, exactly as it does for the
  pointer today.
- **When** the rail is focused and the operator uses Alt/Ctrl/Meta with an arrow **Then** no
  handler acts; the combination belongs to the browser or the operating system.
- **When** a tooltip is open on a tile (`data-tip-open`) **Then** arrowing to another tile moves
  the tooltip with the ring, as focus already does today.
- **When** an in-place page swap replaces the stage **Then** the rail is untouched (it lives in the
  shell) and the stop keeps the tile the operator left it on.

### US2 — Each sidebar list is one stop, and the row's actions are the next (P1)

**Why this priority**: it is the owner's second named surface, and the largest single cost in the
survey — the panel alone held 839 of the page's 1037 stops. The lists also sit *before* the stage,
so the operator pays them on the way to the thing they are reading.
**Independent Test**: from the rail's own stop, press Tab and record every stop until the stage;
then Tab into a list, press Arrow Down twice, Tab, Arrow Right, and read `document.activeElement`
at each step.

**Acceptance scenarios**

1. **Given** the Bible book sidebar at 1440 × 900 **When** the operator Tabs from the rail
   **Then** the sidebar answers three presses — the filter, the chevron that closes it, and the
   book list (69 stops before) — and the list's own rows are reached only by the arrows.
2. **Given** the Bible chapter sidebar **When** the operator Tabs from the rail **Then** it
   answers two — the chevron and the chapter list (53 before).
3. **Given** the songbook sidebar **When** the operator Tabs from the rail **Then** the order is
   the filter, the chevron, the add button, the list, and the actions of the row the ring is on
   (38 before, 4 on the dev build whose first row is a hymn songbook and so has no actions; 5
   when the held row is an ordinary one).
4. **Given** the song sidebar **When** the operator Tabs from the rail **Then** the order is the
   filter, the sort button, the chevron, the add button, the list, and the actions of the ring's
   row.
5. **Given** the service sidebar **When** the operator Tabs from the rail **Then** the order is
   the filter, the template/dated toggle, the chevron, the add button, the list, and the actions
   of the ring's row — six presses for 278 rows (839 before), and the page's tabbable total falls
   from 1037 to 198.
6. **Given** the ring is on a row **When** the operator presses Arrow Down or Arrow Up **Then**
   the ring moves to the next or previous row, holding at the ends, and the Tab stop moves with
   it; exactly one row of the list is ever a stop.
7. **Given** the ring is on a row that has actions **When** the operator presses Tab **Then**
   focus lands on that row's Edit, and Arrow Right moves to its Delete and Arrow Left back; the
   pair is revealed together while the ring is on either of them, and a second Tab leaves the
   list.
8. **Given** the ring is on a row with no actions (a hymn songbook, a Bible book, a chapter)
   **Then** Tab moves on to the next stop and no group is offered.
9. **Given** a list re-rendered in place — a filter typed, a save, a freshness poll, a stage swap
   **Then** the holders are re-applied to the new rows and the list is still one stop.
10. **Given** the name under the ring names a page **When** the operator presses Enter and the
    shell arrives at that page in place **Then** the list is still one stop, the row under the
    ring is the destination's, and the next Tab leaves the list rather than walking to the next
    row. (Measured before the fix: all 28 chapter rows were stops again after the swap, because
    the shell's reconcile mirrored the fresh markup's attributes over the ones the list wrote.)

### US3 — The service's entries list is one stop too (P2)

**Why this priority**: found in review — US2 left this list out ("its grips own the arrow keys"),
and the owner then reported he could not arrow through it at all. It is the same list one panel
over, and the same cost: 24 row stops on `/tatib/100/`.
**Independent Test**: on a service page, Tab from the rail into the second sidebar, arrow down
twice, then Tab and read `document.activeElement` — the ring's entry, then that entry's grip.

**Acceptance scenarios**

1. **Given** a service order's entries list **When** the operator Tabs from the rail **Then** the
   list is one stop, and the row under the ring is the entry the page marks current, else the
   first (`/tatib/100/`: 24 row stops and the container's own stop become 1).
2. **Given** the ring is on an entry **When** the operator presses Arrow Down or Arrow Up **Then**
   the ring walks the entries, holding at the ends, exactly as in US2's lists.
3. **Given** the ring is on an entry **When** the operator presses Tab **Then** focus lands on
   that entry's reorder grip; a further Tab leaves the list.
4. **Given** focus is on a grip **When** the operator presses Arrow Up or Arrow Down **Then** the
   entry moves, as it does today — the reorder keeps the keys there, and the ring stays on the
   grip as the row travels.
5. **Given** a section break that is an entry (a row with a grip and no link) **When** the
   operator arrows onto it **Then** the grip is the row's stop, and a break that is not an entry
   is skipped as it is today.

### US4 — The stage's clusters are one stop each (P1)

**Why this priority**: the owner named every reading page in one breath. The stage is where the
operator actually works, and a three-entry service cost 27 presses for nine clusters.
**Independent Test**: on each of the four page kinds, Tab from the rail into the stage and count;
then arrow inside a cluster and Tab out of it.

**Acceptance scenarios**

1. **Given** a Bible chapter **When** the operator Tabs into the stage **Then** it answers two
   presses — the TB/SIM toggle (one stop for its two buttons, opening on the edition the page
   shows) and the Project button, in that order (the Project control sits right of the switch).
2. **Given** a song whose book allows editing **When** the operator Tabs into the stage **Then**
   the order is Add verse, Project, then each verse's grip and edit as alternating stops — one per
   icon, not a group.
3. **Given** the ring is on a verse's grip **When** the operator presses Arrow Up or Arrow Down
   **Then** that verse moves one place, the verse numbers repaint, the order is written once, and
   the ring stays on the grip — the same contract as a service entry's grip.
4. **Given** a service order **When** the operator Tabs into the stage **Then** the media-files
   button, the projector-window button and Project each take one press, and then the entry list
   alternates one press for its add row (four tiles, walked with Left/Right) and one for that
   entry's actions (Preview/Edit/Delete, walked with Left/Right). A three-entry service costs nine
   presses where it cost twenty-seven.
5. **Given** the Media Library **When** the operator Tabs into the stage **Then** Transfers,
   Settings and Local media status each take one press, the six filter pills take one (walked with
   Left/Right), the sort button takes one, and each file row's own buttons take one (walked with
   Left/Right); the links a row shows to the services using it stay stops of their own.
6. **Given** any cluster **When** the operator presses Tab again **Then** the ring leaves the
   cluster in one press, whatever member it was on, and exactly one member of the cluster is ever
   a stop.
7. **Given** a modal (`<dialog>`) — an entry form, the entry editor — **Then** the reading
   surface's stage groups (US4) do not reach into it, and US5 defines its own choice groups and
   pickers.

### US5 — The form dialogs' choice groups and pickers (P1)

**Why this priority**: the four entry forms are where the operator fills in a service, and each
choice control inside them was one Tab stop per button or per verse square. The screen-mode pair
cost two presses to choose one of two; the verse squares cost one per verse; and the passage's
Chapter / From verse / To verse dropdowns only opened on Enter or Space.
**Independent Test**: open each of the four forms on `/tatib/<pk>/`, Tab to the control, then
arrow inside it and Tab out.

**Acceptance scenarios**

1. **Given** a new text entry **When** the operator Tabs to the default screen mode **Then**
   Multi-line and Single-screen are one stop, opening on the mode the form will save. Arrow
   Right (Arrow Left) moves the ring and switches the mode — the hidden field, `aria-pressed` and
   the helper line all change as a click would — and the next Tab leaves the pair.
2. **Given** a new or edited song entry **When** the operator Tabs to the verse squares **Then**
   the whole grid is one stop, opening on a picked verse or the first. Arrow Left/Right moves
   along the row, Arrow Up/Down to the row above or below, Home/End to the ends, and none of
   them toggles a square. Space or Enter toggles the square under the ring and the summary and
   the live readout repaint; the ring stays on that square; the next Tab leaves the grid.
3. **Given** a new or edited passage entry **When** the operator Tabs to Chapter (or to From
   verse, or to To verse) **Then** its dropdown is already open — no Enter or Space was pressed —
   and the ring is still on the trigger. Arrow Down or Enter moves into the list, where the
   arrows, typing, Enter and Tab behave as today: Tab commits the highlighted option and closes
   the menu, Escape closes it without changing the value. Tab away from the trigger without
   entering the list changes nothing.
4. **Given** a new or edited media entry **When** the operator Tabs to the source choice **Then**
   Upload and Media Library are one stop, opening on the active one. Arrow Right (Arrow Left)
   moves the ring and switches the source — the selected panel, `aria-selected` and the helper
   note all change as a click would — and the next Tab leaves the pair.
5. **Given** any of these dialogs **When** the operator presses Tab once more from the last
   control of a group **Then** focus leaves the group in one press, whatever member it was on,
   and the dialog's remaining controls keep their current order.
6. **Given** the song form with a song chosen **When** the verse grid is re-rendered (a different
   song picked, or the form re-fetched after a 400) **Then** the grid is still one stop, on the
   same verse or the first, and the other squares are not stops.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The rail (`aside.rail`) SHALL be exactly one stop in the document's Tab order. Its painted tiles — the home tile, the five section tiles, the transfer tile while it shows, and the day/night tile — SHALL be reachable only through the rail's arrows, never by Tab themselves. | `reading/R79` (new) |
| FR-002 | The stop SHALL sit on the tile the page marks `aria-current="page"`; with no tile marked, it SHALL sit on the rail's first tile. | `reading/R79` (new) |
| FR-003 | Arrow Down and Arrow Up SHALL move the ring to the next and previous painted tile, holding at the ends rather than wrapping; Home and End SHALL move it to the first and last. | `reading/R79` (new) |
| FR-004 | The stop SHALL follow the ring: moving the ring moves the stop, so a Tab away and back returns to the tile last held. Exactly one tile SHALL carry a non-negative `tabindex` at any moment, and it SHALL be the tile that holds the stop. | `reading/R79` (new) |
| FR-005 | The arrow keys SHALL NOT activate, select, focus a panel, or fetch anything. Enter and Space SHALL keep the native activation of the tile's own element (a link follows, a button presses). | `reading/R79` (new) |
| FR-006 | Every tile that can hold the stop SHALL paint the same focus ring when focused by the keyboard — a 2px `--focus` outline at 3px offset — covering the home tile and the rail's foot tiles, which carried none before. | `reading/R79` (new) |
| FR-007 | Pointer behaviour SHALL be unchanged: hover, tooltips, clicks and the rail's in-place fetches behave as today. A tile with nothing to show SHALL take no place in the ring. | `reading/R79` (new) |
| FR-008 | Each sidebar list (`#panelBody`, and `#chBody` outside the Tata Ibadah contents) SHALL be exactly one stop in the Tab order, held by one row; no row is reachable by Tab directly, and the list container SHALL NOT be a stop of its own. | `reading/R80` (new) |
| FR-009 | Arrow Down and Arrow Up SHALL walk the list's rows, holding at the ends; Home and End SHALL take the first and last; the stop SHALL follow the ring. | `reading/R80` (new) |
| FR-010 | The actions of the row holding the stop (its Edit/Delete pair, or the reorder grip where a row has one) SHALL form the next stop, held by the first action; Arrow Right and Arrow Left SHALL move within it, and a further Tab SHALL leave it. Actions of every other row SHALL NOT be Tab stops. | `reading/R80` (new) |
| FR-011 | The stop SHALL sit on the row the page marks `aria-current`, else the first row; a pointer landing on a row SHALL lend that row the stop from then on. | `reading/R80` (new) |
| FR-012 | The lists SHALL keep one stop each across in-place re-renders (filter, save, freshness poll, stage swap) without re-wiring per row. The shell reconciles a swapped page into the live rows and drops every attribute the fresh markup lacks (`reconcileNode`), which strips the stop from all rows at once, so the holder SHALL be re-applied when `tabindex` itself changes — the rail likewise. | `reading/R80` (new) |
| FR-013 | The sidebar's scroll indicators (`#indUp`, `#indDown`, `#chUp`, `#chDown`) SHALL NOT be Tab stops: the list's arrows walk and scroll the list, and the indicators stay pointer affordances. | `reading/R80` (new) |
| FR-014 | The service order's entries list (`#chBody` on a service) SHALL be one stop of its own, arrow-walked like the other lists, with a row's reorder grip as the next stop. On a grip, Arrow Up/Down SHALL keep moving the row (reorder) rather than the ring, and a row whose only control is its grip SHALL take the ring on that grip. | `reading/R80` (new) |
| FR-015 | A stage cluster marked `role="group"` or `data-nav-group` SHALL be exactly one stop in the document's Tab order: one of its links, buttons or fields holds it, the rest take `tabindex="-1"`, and Arrow Left/Right (Home/End) move the ring inside the cluster. | `reading/R81` (new) |
| FR-016 | A cluster's stop SHALL open on the member that carries the current choice (`aria-pressed` or `aria-checked` = true) and otherwise on its first member, and SHALL follow the member that last took focus. | `reading/R81` (new) |
| FR-017 | Clusters SHALL keep one stop each across in-place re-renders and stage swaps, re-applied when the member set, `tabindex`, `hidden`, `disabled`, `aria-pressed` or `aria-checked` changes. | `reading/R81` (new) |
| FR-018 | The song page's verse actions SHALL NOT be a cluster: each verse's grip and edit SHALL be a stop of its own, in that order, alternating down the page — the owner's choice over the entry rows' grouped shape. | `reading/R81` (new) |
| FR-019 | A verse's grip SHALL move that verse with Arrow Up/Down, one place a press, repainting the verse numbers and writing the order once (`/editor/verse/reorder/`), and SHALL keep the ring. A song with a single verse SHALL keep the grip disabled, as today. | `reading/R81` (new) |
| FR-020 | The stage rules SHALL apply only outside a `<dialog>`, and the dialog rules (FR-021–FR-026) SHALL apply only inside one; each story's scope is the other's exclusion. | `reading/R81` (new) |
| FR-021 | Inside an open dialog, each choice group SHALL be exactly one stop: the text form's screen mode (`[data-create-screen-mode]`), the media form's source tabs (`[role="tablist"]` with `[data-media-tab-button]`) and the song form's verse grid (`[data-verse-tiles]`). All members but one SHALL carry `tabindex="-1"`; the holder SHALL be the member with `aria-pressed`/`aria-selected` true, else a checked verse, else the first. | `reading/R82` (new) |
| FR-022 | Arrow Left/Right (Home/End) within a horizontal group SHALL move the ring to the next/previous/first/last member and SHALL activate it the way a click does — the hidden field, `aria-pressed`/`aria-selected`, the visible panel and the helper text all follow — so the state the form saves is the one the ring is on. | `reading/R82` (new) |
| FR-023 | The verse grid SHALL be arrowed in two dimensions: Left/Right along the row, Up/Down to the row above or below the same column, Home/End to the first/last square, holding at the ends. Arrows SHALL NOT toggle a square. | `reading/R82` (new) |
| FR-024 | Space or Enter on the held verse square SHALL toggle it and leave the ring on it; the summary and the live readout SHALL repaint as a click does. | `reading/R82` (new) |
| FR-025 | A picker trigger (`[data-picker-trigger]`) in a dialog SHALL open its menu when keyboard focus arrives on it — Tab or Shift+Tab, no Enter or Space — and SHALL leave the ring on the trigger. Arrow Down/Up, Enter or Space on the trigger SHALL move into the list (first option when nothing is chosen, the next after the current choice otherwise), where typing, arrows, Enter (commit) and Tab (commit and close) behave as today. Escape on the trigger SHALL close the menu without changing the value, and Tab away SHALL leave without committing. | `reading/R82` (new) |
| FR-026 | The dialog rules SHALL re-apply when the form's content is replaced — a song picked re-renders the verse grid, a 400 re-fetches the form — keeping exactly one stop per group and the ring on the same verse or the first. | `reading/R82` (new) |

### Success criteria

| ID | Criterion |
| --- | --- |
| SC-001 | On `/tatib/100/` at 1440 × 900, the rail answers **1** Tab press (today 7). The page's tabbable total falls from 1037 to 1031 with US1 alone, to 198 once US2 lands (SC-004), and to **66** with US4. |
| SC-002 | Tab, then Arrow Down ×3, walks home tile → Search → Alkitab → Kidung, with the stop on the focused tile at every step. |
| SC-003 | `tests/e2e/test_rail_keyboard.py` — 8 tests, green. |
| SC-004 | On `/tatib/100/` at 1440 × 900, the service sidebar answers **6** Tab presses (today 839) and the page's tabbable total is **198** (today 1037) with US2, **66** with US4. |
| SC-005 | On `/bible/1/` the book sidebar answers **3** (69 before) and the chapter sidebar **2** (53 before); on `/songs/` the songbook sidebar answers **4** on that build's hymn-first list (38 before). |
| SC-006 | `tests/e2e/test_sidebar_keyboard.py` — 10 tests, green; `test_sidebar_date_reveal` green against the changed contract (the pair is one stop walked with Left/Right). |
| SC-007 | On `/tatib/100/` the entries list answers **1** row stop (24 before) with no grip on that build's legacy rows; on an entries-based service the list answers 1 and the ring's grip 1, and `ArrowDown` on a grip still reorders (`tests.e2e.test_reorder` green). |
| SC-008 | On `/tatib/327/` the stage answers **9** stops (27 before): two single controls and seven clusters, each one stop; the page's tabbable total is **20**. The Media Library's pills are 1 stop for 6 buttons; the song page's three verses are 6 stops (grip, edit, grip, edit, grip, edit). |
| SC-009 | `tests/e2e/test_stage_keyboard.py` — 5 tests, green; the verse grip's reorder verified live on `/songs/1817/` (order 1,2,3 → 2,1,3 and back, persisted across a reload). |
| SC-010 | `tests/e2e/test_modal_keyboard.py` — 6 tests, green. Tab on a highlighted song commits it and puts the ring on the verse panel's All (not Cancel): the panel is still hidden while the verses load, so the focus move waits for it and its All button. New text: one stop for the screen-mode pair, ArrowRight switches to Single-screen (hidden field, `aria-pressed`, helper). New song: one stop for the verse grid, arrows move along the row and down the column without toggling, Space toggles and repaints the summary; picking another song re-renders the grid and it is still one stop. New passage: Tab to Chapter opens its menu with the ring still on the trigger, ArrowDown enters the list, Tab commits and closes, Escape closes without changing, All stays a Tab stop even when every verse is ticked: it is `aria-disabled`, not `disabled`, so the ring reaches it before Clear. Tab away commits nothing, and Tab right after closing (Escape) leaves the trigger instead of reopening the same dropdown. New media: one stop for Upload / Media Library, ArrowRight switches the panel. |

## Assumptions

Every default taken while the request was silent, so a reader sees what was decided without the
owner.

1. **"The rail" is the whole `<aside class="rail">`** — home tile, five section tiles, transfer
   tile, day/night tile. The panel's expand handle (`#panelExpand`) is styled as a rail button but
   sits outside the `<aside>`; it keeps its own stop until the owner says otherwise.
2. **The ends hold.** A seven-tile rail that wraps costs the operator their bearings at the fold;
   Home/End already give them the ends in one press.
3. **No ARIA role is added.** The rail stays a navigation landmark (`aria-label="Main
   navigation"`): its tiles are links to destinations, and a `toolbar`/`menu` role would promise a
   widget contract the surface does not have. The arrows are a keyboard convenience on top.
4. **The initial stop is the current tile, else the first** — the roving-tabindex convention, so
   the operator enters where the page says they are.
5. **The phone drawer keeps today's reachability.** Whether a closed off-canvas drawer should hold
   a stop at all is a separate question and is not decided here.
6. **No activation handler is written.** Native link/button activation already covers Enter and
   Space; adding one would risk double-firing the rail's in-place fetch.
7. **"The current row" is the row the ring is on** — the owner's answer, so any row can be
   edited or deleted from the keyboard; a row with no actions offers no group.
8. **The Tata Ibadah contents list was out of US2 and became US3** when the owner reported he
   could not arrow through it (revision 2). Its reorder grips are the one exception to US2's rule:
   on a grip the arrows still move the row, and the ring reaches the grip by Tab rather than by
   Arrow Left/Right, which the grip has no use for.
9. **A cluster's members are its links, buttons and fields.** `tabindex` is ignored when the
   member set is computed, so the module's own `-1` writes cannot shrink it — the stage's clusters
   are made only of those elements.
10. **A file row's "button group" is its own buttons** — share/cancel and remove. The links a row
    shows to the services using that file are navigation and stay stops of their own.
11. **A service's start bar counts as an add row.** `.entry__start` already carries
    `role="group"`, so it becomes a stop like any `.entry__add`.
12. **The scroll indicators leave the Tab order** (`tabindex="-1"`). They exist to scroll
   a long list for a pointer; the arrows now do that for the keyboard, and the owner's order
   for each sidebar names them nowhere.
13. **A cluster's first action holds the stop** — Edit, or the reorder grip where a row has
    one — so a Tab into the group lands on the first action and Left/Right walks the rest.

## Not yet specified

Named by the owner, defined one at a time. Each becomes its own story before gate 1, or its own
slice if it outgrows this one.

- Choice groups inside a modal (TB/SIM, Upload/Media Library, the verse tiles): one stop each with
  arrows inside — specified by US5 for the four entry forms named above; the TB/SIM and Normal/
  Template toggles are the same shape and are not yet decided.
- The entry modals' cycle: the dead `<body>` stop after `Cancel`, and the focus the dialog takes
  when it opens.
- The pickers' Tab contract, which today commits the highlighted option and hops to the next field
  (`tabToNextField`, duplicated in `entries.js` and `projector.js`).
- Whether the song page's alternating grip/edit should ever become a group (the owner chose
  alternating), and the stage's own empty states.