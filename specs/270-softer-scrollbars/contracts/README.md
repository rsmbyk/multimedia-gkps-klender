# Contracts: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md`

## Interfaces exposed by this slice

none — the slice changes stylesheet declarations, design tokens and one client-side class
toggle. It exposes no HTTP endpoint, CLI command, schema, event payload or stored format; the
`is-scrolling` class and `--scroll-dim` property are internal styling states, not an interface
a caller can depend on.

## Not exposed

No setting is added: thickness, tones and morph duration are fixed design values in the
stylesheets, not written to storage, sent to the server or read from configuration. Server-
rendered markup, routes and APIs are deliberately kept as they are (three `<script>` tags are
added to existing templates so the module loads).
