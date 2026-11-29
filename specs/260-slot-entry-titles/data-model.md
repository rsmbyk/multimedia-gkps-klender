# Data model: Generated entries carry the slot's title

No schema change and no migration. This note records the existing fields whose authority moves and
the render-only context added by the slice.

## Persisted fields (unchanged)

| Model / field | Role in this slice |
| --- | --- |
| `ServiceEntry.kind` | 5 FILL_IN / 6 CHOICE identify a slot on a template; 0 TEXT / 4 MEDIA are the resolved kinds whose title the slice overrides |
| `ServiceEntry.fill_kind` | The kind a slot resolves to; the generation guard reads this for fill-ins and the chosen option's `kind` for choices |
| `ServiceEntry.title` | Already `max_length=64`, nullable. On a slot it is the authoritative title; on the generated entry it now comes from the slot for text/media |
| `ServiceEntry.parent` | Identifies a choice's option. Its presence keeps the option's own title editable |
| `TataIbadah.kind` / `.date` | A template has no date; generation creates a dated service. Unchanged |

## Derived, not persisted

| Name | Where | Meaning |
| --- | --- | --- |
| `slot` query parameter | `GET /editor/entry/new/` | Primary key of the fill-in whose **Set** form is open. Rejected unless the row is a FILL_IN on the same Tata Ibadah |
| `entry` query/POST parameter | `POST /editor/entry/validate/` | Same slot, named by the validate action; used to keep the lock on a 400 re-render |
| `slot_title` | render context for `_entry_form.html` | The title copied from the slot into the Title input |
| `slot_title_locked` | render context for `_entry_form.html` | Whether the Title input is rendered `readonly`; false for every other modal path |

## Invariants

1. Validation writes nothing to the template; only **Create** creates the dated service.
2. A fill-in's generated entry title equals `slot.title` for TEXT and MEDIA, regardless of the
   settled form's `title`.
3. A choice's generated entry title equals the choice's `title` for TEXT and MEDIA, while the
   chosen option still supplies the content and media identity.
4. Song and passage entries keep their source title (assumption 8).
5. The option rows on the template keep their own titles; only the generated service row is renamed.
6. A slot with an empty title yields an empty generated title — no fallback is invented.
