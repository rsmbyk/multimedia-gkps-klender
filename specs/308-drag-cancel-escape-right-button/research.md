# Research: Escape or right-click cancels a reorder drag

**Spec**: `specs/308-drag-cancel-escape-right-button/spec.md`
**Unknowns remaining**: 0

## D001 — Listen for Escape and the right button explicitly, only while grabbed

- **Decision**: each engine gains capture-phase listeners that act only while its
  own `drag` is live: `keydown` Escape, `pointerdown` with `button === 2`, and
  `contextmenu`. Each consumed event is `preventDefault`ed and stopped, so the
  key never reaches the sidebar-close rules (R14/R20), a dialog, or the browser
  menu. With no grab in hand the listeners do nothing (FR-006).
- **Rationale**: the entries engine already restores on `pointercancel`/`blur`,
  and spec 241's US3 rode on that — but Escape is a key event, not a pointer
  event, and spec 241 verified the path by inspection (its T012) rather than by
  pressing the key. The owner reports Escape does not cancel; an explicit listener
  is the behaviour, not a hope about the browser. Capture phase is also how both
  engines already take their pointer events (reorder.js lines 464–495), because
  bubble-phase document listeners measurably missed parts of a gesture.
- **Alternatives considered**: relying on `pointercancel` firing for Escape —
  rejected: that is today's unverified assumption for entries and simply absent
  for verses. Handling Escape in the shell's global keydown (`reading.js`) —
  rejected: the grab state lives in each engine, and a shell handler would have
  to reach into both.
- **Provenance**: research (code inspection of `reorder.js`, `songs_verse.js`,
  spec 241's tasks T012).

## D002 — Entries cancel reuses `cancelDrag()`; verses gain the same shape

- **Decision**: in `reorder.js`, cancel calls the existing `cancelDrag()`, which
  already puts `drag.order` (captured at grab) back through `place()` +
  `renumber()` + `morph()` + `applyPaneOrder()` and clears the ghost. One
  addition: when the drag had moved, set the existing `swallow` flag so the click
  that follows the eventual left-button release cannot follow the row's
  quicklink. In `songs_verse.js`, add a `cancelDrag()` of the same shape: capture
  the ordered verse elements at grab (`drag.order`), restore them into their
  existing slots (the `place()` slot-mapping `reorder.js` proves, over `.v`
  elements), `setCompact(false)` to undo the 44px collapse and bring the add row
  back, repaint numbers, clear `is-arranging`/`userSelect`, and remove the
  `touchmove` guard. Nothing posts in either engine.
- **Rationale**: both engines write only on drop, so a cancel is purely local:
  put the nodes back and stop. Reusing the entries path keeps one restore
  behaviour to reason about; the slot-mapping (move only rows whose slot changed)
  is already the proven way to re-place a captured row without detaching it
  mid-gesture.
- **Alternatives considered**: reloading the page region from the server —
  rejected: it would flicker, lose scroll/focus, and still need the ghost and
  compact state cleaned up. Restoring by re-inserting verses before the add row —
  rejected: verses sit among other `#readBody` children; the slot map puts each
  back exactly where it was.
- **Provenance**: research.

## D003 — An abandoned verse drag restores; it no longer writes

- **Decision**: `songs_verse.js`'s `pointercancel` handler calls the new
  `cancelDrag()` instead of `endDrag(null)`. A `pointercancel` after the drag has
  moved therefore restores the pre-drag order and posts nothing (FR-005).
- **Rationale**: today `pointercancel` runs the drop path, so a browser-abandoned
  verse drag (scroll takeover, incoming call on touch) writes whatever partial
  order the row had reached — the operator never chose that order. Entries have
  restored on `pointercancel` all along (`cancelDrag`); making verses match
  removes a silent-write surprise and is the same "abandoned restores" rule R60
  already states for entries.
- **Alternatives considered**: keeping write-on-cancel for verses because phone
  holds depend on it — rejected: the phone hold test suite (spec 296) cancels
  holds *before* the drag arms via movement/`pointercancel` while `holdTimer` is
  live; once armed, the drag already suppresses scroll takeover
  (`stopScrollTakeover`), so a genuine `pointercancel` mid-drag is an
  interruption, not a completed reorder.
- **Provenance**: research; accepted at gate 1 as part of the spec.

## D004 — A right-button release is never a drop

- **Decision**: cancelling on the right-button *press* (`pointerdown`,
  `button === 2`) nulls `drag`, so every later release — either button — is a
  no-op in `endDrag`. As a belt to that brace, a `pointerup` with `button === 2`
  while a drag is live cancels instead of ending the drag, and `contextmenu`
  while grabbed is consumed even on browsers that fire the menu before the
  press reaches us.
- **Rationale**: today the `pointerup` listeners call the drop path for any
  button, so letting go of the right button mid-drag would write the dragged
  order — the opposite of what the press meant. The press is the operator's
  "never mind"; the release afterwards is just fingers leaving the mouse.
- **Alternatives considered**: cancelling on the right-button *release* only —
  rejected: the context menu opens on press on several platforms, and Esc's
  analogue is a press, not a release.
- **Provenance**: research.

## D005 — Keyboard arrow moves are out of the cancel's scope

- **Decision**: Escape and the right button act only on a pointer grab. Arrow-key
  moves keep settling/writing exactly as today (entries 250ms settle, verses per
  press).
- **Rationale**: the request says "while I am grabbing"; an arrow press is a
  completed move the moment it lands (verses write immediately — there is no
  un-writes without a second write back, which the cancel must never do).
- **Alternatives considered**: also reverting a still-unsettled entries keyboard
  move on Escape — rejected for this slice: it needs its own settled-order
  bookkeeping and the request does not ask for it.
- **Provenance**: owner decision — recorded as a gate-1 assumption and accepted
  with the spec.

## Open

None. The remaining unknowns are implementation details the tests pin down
(exact restore of the compact state, click swallowing), not design questions.
