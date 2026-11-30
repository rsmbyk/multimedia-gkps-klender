# Contracts: Hide pending sidebar controls

**Spec**: `specs/262-pending-row-date-overlap/spec.md`

## Interfaces exposed by this slice

none — the slice changes a computed style on existing DOM nodes. It adds no HTTP endpoint, no
message shape, no query parameter, no storage schema and no cross-process event; every existing
interface stays byte-identical.

## Not exposed

The pending class and the controls it hides stay internal to the reading shell's own CSS and JS.
No contract is offered to other surfaces; OBS dock and projector are untouched.
