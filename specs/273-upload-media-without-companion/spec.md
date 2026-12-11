# Feature Specification: upload a media entry file without the companion

**Slice**: `specs/273-upload-media-without-companion`
**Branch**: `feat/273-upload-media-without-companion`
**Created**: 2026-12-11
**Status**: Accepted at gate 1, 2026-12-11
**Input**: "i want to be able to upload a media entry file without media companion/library available"

Today a media entry's bytes always go to the loopback companion on the operator's computer: the browser asks `/status`, sends the file to `/inspect` for its SHA-256 identity and family, and sends it again to `/import` on Save; Django stores only the verified metadata (`MediaIdentity`). When the companion is not running, not installed, or not reachable from this browser, choosing a file fails with "Could not add file", Save stays disabled, and the Media Library tab can only say "Local library unavailable." — so no media entry can be created at all, and the file replacement added by spec 271 cannot be used either.

This slice adds a companion-free upload path to the same New media / Edit media dialog: the operator can still choose a file, have it identified, and save the entry. When the companion cannot be reached, the bytes go to the existing temporary R2 handoff instead: Django signs a one-object upload URL for the file's identity, the browser sends the bytes directly to the private bucket, and the projector computer's companion acquires them by SHA-256 under the rules spec 112 already built — within the same seven-day availability those shares already have.

The slice does not change what a media entry is, where the projector and dock read bytes from, or the companion-present flow: a media entry is still one `ServiceEntry` of kind `MEDIA` with one `MediaIdentity`; when the companion is available every step behaves exactly as today; the Media Library tab still lists this computer's local files.

## User Scenarios & Testing

### US1 — Create a media entry by uploading a file when the companion is unavailable (P1)

**Why this priority**: the owner's request is the whole of it; the companion is a per-computer Docker service, so any computer without the stack (a home laptop, a phone, a fresh projector PC before setup) currently cannot add media at all.

**Independent Test**: stop (or never start) the companion, open New media, drop a small image on the Upload tab, save, and observe the entry created in the service pointing at the uploaded file, with no error about the local library.

**Acceptance scenarios**

1. **Given** the companion is unreachable from this browser, **When** the operator chooses a supported file on the Upload tab, **Then** the selected-file state shows the file's name, family and size, and Save is enabled.
2. **Given** a file chosen that way, **When** the operator saves, **Then** the media entry is created pointing at the file's `MediaIdentity`, its bytes are in the temporary online store under that identity, and the stage shows the entry (title or filename fallback) with the new family.
3. **Given** that entry on a service projected from a computer that has a companion, **When** that computer's companion next acquires the file, **Then** preview and projection use the verified bytes under the existing missing/available states — the operator does nothing more. If no companion fetches the file within seven days, the temporary copy expires and the entry shows the existing missing-file state; re-uploading the same bytes restores it.

### US2 — Replace a media entry's file when the companion is unavailable (P1)

**Why this priority**: spec 271 made Edit use the same picker as create, so the same dead end blocks replacing a missing file on a companion-less computer; the fix should not strand the recovery path.

**Independent Test**: with the companion unreachable, open Edit on a media entry, upload a different file, save, and observe the entry repointed at the new file while keeping its title and position.

**Acceptance scenarios**

1. **Given** a media entry and an unreachable companion, **When** the operator opens Edit, **Then** the current file is shown with its "Local library unavailable" state, and the Upload tab still accepts a replacement file.
2. **Given** a replacement uploaded that way and saved, **When** the stage refreshes, **Then** the entry shows the new file's name/family and keeps its title and order; the old identity is not deleted.

### US3 — The companion-present flow and the Media Library tab are unchanged (P2)

**Why this priority**: the local-first design (bytes on the projector computer, nothing through Vercel) is deliberate; the new path must be a fallback, not a silent reroute of every upload.

**Independent Test**: with the companion running, upload a file in New media and confirm the existing note ("copied to this computer's Media Library"), the library listing gaining the file, and the Media Library tab picking files as today.

**Acceptance scenarios**

1. **Given** the companion is reachable, **When** a file is uploaded, **Then** it is copied to this computer's Media Library first, exactly as today.
2. **Given** the companion is unreachable, **When** the operator opens the Media Library tab, **Then** it shows the existing "Local library unavailable." state and offers no pick — picking from a library that cannot be read stays impossible.

### Edge Cases

- **When** the companion becomes unreachable between choosing a file and saving, **Then** the save continues through the companion-free path: any companion failure — status, inspection or import — engages the fallback for that file.
- **When** the companion is unavailable and R2 is not configured (the bucket variables are absent), **Then** the save is refused with an error naming the missing online-sharing configuration; the dialog stays open with the file still chosen, and no entry or identity is created.
- **When** the chosen file is empty, over 200 MB, unsupported, or malformed, **Then** the existing error dialog refuses it on the companion-free path too, with the same wording, and no entry is created.
- **When** the same bytes already have an identity (locally, online, or on another computer), **Then** the companion-free path reuses that identity instead of duplicating it, as the companion path does today.
- **When** the file's bytes change between identification at choose time and the upload at save time, **Then** the mismatch is detected and the save refused with "choose it again" guidance — the entry must never point at an identity its bytes do not hash to.
- **When** a companion-free upload is used on a past or undated service, **Then** acquisition follows the existing rules for those services; this slice adds no new download behaviour.
- **When** two edits race (the entry changed between opening and saving), **Then** the existing version guard rejects the stale write, as in spec 271.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The Upload tab SHALL accept a chosen file and enable Save when the companion is unreachable, identifying the file (SHA-256, size, family, plain filename) without the companion. | `media-library/R8` (new) |
| FR-002 | Saving a companion-free upload SHALL register the file's `MediaIdentity`, place its bytes in the temporary online store under a signed one-object upload, and create (or, in Edit, repoint) the media entry at that identity, keeping title handling and entry position rules as today. | `media-library/R8` (new) |
| FR-003 | A companion-free save SHALL NOT create an entry whose bytes exist nowhere reachable: either the bytes are confirmed in the temporary store for that identity, or the save is refused. | `media-library/R8` (new) |
| FR-004 | The file's family SHALL be determined from its content, not from its filename extension or browser-reported type, on the companion-free path as on the companion path: the browser mirrors the companion's signature checks. | `media-library/R8` (new) |
| FR-005 | The companion-free path SHALL enforce the same limits as the companion: five families (image, audio, video, PDF, PowerPoint), plain filename of at most 255 characters, and 1 byte to 200 MB inclusive. | `media-library/R8` (new) |
| FR-006 | When the companion is reachable, the existing local flow SHALL be unchanged: inspection, copy-on-save into this computer's Media Library, the current note copy, and the Media Library tab inventory. The companion-free path SHALL engage on any companion failure during choose or save. | `media-library/R8` (new) |
| FR-007 | The Media Library tab SHALL keep showing "Local library unavailable." and offering no pick while the companion is unreachable. | `media-library/R8` (new) |
| FR-008 | A failed companion-free save (destination unconfigured, upload failed, identity mismatch) SHALL refuse with a clear error naming the cause, keep the dialog open with the chosen file intact, and create no half-saved entry. Closing the dialog while identification or a transfer is running SHALL ask for confirmation first; confirming cancels the operation and saves nothing, declining keeps it running. | `media-library/R8` (new) |
| FR-009 | Edit's file replacement (spec 271) SHALL work through the companion-free path on the same terms as create, keeping the entry's title, position and kind. | `media-library/R8` (new) |

### Key Entities

- **Media entry** — a `ServiceEntry` of kind `MEDIA` with a `MediaIdentity` and one of five families; this slice changes only how its file may arrive, not what it is.
- **MediaIdentity** — the immutable server-side identity (`sha256` primary key, byte count, family, display filename). Registration stays metadata-only through `/editor/media/register`.
- **Companion-free upload** — a browser-chosen `File` identified in the page (SHA-256, size, family, name) and transferred to the temporary online store without the loopback companion.
- **MediaShare** — the existing temporary per-identity online copy (seven days) that another computer's companion already acquires from; companion-free bytes live there until fetched or expired.
- **Local library file** — a file stored by the companion on one computer, listed by `/files`. Unchanged by this slice.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A media entry can be created by uploading a file while the companion is unreachable. | E2E with the companion connection refused: New media → Upload a small image → Save; assert the entry exists with the expected sha, family and filename, and the stage shows it. |
| SC-002 | The uploaded bytes are acquirable by SHA-256 from a companion-equipped computer under the existing handoff rules. | After SC-001, acquire the identity through the existing cloud/download path and assert the bytes hash to the entry's sha. |
| SC-003 | With the companion present, uploading behaves exactly as before, including the local copy and note copy. | Existing media E2E (`tests.e2e.test_media_library`) green unchanged; the new companion-free E2E does not alter its assertions. |
| SC-004 | Unsupported, empty, or over-limit files are refused on the companion-free path with the existing error wording, and no entry is created. | E2E/unit: choose an unsupported and an empty file with the companion down; assert the error dialog texts and that no `MediaIdentity`/entry was created. |
| SC-005 | A failed companion-free save leaves the dialog open with the chosen file and creates no entry. | E2E with the destination forced to fail (including unconfigured); assert error state, file still selected, entry list unchanged. |
| SC-006 | The existing suites stay green, including media library, editor, projector and dock tests. | `multimedia.web.test_media`, `multimedia.web.tests` (editor/projector classes), `tests.e2e.test_media_library`, `test_projector`, `test_obs_dock`; full matrix at the push step. |

## UI/UX

The preview at `specs/273-upload-media-without-companion/preview/preview.html` (static, assembled from the project's real media-entry classes, tokens and dialog geometry as in spec 271; the fetch-dependent parts — companion reachability, identification, transfer and server save — are simulated in the preview and checked live against the app after implementation).

Measured geometry is carried from spec 271's preview of the same dialog (unchanged by this slice):

- **Layout / position**: the large media entry modal is width min(840px, calc(100vw - 32px)) and height min(760px, calc(100dvh - 32px)); at 1280×900 it is 840×760, and at a 780×437 window it is 748×405. The Upload panel and drop zone keep their current boxes; the Media Library panel keeps its scrolling list box. No new region is added — the companion-free states reuse the prompt, selected-file area, note line and error dialog.
- **Size / spacing**: tabs 320×44 with 36px buttons; drop area minimum height 270px (220px at ≤650px); title field 38px; Save 70×38 and Cancel 83×38 in the 38px action row. Library rows stay 12px 8px padding, 66px tall, 36px icon.
- **Colour / typography**: existing tokens only — `--focus` for tab thumb and selected ring, `--head-ink` for metadata, `--danger` for errors, `--active-bg`/`--active-ink` for Save; the neutral tone for "Local library unavailable" as today. Filename 14px/650, metadata 12px, tab labels 13px/600. Companion-free note copy in the preview: "The local library is unavailable, so this file will be shared online for seven days instead of copied to this computer." Unconfigured-destination error: title "Online sharing is not configured", message naming the missing configuration and that the entry was not saved.
- **States**: companion unavailable on the Upload tab (prompt offered, no error yet), file chosen (selected-file area with name, family · size, and the online note above), identifying/transferring (Save disabled), destination unconfigured or failed (error dialog naming the cause, file retained, dialog open), Media Library tab unavailable ("Local library unavailable."), plus every existing state from spec 271 (available/missing current file, library empty, hover/active/focus, reduced motion).
- **Motion**: none new beyond the existing dialog scale/fade (190ms in, 150ms out).
- **Responsive**: as spec 271 — at ≤650px the editor is viewport minus 20px, gutters 18px, tabs 320px max, drop minimum 220px, action row fixed at the bottom.

## Assumptions

- **Byte home**: the existing temporary R2 handoff — Django signs a one-object upload URL for the registered identity, the browser sends the bytes directly, and the projector computer's companion acquires them by SHA-256 under spec 112's rules. (Clarified 2026-12-11.)
- **Expiry**: the temporary store's seven-day availability applies as-is; a companion that fetches within the window keeps its local copy permanently under library rules. (Clarified 2026-12-11.)
- **Scope**: both create and Edit-replace use the fallback, since one form and one script serve both. (Clarified 2026-12-11.)
- **Engagement**: the fallback engages on any companion failure during choose or save (status, inspection or import), not only on upfront unreachability. (Clarified 2026-12-11.)
- **Family authority**: the browser mirrors the companion's content-signature checks (head/tail bytes, five families) so refusals match today's behaviour; the server keeps trusting the editor-session payload exactly as it trusts the companion today. (Clarified 2026-12-11.)
- **Unconfigured destination**: the save is refused with an error naming the missing configuration; no metadata-only entry is created, because an entry pointing at bytes that exist nowhere fails later on the projector, where it is hardest to diagnose. (Clarified 2026-12-11.)
- Bump: minor (new capability) — declared at Plan and re-checked before delivery; the card is `ITEM-293`, the capability `media-library/R8`.

## Clarifications

### Session 2026-12-11

- Q: When the companion is unavailable, where do the uploaded bytes go? → A: The existing temporary R2 handoff — the browser uploads directly with a Django-signed URL; the projector companion acquires by SHA-256.
- Q: Is reusing the seven-day expiry acceptable if no companion fetches in time? → A: Yes, reuse it as-is.
- Q: Create only, or also Edit-replace? → A: Both create and Edit.
- Q: Does the fallback engage only at pick time, or on any companion failure? → A: On any companion failure during choose or save.
- Q: When R2 is unconfigured, refuse or save metadata-only? → A: Refuse with a named-cause error; no metadata-only entry.
- Q: Who determines family without the companion? → A: The browser, mirroring the companion's content signatures.
- Re-checked against the whole spec after each answer: no contradictions; the losing statements were the draft's unresolved alternatives, now replaced above.

## Open questions

- None. The six Clarify answers above close the Specify markers; zero clarification markers remain.
