# Contracts: Centre the custom error card on the page

**Spec**: `specs/301-error-page-centering/spec.md`

none — no external interface is added or changed. Error responses keep their
statuses, their `{"detail": …}` JSON shape for machine requests, their DEBUG-on
technical pages and their noindex standalone card (routing/R4); the only
rendering change is FR-004's conditional home link at path `/`, which is the
spec's own requirement rather than a new contract.
