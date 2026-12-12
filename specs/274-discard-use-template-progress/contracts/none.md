# Contracts: none

**Spec**: `specs/274-discard-use-template-progress/spec.md`

This slice exposes no external interface: no URL, request/response shape, API, schema or
cross-module contract changes. The only surfaces are the leave card's markup in
`_generate_modal.html` and one click branch in `static/web/generate.js` that removes a
browser-local record through the existing `clearSaved()` seam (spec 255).

Stated explicitly per SDD-12 — `contracts/` is never silently absent.
