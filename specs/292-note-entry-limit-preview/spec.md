# Feature Specification: Note entry text limit, note modal preview removal, untruncated reading stage

**Slice**: `specs/292-note-entry-limit-preview`
**Branch**: `feat/292-note-entry-limit-preview`
**Created**: 2026-12-14
**Status**: Draft (Gate 1 pending)
**Input**: "i want you to set the limit to 64 characters. and then i want you to remove the preview button on the new/edit note modal. also, make the note entry to never get truncated on the reading stage so it would never need a preview button on the entry row's action buttons"
**Demand**: `ITEM-313` (new card, Speccing at the owner's proceed)
**Capability**: `reading/R84` (modified)
**Preview**: live preview at `http://127.0.0.1:8771/tatib/1/` (dev server on `127.0.0.1:8771`, worktree `feat/292-note-entry-limit-preview`); probe at `specs/292-note-entry-limit-preview/preview/probe.py`; its measurements are in `## UI/UX` and in the probe's JSON

Spec 287 added the note entry. Its form field was a plain single-line input with no
character limit, its new/edit modal carried the shared Preview control even though the
modal-preview requirement (R83) names only Text, Passage, Song and Media, and its reading
stage item was hard-clamped to three body lines with a trailing `…` and a preview action
when the clamp fired. The note text is the whole cue label, so a clamp on the stage
offered a preview that the note's 64-character form limit would make unnecessary. This
slice caps the note entry at 64 characters, removes the note modal's Preview control, and
stops the reading stage from clamping or previewing a note. Other kinds keep their
existing behaviour.

## User Scenarios & Testing

### US1 — Add a note within the 64-character limit (P1)

**Why this priority**: The limit is a drafting constraint on a cue line; without it the
operator cannot tell where the entry ends or what the editor will accept.
**Independent Test**: add a note with exactly 64 characters (accepted, saved), then one
with 65 (refused, no entry created), and type 65 characters into the new-note input
(the browser field stops at 64).

**Acceptance scenarios**

1. **Given** the note entry form **When** the operator enters 64 characters and saves
   **Then** the note is saved and its text is exactly those 64 characters.
2. **Given** the note entry form **When** the operator enters 65 characters and saves
   **Then** the save is refused with the field's "at most 64 characters" validation
   message and no note entry is created.
3. **Given** the new-note modal **When** the operator types beyond 64 characters
   **Then** the single-line input holds at most 64 characters (the browser cap).

### US2 — Edit a note without a preview control (P1)

**Why this priority**: The note modal is where the operator edits the cue line; the
Preview control is redundant once the stage shows the whole note.
**Independent Test**: open the new-note modal and an existing note's edit modal; count
the preview controls and the action buttons; save with empty text and with text.

**Acceptance scenarios**

1. **Given** the new-note modal **When** it renders **Then** it has no
   `data-entry-preview` control and its action row carries Save and Cancel only.
2. **Given** an existing note's edit modal **When** it renders **Then** it has no
   `data-entry-preview` control and its action row carries Save and Cancel only.
3. **Given** the note modal with empty text **When** it renders **Then** Save is
   disabled, as for every entry with no text; with text, Save is enabled.

### US3 — See a long note whole on the reading stage (P1)

**Why this priority**: The stage is where the operator recognises the note before
stepping; a clamped label with a preview button asks the operator to open a preview for
text the note is limited to 64 characters of.
**Independent Test**: put a four-paragraph note with a unique tail and a
  64-character note on services, open their reading stages, and inspect the note
  items' text and action buttons; also edit a long single-paragraph note and check
  its modal.

**Acceptance scenarios**

1. **Given** a service with a four-paragraph note (old data, longer than the
   stage clamp) **When** its reading stage renders **Then** the note item's body
   contains all four paragraphs and the unique tail with no trailing `…` clamp
   and no preview button; its action row still offers Edit and Delete.
2. **Given** a 64-character note **When** its reading stage renders **Then** the
   stage item shows the whole text and offers no preview.
3. **Given** a text, scripture, song, media or section-break item **When** its reading
   stage renders **Then** its existing clamp/preview behaviour is unchanged.

### Edge Cases

- **When** a note is saved with 64 characters **Then** the stored text is exactly 64
  and the reading stage shows it whole.
- **When** a note is saved with 65 characters through the form **Then** it is refused
  and no entry is created; the form and the server agree.
- **When** a note longer than 64 characters already exists (created before this slice,
  or through a path that does not use the form) **Then** the reading stage still shows
  it whole and offers no preview; the form limit applies to new and edited entries.
- **When** the note text is whitespace-only or empty **Then** it is refused as today,
  with no entry created or changed.
- **When** the operator opens a note's edit modal **Then** the same no-preview control
  and 64-character input rule apply as for a new note.
- **When** a text entry or any other kind is on the page **Then** its modal still has
  Preview and its stage row still offers Preview when its clamp fires; only the note
  path changes.
- **When** the note appears in the contents sidebar **Then** its short label is a
  navigation label, not the note body; the stage item is the surface the request names.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A note entry's text form field SHALL be capped at 64 characters: the widget carries `maxlength="64"` and the server-side `CharField(max_length=64)` accepts 64 and refuses 65 with its field validation message; an empty or whitespace-only note SHALL still be refused. | `reading/R84` (modified) |
| FR-002 | The new-note and edit-note modals SHALL NOT render a Preview control. Their action row SHALL carry Save and Cancel only, with Save disabled while the text is empty and enabled with text; the preview endpoint may remain available to non-UI callers but SHALL NOT be surfaced from the note modal or the note row. | `reading/R83`/`R84` (R84 modified; R83's note exclusion already stated) |
| FR-003 | A note item on the reading stage SHALL render with its full text, no hard three-line clamp and no trailing `…`; its action row SHALL offer Edit and Delete and SHALL NOT offer Preview. This applies to any stored note length, including one longer than 64 characters. | `reading/R84` (modified) |
| FR-004 | Text, scripture, song, media and section-break items SHALL keep their existing modal Preview controls and stage clamp/preview behaviour; the change SHALL NOT alter their fields, limits or actions. | `reading/R83`/`R84` (unchanged) |
| FR-005 | A note created or edited through the editor after this slice SHALL NOT exceed 64 characters, while a note already stored longer than 64 remains readable whole on the reading stage. | `reading/R84` (modified) |

### Key Entities

- **Note entry** — unchanged: a `ServiceEntry` of kind `note` with operator text in
  `text`; the editor field's 64-character cap is the only new constraint.
- **Stage note item** — the reading-page item for a note; its body is the note text and
  its actions are Edit/Delete (no Preview) for every stored length.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | 64-character note text saves; 65 is refused with the validation message and creates no entry; the browser input stops at 64 | Unit tests: `OperatorNoteEntryTests` 64-accept / 65-refuse / maxlength pin; E2E `test_note_modal_has_no_preview_and_caps_input_at_64` types 65 and pins 64; live probe: type 65, input length 64 |
| SC-002 | New and edit note modals have no Preview control and Save/Cancel only | E2E `test_note_modal_has_no_preview_and_caps_input_at_64` opens both modals and counts 0 preview; live probe: `data-entry-preview` count 0 in both; action button texts Save, Cancel; unit pin on the new and edit form HTML |
| SC-003 | A four-paragraph note (old data, longer than the stage clamp) shows whole on the reading stage with Edit/Delete and no Preview; a 64-character note also shows whole with no Preview | E2E `test_note_stage_shows_full_text_and_offers_no_preview` uses the four-paragraph fixture; live probe: the unique tail in the pk6 stage item, preview button false, Edit/Delete true; unit pins on the four-paragraph and 64-character note items; edit modal loads the pk5 single-paragraph value |
| SC-004 | Other kinds keep their preview/clamp behaviour and no new regression appears | Focused note modules green: 18 unit and 10 E2E; a long text-entry item still shows its Preview and stays clamped (probe pk4); the three unit failures were verified on base with this slice's source stashed, and `test_entry_preview` is the known develop-red module (hover/geometry) with no note-related failures |

## UI/UX

Live preview at `http://127.0.0.1:8771/tatib/1/` (probe: `specs/292-note-entry-limit-preview/preview/probe.py`;
run from the worktree). Measurements were taken at 1440×900, default theme, with the
fixture service `id=1` carrying a four-paragraph note (`pk=6`, the stage case) and
a long single-paragraph note (`pk=5`, the edit case). The change is behavioural; no
box, colour, type size or motion is new.

- **Layout / position**: unchanged. The note stage item keeps its body paragraphs and
  kind icon column from spec 289; the modal keeps its single field and action row.
- **Size / spacing**: the note text input keeps the field's existing width and height;
  `maxlength="64"` adds no chrome. The modal's action row keeps the same buttons;
  removing Preview leaves Save and Cancel in the same positions.
- **Colour / typography**: unchanged tokens and faces.
- **States**:
  - New/edit note modal: empty text → Save disabled, Cancel enabled; 64 characters →
    Save enabled; 65 typed → input holds 64; no Preview control in either modal.
  - Reading stage note: full text, no `…`, no Preview; Edit and Delete present. A text
    entry item still has Preview and its clamp path.
  - Empty/whitespace note: refused as today (no entry created or changed).
  - Loading/error: the 65-character save returns the field's validation message; no
    entry is created. Loading states are unchanged.
- **Motion**: none.
- **Responsive**: inherited; the input's `maxlength` and the modal's control set are
  viewport-independent. The note stage body's existing responsive rules are unchanged.

## Assumptions

- The preview edits were made in the worktree before this pack, uncommitted, so the live
  preview could be measured; no commit exists before Fold. Base: `origin/develop` at
  `113e2ca6` (spec 290). The dev server runs this worktree on `127.0.0.1:8771` with a
  throwaway database and a fixture service `id=1`.
- "The reading stage" is the stage item named by "the entry row's action buttons". The
  contents sidebar's short note label is a navigation label, not the note body; this
  slice does not change it.
- The 64-character limit applies to note entry text entered or edited through the
  editor/form. The reading stage never truncates any stored note, including one longer
  than 64 characters; this keeps old data readable and satisfies "never truncated".
- The note preview endpoint remains in the code for non-UI callers; no UI path reaches
  it for a note. Removing the endpoint is not part of the request.
- `bump: patch` is expected (a fix to existing behaviour); declared at Plan, shown at
  gate 2.
- The card is new (`ITEM-313`), in Speccing at the owner's proceed; the owner promotes
  it to `Ready` after gate 1.

## Clarifications

### Session 2026-12-14

- The request names the three behaviours directly: 64-character limit, no preview in
  the new/edit note modal, no reading-stage truncation for notes. No
  `[NEEDS CLARIFICATION]` markers remain. No question was skipped.