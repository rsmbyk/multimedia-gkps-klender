# Contracts: none

Spec 292 changes no external interface: no endpoint, payload, API shape, model
field or migration. The existing entry save and preview endpoints keep their
shapes; the note preview endpoint remains available to non-UI callers (D006), and
no UI path reaches it for a note after this slice.

The user-visible surface is the note form field and the note modal/stage action
row; their internals are specified in `../data-model.md` and `../spec.md`. The
only contract-adjacent changes are the form's `max_length=64` (server validation
and the template's mirrored `maxlength`) and the note branch's `preview: None`
(no clamp, no Preview for notes).