# Contracts: Rail tooltip delay

**Spec**: `specs/268-rail-tooltip-delay/spec.md`

## Interfaces exposed by this slice

none — the slice edits one client-side numeric constant and adds browser assertions. It exposes no
HTTP endpoint, CLI command, schema, event payload or stored format; the tooltip's `data-tip-open` and
`#ftip.show` states are existing DOM states, not an interface a caller can depend on.

## Not exposed

The hover delay is not configurable and is not written to storage or sent to the server. The tooltip
markup, CSS declarations and server-rendered reading context are deliberately kept as they are.
