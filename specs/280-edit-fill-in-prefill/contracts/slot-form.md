# Contract: the settled slot form request

**Spec**: `specs/280-edit-fill-in-prefill/spec.md` · **Route**: `web-entry-new` (existing)

## Request

`POST /editor/entry/new/?kind=<name>&tatib=<pk>&slot=<fill-in pk>` with CSRF (header or field),
body `application/x-www-form-urlencoded`:

| Parameter | Shape | Meaning |
| --- | --- | --- |
| `kind`, `tatib`, `slot` | query (existing) | the kind's form for this template's fill-in |
| `initial__<field>` | repeated, one per settled value | the slot's settled form data, field names as posted at Set (`kind` numeric, `verses` repeated, `media`/`media_filename`, `text`, `default_screen_mode`, scripture numbers) |

`csrfmiddlewaretoken` and `expected_parent_version` are not sent as initial data; the fragment
renders its own fresh tokens/versions from the template.

## Response

`200` — the kind's `_entry_form.html` fragment, bound to the initial data, heading
`Edit <kind>`, posting (after `entries.js` rewrites the action) to the validate endpoint as a
slot form always does. When `slot` does not name a fill-in on `tatib`, or no initial data is
present, the response is the blank New fragment exactly as today — the initial data is ignored,
never an error. A value that no longer resolves renders the ordinary bound-field error (the
400-re-render rendering), not a 500.

## Invariants

- Read-only: this request writes nothing (the fragment's later validate POST still writes nothing).
- The Generate Create payload is unchanged (spec 167): this contract ends at the fragment.
