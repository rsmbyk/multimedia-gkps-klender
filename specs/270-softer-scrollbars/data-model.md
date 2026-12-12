# Data Model: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md`

## Entities

No new persistent entity. The slice adds no model, migration, request body, stored record or
storage key. The objects it writes are stylesheet declarations, design tokens and one transient
DOM class.

| Existing object | Type | What the slice does with it | From |
| --- | --- | --- | --- |
| `--scroll-thumb` / `--scroll-thumb-hover` | design tokens (hex, per theme) | Resting hexes change to `#C9C3B2` / `#3A372F`; hover hexes unchanged. | FR-002, SC-003 |
| `--scroll-dim` | registered custom property (`<percentage>`, initial 100%, inherits) | Transitioned on scrollers over `var(--ease)`; thumb `color-mix()` reads it. | FR-003, SC-003 |
| shared scrollbar | CSS pseudo-element drawing (4px lane + thumb) | Universal rule + the two standalone sheets; find panel joins it. | FR-001, FR-009, SC-001 |
| padded scroller | scroll container with ≥4px borrowable right padding | Stable gutter reserves the 4px lane inside its padding (per-pane rules). | FR-004, SC-002 |
| edge-to-edge scroller | scroll container without borrowable padding | Keeps lane-only-when-overflowing at 4px. | FR-005 |
| `is-scrolling` class | transient DOM state (scrollbars.js) | Set on the scrolled pane/root for ~1s after its last scroll event; carries `--scroll-dim: 0%`. | FR-003, SC-003 |
| hidden-bar surfaces | existing display-none pseudo rules | Unchanged; mini panel additionally pins `scrollbar-gutter: auto`. | FR-007 |

**Relationships**: the shared scrollbar *reads* the two tones and `--scroll-dim`; a padded
scroller *reserves* the lane from its padding; `is-scrolling` *drives* `--scroll-dim` to 0%
while present. No object reads server state.

**Validation**: tones are hex values checked by the contrast-band pins; `--scroll-dim` is a
percentage between 100% (rest) and 0% (active) by construction. No new validation rule is
introduced.

**State transitions**: thumb `rest → active` over 200ms on scroll (or instantly on thumb hover)
→ `active` held while scrolling/hovering and for ~1s after the last scroll → `active → rest`
over 200ms on release. Reduced motion collapses both transitions to 0ms. A nested scroller
inherits its ancestor's `--scroll-dim` while the ancestor is active.

## Invariants

- Every surface the shared drawing covers paints a flat 4px thumb, buttonless, transparent track (FR-001).
- A padded pane's content boxes are identical whether or not it overflows (FR-004).
- The resting thumb is dimmer than spec 087's in both themes; the active tone is today's hover tone (FR-002).
- Hovering a pane away from its thumb never brightens the thumb (FR-002).
- Deliberately hidden bars stay hidden and reserve no lane (FR-007).
- Scrolling mechanics (drag, wheel, keyboard, touch, programmatic) are the browser's own (FR-008).

## Not modelled

- The picker-menu and Transfers edge seatings beyond their lane thickness — owned by
  `reading/R59` and the media-library Transfers rule (modified only for thickness).
- Which panes exist or how their content is fetched — the delegated listener serves any
  scroller, present or swapped in.
- Legacy Fomantic surfaces that load no design tokens — they keep their current drawing
  (spec 087 scope).
