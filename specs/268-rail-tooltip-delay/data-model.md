# Data Model: Rail tooltip delay

**Spec**: `specs/268-rail-tooltip-delay/spec.md`

## Entities

No new entity. The slice adds no model, migration, request body, stored record or `localStorage` key.
Every object it writes already lives in `static/web/reading.js`.

| Existing object | Type | What the slice does with it | From |
| --- | --- | --- | --- |
| `HOVER_DELAY` | script constant (ms) | Changes from `600` to `150`; read by both tooltip binders. | FR-001, FR-002, SC-001, SC-002 |
| rail tooltip | DOM state (`data-tip-open`, `aria-describedby`, `::after`) | Opens 150 ms after non-touch pointer entry; all other transitions unchanged. | FR-001, FR-003, FR-004 |
| floating book-tip (`#ftip`) | DOM state (`show`, `aria-describedby`) | Opens 150 ms after non-touch pointer entry on a mini book tile; hidden outside mini mode. | FR-002, US2/AC2 |
| tooltip paint | CSS declarations in `components.css` | Unchanged — offset, padding, radius, font, colours and 130 ms fade. | FR-005 |

**Relationships**: `HOVER_DELAY` — *drives* → rail tooltip timer and floating book-tip timer; the two
binders share it, so the surfaces cannot drift. Neither tooltip reads server state.

**Validation**: the delay is one finite millisecond value; a tooltip is open only while its open-state
attribute or `show` class is set. No new validation rule is introduced.

**State transitions**: `closed → pending` on `pointerenter` (non-touch only) → `open` after 150 ms;
`pending → closed` on `pointerleave` or `blur` before the timer fires; `open → closed` on
`pointerleave`, `blur` or Escape. Keyboard `:focus-visible` moves straight to `open` (FR-004).

## Invariants

- Rail tooltip and floating book-tip use the same delay value (FR-001, FR-002).
- The tooltip's position, box, colour and fade do not change (FR-005).
- A touch pointer never raises a hover tooltip; a keyboard focus raises one immediately (FR-004).
- A pending timer is cancelled when the pointer or focus leaves before it fires (FR-003).
- The mini tip never opens while the books panel is expanded (US2/AC2).

## Not modelled

- The rail's mark identities and labels — owned by `reading/R29`.
- Theme palettes and the day/night control — owned by `reading/R75`.
- Hover feedback on media filters and other controls — no timing requirement in this slice.
- Server-side service, song or media records — no endpoint or field changes here.
