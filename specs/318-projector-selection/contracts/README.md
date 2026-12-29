# Contracts: the projector page and the reading page select only the texts the owner named

**Spec**: `specs/318-projector-selection/spec.md`

none — no HTTP endpoint, script interface, model, event or template contract
changes. The slice adds `user-select` declarations to two stylesheets
(`static/styles/design/projector.css`, `static/styles/design/components.css`);
the DOM classes, ARIA and navigation contracts the E2E tests measure through
are pre-existing.
