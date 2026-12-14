# Data model — spec 295

`none` — no model, field, endpoint or persistence change. The slice is client-side
placeholder resolution plus one transient template skeleton:

- **Destination kind** (`chapter`, `song`, `service`, `results`, `media-library`) is derived
  in the browser from the request/`#read`/result row; nothing is stored or sent.
- **Seed** (`name`, `no`, `eyebrow`, `query`) is transient data read from the sidebar, the
  result row or the current `#read`; it is not persisted.
- **Skeleton rows** in `media_library.html` are static markup with `data-skeleton="true"` and
  no `data-sha`; `render()` removes them before reconciliation. They are not data and never
  reach the library's state.
- The navigation option added internally (`kind`/seed resolution in `navigate()`) is a
  same-document function argument, not an interface: see `contracts/README.md`.