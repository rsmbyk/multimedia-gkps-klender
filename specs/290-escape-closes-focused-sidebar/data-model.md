# Data Model: Escape closes the focused sidebar

**Spec**: `specs/290-escape-closes-focused-sidebar/spec.md`

No entity, field, schema or API changes. The behaviour is a function of the shell's existing DOM
state and the document's focus.

| Surface | Values | Meaning |
| --- | --- | --- |
| `document.documentElement[data-nav]` | `open` / `mini` / `closed` | the first list (`#panel`) is open, minimised, or closed |
| `document.documentElement[data-ch]` | `open` / `closed` | the contents list (`#chapters`) is open or closed |
| `document.documentElement[data-rail]` | `open` / `closed` | the phone menu drawer is open or closed (below 1272px only) |
| `document.activeElement` | any focused element, or `body` | the focus authority; a sidebar holds focus when the active element is inside it |

## Invariants

- Above 1272px, one Escape closes at most one of `#panel` / `#chapters`, and only the one that
  holds focus (or neither).
- Closing the first list never closes the contents list; closing the contents list never closes
  the first list.
- After a close above 1272px, focus is the section's rail tile
  (`.rail [data-panel="<activeSection>"]`), the same target the close chevrons use.
- Below 1272px, one Escape closes the whole stack (`nav`, `ch`, `rail` closed) as R14 says.
- An open `<dialog>` prevents any sidebar change on Escape.

## Not modelled

- No new field, no persistence, no server state. The filter input values are ordinary DOM state,
  unchanged.