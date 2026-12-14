# Data Model: Note entry text limit, note modal preview removal, untruncated reading stage

**Spec**: `specs/292-note-entry-limit-preview/spec.md`

## Entities

### ServiceEntry.text (note)

Existing model (`multimedia/tatib/models.py`); this slice adds form validation only.
No migration, no new field, no column constraint.

| Surface | Type / value | Constraint | From |
| --- | --- | --- | --- |
| `TataIbadahItem.text` | `TextField(blank=True)` | unchanged; unbounded column; old values any length | FR-003, FR-005 |
| `NoteEntryForm.text` | `forms.CharField(max_length=64, widget=forms.TextInput)` | accepts 64, refuses 65 with the field's "at most 64 characters" error; strips and refuses blank/whitespace | FR-001 |
| Note template input | `maxlength="{{ form.text.field.max_length }}"` | browser cap mirrors the server cap; no client-only drift | FR-001 |
| Reading-stage note item | body = full stored text | no `_clamped_paragraphs` clamp, no trailing `…`, no preview; Edit/Delete actions remain | FR-003 |
| Note preview payload | `None` for notes | no UI preview in the modal or row; the endpoint remains for non-UI callers | FR-002, D006 |

**Relationships**: a note is an ordinary `ServiceEntry` row in the service order; the
form cap and the stage exemption apply to its `text`, not to its position or other
fields. Old notes keep their stored length and render whole.

**Validation**: the form's `max_length` is the new/edited rule; `clean_text` still
strips and refuses blank. The model field itself has no max length, so a note
created outside the form (ORM/shell/import) can exceed 64 and is still readable
whole on the stage (FR-003, FR-005).

**State transitions**: created → edited → deleted, identical to a text entry; the
form cap applies on create and edit. A note's kind never changes.

## Invariants

- A note created or edited through the form is at most 64 characters; a stored note
  may be longer and still renders whole on the stage.
- A note item on the reading stage never carries a clamp ellipsis or a Preview
  action, for any stored length.
- Text, scripture, song, media and section-break items keep their existing clamp
  and Preview behaviour.
- The note preview endpoint remains available to non-UI callers; no UI path reaches
  it for a note.

## Not modelled

- No migration, no new column, no new table; the 64 is a form validation rule, not
  a schema constraint.
- The preview endpoint is not a UI surface here; its non-UI contract is unchanged.
- The contents sidebar's short note label is a navigation label, not the note body;
  this slice does not change it.