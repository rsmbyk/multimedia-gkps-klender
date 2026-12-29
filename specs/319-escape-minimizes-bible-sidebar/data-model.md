# Data Model: Escape minimizes the Bible book sidebar

**Spec**: `specs/319-escape-minimizes-bible-sidebar/spec.md`

No entity, field, schema or API changes. The behaviour is a function of the shell's existing
DOM state and the document's focus.

| Surface | Values | Meaning |
| --- | --- | --- |
| `document.documentElement[data-nav]` | `open` \| `mini` \| `closed` | the first list (`#panel`) is open, minimised, or closed. Alkitab has all three; Kidung/Tata Ibadah only `open`/`closed`. |
| `document.documentElement[data-ch]` | `open` \| `closed` | the contents list (`#chapters`) is open or closed |
| `document.documentElement[data-section]` | `alkitab` \| `kidung` \| `tatib` | the section whose first list is focused |
| `document.documentElement[data-narrow]` | absent \| `true` | the ≤1272px drawer stack; the preview's stand-in for `mqOverlay` |
| `document.activeElement` | any focused element, or `body` | the focus authority; a sidebar holds focus when the active element is inside it |
| `#bookFilter` value | string | filter text; the filter's keydown clears and stops for non-empty text, and delegates the empty case to the document handler |
| `dialog[open]` | present/absent | an open dialog owns Escape; the document handler returns before any sidebar change |

## Invariants

- Above 1272px, one Escape minimizes/closes at most one first list — the one that holds
  focus. The contents list is untouched by the first-list branch; the other sidebar stays
  open.
- Alkitab `open` + Escape → `mini`; Alkitab `mini` + Escape → `closed`; Kidung/Tata Ibadah
  `open` + Escape → `closed`.
- After a minimize/close/contents close, focus is the current section's rail tile
  (`.rail [data-panel="<activeSection>"]`), the same target the chevrons use.
- Below 1272px, one Escape closes the whole stack (`nav`, `ch`, `rail` closed) as R14 says.
- An open `<dialog>` prevents any sidebar change on Escape.

## Not modelled

- No new field, no persistence, no server state. The filter input values are ordinary DOM
  state, unchanged. The preview's `data-narrow` stands in for the real media query; the
  real page never carries that attribute.