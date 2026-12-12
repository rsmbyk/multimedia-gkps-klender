# Feature Specification: Editing a settled fill-in reopens its form filled

**Slice**: `specs/280-edit-fill-in-prefill`
**Branch**: `fix/280-edit-fill-in-prefill`
**Card**: ITEM-304
**Created**: 2026-12-12
**Status**: Accepted
**Input**: "when you edit a fill-in inside a generate modal, the form should be filled with the current fill-in values"

In the Generate modal (Use template, spec 167), a fill-in is settled through its kind's own
modal — validated, never saved — and its button then reads **Edit**. That Edit today fetches the
kind's blank New form, so revising a settled value means choosing everything again from empty,
with only the row's one-line label showing what the slot currently holds. The settled values are
not lost: the validate endpoint echoes the form data back and the dialog holds it (in memory and
in the seven-day draft, specs 253/255). Edit should carry those values into the reopened form, so
the form opens filled with the fill-in's current values for every kind a fill-in resolves to —
text, passage, song and media — and saving it unchanged settles the same values again.

This modifies `reading/R36` (spec 167). It adds no model, migration or new record: a settled
slot remains client-held validated data, and the template is still never the write target.
Clarify settled both open decisions (see §Clarifications): "filled" includes media, and the
reopened form's heading reads **Edit** — like an ordinary entry's Edit form, and like the row's
own button already says.

## User Scenarios & Testing

### US1 — Edit reopens a settled text, song or passage fill-in filled (P1)

**Why this priority**: the request itself. The operator revising a settled fill-in starts from
the value the row holds, not from a blank form — for the three kinds whose forms render their
values from the entry being edited.

**Independent Test**: settle a text fill-in with words and **Single-screen**, press **Edit**, and
read the form: the words are in the Text field, the screen mode reads Single-screen, Save is
enabled. Repeat for a song fill-in (its song named, exactly the picked verses ticked, the summary
naming them) and a passage fill-in (Book, Chapter, From and To verse showing the settled
passage). Change one value, save, and the row reflects the new value.

**Acceptance scenarios**

1. **Given** a text fill-in settled with `Tuhan, dengarkanlah kami.` in Single-screen mode,
   **when** Edit opens its form, **then** the Text field holds those words, the screen-mode
   control reads Single-screen selected, the locked Title still holds the fill-in's title, and
   Save is enabled.
2. **Given** a song fill-in settled with hymn `NKB 152 Ada Kuasa` and verses 1–2,
   **when** Edit opens, **then** the Song field reads `NKB 152 Ada Kuasa`, the hidden song holds
   that song, exactly verses 1 and 2 are ticked, the summary reads `Bait 1–2`, and Save is
   enabled.
3. **Given** a passage fill-in settled as Matius 5:13–14, **when** Edit opens, **then** the Book
   field reads `Matius`, Chapter reads `5`, From verse `13`, To verse `14`, in the settled
   translation's edition, and Save is enabled once the chapter's verses have loaded.
4. **Given** any of the above filled forms, **when** Save is pressed unchanged, **then** the slot
   settles again with the same values and the row shows the same value as before.
5. **Given** any of the above filled forms, **when** one value is changed and Save is pressed,
   **then** the slot's settled data is the changed value (held by the dialog and its draft), and
   nothing has been written to the template.
6. **Given** a settled fill-in of any kind, **when** Edit opens its form, **then** the form's
   heading reads `Edit <kind>` (Edit text, Edit song, Edit passage, Edit media), not the New
   form's heading.

### US2 — Edit reopens a settled media fill-in with its file set (P2)

**Why this priority**: the same request for the fourth kind. Its picker is companion-backed, so
the settled file's preselection is the part that needs its own story.

**Independent Test**: settle a media fill-in with a file from the Media Library, press Edit, and
read the form: the settled file is named as the current selection, it is the library's selected
row, Save is enabled, and saving unchanged settles the same file without an upload.

**Acceptance scenarios**

1. **Given** a media fill-in settled with `banner.png`, **when** Edit opens, **then** the form
   names `banner.png` as the file currently set for the fill-in, the hidden media fields carry
   its hash and filename, and the Media Library selection is that file.
2. **Given** that filled form, **when** Save is pressed unchanged, **then** the slot settles
   again with the same file and no upload or re-registration is sent.
3. **Given** that filled form, **when** a different library file is picked (or a file uploaded)
   and Save is pressed, **then** the slot settles with the new file through the existing
   upload/register path.

### US3 — Blank where it was blank, untouched where it was untouched (P2)

**Why this priority**: the prefill must come only from the slot's own settled state — never from
another slot, another template, or a stale draft — and opening or cancelling the form must not
disturb the slot.

**Independent Test**: open **Set** on a never-settled fill-in (blank, save disabled where the
kind gates it); reopen Generate from a saved draft and Edit a restored slot (filled from the
restored record); cancel an Edit without saving (the row's settled value is unchanged, and the
template holds no new entry).

**Acceptance scenarios**

1. **Given** a fill-in that has never been settled, **when** Set opens, **then** the form is
   blank exactly as today — only the locked Title of a text/media fill-in is prefilled.
2. **Given** a settled draft restored after the dialog was closed (spec 255), **when** Edit
   opens that slot, **then** the form is filled from the restored record's values.
3. **Given** settled values naming a slot of another template, **when** a form is opened for this
   template's fill-in, **then** those values do not appear in it.
4. **Given** a filled Edit form, **when** it is cancelled without saving, **then** the slot keeps
   its previously settled value, and no entry is written anywhere.
5. **Given** a filled form re-rendered with a field error (settings changed since settling, e.g.
   the song deleted), **when** the error fragment shows, **then** the values that still exist
   remain filled and the invalid field shows its error — the ordinary error re-render's
   behaviour, not a blank form.

## Edge Cases

- **When** a settled song or passage resource was deleted after settling, **then** the reopened
  form shows the field empty/errored rather than crashing, and the operator picks a replacement;
  the row's label until then still names the settled value from the draft.
- **When** a text fill-in's settled words are long, **then** the field holds all of them — the
  values travel in the form request body, not a URL, so no length limit applies beyond the
  field's own.
- **When** the companion's Media Library is unreachable on reopening a media fill-in, **then**
  the settled file is still named as currently set and Save stays enabled: re-settling the same
  file needs no companion round-trip.
- **When** a choice's **Change** is used, **then** nothing changes: the chooser already marks
  and focuses the chosen option (spec 167), and this slice does not touch it.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | **Edit** on a settled fill-in SHALL open that kind's form filled with the slot's settled values under an `Edit <kind>` heading: text words and screen mode (Title locked as today), song and ticked verses with their summary, passage book/chapter/from/to in its edition, media file as the current selection. | `modified: reading/R36` |
| FR-002 | The values a reopened form holds SHALL be the slot's validated settled data — the echo the validate endpoint returned at Set, or the same record restored from the seven-day draft — per field, repeated keys (a song's verses) included. | `modified: reading/R36` |
| FR-003 | Saving a filled form unchanged SHALL settle the slot again with the same values through the existing validate path; changing a value SHALL settle the changed value. Nothing SHALL be written to the template (or anywhere) by opening, cancelling or saving the form. | `modified: reading/R36` |
| FR-004 | A fill-in that was never settled SHALL open blank on Set exactly as today, save for the locked Title; settled values SHALL prefill only their own fill-in on their own template. | `modified: reading/R36` |
| FR-005 | A reopened media form SHALL preselect the settled file in the Media Library picker and name it as currently set; re-saving it unchanged SHALL NOT upload or re-register it, while picking or uploading a different file uses the existing paths. | `modified: reading/R36` |
| FR-006 | No model, migration, new endpoint or payload key at Create is added: generation still re-validates the same settled data shape it does today (spec 167). | `modified: reading/R36` |

### Key Entities

- **Settled slot data** — the validate endpoint's echo held by the dialog (`settled[slot].data`,
  lists per field) and persisted in the seven-day draft; the only source of a reopened form's
  values, and never stored server-side.
- **Slot form initial data** — the settled data handed back to the kind's form fragment so it
  renders bound, as an ordinary entry's Edit form renders its instance; honoured only when it
  names a fill-in on the form's own template.
- **Settled media selection** — the hidden media hash + filename a media slot was settled with,
  read by the media picker as its initial library selection on a slot form.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | All three text/song/passage fills pass: exact words + mode, exact song label + ticked verse IDs + `Bait 1–2`, exact book/chapter/from/to labels — each with Save enabled and an unchanged re-save settling the same row value. | Playwright in `tests/e2e/test_generate_fill_in_edit_prefill.py` (text, song, scripture tests) |
| SC-002 | The media fill passes: hidden hash/filename equal the settled file, the current-selection strip names it, the library row is selected, Save enabled, unchanged re-save settles with no upload request. | Same e2e (media test, companion mocked at the loopback boundary) |
| SC-003 | First Set stays blank (empty words, save gated) and a restored draft's slot reopens filled. | Same e2e (text test's first-Set assertion; preseeded-draft tests) |
| SC-004 | Cross-template settled values never appear in another template's form; the server-side guard rejects them. | Django test `test_settled_values_only_prefill_their_own_fill_in` |
| SC-005 | The bound rendering itself is pinned per kind (textarea content, screen-mode selection, song label + checked verses, selected book option + verse initials, media hidden fields + strip). | Django tests in `multimedia/web/test_tatib_templates.py::SlotEndpointTests` (`test_editing_a_settled_*`) |
| SC-006 | The change adds no model/migration/endpoint/Create-payload change, and the neighbouring generate/progress suites stay green. | inspection of the changed-file list; targeted runs of the generate contract, progress and template e2e neighbours |

## UI/UX

Live preview: `specs/280-edit-fill-in-prefill/preview/README.md` (the template page in this
worktree's dev server; settle a fill-in, then Edit it). No layout, colour, typography or motion
change — the modal and its forms are the existing surfaces (spec 167, spec 260); what changes is
the values the controls hold when the form opens. The approved values:

- **Layout / position**: unchanged. The editor dialog, its large frame for text/media and every
  field's seat are as spec 260 left them; a filled form occupies the same boxes as the blank one
  (the media form gains the same current-file strip an Edit form already shows, above the tabs).
- **Size / spacing**: unchanged inherited sizes. The heading reads `Edit <kind>`. Values that must read back exactly: Text field =
  the settled words; screen-mode switcher `data-selected` = the settled mode (Single-screen
  button pressed); Song field value = `NKB 152 Ada Kuasa` for that fixture song (book short name,
  number, title — `_entry_song_option_label`'s format); verse tiles ticked = the settled verse
  IDs, summary `Bait 1–2`; Book field = the settled translation's book name (`Matius`), Chapter
  trigger `5`, From `13`, To `14`; media hidden `media` = the settled SHA-256,
  `media_filename` = `banner.png`, strip naming that file.
- **Colour / typography**: unchanged tokens and type; no new colour literal.
- **States**: filled rest (every control holding its settled value, Save enabled for text/song/
  passage once the passage's verses load, and for media with its file preselected); first-Set
  empty (blank controls, Save gated as today); edited dirty (the shared dirty-form guard treats
  the filled values as the clean snapshot); validation-error re-render (settled values that still
  resolve stay filled, the invalid field errors); loading (the editor's existing loading state
  while the fragment fetches).
- **Motion**: none added. The passage cascade's verse load keeps its existing behaviour.
- **Responsive**: inherited from the editor dialog; no breakpoint changes.

## Assumptions

- A choice's **Change** flow is out of scope: the chooser already marks the chosen option and
  focuses it (spec 167), so "the form should be filled" has no blank-form problem there.
- The reopened form is still the kind's validation form posting to the validate endpoint — it is
  an edit of the slot's settled resolution, not of a stored entry, so no `expected_version` or
  saved-entry identity appears.
- Bump `patch` (next release): a user-visible fix on an existing surface, no new capability —
  declared at Plan per VER-03 and applied pre-merge per VER-04.

## Clarifications

### Session 2026-12-12

- Q: Does "filled" include media, or only text, passage and song?
  → A: All four kinds (owner decision, 2026-12-12). Media arrives preselected and an unchanged
  re-save settles again without re-uploading (US2, FR-005).
- Q: Should the reopened form's heading read "Edit <kind>" or keep "New <kind>"?
  → A: `Edit <kind>` (owner decision, 2026-12-12) (US1/AC6, FR-001).
- Skipped questions: none. Open items at close-out: zero — no `[NEEDS CLARIFICATION]` markers
  remain.
