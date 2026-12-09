# Feature Specification: Rail tooltip delay

**Slice**: `specs/268-rail-tooltip-delay`
**Branch**: `fix/268-rail-tooltip-delay`
**Created**: 2026-12-06
**Status**: Accepted at gate 1, 2026-12-06
**Input**: "can you reduce main rail popover time to display"
**Capability**: `reading` — this slice creates `reading/R76` (rail tooltip timing); Fold assigns the next free number after R75.

## User Scenarios & Testing

### US1 — The main rail's hover label arrives promptly (P1)

**Why this priority**: this is the surface the request names; 600 ms reads as a wait when the pointer crosses the rail.
**Independent Test**: hover a main rail button and read `data-tip-open` at 150 ms and at 75 ms after pointer entry.

**Acceptance scenarios**

1. **Given** a reading page with a `.rail__btn[data-tip]` and a non-touch pointer **When** the pointer enters that button and 150 ms pass **Then** the button carries `data-tip-open="true"` and its `::after` shows the label.
2. **Given** the same hover **When** only 75 ms have passed **Then** the button does not yet carry `data-tip-open="true"`.

### US2 — The mini book-tile label uses the same timing (P2)

**Why this priority**: the same constant drives both tips; leaving the mini tip at 600 ms would split one behaviour into two numbers.
**Independent Test**: collapse the first sidebar to mini, hover a `.book` tile and read the floating tip's `show` class at 150 ms.

**Acceptance scenarios**

1. **Given** the books panel is in mini mode **When** a non-touch pointer enters a book tile and 150 ms pass **Then** the floating `#ftip` carries `show` and names that book.
2. **Given** the books panel is expanded **When** a book tile is hovered **Then** no floating tip appears, as before.

### Edge Cases

- **When** the pointer is a `touch` pointer **Then** no hover tooltip is raised on either surface.
- **When** focus arrives by keyboard (`:focus-visible`) **Then** the label opens immediately, with no delay.
- **When** the pointer leaves, or focus blurs, before 150 ms **Then** any pending timer is cleared and no label appears.
- **When** Escape is pressed while a rail label is open **Then** that label closes, as before.
- **When** `prefers-reduced-motion` is set **Then** the 130 ms fade stays as it is today and only the hover delay changes.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A non-touch pointer entering a main rail button SHALL open that button's tooltip after 150 ms, never after 600 ms. | `reading/R76` (new) |
| FR-002 | A non-touch pointer entering a mini book tile SHALL open the floating tooltip after the same 150 ms. | `reading/R76` (new) |
| FR-003 | Pointer leave, blur and Escape SHALL keep their current behaviour: a pending tooltip is cancelled, an open one is closed. | `reading/R76` (new) |
| FR-004 | Keyboard focus SHALL keep opening a tooltip immediately, and touch pointers SHALL keep raising no hover tooltip. | `reading/R76` (new) |
| FR-005 | The tooltip's position, size, colour and 130 ms fade SHALL NOT change; the delay is the only timing that moves. | `reading/R76` (new) |

### Key Entities

- **Hover delay** — one millisecond value shared by the rail tooltip and the floating mini book-tip; 150 ms after this slice, 600 ms before it.
- **Tooltip** — a label bound to a rail button (`data-tip-open`, `::after`) or to a mini book tile (`#ftip`, `show`), with pending, open and closed states.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Every main rail tooltip is open 150 ms after pointer entry and closed at 75 ms. | Browser assertion on `data-tip-open` at the two timestamps. |
| SC-002 | The mini book-tip is open 150 ms after pointer entry in mini mode. | Browser assertion on `#ftip.show`. |
| SC-003 | The existing 650 ms E2E tooltip assertion still passes without editing its wait. | `tests/e2e/test_reading.py` tooltip scenario, run unchanged. |

## UI/UX

- **Layout / position**: unchanged — tooltip at `left: calc(100% + var(--tip-x))` from the button, `--tip-x = (80px − 44px) / 2 + 10px = 28px`; the rail-foot tooltip flips to the button's left at ≤720 px.
- **Size / spacing**: unchanged — `padding: 7px 11px`, `border-radius: 7px`, `font: 500 13px/1.25`; hit target 44 × 44 px (40 × 40 px at ≤560 px).
- **Colour / typography**: unchanged — light `--tip-bg: #1F1F1D` on `--tip-ink: #FFFFFF`; dark tokens unchanged.
- **States**: hover → open at 150 ms · `:focus-visible` → open immediately · touch → no tooltip · pointerleave/blur → cleared · Escape → closed · reduced motion → same 150 ms delay.
- **Motion**: unchanged — `opacity 130ms ease`, `transform 130ms ease`.
- **Responsive**: unchanged across 320–1440 px; the 720 px rail-foot flip and 560 px hit-target shrink stay as they are.

## Assumptions

- Both tooltips move to 150 ms because they share one `HOVER_DELAY` constant — owner answer to the scope question.
- 150 ms is the chosen value — owner answer to the delay question.
- Keyboard focus, touch, dismissal and the fade are out of scope and keep their current behaviour — the request names only the time to display.
- No new setting or configuration is added; the constant is edited in place — smallest surface that delivers the behaviour.
- The existing E2E wait of 650 ms is left untouched; a shorter delay still satisfies it — no test change is needed.

## Clarifications

### Session 2026-12-06

- Q: Which surface should the shorter delay affect? → A: Rail + mini book tiles (one shared constant).
- Q: New hover delay? → A: 150 ms.
- Q: How should I land the change? → A: Full spec slice (card, spec pack, own worktree and branch).
- Q: Preview? → A: The owner asked to see the preview; it is presented at gate 1.
- Zero open clarification markers remain.
