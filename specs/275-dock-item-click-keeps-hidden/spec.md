# Feature Specification: Dock item click keeps hidden words

**Slice**: `specs/275-dock-item-click-keeps-hidden`
**Branch**: `fix/275-dock-item-click-keeps-hidden`
**Created**: 2026-12-11
**Status**: Accepted at gate 1, 2026-12-11
**Input**: "can you make when an item inside an entry in dock is clicked, the display state should stays" — clarified by the owner: "i mean the display state which reflected by the eye icon button. whether the texts is being shown or not"
**Capability**: `dock` — modifies `dock/R14` (the item-inside-the-block jump) and `dock/R15` (the item click as a following trigger); `display-state` — modifies `display-state/R2` (what a service-screen move writes).

## User Scenarios & Testing

### US1 — Jumping to a screen while the words are hidden keeps them hidden (P1)

**Why this priority**: this is the reported defect. The operator hides the words (the eye button
in the runner head, pressed), then clicks a screen row inside an entry to move the place. Today
that click writes the display state with the words shown, so the clicked screen flashes onto the
projector and the caption overlay — in front of the congregation — until the eye is pressed again.

**Independent Test**: put a service on air, hide its words from the dock, expand another entry and
click one of its screen rows; then read the display state, the eye button and a projector page in
the same browser.

**Acceptance scenarios**

1. **Given** a service is on air with its words shown **When** the operator clicks a screen row
   inside an open entry block **Then** exactly that screen goes on air with the words shown, as
   today.
2. **Given** a service is on air with its words hidden (the eye pressed) **When** the operator
   clicks a screen row inside an open entry block **Then** exactly that screen becomes the live
   screen, the words stay hidden on every surface, and the eye stays pressed.
3. **Given** the words are hidden **When** the sticky Next band is clicked **Then** the live
   pointer moves to the next entry's first screen as today, and the words stay hidden.
4. **Given** the words are hidden for the service on air **When** the operator clicks an item
   inside an entry of a different service the dock is browsing **Then** that service and screen
   become the live place and the words stay hidden.

### US2 — Starting a display from idle still shows the words (P2)

**Why this priority**: an item click with nothing on air is the act of displaying a service, not
a move within one; there is no shown/hidden choice to preserve yet.

**Independent Test**: with no display state, open a service in the dock, expand an entry and click
a screen row.

**Acceptance scenarios**

1. **Given** nothing is on air **When** an item inside an entry is clicked **Then** that service
   and screen go on air with the words shown, as today.
2. **Given** the words are shown **When** the eye button is pressed **Then** the words hide, as
   today — the eye remains the one control that changes shown/hidden from the dock.

### Edge Cases

- **When** a go to is on air **Then** the service's rows are not drawn and no item click can
  reach this path (dock R3); the go to's own rows keep their behaviour.
- **When** the transport Previous/Next buttons, the arrow keys, Home/End or a bait chip move the
  screen **Then** they keep today's behaviour (the move shows the words); only an item click
  preserves the flag.
- **When** the preserved move is broadcast to a second dock tab or received by the projector
  **Then** those surfaces take the flag from the message's own `on` value instead of assuming the
  words are shown, so nothing flashes there either.
- **When** reduced motion is set **Then** the centring stays instant, as today; nothing about the
  motion changes.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Clicking a screen row inside an open entry block SHALL move the live screen to that row exactly as today (jump, live marking, centring and following per R14/R15), and SHALL NOT change the display state's shown/hidden flag when a service is on air. | `dock/R14` (modified), `dock/R15` (modified) |
| FR-002 | Clicking the sticky Next band SHALL keep the same flag: it remains an item click (R15) for projection, centring and following, and for the shown/hidden flag. | `dock/R15` (modified) |
| FR-003 | When no service is on air, an item click SHALL start the display with the words shown, as today; the eye button SHALL remain able to hide and show the words from the dock. | `dock/R14` (modified), `display-state/R2` (modified) |
| FR-004 | A service-screen move made by an item click SHALL write the state's `on` value unchanged in the same single write that moves the screen (no second write, no flash), and its broadcast SHALL carry that `on` value so receiving surfaces (a second dock tab, the projector) honour it; a broadcast without an `on` value SHALL read as shown, as today. | `display-state/R2` (modified) |
| FR-005 | Transport buttons, arrow/Home/End keys, bait chips, the eye button, `show` from the reading page's project control, and every go-to verb SHALL keep their current shown/hidden behaviour. | `display-state/R2` (modified) |

### Key Entities

- **Shown/hidden flag (`on`)** — the display state's words-up boolean; painted by the projector
  and overlay, reflected by the dock's eye button (`aria-pressed` = words hidden, title
  "Hide words" / "Display this service").
- **Item click** — a click on a screen row inside an entry block, or on the sticky Next band
  (dock R15's own definition); the only projection path from the list (dock R14).
- **Item-click move** — the single display-state write an item click makes: service and screen
  move, the go to ends as any service-screen move does (display-state R2), and `on` is carried
  through unchanged when a service was on air.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | With words hidden, an item click moves the live screen and `on` remains false in the stored state, the eye stays pressed, and no surface paints the words. | Playwright: state read + eye `aria-pressed` + projector `data-showing` after the click. |
| SC-002 | With words shown and from idle, an item click behaves exactly as today (`on` true). | Same probe, both starting points. |
| SC-003 | The existing dock suites that click items (jump, following, Next band, go to) pass without editing their assertions. | Targeted E2E files named in the plan, run unchanged. |

## UI/UX

- **Layout / position**: unchanged — no markup, size or position change; the eye button, entries
  and screen rows keep their boxes.
- **Size / spacing**: unchanged.
- **Colour / typography**: unchanged.
- **States**: hover · focus · active · disabled · empty · error · loading — all as today; the one
  state change is that the eye's pressed (words-hidden) face now survives an item click instead
  of flipping to unpressed.
- **Motion**: unchanged — the item click's centring glide and crossing morph stay 200 ms on the
  shared sine ease, the block toggle stays 230 ms ease-in-out, and reduced motion stays instant.
- **Responsive**: unchanged across the dock's panel widths.

## Assumptions

- Scope is item clicks only — a screen row inside an entry and the sticky Next band, which R15
  already classifies as an item click — owner answer to the scope question. Transport buttons,
  keys and bait chips are out of scope and unchanged.
- When nothing is on air there is no shown/hidden choice to preserve, so an item click still
  starts the display shown — owner answer to the scope question.
- A browsed different service clicked while words are hidden switches the live place hidden:
  the flag belongs to the display, not to the service, so it carries across the switch. (Recorded
  here for Gate 1 rather than asked separately.)
- No new control, setting or copy: the eye remains the only shown/hidden control in the dock.
- The projector's own keyboard moves keep showing the words (its local `showing` act); only the
  dock's item click changes.

## Clarifications

### Session 2026-12-11

- Q: What does "the display state should stay" mean? → A: The state the eye icon reflects —
  whether the texts are shown or not (`on`).
- Q: Which clicks keep the flag? → A: Item clicks only (screen row + Next band), and from idle
  an item click still shows the words.
- Zero open clarification markers remain.
