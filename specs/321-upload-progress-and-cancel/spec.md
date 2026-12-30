# Feature Specification: upload progress and control for media entries and the Media Library

**Slice**: `specs/321-upload-progress-and-cancel`
**Branch**: `feat/321-upload-progress-and-cancel`
**Created**: 2026-12-29
**Status**: Accepted (gate 1, 2026-12-29)
**Revised**: 2026-12-29 — gate 1 (final): the saving progress stays on the Save button itself and must actually show (a working label within one frame of the press, `Uploading… N%` on the companion import as on the online path, `Saving…` otherwise; choosing a file shows `Checking…`); while a save runs the modal cannot be cancelled — its Cancel button is disabled, and a backdrop click or Escape does nothing — and the chosen file cannot be replaced — the Choose another file buttons, the file input and the Media Library picker rows are disabled and a drop is ignored; no separate dialog, overlay, bar or spinner
**Input**: owner message (2026-12-29), verbatim: "i have some concerns regarding the upload processes:
- the media entry upload when the media library unavailable seems to no working
- i want the app to show a blocking upload (or save) progress when saving the media entry modal
- the responsiveness of the "Share online" button which freezes after you click it and only turn into the upload progress after the upload actually starts. turn it into an indefinite upload progress while checking/waiting for the upload to start. the cancel upload button also kind of not working. even if you press it, the upload still continues."
**Demand**: cards `ITEM-352`, `ITEM-353`, `ITEM-354` (Backlog)
**Capability**: modifies `media-library/R8`, `media-library/R9`, `media-library/R10`; new requirements in `media-library` allocated at Fold (`R13`+)
**Preview**: static preview at `specs/321-upload-progress-and-cancel/preview/index.html` — the Media Library row and the media entry dialog built from the real templates, class names and stylesheets, with the proposal as one marked block toggled "before" and "after" on the same page

Three upload processes answer badly today.

**Saving a media entry** that carries a file looks stale while the app works. Measured on the
develop stack with the companion reachable (a 6.1 MB PDF, the companion's inspect/import
slowed to 300 ms per request): after choosing the file the modal keeps the idle drop prompt
for ~1 s; after pressing Save the button is disabled but its label stays `Save` at +0.28 s,
+0.49 s and +1.34 s, the import request (`POST /v1/import`) runs unseen, and the dialog
vanishes at +2.29 s — the operator sees the same still modal whether the app is working or
hung. The only progress indicator that exists today is the online path's direct PUT
(`Uploading… N%` in `putOnline`, `media-entry.js`), and even that shows only during the PUT
itself — the register and begin requests before it, the companion's import and register, and
the check after choosing a file show nothing. The owner's gate-1 answers (2026-12-29) settle
the shape: "no, use the current progress on the button" and then, seeing production's
silence: "the modal stales when i click the save button while the app doing something i dont
know what. and the upload indicator on the button does not show". So the Save button's own
label carries the progress — the way the online path already does — and it must actually
show: on the press (before any request is awaited), through every phase (`Uploading… N%`
while bytes move on the companion import and the online PUT alike, `Saving…` for the phases
without a total), and after choosing a file the drop area shows a `Checking…` state while
the file is inspected. And the owner's last gate-1 answer (2026-12-29), "the save process
should not be cancelable. disable the cancel button and the modal's overlay click while
saving the media/file": while a save runs the modal cannot be cancelled — its Cancel button
is disabled, a backdrop click and Escape do nothing, and the cancel-upload confirmation
(`#mediaCancelUploadDialog`) is no longer opened for a media entry save; that modifies
spec 273's rule in `media-library/R8` that closing during a transfer asks for confirmation
first. And the owner's latest gate-1 answer (2026-12-29), "also prevent them from replacing
the files (either from file picker or media library picker)": while a save runs the chosen
file cannot be replaced either — the Choose another file buttons (`[data-media-choose]`) and
the file input (`[data-media-file]`) are disabled, a file dropped on the drop area is
ignored, and the Media Library picker rows (`[data-media-library-list] [data-media-hash]`)
are disabled. No dialog, overlay, bar or spinner is added; the rest of the modal behaves as
today.

**Sharing a file online** from the Media Library row freezes between the click and the moment
the transfer appears. The row's Share online button calls the handoff, which asks the server to
begin a share, hands the permission to the companion to start the transfer, and polls; the row
only redraws from the handoff's two-second poll, so for the whole of the round trip the button
looks untouched and can be pressed again. Then the cancel ring: pressing it asks the companion
to cancel, but the row keeps showing the ring until the next poll (the library's own refresh
does not read the transfers), the row's DOM node is replaced whenever a poll's `bytes_done`
changes, and the companion checks its cancel event once per 1 MB block — so an upload that was
cancelled keeps sending block after block until the loop comes round.

**Uploading a media entry while the local library is unavailable** ends in a refusal that the
dialog never warned about. The Upload tab accepts a file and promises it "will be shared online
for seven days instead of copied to this computer", and Save then fails with `Online sharing
is not configured.` — the designed refusal of spec 273 (`media-library/R8`), because this
computer's Compose stack carries no `GKPS_R2_*` values (no `.env` in the checkout; the `web`
container has none). The companion is reachable again on this computer, so the normal path
works (checked on the develop stack: inspect → import → save); the unavailable path can only
work when the deployment is configured for online sharing, and the dialog should say so
before a file is chosen rather than after the operator has uploaded one.

The change is client-side JavaScript, one companion constant (the upload loop's cancel
granularity), one stylesheet rule (the Share online pending ring), and a small server-side
answer for whether online sharing is configured. No transfer API changes: the companion's
endpoints, the two-second poll cadence and the Transfers dialog stay as they are.

## User Scenarios & Testing

### US1 — Saving a media entry shows its live progress on the Save button, from the press (P1)

**Why this priority**: the owner's second concern and the widest surface — every media entry
save that carries a file passes through it, the local library path and the online path alike.
**Independent Test**: open New media (or Edit media), choose a file (the drop area reads
`Checking…` until the file is shown), press Save and watch the Save button: within one frame
it reads a working label and never reads `Save` again while the save runs — `Uploading… N%`
as bytes move on the companion import as on the online path, `Saving…` otherwise; the Cancel
button is disabled and a backdrop click or Escape does nothing (the save cannot be
cancelled), and the chosen file cannot be replaced (the Choose another file buttons, the file
input and the Media Library picker rows are disabled, a drop is ignored); on failure the
button reads `Save` again and the error dialog names the cause; on success the modal closes.

**Acceptance scenarios**

1. **Given** the New media dialog, **When** a file is chosen and the companion is inspecting
   it, **Then** the drop area shows the file's name with a `Checking…` state (not the idle
   prompt) and the Save button is disabled until the file appears as selected.
2. **Given** the New media dialog with the file chosen, **When** Save is pressed, **Then**
   before any request is awaited the Save button is disabled and its label is a working label
   (never `Save` again while the save runs).
3. **Given** the Save press with the companion reachable, **Then** the button reads
   `Uploading… N%` as the bytes go to `/v1/import` (the label the online path already shows
   today), then `Saving…` for the registration step, and the modal is visibly working
   throughout — no dialog, overlay or progress bar is added.
4. **Given** the online path with progress, **Then** the button reads the same
   `Uploading… N%` during the PUT, and `Saving…` before the PUT starts and for the completion
   step.
5. **Given** an upload whose length is not computable, **Then** the button reads `Saving…`
   and stays disabled, with no percentage.
6. **Given** the saving state showing, **When** the dialog's Cancel is clicked, the modal's
   backdrop is clicked or Escape is pressed, **Then** nothing happens: the Cancel button is
   disabled, no cancel-upload confirmation opens, the modal stays open and the save continues
   to its end.
7. **Given** the upload or the save fails, **When** it ends, **Then** the button reads `Save`
   and is enabled again, the existing error dialog names the cause, and the chosen file is
   intact.
8. **Given** the upload and the save succeed, **Then** the modal closes and the entry appears
   as today.
9. **Given** an entry edited to replace its file, **Then** the same button progress shows while
   the replacement uploads, and the same check state after choosing the replacement.
10. **Given** the saving state showing, **When** the operator clicks a Choose another file
    button, drops a file on the drop area or clicks a Media Library picker row, **Then** the
    chosen file is not replaced: the Choose another file buttons and the file input are
    disabled, the drop is ignored, the picker rows are disabled, the button keeps its progress
    label, and the save runs to its end with the same file.

### US2 — Share online answers at once, before the transfer starts (P1)

**Why this priority**: the owner's third concern, first half — the button that "freezes after
you click it and only turn into the upload progress after the upload actually starts".
**Independent Test**: on the Media Library page, click Share online on a row and watch the
row: an indefinite upload progress appears immediately, before the server answers, and turns
into the determinate ring once the transfer is active.

**Acceptance scenarios**

1. **Given** a local file row showing Share online, **When** the button is clicked, **Then**
   the row shows an indefinite upload progress indicator in the same slot before any network
   answer arrives, and a second click in that state starts nothing.
2. **Given** the share request succeeds and the companion starts the transfer, **Then** the
   indicator becomes the determinate progress ring whose arc follows the transfer's
   `bytes_done` against its size.
3. **Given** the share is refused (server error, no configuration, offline), **Then** the row
   returns to the Share online button and the existing alert names the cause.
4. **Given** the row at rest or hovered, **When** the share button turns into the progress
   indicator, **Then** the row's height, the indicator's box (the ring's 40×40) and the row's
   hover and focus rules are unchanged.

### US3 — Cancelling an upload stops it and shows at once (P1)

**Why this priority**: the owner's third concern, second half — "the cancel upload button also
kind of not working. even if you press it, the upload still continues."
**Independent Test**: with an upload active, press the ring in the row (or the stop in the
Transfers dialog): the companion sends no further block, the transfer ends cancelled, and the
row shows Share online again without waiting for the next poll.

**Acceptance scenarios**

1. **Given** an active upload, **When** its cancel control is pressed, **Then** the companion
   sends at most one more small chunk (≤ 64 KB) and marks the transfer `cancelled`.
2. **Given** the same press, **Then** the control answers the press at once (it disables) and
   the row shows the Share online button again as soon as the cancellation is known, without
   waiting for the next two-second poll.
3. **Given** a poll arrives while the upload is active, **Then** the ring's progress updates in
   place: the cancel control under the pointer stays the same element.
4. **Given** the cancel request fails (companion gone, refused), **Then** the control returns
   to its active state and the failure is named.
5. **Given** an upload that has already finished, **When** cancel is pressed, **Then** nothing
   changes.

### US4 — Saving a media entry while the local library is unavailable tells the truth (P1)

**Why this priority**: the owner's first concern; it decides what the dialog promises before a
file is uploaded, and the promise it makes today is false on an unconfigured deployment.
**Independent Test**: open New media with the companion unreachable and the server without
online sharing: the dialog says so before a file is chosen; with online sharing configured,
choosing and saving still uploads to the temporary store (spec 273, `media-library/R8`).

**Acceptance scenarios**

1. **Given** the companion cannot be reached and this server has no online sharing configured,
   **When** the New media dialog opens, **Then** the Upload tab names the missing
   configuration before a file is chosen and does not promise the file will be shared online.
2. **Given** the same state, **When** a save is nonetheless attempted, **Then** the refusal
   names the missing configuration, no upload request is made and no entry is created.
3. **Given** the companion cannot be reached and online sharing is configured, **When** a file
   is chosen and saved, **Then** the file is identified in the page, uploaded to the temporary
   store and completed before the entry is saved — `media-library/R8` unchanged.
4. **Given** the companion is reachable, **Then** the local path (inspect → import → save) is
   unchanged.

### US5 — The rest of the upload surfaces keep their behaviour (P2)

**Why this priority**: the guards — the polls, the Transfers dialog and the ordinary row at
rest must not move while the three states above are added.
**Independent Test**: with the change in place, the Transfers dialog draws, scrolls and
cancels as before, an idle poll still leaves the list untouched, and the ordinary row still
shows its share button, its online glyph and its days.

**Acceptance scenarios**

1. **Given** the connected list idle, **When** poll cycles pass unchanged, **Then** no row
   rebuilds and nothing blinks (`media-library/R10`).
2. **Given** the Transfers dialog with an active upload, **When** its stop button is pressed,
   **Then** the transfer cancels as US3 describes.
3. **Given** an available-online file, **Then** its row still shows the available-online glyph
   with its remaining-days count, and no upload control.

### Edge Cases

- **When** Save is pressed and the file is already in the library (a reused identity), **Then**
  no bytes move and the button reads `Saving…` briefly (registering) then the save finishes as
  today.
- **When** the fill-in is reopened with its settled file (no bytes to move), **Then** the button
  is not relabelled; the save proceeds as today.
- **When** the saving state is showing and the operator clicks Cancel, clicks the backdrop or
  presses Escape, **Then** the save continues and the button keeps its progress label; when
  the save ends — success closes the modal; failure returns it with the Save button at `Save`
  — the Cancel button is enabled again and the modal closes normally.
- **When** a file is being checked after choosing (`Checking…`) and the operator closes the
  modal, **Then** the check is abandoned as today (`cancelUpload`) — the non-cancellable rule
  covers the save, not the check.
- **When** a second file is chosen while a check is running, **Then** the first check is
  abandoned (`cancelUpload`) and the drop area shows the latest file's `Checking…` state.
- **When** the chosen file is dropped on the drop area, **Then** the same `Checking…` state
  shows as for a file chosen by the button.
- **When** the saving state is showing and a file is dropped on the drop area, a Choose another
  file button is clicked or a Media Library picker row is clicked, **Then** nothing changes —
  the drop is ignored, the buttons and rows are disabled, the chosen file stays, and the save
  continues to its end. When the save ends — success closes the modal; failure returns it with
  the chosen file intact — those controls are enabled again.
- **When** the chosen file is replaced during the check (`Checking…`) by choosing another file,
  **Then** the first check is abandoned as today — the non-replaceable rule covers the save,
  not the check.
- **When** two rows are uploading at once, **Then** each row shows its own ring and both can be
  cancelled independently.
- **When** a share is clicked and the row leaves the list (the file was removed meanwhile),
  **Then** no error is raised and the transfer, once started, still shows in Transfers.
- **When** the companion is unreachable and the operator picks a file, **Then** the in-page
  identification still runs as today (spec 273); only the promise before choosing and the
  configuration check change.
- **When** `prefers-reduced-motion: reduce` is set, **Then** the Share online ring's pending spin stops and the percentages still update.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | While a media entry save moves bytes (companion import or online store) or registers the identity, the Save button of the entry modal SHALL be disabled and its own label SHALL show the saving state — no separate dialog, overlay or progress bar is added to the modal, and the rest of the modal behaves as today. | new: `media-library` |
| FR-002 | From the moment Save is pressed — before any request is awaited — the Save button SHALL be disabled and its label SHALL change to a working label that names the current phase and stays live until the dialog closes; it SHALL NOT read `Save` again while the save runs. The label SHALL read `Uploading… N%` (N the whole-number percentage of bytes sent against the file size) while the browser reports bytes against a total — on the companion import as on the online path — and `Saving…` for every phase without a total (before the bytes start, the register and begin requests, the registration step after the bytes, the final save). | new: `media-library` |
| FR-003 | While a media entry save is running (from the Save press until it ends) the modal SHALL NOT be cancellable: its Cancel button SHALL be disabled, a click on the modal's backdrop SHALL do nothing, Escape SHALL do nothing, and the cancel-upload confirmation (`#mediaCancelUploadDialog`) SHALL NOT open for a media entry save. When the save ends — success closes the modal; failure returns it editable with the Save button back at `Save` — the Cancel button SHALL be enabled and the modal's normal closing rules SHALL apply again. This modifies `media-library/R8`'s rule that closing the dialog during a transfer asks for confirmation first. | `media-library/R8` |
| FR-004 | On failure the Save button SHALL read `Save` and be enabled again, the existing error dialog SHALL name the cause, and the modal SHALL keep the chosen file; on success the modal SHALL close with the save, the entry appearing as today. | new: `media-library` |
| FR-005 | The button progress SHALL show on both the new and the replace-file (edit) save, and SHALL NOT relabel the button when the save moves no bytes (a settled fill-in saved unchanged). | new: `media-library` |
| FR-006 | Clicking Share online SHALL replace the row's share button with an indefinite upload progress indicator before any network answer arrives; the indicator SHALL occupy the same control slot and the same box as the determinate ring it becomes (`.media-handoff__ring`, 40×40 in the shipped stylesheet), take no row height (the cloud cell is `min-height: 40px`), keep the row's hover and focus rules, and ignore further clicks while it shows. | new: `media-library` |
| FR-007 | When the companion reports the transfer for that file as `active`, the indicator SHALL become the determinate progress ring driven by the transfer's `bytes_done` against its size. | `media-library/R9` |
| FR-008 | When the share is refused or fails, the row SHALL return to the Share online button and the existing alert SHALL name the cause. | `media-library/R11` |
| FR-009 | A poll that only advances an active upload's `bytes_done` SHALL update that row's progress in place: the cancel control under the pointer SHALL stay the same element, and the row SHALL NOT be rebuilt while its upload state is unchanged. | `media-library/R10` |
| FR-010 | Pressing an upload's cancel control (the ring in the row, or the stop button in the Transfers dialog) SHALL cancel the transfer in the companion, which SHALL observe the cancellation after sending at most 64 KB more of the file and mark the transfer `cancelled`. | `media-library/R9` |
| FR-011 | The cancel control SHALL answer the press at once (disabled, a cancelling state), and the row SHALL show the Share online button again as soon as the cancellation is known, without waiting for the next poll. | `media-library/R9` |
| FR-012 | When the cancel request fails, the control SHALL return to its active state and the failure SHALL be named. | new: `media-library` |
| FR-013 | When the companion cannot be reached and this server has online sharing unconfigured, the media entry dialog SHALL name the missing configuration in the Upload tab before a file is chosen, SHALL NOT promise that the file will be shared online, and a save attempt SHALL be refused with that cause, making no upload request and creating no entry. | `media-library/R8` |
| FR-014 | When the companion cannot be reached and online sharing is configured, the existing fallback SHALL run unchanged: identify in the page, register, upload to the temporary store, complete, then save the entry. | `media-library/R8` |
| FR-015 | When the companion is reachable, the local path (inspect → import → save) and every other reading of the row SHALL be unchanged. | `media-library/R8`, `media-library/R9` |
| FR-016 | The companion's transfer endpoints, the two-second poll cadence and the Transfers dialog's drawing and behaviour SHALL NOT change; an upload cancelled from Transfers SHALL cancel as FR-010 describes. | `media-library/R1`, `media-library/R10` |
| FR-017 | After a file is chosen or dropped, while the file is checked (the companion's `/v1/inspect`, or the in-page identification when the companion cannot be reached), the drop area SHALL show that file's name with a `Checking…` state instead of the idle prompt, and the Save button SHALL stay disabled until the check answers; the modal SHALL NOT sit on its previous state while the app works. The check SHALL stay cancellable and replaceable as today. | new: `media-library` |
| FR-018 | While a media entry save is running (from the Save press until it ends), no control that replaces the chosen file SHALL respond: the Choose another file buttons (`[data-media-choose]`) and the file input (`[data-media-file]`) SHALL be disabled, a file dropped on the drop area SHALL be ignored, and the Media Library picker rows (`[data-media-library-list] [data-media-hash]`) SHALL be disabled; switching tabs SHALL stay possible (viewing only). When the save ends — success closes the modal; failure returns it editable with the chosen file intact — those controls SHALL be enabled again. | `media-library/R8` |

### Key Entities

- **Transfer (companion)** — `transfers` row: id, direction, sha256, name, size, bytes_done,
  status (`active` · `completed` · `cancelled` · `failed`), automatic, started_at, ended_at,
  error. Unchanged; FR-010 changes only when the running upload observes its cancel event.
- **MediaShare (Django)** — unchanged (pending → available, seven-day expiry).
- **MediaIdentity (Django)** — unchanged.
- No new entity: the Save button's progress label, the indefinite ring and the cancelling state
  are view state only.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Saving a media entry with a file shows a live working label on the Save button from the press and it tracks the bytes | E2E: sampling every 100 ms from the Save press, the first sample (within one frame) is a working label, never `Save` again while the save runs; `Uploading… N%` appears on the companion import and never decreases until the registration step, which reads `Saving…` |
| SC-002 | While the save runs, the Save button is disabled and the modal's Cancel button is disabled | E2E: Save is disabled and relabelled; Cancel is disabled the whole time the save runs |
| SC-003 | While the saving state shows, Cancel, the backdrop and Escape do nothing | E2E: Cancel is disabled; a click on the modal's backdrop and Escape leave the modal open, open no `#mediaCancelUploadDialog`, and the save runs to completion (the entry is created); once the save has ended the modal behaves as before |
| SC-004 | Share online shows an indefinite indicator before the network answers | E2E: with the share-begin response held, the row shows the indefinite indicator while the request is open (before the response is released) |
| SC-005 | The indefinite indicator becomes the determinate ring when the transfer starts | E2E: after the transfer reports active at 1024 of 2048 bytes, the ring shows 50% |
| SC-006 | Cancel stops the upload and shows at once | Unit: after the cancel event is set during a block the companion sends at most 64 KB more and the row ends `cancelled`. E2E: the control disables on the press and the row shows Share online once the cancel answers, without a poll cycle passing |
| SC-007 | A poll that advances progress keeps the cancel control's element | E2E: hold the element reference across two polls; the same node is still in the list and still the cancel button |
| SC-008 | With the companion unreachable and sharing unconfigured, the dialog says so before a file is chosen | E2E: the dialog's Upload tab shows the named cause and no promise text; a save attempt makes no request to `/media-library/cloud/` and creates no entry |
| SC-009 | The Save button carries the progress on both paths; no overlay, bar or spinner is added to the modal | E2E: the button's label is `Uploading… N%` on the companion import as on the online path; no `.editor__progress`, `.editor__loading-spinner` or saving overlay exists in the modal |
| SC-010 | After a file is chosen, the drop area shows a `Checking…` state (not the idle prompt) until the check answers | E2E: with `/v1/inspect` held, the drop area shows the chosen file's name and `Checking…` within one frame and the Save button is disabled; when the check answers the file shows selected and Save is enabled |
| SC-011 | While the saving state shows, the chosen file cannot be replaced (file picker, drop or Media Library picker) | E2E: during the save the `[data-media-choose]` buttons and `[data-media-file]` input are disabled, a dropped file is ignored, and the Media Library picker rows are disabled — the chosen file's name and the button label are unchanged and the save completes with that file; after the save ends (or fails) the controls are enabled again |

## UI/UX

Static preview at `specs/321-upload-progress-and-cancel/preview/index.html` (built from the real
`media_library.html` and `_entry_form.html` markup, real class names, and
`tokens.css` / `components.css` / `generate.css` by relative path). Numbers below are the CSS
values the preview renders with; the measured checks named beside them are for the E2E lane.

- **Layout / position**: no layout change while saving — the Save button (`.editor__save`,
  in the modal's `.editor__actions` row at the right) is the indicator; its label widens from
  `Save` to `Uploading… N%` / `Saving…` inside the existing button, right-aligned as today; no
  block, overlay, bar or second dialog is added over the modal. After a file is chosen the drop
  area (`.media-entry__drop`) shows the file's name with a `Checking…` line in the same spot
  the selected file appears, instead of the idle prompt. The row's indefinite indicator
  occupies the share control's slot at the row's right and the same box as the determinate
  ring (`.media-handoff__ring`, 40×40 in the shipped stylesheet; the cloud cell is
  `min-height: 40px`, so the row height does not change).
- **Size / spacing**: the Save button keeps its height (min-height 38px) and padding; the
  label's longer text may widen it to the left of the actions row as `Uploading… N%` already
  does today on the online path; indeterminate ring 40×40px (the same box as the determinate
  `.media-handoff__ring`; its spinner is drawn by an 18×18 `::after`, 2px stroke in `--divider`
  with a `--focus` head), row height unchanged.
- **Colour / typography**: existing tokens only — the Save button's own `--active-bg` /
  `--active-ink` and its existing disabled opacity; ring stroke `--focus` over `--divider`.
- **States**: share button at rest → indefinite ring (animated) → determinate ring (progress
  0–100%) → cancelled → share button; drop area after choosing a file: idle prompt → chosen
  file's name with `Checking…` → the chosen file (icon, name, family · size) with the Save
  button enabled; Save button: `Save` → `Uploading… N%` (disabled) ⇄ `Saving…` (disabled,
  every phase without a total) → success (modal closes) → failure (back to `Save`, error
  dialog names the cause); the modal's Cancel button is disabled, the backdrop inert and the
  chosen file non-replaceable (the Choose another file buttons, the file input and the Media
  Library picker rows are disabled; a drop is ignored) for the whole saving state (no
  cancel-upload confirmation opens). Under
  `prefers-reduced-motion: reduce` the ring's pending spin stops; the percentages still update.
- **Motion**: the ring's rotation is a continuous spin (linear, ~800ms per turn, matching the
  existing `editor-load-spin`); the determinate arc is driven by `--progress` exactly as the
  existing ring is; the button's label text updates with each progress event (and immediately
  on the press); nothing else moves — no layout shift.
- **Responsive**: the ring is 40×40 at every width (the shipped `.media-handoff__ring` rule),
  and the button label behaves as today's `Uploading… N%` does on the phone-width modal — the
  modal's phone layout is unchanged.

## Assumptions

- The refusal the owner saw with the library unavailable is the unconfigured one (`Online
  sharing is not configured.`, HTTP 503): the develop Compose stack on this computer has no
  `GKPS_R2_*` values and no `.env`. If the message was different (for example `The online
  upload could not be completed.` with R2 configured), FR-013/FR-014 change to match and the
  bucket's CORS rule for the origins in use (spec 273, finding A2) becomes the cause.
- The local Compose stack is left unconfigured for online sharing; with `GKPS_R2_*` set, the
  spec 273 fallback is expected to run without code changes (FR-014).
- The owner's gate-1 answers (2026-12-29) settled the shape: a nested saving dialog was asked
  for first, then withdrawn, then an in-modal bar, then withdrawn — then "no, use the current
  progress on the button" — and then, seeing that production's modal sits still on Save and
  the button indicator never shows: "the modal stales when i click the save button while the
  app doing something i dont know what. and the upload indicator on the button does not show".
  So the saving state is the Save button's own label — `Uploading… N%` while bytes move on
  the companion import and the online PUT alike, `Saving…` for every phase without a total —
  and it must actually show: the label changes in the same frame as the press, before any
  request is awaited (FR-002); no dialog, overlay, bar or spinner is added, and the rest of
  the modal behaves as today.
- The percentage on the companion import is the browser's own upload progress against the
  file's size: the import request must be one the browser can report progress for (the XHR's
  `upload.onprogress`, as the online path already uses) — a `fetch` body reports nothing, so
  the import changes from `fetch` to XHR or an equivalent with progress; a Plan decision.
  The label reads `Saving…` for every phase that has no total.
- The `Checking…` state after choosing a file is a line of text in the drop area (the chosen
  file's name plus `Checking…`, with the existing drop-area styling); it needs no new
  component. The word "Checking…" is the spec's name for the state; the Plan/Implement may
  word it as `Checking…` and the checklist pins the behaviour (a working state in the drop
  area, Save disabled), not the exact characters.
- What "immediately" means: the working label is set synchronously in the Save press handler
  (and in the choose handler), before the handler awaits its first request — measured by a
  sampling probe that reads the button text within 100 ms of the press.
- The owner's "no spinner" remark (gate 1, 2026-12-29) applied to the withdrawn dialog; with the
  progress on the button the label text is the indicator (no spinner is added to the button).
- The save cannot be cancelled (owner, gate 1, 2026-12-29: "the save process should not be
  cancelable. disable the cancel button and the modal's overlay click while saving the
  media/file"): "while saving" means from the Save press until the save ends (success,
  failure, or the companion's answer). The dialog cannot be closed while it runs — Cancel is
  disabled, the backdrop click and Escape do nothing — and `#mediaCancelUploadDialog` no
  longer opens for a media entry save (its rule in `media-library/R8` is modified). The
  `Checking…` state after choosing a file stays dismissible as today (closing then abandons
  the check). The row's upload-cancel control and the Transfers dialog's stop (US3) are
  untouched: they cancel a Share online transfer, not a media entry save.
- The chosen file cannot be replaced while saving (owner, gate 1, 2026-12-29: "also prevent
  them from replacing the files (either from file picker or media library picker)"): during
  the save the Choose another file buttons and the file input are disabled, a file dropped on
  the drop area is ignored, and the Media Library picker rows are disabled; switching tabs
  stays possible (viewing only). "While saving" is the same span as for the non-cancellable
  rule (from the Save press until the save ends). The `Checking…` state and the ordinary
  editing state before Save stay as today — a second file chosen then replaces the first.
- The cancel control in the Media Library row and the stop button in the Transfers dialog stay
  two separate controls doing the same cancellation; only the row's own behaviour is extended.
- The 64 KB bound is the largest chunk the companion sends without checking its cancel event;
  the exact chunk size is a Plan decision within that bound.
- The dialog asks the server whether online sharing is configured when it opens (one small
  request); a failure to answer is read as unconfigured only when the server names it so.
- No capability gains a new user-visible surface beyond these three; the Transfers dialog,
  the share row's online glyph and the seven-day expiry are untouched.

## Clarifications

### Session 2026-12-29

- Q: What did the media entry dialog say when the local library was unavailable and Save was
  pressed? → SKIPPED at Specify; assumed the unconfigured refusal (`Online sharing is not
  configured.`), recorded above as the first assumption.
- Q: Should the saving progress replace the form inside the dialog or open over it? → owner at
  gate 1 (2026-12-29, after seeing the previews), in order: "make the saving media dialog open
  as a nested dialog on top of the media entry modal" → "remove the progress indicator in
  saving media dialog and make the progress bar full width" → "i take back the saving media
  dialog. i wanna use the current ones but with revamped ux" → "no, use the current progress
  on the button" → then, after finding production's Save button shows nothing: "the modal
  stales when i click the save button while the app doing something i dont know what. and the
  upload indicator on the button does not show". Final shape: the Save button's own label
  carries the progress and must actually show — a working label in the same frame as the
  press, `Uploading… N%` on the companion import and the online PUT, `Saving…` otherwise — and
  choosing a file shows a `Checking…` state in the drop area; and then "the save process
  should not be cancelable. disable the cancel button and the modal's overlay click while
  saving the media/file" — while saving the Cancel button is disabled and the backdrop click
  and Escape do nothing (the cancel-upload confirmation no longer opens for a media entry
  save); and then "also prevent them from replacing the files (either from file picker or
  media library picker)" — while saving the chosen file cannot be replaced (the Choose another
  file buttons, the file input and the Media Library picker rows are disabled; a drop is
  ignored); no dialog, overlay, bar or spinner is added; the rest of the modal behaves as
  today. FR-001–FR-005, FR-017, FR-018, US1, SC-001–SC-003, SC-009, SC-010, SC-011, UI/UX, the
  preview and the checklist were revised to this shape.
- Q: Does cancel need to also cover the `media-entry.js` online upload's own XHR? → BEFORE:
  assumed yes, through the cancel-upload confirmation (its `xhr.abort()`). SUPERSEDED by the
  owner's gate-1 answer of 2026-12-29: the save is not cancellable — Cancel is disabled and
  the backdrop click and Escape do nothing while saving (FR-003), so no abort path is offered
  for a media entry save.
- Q: What happens to the existing cancel-upload confirmation (`#mediaCancelUploadDialog`) for a
  media entry save? → owner, gate 1 (2026-12-29): "the save process should not be cancelable.
  disable the cancel button and the modal's overlay click while saving the media/file". It no
  longer opens for a media entry save; the dialog itself stays in the page (its markup is not
  removed) and the Transfers dialog / Share online cancel (US3) are untouched.
- Q: Can the chosen file be replaced while the save runs? → owner, gate 1 (2026-12-29): "also
  prevent them from replacing the files (either from file picker or media library picker)". No
  — the Choose another file buttons and the file input are disabled, a drop is ignored and
  the Media Library picker rows are disabled (FR-018); tab switching stays possible.
- Gate 1 (2026-12-29): answers in order — "can you show me some previews first?" (previews
  shown); "make the saving media dialog open as a nested dialog on top of the media entry
  modal" (nested dialog, withdrawn next); "remove the progress indicator in saving media
  dialog and make the progress bar full width" (withdrawn next); "i take back the saving media
  dialog. i wanna use the current ones but with revamped ux" (in-modal bar, withdrawn next);
  "no, use the current progress on the button"; then "the current productionthe modal stales
  when i click the save button while the app doing something i dont know what. and the upload
  indicator on the button does not show" (button label shows at every phase, from the press);
  then "the save process should not be cancelable. disable the cancel button and the modal's
  overlay click while saving the media/file" (FR-003, US1 scenario 6, SC-002, SC-003, UI/UX
  states and assumptions revised — the save cannot be cancelled); then "also prevent them
  from replacing the files (either from file picker or media library picker)" (this revision:
  FR-018, US1 scenario 10, SC-011, edge cases, UI/UX states and assumptions revised — the
  chosen file cannot be replaced while saving). Slice stays Draft, gate 1 re-asked.
- Implementation note (2026-12-30): the shipped `.media-handoff__ring` rule at the end of
  `components.css` sets the ring to 40×40 at every width (the 36px rule earlier is overridden),
  so the pending ring and the determinate ring share that 40×40 box; the spec's size wording
  (FR-006, US2/AC4, UI/UX) was corrected to the measured box, and the cloud cell's
  `min-height: 40px` keeps the row height unchanged.
- Gate 1 acceptance (2026-12-29): the owner chose "Accept — go on to plan it" on the revised
  spec (progress on the Save button from the press, `Checking…` after a file is chosen, the
  save non-cancellable, the chosen file non-replaceable while saving). Status set to Accepted;
  the slice moves to Plan.
