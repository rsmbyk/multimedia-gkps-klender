# Feature Specification: replace the file on a media entry

**Slice**: `specs/271-replace-media-entry-file`
**Branch**: `feat/271-replace-media-entry-file`
**Created**: 2026-12-10
**Status**: Accepted at gate 1, 2026-12-10
**Input**: "hi, i want to be able to edit the media entry in service page" — clarified as: replace the file a media entry points to, picking it from the local Media Library or uploading a new one; the file it pointed at before stays in the Media Library, unused.

This slice changes a deliberate product decision in spec 103: after creation, a media entry's edit used to change only its title, with the file identity, detected type and saved filename read-only, and the stated recovery path being to create a new entry and delete the old one. That rule is superseded here. A media entry's file can now be replaced in place, from the same local Media Library and upload path the create form uses. The entry keeps its title and position; the stage, projector and dock follow the new file on the next refresh. The old file is not deleted and remains in the Media Library, unused by this entry.

The slice does not change what a media entry is, how it projects, or how the Media Library cleans up: a media entry is still one `ServiceEntry` of kind `MEDIA` with one `MediaIdentity`; the projector still gives it its media screen and one built-in rest (spec 165); the library still lists every file it stores.

## User Scenarios & Testing

### US1 — Replace the file on a media entry (P1)

**Why this priority**: the owner's request is the whole of it; the current edit dialog explicitly says the file reference cannot be changed, so the only workaround is delete-and-recreate, which loses the entry's position and any title.

**Independent Test**: open a service with a media entry, choose Edit, pick a different file from the Media Library (or upload one), save, and observe the stage row, its subtitle and the projector screen use the new file while the entry stays in the same position and keeps its title.

**Acceptance scenarios**

1. **Given** a media entry with an available file and a title, **When** the operator chooses Edit, picks a different file from the Media Library, and saves, **Then** the entry still has the same position and title, its file becomes the picked file, and the stage shows the new filename (or the kept title) with the new family.
2. **Given** a media entry, **When** the operator chooses Edit, uploads a new file, and saves, **Then** the new file is copied to this computer's Media Library, registered as its identity, and the entry points at it; the old file is still in the library.
3. **Given** a media entry with a title, **When** the file is replaced, **Then** the title is kept; when the title was blank, the stage heading falls back to the new filename as it does for any untitled media entry.
4. **Given** a media entry that is the last entry of a service, **When** it is replaced, **Then** the projector still ends on its built-in rest, and the new media screen is followed by that rest.

### US2 — Replace a media entry whose file is missing (P1)

**Why this priority**: the current edit dialog can report a missing file but offers no recovery; the owner's request includes the ordinary case where the file is gone and must be put back.

**Independent Test**: make the entry's file unavailable in the local library, open Edit, choose a file that is present (library or upload), save, and observe the entry reports available again and the stage shows the new file.

**Acceptance scenarios**

1. **Given** a media entry whose file is missing on this computer, **When** the operator opens Edit, **Then** the current file is shown with its missing state, and the operator can choose a replacement from the Media Library or upload one.
2. **Given** that missing entry, **When** a replacement is saved, **Then** the entry points at the replacement, its state becomes available (if the replacement is present), and the old missing file is left in the library unchanged.

### US3 — The replaced file stays in the Media Library (P2)

**Why this priority**: the owner chose not to delete the old file; deleting is destructive and should be a separate, deliberate action.

**Independent Test**: replace a media entry's file, then open the Media Library and confirm the old filename is still listed (with its other metadata) and is no longer referenced by that entry.

**Acceptance scenarios**

1. **Given** a media entry is replaced, **When** the Media Library is opened, **Then** the old file is still present and the new file is also present.
2. **Given** the old file is used by no other entry after the replacement, **Then** it remains listed; the library's existing use/cleanup behaviour is not changed by this slice.

### Edge Cases

- **When** the replacement is the same file as the current one (same SHA-256), **Then** saving is allowed and leaves the entry effectively unchanged; no duplicate file is added.
- **When** the replacement is a different family (image → audio, etc.), **Then** the entry's icon, family label and projector screen follow the new family; the entry is still kind `MEDIA`.
- **When** the local Media Library is unavailable or the chosen file cannot be inspected/registered, **Then** the save is refused with a clear error, the dialog stays open, and the entry still points at the old file.
- **When** the entry's file is missing and the operator has no replacement, **Then** the dialog can still save a title change, but the file replacement cannot be completed; the entry remains missing.
- **When** two edits race (the entry changed between opening and saving), **Then** the version guard rejects the stale write with the existing conflict response; the operator reopens and replaces again.
- **When** the old file is used by another service or entry, **Then** replacing this entry does not affect that other reference; the old identity stays available to it.
- **When** the service is projected or the dock is open, **Then** the next version-aware refresh shows the new file; the current screen does not jump until the operator steps or the refresh follows the service (spec 259/274 rules).

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A media entry's edit form SHALL offer a replacement file picker with the same Upload and Media Library sources as create, preselecting the current file. | `reading/R77` (new) |
| FR-002 | Choosing a file from the Media Library or uploading one, then saving, SHALL repoint the entry's `media` to that file's `MediaIdentity` and update `media_filename` to the picked file's name, keeping the entry's `title`, `tatib`, `order_number` and kind. | `reading/R77` (new) |
| FR-003 | The new file SHALL be registered through the existing companion/register path before the entry save, so the server has the identity and the file is available on this computer; an upload SHALL be copied to the local Media Library first. | `reading/R77` (new) |
| FR-004 | The old `MediaIdentity` SHALL NOT be deleted or modified by a replacement; it stays in the Media Library and remains available to any other entry. | `reading/R77` (new) |
| FR-005 | The edit form SHALL keep the title editable and SHALL reject a kind change; the media entry remains kind `MEDIA`. | `reading/R77` (new) |
| FR-006 | A missing current file SHALL be shown in its missing state and SHALL NOT block choosing a replacement; a save with a valid replacement SHALL clear the missing state for the entry. | `reading/R77` (new) |
| FR-007 | When the library is unavailable or the chosen file cannot be inspected/registered, SHALL return a clear error, keep the dialog open, and leave the entry unchanged. | `reading/R77` (new) |
| FR-008 | The existing version guard SHALL apply: a stale edit SHALL be rejected with the existing conflict response rather than overwriting a newer entry. | `reading/R77` (new) |

### Key Entities

- **Media entry** — a `ServiceEntry` of kind `MEDIA` with a `MediaIdentity` and one of five families; its editable fields on this slice are `title`, `media` and `media_filename`.
- **MediaIdentity** — the immutable server-side identity (`sha256` primary key, byte count, family, display filename). A replacement points the entry at a different identity; the old identity is not mutated.
- **Local library file** — a file stored by the companion on this computer, listed by `/files` and inspected/imported through the companion's API. A replacement is either an existing library file or a new upload copied into the library.
- **Entry version** — the optimistic-version guard on `ServiceEntry`; a stale replacement save is rejected.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Replacing a media entry's file from the Media Library updates the entry and the stage, keeping position and title. | E2E on a service with a media entry: open Edit, choose a different library file, save, assert the row's title/subtitle and the entry's `media_id`; assert order unchanged. |
| SC-002 | Replacing a media entry's file by upload copies/registers the new file and repoints the entry; the old file remains in the library. | E2E: upload a small image, save, assert the new sha is the entry's `media_id`, the old sha still appears in `/files`, and the stage shows the new filename. |
| SC-003 | A missing current file can be replaced, and the entry becomes available again. | E2E/fixture: hide the current file, open Edit, replace, save, assert the entry's availability is available and the stage shows the new file. |
| SC-004 | The old file is not deleted by a replacement. | After a replacement, assert the old sha is still in the local library listing and still resolves; assert no library deletion call was made. |
| SC-005 | A failed replacement (library unavailable / un-inspectable file) leaves the entry unchanged and shows a clear error. | Force the companion `/files` or `/inspect` to fail; save; assert HTTP/error state, the entry's `media_id` unchanged, and the dialog still open. |
| SC-006 | The existing suites stay green, including the media editor and projector/dock tests. | `multimedia.web.test_media`, `multimedia.web.tests` (editor/projector classes), `tests.e2e.test_media_library`, `test_projector`, `test_obs_dock`; full matrix at the push step. |

## UI/UX

The preview at `specs/271-replace-media-entry-file/preview/preview.html` (static, assembled from the project's real media-entry classes, tokens and dialog geometry; the fetch-dependent parts — library inventory, upload inspection and the server save — are simulated in the preview and checked live against the app after implementation).

Measured on the preview at 1280×900 (light and dark, current file available):

- **Layout / position**: the large media entry modal is width min(840px, calc(100vw - 32px)) and height min(760px, calc(100dvh - 32px)); at 1280×900 it is 840×760 centered at (220, 70), and at the user's 780×437 window it is 748×405 centered at (17, 16). Its content is 840×760 / 748×405; the form is 796×677 / 704×322; the scroll body is 796×525 / 704×280 and holds the File field, the 320×44 tab switch, the Upload panel (796×344 / 704×344) with the drop zone (796×329 / 704×329), the current-file row inside that drop zone (742×68 / 650×68, the drop's 25px padding) above the prompt, the library panel (796×242 / 704×242) and the title field (796×38 / 704×38); the action row is 796×38 / 704×38 with Save 70×38 and Cancel 83×38 at y=656 / y=357. The drop zone is 329 tall, taller than the 280px scroll at 780 (525px at 1280), so the picker scrolls at 780 and fits at 1280; the current-file strip is the first thing inside the drop zone, above the prompt — not a separate strip above the tabs. At a 650px viewport the dialog is 620 wide (min of 840 and the viewport minus 30), the content 576 wide, and the drop scrolls.
- **Size / spacing**: the File label is 12.5px/560; the current-file row is 12px padding, 9px radius, 650×68 inside the drop zone at 780×437 (742×68 at 1280×900), with a 14px/650 filename and 12px metadata. The tabs are 320×44 with 36px buttons. Library rows are 12px 8px padding, 66px tall, with a 36px icon and a 1px divider; the selected row adds a 1px focus ring and a 10% focus wash. The title field is 38px tall; the action buttons are 38px. The drop area keeps its 270px minimum height (220px at ≤650px) and grows to fit the current row plus the prompt (329px here), which is taller than the 280px scroll at 780×437 (525px at 1280×900), so the picker scrolls at 780 and fits at 1280. The scroll body owns the library list; the action row stays at the bottom when the content is taller than it.
- **Colour / typography**: reuse the existing tokens only — `--focus` for the selected ring/wash and the tab thumb, `--head-ink` for metadata, `--danger` for a missing file, `--active-bg`/`--active-ink` for the primary action, and the app's connected green `#17804d` for an available current file (10% wash on `--canvas`, 45% green border, green metadata). The neutral base style is kept for a local library that is unavailable. The filename is 14px/650, metadata 12px, tab labels 13px/600, row names 14px/600. No new colour, no new mark; the file icon is the existing 54px media icon (36px inside a library row).
- **States**: current file available (success-green strip inside the drop zone, "Available on this computer"), current file missing (danger border/text, "File missing on this computer", Save disabled until a replacement is chosen), local library unavailable (the current neutral strip style, "Local library unavailable"; this state wins over a missing current file, so the strip stays neutral rather than red), library empty ("No media in this library yet" + upload hint), a file selected (aria-selected, focus ring, "This entry will use <name>. The current file stays in the library."), the current file selected ("Currently in use. Choose another file to replace it."), upload inspected (selected-file area with "Already in Media Library" when reused), saving (Save disabled, "Saving…"), save error (error dialog, entry unchanged), hover/active/focus on tabs and library rows, reduced motion (no transitions).
- **Motion**: none new beyond the existing dialog scale/fade (190ms in, 150ms out) and the library list's existing behaviour; the replacement note appears with the selection, not as a separate animation.
- **Responsive**: at ≤650px the editor is viewport minus 20px, content gutters 18px, the tabs stay 320px max, the current-file row and library rows keep their padding, the drop area is 220px minimum, and the action row stays fixed at the bottom.

## Assumptions

- The old file stays in the Media Library, unused — the owner chose this on 2026-12-10. No library deletion is offered by this slice.
- Replacement works for all five families and may change the family; the entry remains kind `MEDIA`.
- The title is kept as-is; an untitled entry falls back to the new filename.
- The replacement must be present on this computer (library file or successful upload). A file only available in the cloud/other computers is not a replacement source for this local edit.
- Re-selecting the current file is allowed and is a no-op; the version guard decides whether the row actually changed.
- The edit dialog uses the same large frame as the media create/edit dialog (840×760 max; 748×405 at 780×437); the library panel scrolls inside it rather than widening the dialog.
- Bump: minor (feature) — `VERSION` 1.38.3 → 1.39.0, one `### Added` line in `[Unreleased]`; the card is `ITEM-291`, the capability `reading/R77`. This is declared at Plan and re-checked before delivery.

## Clarifications

### Session 2026-12-10

- Q: What do you need to edit on a media entry? → A: Replace the file the entry points to, picking it from the local Media Library or uploading a new one.
- Q: What should happen to the file it pointed at before? → A: Keep it in the Media Library, unused.
- Superseded: spec 103's "After creation, Edit changes only the title… To use different bytes, create a new media entry and optionally delete the old entry" is replaced by this slice. The old spec remains as history; the folded capability gains `reading/R77`.

## Open questions

- None. The two owner answers above close the request; the defaults above are recorded.
