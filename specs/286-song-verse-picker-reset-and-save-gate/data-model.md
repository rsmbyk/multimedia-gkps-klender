# Data Model: a same-song re-pick and the Save gate

**Spec**: `specs/286-song-verse-picker-reset-and-save-gate/spec.md`

## Entities

No persistent field, model or migration changes. The existing records keep their contracts:

| Entity | Relevant fields | Constraint |
| --- | --- | --- |
| `Song` | `id`, `title`, `number`, `sub_number`, `book` | Existing search/order semantics unchanged |
| `Verse` | `id`, `number`, `song` | Picker answers `{id, number}`; IDs are submitted |
| `ServiceEntry` | `song`, `verses`, `kind` | Stored verse list stays a list of IDs |
| `VersePickerState` (ephemeral) | `keptIds`, `lastTile`, `dragPreview` | Exists in the form only; discarded when the dialog closes |

**Relationships**: `Song` 1—n `Verse`; `ServiceEntry` n—n `Verse` through its stored ID list.
**Validation**: at least one verse for a song that has verses; no verse may be chosen for a song
with none. The guards live in the forms layer and are unchanged; the client Save gate mirrors
them for the button.
**State transitions**: `no song → song picked → verses chosen → saved`; a same-song re-pick keeps
the ticked IDs that the returned list carries; a different song or a fresh pick starts at verse 1
only; an empty kept set stays empty and disables Save.

## Invariants

- The hidden `name="verses"` inputs always carry IDs, never display numbers.
- A drag preview changes paint and the readout only; form values change on release.
- A programmatic render (pick, same-song re-pick, All, Clear, drag commit) leaves the Save gate
  equal to the ticked set: enabled iff at least one verse is ticked and the song has verses.
- The kept IDs are filtered to the returned verse list; a missing ID is dropped; an empty result
  stays empty.
- The submitted payload and the stored list are unchanged.

## Not modelled

- The preview's sample songs and states are preview-only and never land in the product data or UI.
- The kept-ID array is ephemeral and not persisted; the dialog closes and it is discarded.