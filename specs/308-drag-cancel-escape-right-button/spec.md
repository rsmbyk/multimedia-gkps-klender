# Feature Specification: Escape or right-click cancels a reorder drag

**Slice**: `specs/308-drag-cancel-escape-right-button`
**Branch**: `feat/308-drag-cancel-escape-right-button`
**Created**: 2026-12-23
**Status**: Accepted (gate 1, 2026-12-23)
**Input**: "while im grabbing something to reorder (song verse, service entry), when i press esc key or right mouse button, it cancels the reorder (put the grabbed item back to its original position)"
**Demand**: `ITEM-332`
**Capability**: `modified: reading/R40`, `modified: reading/R60`

Two pointer-drag engines let an operator rearrange a list, and neither one listens
for Escape or a right-button press while the item is in hand:

1. **Service entries** (`static/web/reorder.js`): the gesture restores the pre-drag
   order on `pointercancel` and window `blur`, and `reading/R60` (spec 241) already
   promises "Escape cancels it" — but nothing handles the Escape key itself, so the
   promise rides on the browser happening to fire `pointercancel`. A right-button
   press is ignored, the context menu opens over the drag, and releasing the right
   button reaches the same `pointerup` handler as a drop.
2. **Song verses** (`static/web/songs_verse.js`): there is no cancel path at all.
   `pointercancel` calls the drop path, so an abandoned verse drag *writes* whatever
   partial order it reached; Escape changes nothing; a right-button release is a
   drop.

The fix is one behaviour on both engines: while an item is grabbed, Escape or a
right-button press abandons the gesture — ghost gone, the item and every row it
passed back in their pre-drag places and numbers, the stage back in step, and no
write posted (a drag writes only on drop, so there is nothing server-side to undo).

## User Scenarios & Testing

### US1 — A grabbed service entry can be put back (P1)

**Why this priority**: the contents list is the service order itself; an operator
who grabs the wrong row mid-service needs a way out that is not "put it back by
eye and drop it", which writes a reorder they never wanted.
**Independent Test**: grab the first contents row, drag it over the third, press
Escape (in a second run, press the right button). The sidebar and the stage show
the original order and numbers, no reorder request was posted, and the server
order is unchanged after a reload.

**Acceptance scenarios**

1. **Given** a service with three entries and a break **When** the first entry is
   dragged over the third and Escape is pressed **Then** the sidebar reads
   `1, 2, 3, break` with numbers 1–3, the stage reads the same order, the ghost is
   gone, and no `/editor/entry/reorder/` request was made.
2. **Given** the same drag in progress **When** the right mouse button is pressed
   **Then** the same restore happens, no context menu opens, and releasing either
   button afterwards neither posts the dragged order nor follows the row's
   quicklink.
3. **Given** a drag cancelled by Escape **When** a new drag starts **Then** it reads
   the current rows and drops write the new order as before.
4. **Given** no drag in progress **When** Escape is pressed **Then** today's Escape
   owners keep it (sidebar focus rule `R20`, drawer stack `R14`, open dialogs) —
   the cancel consumes the key only while an item is actually grabbed.

### US2 — A grabbed song verse can be put back (P1)

**Why this priority**: verses reorder the same way and are grabbed the same way;
leaving verses without the way out the owner asked for would make the two lists
behave differently for no reason.
**Independent Test**: on an ordinary song with three verses, grab verse 1's grip,
drag it past verse 3, press Escape (second run: right button). The verses are back
in order with their full lines painted, the numbers read 1–3, and no
`/editor/verse/reorder/` request was made.

**Acceptance scenarios**

1. **Given** a song with three verses **When** verse 1 is dragged past verse 3 and
   Escape is pressed **Then** the verses read in their original order, the compact
   44px collapse is undone (full lines back, the add row back), and nothing was
   posted.
2. **Given** the same drag in progress **When** the right mouse button is pressed
   **Then** the same restore happens and no context menu opens.
3. **Given** a verse drag the browser abandons (`pointercancel`, e.g. a scroll
   takeover on touch) **When** it ends **Then** the pre-drag order and full lines
   are restored and nothing is posted — the same rule the entries already play by.
4. **Given** a single verse (grip disabled) or a hymn verse (no grip) **When** the
   operator presses Escape or right-clicks **Then** nothing changes; there is no
   grab to cancel.

### US3 — A completed drop is untouched (P2)

**Why this priority**: the cancel must not become a new way to lose a wanted
reorder; the drop remains the one write.
**Independent Test**: the existing drop and keyboard suites pass unchanged.

**Acceptance scenarios**

1. **Given** a drag in progress **When** the left button is released over another
   row **Then** the order is written once, exactly as today.
2. **Given** a focused grip **When** Arrow Up/Down moves the row **Then** the move
   settles and writes as today (spec 273); Escape after an arrow move does not
   undo a completed keyboard move.

### Edge Cases

- **When** Escape or the right button lands before the 3px dead zone is crossed
  (grabbed, not yet moved) **Then** the grab simply ends: no ghost was made, the
  order never changed, for verses the compact collapse is undone.
- **When** a dialogue or picker is open **Then** no drag is in progress (dragging
  starts from a grip on the page), so Escape keeps belonging to the dialog.
- **When** the right button is pressed with no drag in progress **Then** the
  context menu behaves as today; suppression lasts only for the grab.
- **When** a drag is cancelled and the held left button is then released over a
  verse row on a coarse pointer **Then** no edit modal opens from that release.
- **When** the window loses focus mid-drag **Then** today's restore still plays
  (`blur` for entries); the new keys join it rather than replacing it.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Escape during a service-entry drag SHALL restore the pre-drag order, numbers and stage order, remove the ghost, and post nothing. | `modified: reading/R60` |
| FR-002 | A right-button press during a service-entry drag SHALL cancel exactly as Escape does; the context menu SHALL NOT open; later releases of either button SHALL NOT drop, post or follow the row's link. | `modified: reading/R60` |
| FR-003 | Escape during a song-verse drag SHALL restore the pre-drag order and numbers, undo the compact collapse, remove the ghost, and post nothing. | `modified: reading/R40` |
| FR-004 | A right-button press during a song-verse drag SHALL cancel exactly as Escape does, and the context menu SHALL NOT open. | `modified: reading/R40` |
| FR-005 | An abandoned song-verse drag (`pointercancel`) SHALL restore the pre-drag order and post nothing. | `modified: reading/R40` |
| FR-006 | While no drag is in progress, Escape and the right button SHALL keep today's owners and behaviour (R14, R20, open dialogs, context menu). | `modified: reading/R60` |
| FR-007 | A completed drop and keyboard arrow moves SHALL keep their current single-write behaviour. | `modified: reading/R40`, `modified: reading/R60` |

### Key Entities

- **Grab** — a pointer drag in `reorder.js` (`drag`: row, pk, frozen midpoints,
  `order` at grab time) or in `songs_verse.js` (`drag`: row, frozen midpoints,
  `from`). The grab holds the pre-drag order; cancelling means putting it back.
- **Cancel** — the existing entries path (`cancelDrag()` in `reorder.js`); verses
  gain the same shape (`cancelDrag()` in `songs_verse.js`) plus compact undo.
- **Settled order** — the last order the server confirmed; a cancel never touches
  it, because nothing was written.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Escape and right-click each cancel a service-entry drag with no write | E2E in `tests/e2e/test_reorder.py`: drag, cancel, assert original sidebar + stage order and numbers, ghost count 0, and server order unchanged after reload |
| SC-002 | Escape and right-click each cancel a verse drag with no write | E2E in `tests/e2e/test_verse_reorder.py`: same assertions on the song page plus full lyric lines restored |
| SC-003 | An abandoned verse drag restores instead of writing | E2E: `pointercancel` mid-drag leaves the server order untouched |
| SC-004 | Drops and keyboard moves are unchanged | the existing `test_reorder.py`, `test_stage_keyboard.py` and `test_mobile_verses.py` suites stay green |

## UI/UX

No new visual design and no new numbers: the cancel ends in the same painted rows
the drag started from. The states below already exist and keep their measures, so
the preview is the live screens (`specs/308-drag-cancel-escape-right-button/preview/README.md`).

- **Layout / position**: unchanged — `#chList` contents rows; song-page `.v` rows.
- **Size / spacing**: unchanged — the verse compact collapse stays 44px one-line
  rows (R40); the entries ghost carries the row at its own size (spec 081).
- **Colour / typography**: unchanged.
- **States**: hover · focus · dragging (ghost 1:1 with the pointer, real row a
  tinted placeholder, numbers read `from→now` on verses) · cancelled (pre-drag
  rows, numbers and full verse lines, same frame — no new motion) · dropped.
- **Motion**: none added; the restore morphs rows back with the existing FLIP.
- **Responsive**: at ≤720px there is no Escape key or right button in the gesture;
  the phone hold-reorder (R90) is unchanged except that its abandoned drag now
  restores (FR-005).

## Assumptions

- **Pointer grabs only** — keyboard arrow moves are completed moves: entries settle
  250ms then write once, verses write per press, so there is no grab in hand to
  give back; Escape after an arrow move leaves it alone (FR-007). The request said
  "while grabbing", and the right button has no keyboard equivalent.
- **Right-click = a right-button press while the left button is still down** (the
  grabbed state). The context menu is suppressed only during the grab (FR-006).
- **The release that ends a cancelled grab does nothing** — no drop, no quicklink
  jump (entries), no verse editor (phone tap path). The operator already said
  "never mind" once; the gesture should not act on the way out.
- **Nothing is posted on cancel and nothing needs undoing server-side** — both
  engines write only on drop or settled keyboard move (spec 026, R40, R60).
- **Hymn verses cannot be grabbed** (no grip, R40), so there is nothing to cancel
  there; the owner-session lyric edit is untouched.

## Clarifications

### Session 2026-12-23

No `[NEEDS CLARIFICATION]` markers: the request names the trigger (Escape, right
mouse button), the scope (song verse, service entry) and the outcome (item back at
its original position). The five defaults above were recorded as assumptions for
gate 1; the owner accepted the spec with them on 2026-12-23.
