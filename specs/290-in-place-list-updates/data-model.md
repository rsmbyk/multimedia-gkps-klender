# Data model — spec 290

`none` — no model, field, endpoint or persistence change. The slice is
client-side presentation only:

- **Row identity** already exists (`data-i`, `data-name`, `data-entry-pk`,
  `data-sha`); the change reads it, never writes it.
- **Change kind** (`entered` / `edited` / `left` / `moved`) is a transient
  diff computed inside one refresh in the browser. Nothing is stored,
  sent, or read back.
- The navigation option added internally (`quiet` on `navigate()`) is a
  same-document function argument, not an interface: see
  `contracts/README.md`.
