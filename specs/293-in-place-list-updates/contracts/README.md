# Contracts — spec 293

`none` — the slice adds no external HTTP API, message channel, event or
persistence interface. It reuses the existing same-origin page fetch and
the existing internal `editor:saved` DOM event; the `quiet` flag is an
argument to the in-document `navigate()` function, documented in
`research.md` D1, and never crosses a document boundary.
