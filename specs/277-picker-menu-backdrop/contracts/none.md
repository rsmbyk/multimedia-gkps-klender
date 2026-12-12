# Contracts: none

**Spec**: `specs/277-picker-menu-backdrop/spec.md`

This slice exposes no external interface: no URL, request/response shape, API, schema or
cross-module contract changes. The only change is CSS on the existing `.editor__picker-menu`
pseudo-element and its reduced-motion override. The existing picker contract — popover in the top
layer, viewport-capped positioning, in-menu filter, keyboard commit, Escape/outside-click
dismissal — is unchanged and is not restated here.

Stated explicitly per SDD-12 — `contracts/` is never silently absent.