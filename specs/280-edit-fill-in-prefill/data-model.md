# Data Model: Editing a settled fill-in reopens its form filled

**Spec**: `specs/280-edit-fill-in-prefill/spec.md`

No database entity changes. The slice adds render-time/request shapes only.

## Entities

### Settled slot data (client-held, pre-existing)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `key` | slot pk (string) | a fill-in on the dialog's template | FR-002 |
| `data.<field>` | list of strings | every POST field of the validated form, repeated keys kept (a song's verses) | FR-002 |

**Relationships**: held by the Generate dialog per template; persisted in the seven-day draft
record (spec 255) keyed by template.
**Validation**: produced only by a successful validate; re-validated again at Create (spec 167).
**State transitions**: absent → settled (validate echo) → revised (a later validate echo) →
cleared (Create or Discard).

### Slot form initial data (request shape)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `initial__<field>` | repeated string | field names of the kind's form; `kind` is the model's numeric value | FR-001 |
| `slot` | query parameter | must name a fill-in on the form's `tatib`, else initial data is ignored | FR-004 |

**Relationships**: one request → one bound form fragment; consumed by the editor dialog only.
**Validation**: the server binds, never trusts: an unresolvable reference renders as the
ordinary field error a bound form shows.
**State transitions**: none — the request is read-only.

### Settled media selection (picker state)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `sha256` | string | the settled `media` hidden value | FR-005 |
| `name` | string | the settled `media_filename` hidden value | FR-005 |
| `initial` | boolean (JS) | true only for the seeded selection on a slot form | FR-005 |

**Relationships**: seeds the media picker's library selection on slot forms; replaced by the
companion's real file record when it answers with the same hash.
**Validation**: unchanged re-save posts the hidden fields as they stand; any other selection
goes through the existing upload/register path.

## Invariants

- Settled data prefills only its own fill-in on its own template (FR-004, D004).
- Repeated keys survive both hops — validate echo → dialog/draft → bound form — so a song's
  verses re-render ticked (FR-002, spec 167's contract).
- Opening, cancelling or saving a slot form writes nothing to the template (FR-003, spec 167).
- An ordinary Add/Edit form is never bound from initial data: no `slot`, no fill-in, no bind.

## Not modelled

- **Server-side settled resolutions** — deliberately not stored (D005); the draft is the record.
- **Choice selections** — the chooser's chosen option is template data, already marked (spec 167).
- **Text screen breaks** — a text slot's form carries words and screen mode only, as at Set;
  breaks are derived at generation exactly as today.
