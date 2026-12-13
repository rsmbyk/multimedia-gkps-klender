# Data Model: Operator note entry

**Spec**: `specs/287-operator-note-entry/spec.md`

## Entities

### ServiceEntry (note kind)

Existing model (`multimedia/tatib/models.py`); this slice adds one choice
value and the validation branch. No new model, no new table.

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `kind` | int (`ServiceEntryKind.NOTE = 7`) | required; existing rows keep values 0–6 (migration alters choices only) | FR-001 |
| `tatib` | FK `TataIbadah` | PROTECT, as every entry | FR-001 |
| `order_number` | positive int | shared service order; compaction on delete as today | FR-003 |
| `text` | text | required non-blank after strip (`A note entry needs its text.`); stored stripped by the form | FR-002 |
| `title` | char(64) | unused for notes; stays blank | FR-001 |
| everything else | — | `default_screen_mode`, `screen_breaks`, scripture/song/media fields, `fill_kind`, `parent` all unused and inert for notes | FR-001, FR-009 |

**Relationships**: `TataIbadah` 1—n note entries — a note occupies an order
position among the service's other entries, on dated services and templates
alike.
**Validation**: `ServiceEntry.clean()` extends the TEXT text-required rule to
NOTE; slots, options and screen-break rules do not fire for notes (no
`fill_kind`, no `parent`, `screen_breaks` stays null so the breaks validator
never sees it).
**State transitions**: `created → edited/reordered → deleted` — identical to
a text entry; generation/template-copy creates a new row carrying kind and
text (FR-004). A note's kind never changes after creation (no endpoint offers
a kind change for any entry).

### Projector payload entry/screen (note)

Built by `_projector_data` (`multimedia/web/reading/views.py`), embedded as
the data island the projector, dock and overlay read:

| Shape | Note value | From |
| --- | --- | --- |
| screen | `{blank: true, header: '', lines: [], entry_index, entry_key}` — exactly one | FR-005 |
| entry `type` | `'note'` | FR-005 |
| entry `label` | the whole note text | FR-005, FR-006 |
| entry `untitled` | `true` (routes the cue to the running-label treatment) | FR-006 |
| entry `title` / `content` | both the note text (an edit is a content change: restart at its only screen) | FR-005 |
| entry `start`/`end` | both the one blank screen's index | FR-005 |

**Relationships**: screens carry `entry_key` back to the entry row; screen
indices on all surfaces count the note's blank as one step (real-step ruling).
**Validation**: none at runtime — the payload is server-built from validated
rows. An empty-text note cannot exist (model rule), so `label` is never blank.
**State transitions**: the note's screen follows the shared display state
like every screen (spec 259 transitions key on entry key/version and the
title/content pair above).

## Invariants

- A note row always has non-blank `text` and blank `title` (FR-002).
- A note contributes exactly one screen to every payload, and it is blank
  (FR-005) — so projector stage and overlay paint nothing for it, by
  construction, on every surface that renders screens generically.
- Slots never resolve to notes: `SlotKind` keeps values 0, 1, 2, 4 (FR-009).
- Search page rows include notes; the Go To matcher is untouched (FR-010, D005).

## Not modelled

- The note's glyph artwork is presentation, not data; it lives in the three
  mark registries (dock `ENTRY_KIND_MARKS`, `_toc_mark.html`,
  `_entry_kind_icon.html`) at their existing sizes.
- "Congregation may glimpse the cue while chrome is up" is a team writing
  agreement (spec Assumptions), deliberately not a field, flag or warning.
