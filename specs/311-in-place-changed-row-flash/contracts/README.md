# Contracts: Only changed rows flash after an in-place update

**Spec**: `specs/311-in-place-changed-row-flash/spec.md`

`none` — the slice adds no external HTTP API, message channel, event,
template contract or persistence interface. It changes the internal
same-document comparison in `static/web/reading.js` and adds two internal CSS
selectors in `static/styles/design/components.css` for rows carrying both the
enter class and a surface flash class. Both remain inside the reading shell and
never cross a document boundary.
