# media-library

**capability**: `media-library`
**last folded**: 2026-12-29
**slices**: `321-upload-progress-and-cancel`, `304-media-row-preview-focus`, `293-in-place-list-updates`, `285-share-unregistered-media`, `284-media-link-download`, `283-library-poll-blink`, `282-media-row-hover-preview`, `273-upload-media-without-companion`, `270-softer-scrollbars`, `265-emf-cell-backgrounds`, `239-media-filter-pill-hover`, `182-host-font-detection`, `152-transfer-scrollbar-edge`, `149-transfer-separator-seam`, `166-slides-render-fidelity`

The local Media Library and the companion's transfer dialog. This file starts at spec 149: no
media-library capability existed while the slices that built the surface landed (113, 117, 118), so
their requirements are not folded here and the tree begins with the transfer dialog's drawing rules.

**Known split, not yet resolved.** Spec 146's age grouping of this dialog folded into
`reading/R22`–`R23` because this file did not exist when it landed, so the Media Library's behaviour
currently lives in two capabilities. Moving those requirements here (renumbering them, or leaving
`R<n>` in place as a cross-reference) is its own decision and is left to the pass that next touches
the library.

### R1 — The Transfers dialog draws each boundary once, scrolls inside its own frame, and its bar is the dialog's edge

At the boundary between the transfers that finished in the current session and the older ones, the
dialog SHALL draw exactly one line: 2px in `--divider`, 9px from the text above it and 9px from the
text below it. Every other row boundary SHALL remain a single 1px `--divider` border.

When the rows are taller than the dialog's `max-height`, the list SHALL be the element that scrolls,
the `Transfers` title SHALL stay in place above it, and no row SHALL paint outside the dialog: at the
end of the scroll the last row's border sits 22px above the dialog's own border. A list short enough
to fit SHALL take the dialog's natural height and show no scrollbar; its flat 3px lane stays
reserved inside its padding, so no row moves when it starts or stops scrolling (modified
2026-12-10 by `270-softer-scrollbars`).

The list's scroll area SHALL span the dialog's inner box on the right and the bottom: its scrollbar
paints against the dialog's right border with no canvas between them, and its lane ends at the
dialog's bottom border. The rows, the title, the age headings and the list's top SHALL NOT move, and
the bar SHALL keep the app's shared drawing — flat 3px, `--scroll-thumb`, rounded, no stepper buttons (modified 2026-12-10 by `270-softer-scrollbars`). The
dialog SHALL clip its content to its rounded border, so the bar's bottom end is cut by the 12px corner
instead of painting over it.

**Scenarios**

- **Given** nine transfers, two of which finished after this session started, **When** the dialog is
  opened from the rail, **Then** the boundary between them is one 2px line with 9px above and below
  and no second line within 20px of it.
- **Given** fifteen completed transfers, **When** the dialog is opened, **Then** the list scrolls, the
  title stays in place, and nothing paints outside the dialog.
- **Given** a dialog opened from the Media Library's own Transfers button, or one holding an active
  transfer, **Then** no session divider is drawn and every boundary is a 1px border.
- **Given** fifteen completed transfers scrolled to their end, **Then** the bar's right edge is against
  the dialog's right border and its bottom meets the bottom border, cut by the corner radius, with the
  last row still 22px above the dialog's border.
- **Given** the same dialog, **Then** every row's text, an age heading and the title sit on the x they
  sat on before, and the list's top is still 14px below the title.

### R2 — A converted deck keeps the deck's own layout

A PowerPoint file SHALL be converted by an Impress that places text where the deck places it — 25.2 or
newer — and each family a deck names SHALL be drawn in a proportional face: `Calibri` and `Calibri
Light` in Carlito, `Cambria` in Caladea, `Arial` in Liberation Sans, `Arial Narrow` in Liberation Sans
Narrow, `Times New Roman` in Liberation Serif, `Courier New` in Liberation Mono — unless the computer
that converts has the family itself, in which case that family SHALL be the one drawn: the mapping is
a fallback, never an override. A family with no free
metric equivalent SHALL be drawn in a proportional substitute, and no proportional family SHALL be
drawn in a monospaced one. A build of the image SHALL fail when one is. The conversion command, its
120-second ceiling, its 2 GB memory and 400 MB file limits and its private LibreOffice profile SHALL
stay as they are. (spec 166; modified by spec 182)

**Scenarios**

- **Given** a deck set in Calibri and Times New Roman, **When** it is converted, **Then** every word on
  its pages lands within 1 pt of the same deck converted by LibreOffice 25.2 with the same mapping, and
  no page embeds a monospaced face.
- **Given** the reported bulletin of 16 slides, **When** page 1 is converted, **Then** its title ink
  measures 477 × 199 px at 96 dpi — the reference's own box — and page 3's words are within 0.7 pt.
- **Given** the same deck's offering page, **When** its band is converted, **Then** the band holds five
  words, each amount on its label's line at x 475.45 and x 785.56, and nothing is clipped by the edge.
- **Given** a deck that sets a run in `Courier New`, **When** it is converted, **Then** that run is still
  monospaced — the rule refuses a mono answer to a proportional request, not the face itself.
- **Given** a computer with `Calibri` installed, **When** a deck set in `Calibri` is converted, **Then**
  the real Calibri is drawn rather than Carlito, and the renderer's identity changes so a deck converted
  earlier is converted again. (spec 182)

### R3 — A derivative is named after the renderer that made it

The PDF of a deck SHALL be keyed on the renderer's identity — its LibreOffice version, its converter
revision and its font inventory — so that a rebuilt image, a newer LibreOffice or an added font produces
a new PDF on the next request, while an unchanged renderer converts a deck once and shares that one
conversion between concurrent requests. If the font inventory cannot be read, the version and the
revision SHALL still key it. (spec 166)

**Scenarios**

- **Given** a deck already converted, **When** a font is added or the LibreOffice version changes,
  **Then** the next request converts again and the page shows the new render.
- **Given** neither changes, **When** the same deck is requested twice, **Then** it is converted once.
- **Given** a derivative produced by an older renderer, **When** the new one is written, **Then** the
  library's own record — the deck's SHA, name, family, references and deadline — is unchanged.

### R8 — A media entry's file can be uploaded when the companion is unavailable

Closing the dialog while a file is being checked after choosing (the companion's `/v1/inspect`, or the in-page identification above) asks for confirmation first; confirming cancels the operation and saves nothing, declining keeps it running. A media entry **save** is not cancellable (modified 2026-12-29 by `321-upload-progress-and-cancel`): from the Save press until the save ends the dialog's Cancel button is disabled, a click on the modal's backdrop and Escape do nothing, and `#mediaCancelUploadDialog` is not opened for it; when the save ends — success closes the modal; failure returns it editable with `Save` on the button — Cancel is enabled again and the dialog's normal closing rules return. When the companion is unreachable and this server has online sharing unconfigured, the dialog SHALL say so in the Upload tab before a file is chosen rather than promising the seven-day share, and a save attempt SHALL be refused with that cause, making no upload request and creating no entry; `GET /media-library/cloud/config/` answers `{"configured": bool}` (a boolean, never a value) for that check. (spec 273; modified 2026-12-29 by `321-upload-progress-and-cancel`)

**Scenarios**

- **Given** the companion is unreachable, **When** the operator uploads a supported file in New media and saves, **Then** the entry is created pointing at the file's identity, its bytes are in the temporary store under that fingerprint, and the stage shows the entry.
- **Given** the companion is unreachable and the entry is edited, **When** a replacement file is uploaded and saved, **Then** the entry points at the new file keeping its title and position, and the old identity is untouched.
- **Given** the companion is unreachable and online sharing is unconfigured, **When** the operator saves, **Then** the refusal names the missing configuration, the dialog stays open with the file chosen, and no entry is created.
- **Given** a companion-free upload no companion fetches within seven days, **When** the temporary copy expires, **Then** the entry shows the existing missing-file state, and uploading the same bytes again restores it.
- **Given** a file being checked after choosing, **When** the operator tries to close the dialog, **Then** a confirmation asks first; confirming abandons the check and saves nothing, declining keeps it running.
- **Given** a media entry save in flight, **When** the operator clicks Cancel, clicks the modal's backdrop or presses Escape, **Then** nothing happens — Cancel is disabled, no confirmation opens and the save runs to its end; once it ends the dialog closes (success) or returns editable with `Save` on the button (failure). (modified 2026-12-29 by `321-upload-progress-and-cancel`)
- **Given** the companion is unreachable and online sharing unconfigured, **When** the New media dialog opens, **Then** the Upload tab names the missing configuration before a file is chosen, no upload request is made and no entry is created; with online sharing configured the fallback above still runs unchanged. (modified 2026-12-29 by `321-upload-progress-and-cancel`)

### R4 — The converter draws the faces the computer has, and the folder an operator adds

The companion SHALL read two host sources, re-scanned when it starts: the computer's own font
directories, mounted read-only under `/usr/share/fonts/host`, and the operator's directory, mounted
read-only at `/usr/share/fonts/operator` from `GKPS_FONTS_DIR` (default `.fonts/` inside the checkout).
A face from either source SHALL join the renderer's inventory without rebuilding the image or changing
code. When one family exists in both, the operator's copy SHALL be the one drawn. A source the Docker
daemon cannot read SHALL be skipped and named, never mounted as an empty directory. Absent or empty,
the companion SHALL convert exactly as it does without it. (spec 166; modified by spec 182)

**Scenarios**

- **Given** a font file in that directory, **When** the companion starts, **Then** the family is
  available to the converter and the identity changes, so a deck converted before it is converted again.
- **Given** no such directory, **When** the companion starts, **Then** it starts as before and the
  substitute faces are used.
- **Given** a computer with the face installed, **When** the launcher mounts that computer's font
  directories beside the operator's, **Then** the face joins the inventory and wins over the image's
  substitute. (spec 182)
- **Given** a directory the Docker daemon cannot read, **When** the launcher runs, **Then** it is
  skipped and named, and a start that mounted nothing visible is reported. (spec 182)

### R5 — The companion manages this computer's origins on its own page

The companion SHALL serve a configuration page on its own loopback address (`http://127.0.0.1:63174/`)
that manages the origins this computer accepts: the operator adds, edits and deletes recorded origins
on the page under the exact-origin grammar with the first broken rule named under the form, a
duplicate is refused as both an add and an edit, and a deletion renumbers the list. The local seeds
(`http://localhost:<WEB_PORT>` and `http://127.0.0.1:<WEB_PORT>`) SHALL be shown read-only. The
companion SHALL enforce the union of the seeds and the recorded set on every request; a request from
an origin outside it SHALL be refused with a message naming the page and no CORS header, and the web
app SHALL surface that message in its local-media status popup when present. The recorded set SHALL
live in the companion's volume — it survives a restart — and removing the volume removes it. The
page SHALL also list the font directories the converter sees with each one's family count, and say
outright when none is found. The page and its endpoints SHALL be bound to the loopback host and the
page's own origin, with no media token. (spec 192)

**Scenarios**

- **Given** a fresh start with nothing recorded, **When** the page is opened, **Then** the empty
  state is said outright beside the read-only local seeds and the font directories with their counts.
- **Given** an origin typed with a path or trailing slash, **When** it is added, **Then** the first
  broken rule is named under the form and nothing is recorded.
- **Given** a valid origin recorded, **When** the companion restarts, **Then** the set is still
  recorded and enforced.
- **Given** the operator edits a recorded row inline, **When** they press Discard or click outside
  the field, **Then** the edits are discarded and the row keeps its origin.
- **Given** a recorded origin deleted, **When** the list is shown, **Then** the remaining rows are
  renumbered from one.
- **Given** a browser origin that is neither a seed nor recorded, **When** it uses the companion,
  **Then** it is refused with the page-naming message and the web app's status popup shows it.
- **Given** a computer whose font mounts are all empty, **When** the page is opened, **Then** the
  fonts section says no font directory was found. (spec 192)

### R6 — The Media Library's unpressed filter pills answer the pointer

The Media Library's file-type filter pills and the Unused pill SHALL take a `--focus` border
and an `--icon-hover-bg` fill while hovered — the same pair the sort and icon buttons in
that filter row already use. A pill with `aria-pressed="true"` SHALL keep its accent fill,
text and border while hovered. The change SHALL alter no box geometry, label colour,
focus-visible outline, separator dot or filter behaviour, and no surface outside those
unpressed pills SHALL change. (spec 239)

**Scenarios**

- **Given** the Media Library page with no filter selected, **When** the pointer moves over any
  of the six pills, **Then** that pill's border reads `--focus` and its fill `--icon-hover-bg`,
  in both themes.
- **Given** a hovered pill, **When** the pointer leaves it, **Then** its transparent fill and
  `--divider` border return, with no transition or added motion.
- **Given** a pressed pill, **When** it is hovered, **Then** its background, border and text
  colours are identical to its resting values.
- **Given** a pill at rest, hovered or pressed, **When** its box is measured at 1440px, **Then**
  it stays 63.36 × 30 px and the keyboard focus-visible outline stays 2px with 2px offset. (spec 239)

### R7 — A converted deck keeps the cell fills its EMF pictures paint

Before a deck reaches the converter, each EMF it carries — a `ppt/media/*.emf` part of a
`.pptx`, or an EMF blip inside a `.ppt`'s OLE container — SHALL be tested against the patch
contract: a record chain that parses cleanly to the end of the file, at least one `ExtTextOut`,
every one of them under an effective background mode of TRANSPARENT with no `ETO_OPAQUE` and
the rectangle `(0, 0, -1, -1)`, and one background colour uniform across all of them. An EMF
that qualifies SHALL have every `SETBKMODE` value that reads TRANSPARENT set to OPAQUE — a
four-byte value change per record, with no record, offset or size altered — and every byte of
the deck outside that EMF's data (plus, for a `.pptx`, the archive checksum fields that cover
it) SHALL reach the converter unchanged. An EMF that does not qualify, a record stream that
cannot be parsed, a container that cannot be opened, or a patched stream whose recompression
does not fit the space the file gives it SHALL reach the converter unchanged, and a patch step
that cannot run SHALL NOT fail the conversion. The patch SHALL run only on the temporary copy
on the way to the converter; the stored file in the library and its SHA SHALL remain untouched.
The converter's revision SHALL change with this behaviour so every derivative converted before it
is converted again on its next request, while an unchanged converter still converts a deck once
and shares that one conversion between concurrent requests. Nothing else changes: the conversion
command, its 120-second ceiling, its 2 GB memory and 400 MB file limits and its private profile;
the library's own record for a deck; the projector's painting and fitting; routes, payloads, the
upload and transfer flow. (spec 265)

**Scenarios**

- **Given** a deck whose EMF picture carries qualifying `ExtTextOut` runs under a uniform
  TRANSPARENT background, **When** it is converted, **Then** the derived PDF carries those fills
  and the stored deck bytes and SHA are unchanged.
- **Given** a binary `.ppt` deck whose EMF blip qualifies the same way, **When** it is converted,
  **Then** its derived PDF carries the fills and every byte outside the patched record span is
  unchanged.
- **Given** a deck with no EMF picture, or an EMF that fails the contract (OPAQUE mode,
  `ETO_OPAQUE`, differing colours, non-empty rectangle, no `ExtTextOut`, or an unparseable
  stream), **When** it is converted, **Then** that part reaches the converter byte-identical and
  the conversion proceeds.
- **Given** a derivative converted before this change, **When** the next request arrives after the
  revision changes, **Then** the deck is converted again once and the library's record is
  unchanged.

### R9 — A file row's buttons sit together, show on hover or focus, and the row opens the file's preview

A Media Library file row SHALL grid as file icon, main cell and one actions group; the cloud
control (share online, cancel upload, or the available-online glyph with its remaining-days
count) and the remove button SHALL sit side by side at the row's right, 36×36px on one line,
and the row SHALL take no extra height from them. The row's buttons SHALL paint at opacity 0
with no pointer response at rest — their space reserved, so nothing moves — and SHALL appear
on row hover or while the row holds keyboard focus, and SHALL be painted outright where there
is no hover to reveal them with. Quiet focus restored after a modal closes (the
`focus-restore-quiet` contract, spec 058) SHALL NOT by itself paint them — a row whose
pointer-opened Preview has closed shows its buttons again only on hover or real keyboard
focus, while a keyboard-opened Preview returns visible focus to the row itself with its
buttons painted (modified 2026-12-16 by `304-media-row-preview-focus`). A hovered row SHALL take the `--icon-hover-bg` fill; an
unused row SHALL keep its 3px left border while hovered. The available-online glyph and its
days SHALL stay painted at rest. A protected file's remove button SHALL stay hidden and
disabled, hovered or not. The cloud control's box SHALL also carry the upload states (modified 2026-12-29 by `321-upload-progress-and-cancel`): a Share online click shows an indefinite ring in that slot at once, the determinate cancel ring follows when the transfer is active, and a pressed cancel shows a disabled cancelling ring until the companion acknowledges the cancel — each in the same 40×40 box as the ring, with the row's height unchanged.

Clicking a row outside its buttons and service-use links, or pressing Enter/Space on the
focused row, SHALL open the entry Preview dialog (`#previewModal`) with that file's payload —
its filename as title and its SHA-256 under the family's image, audio, video, PDF or slides
host — with the dialog's existing sizing, loaders, unavailable states and close rules. A
click on any button or service-use link inside the row SHALL NOT open the preview.

The list SHALL be one keyboard stop: the focused row carries `tabindex="0"`, every other row
`tabindex="-1"`; Arrow Up/Down and Home/End SHALL move focus and the stop between rows; Tab
from a row SHALL enter that row's action buttons — the only row whose buttons are Tab stops —
walked with Arrow Left/Right and Home/End; service-use links SHALL keep their own stops,
after the focused row's actions. This supersedes `reading/R81`'s per-row actions stop for
this list only. (spec 282)

**Scenarios**

- **Given** the Media Library with files listed, **When** a row is measured at 1440px or
  390px, **Then** its cloud and remove buttons sit side by side, 36×36px, centres level, and
  the row is no taller for them.
- **Given** a row at rest, **When** the pointer hovers it, **Then** the row takes the
  `--icon-hover-bg` fill, its buttons paint and answer the pointer, and no box moves; an
  unused row keeps its 3px left border under the fill.
- **Given** a row reached by Tab, **When** it takes focus, **Then** its buttons appear; on a
  touch device with no hover they are shown outright.
- **Given** a row clicked to open its Preview, **When** the Preview closes and the pointer
  leaves the row, **Then** its buttons return to opacity 0 with no pointer response and no
  further click; **given** the row instead opened by Enter, **when** Escape closes the
  Preview, **then** the row itself holds focus, its buttons are painted, and Arrow keys walk
  rows again (modified 2026-12-16 by `304-media-row-preview-focus`).
- **Given** any family's row, **When** its icon or text area is clicked (or Enter/Space is
  pressed on the focused row), **Then** the Preview dialog opens with that file, or its
  existing unavailable state when the companion cannot serve the bytes; Escape closes it.
- **Given** a row, **When** its share, cancel-upload or remove button is clicked, or a
  service-use link is followed, **Then** that control acts and the dialog does not open.
- **Given** the list reached by Tab, **When** Arrow Down/Up is pressed, **Then** focus and
  the single stop move row to row; Tab again enters the focused row's buttons, walked with
  Arrow Left/Right, and no other row's buttons answer Tab.

### R10 — An unchanged status poll does not redraw the file list

The handoff polls the companion every 2 seconds and dispatches `media:status` on every
cycle. The Media Library SHALL redraw its file list on such an event only when the event's
`online`, `transfers`, or `files` payload differs (by serialized value) from the payload the rows
were last drawn from. An unchanged poll SHALL leave the row DOM nodes, keyboard focus and
hover exactly as they are — no rebuild, no blink. A poll that only advances an active upload's `bytes_done` SHALL update that row's ring in place (its `--progress` and aria-label) without rebuilding the row, so the cancel control under the pointer stays the same element (modified 2026-12-29 by `321-upload-progress-and-cancel`). A changed payload (a file coming
online, a file arriving in the inventory, transfer progress advancing or finishing) SHALL
redraw as before. Refresh
actions (initial load, Share, Remove, Save setting) are unaffected and still draw the
list exactly once. The poll itself, its cadence and the event's shape SHALL NOT change.

A refresh SHALL reconcile rows by `data-sha` instead of rebuilding the list: a row whose drawn
content is unchanged SHALL keep its DOM node (focus, hover and tab stops survive), a changed row
SHALL be rebuilt in its place, a new row SHALL enter at its sorted or grouped position with the
180ms enter motion (none on the first paint into an empty list), and a removed row SHALL fade out
over 150ms with its controls dead before its node goes. Neighbours of an entered or leaving file
SHALL slide with a 200ms transform-only FLIP rather than jump, and under
`prefers-reduced-motion: reduce` a removal applies instantly with no fade or slide.
(spec 283; modified 2026-12-14 by `293-in-place-list-updates`; modified 2026-12-29 by `321-upload-progress-and-cancel`)

**Scenarios**

- **Given** the connected list idle, **When** several poll cycles pass unchanged, **Then**
  the same row nodes remain — hover and focus survive, and nothing blinks.
- **Given** a file gaining an `online` deadline, **When** that status arrives, **Then** the
  list redraws and the row shows its available-online glyph.
- **Given** an active upload, **When** a poll's transfer bytes advance, **Then** that row's
  ring progress updates in place and the cancel control stays the same element, without a
  rebuild of the row (modified 2026-12-29 by `321-upload-progress-and-cancel`).
- **Given** Share, Remove or Save setting, **When** the refresh completes, **Then** the
  list is drawn exactly once; only the affected row changes, and untouched rows keep their
  nodes (a removed row's neighbours slide, per the paragraph above).
- **Given** a file imported on this computer while the page is open, **When** its inventory
  arrives, **Then** the list redraws once with the new row and no idle poll blinks.
  (modified 2026-12-13 by `284-media-link-download`)
- **Given** the connected list, **When** a file is removed and the refresh completes,
  **Then** only that row exits and leaves, the result count drops by one, and the rows it
  displaced keep their DOM nodes and slide up into its place.


### R11 — A local file can be shared before any entry registers it

Share online SHALL work for every file in the local library, including a file no saved
service entry ever referenced: the share-begin request carries the file's metadata
(SHA-256 from the URL, size, family, plain filename), and when no identity exists the
server SHALL register it under the same validation as `/editor/media/register/` before
issuing the upload permission; when one exists, supplied metadata SHALL agree with it or
the share SHALL be refused HTTP 409 naming the fingerprint conflict, and invalid metadata
SHALL be refused HTTP 400 creating nothing. A begin request with no metadata SHALL keep
the previous shape for registered files. Every refusal the share-begin endpoint controls
SHALL answer JSON `{"error": …}` (400/403/404/405/409, 503 unchanged), never an HTML error
page, and the browser readers that consume share responses SHALL tolerate a non-JSON
body by naming its HTTP status — a share failure SHALL NOT surface as a JSON parse error.
A share row with no expiry SHALL read as not live at begin-share, as it already does for
availability. Live-share idempotence, completion verification and the seven-day expiry
SHALL NOT change. (spec 285)

**Scenarios**

- **Given** a companion file with no `MediaIdentity` (never saved into an entry), **When**
  the operator clicks Share online, **Then** its identity is registered from the file's
  metadata and the signed upload permission is issued.
- **Given** a registered file, **When** Share is clicked with or without metadata,
  **Then** the share behaves as before spec 285.
- **Given** metadata whose size or family disagrees with the stored identity, **When**
  Share is clicked, **Then** the refusal is HTTP 409 `Fingerprint metadata conflicts.`
  and no upload starts.
- **Given** an unknown SHA-256 with no metadata, **When** begin is called, **Then** the
  answer is HTTP 404 JSON naming that the file is not registered on the server.
- **Given** a refusal below the view (an HTML error page), **When** the client reads it,
  **Then** the alert names the HTTP status, e.g. `Transfer unavailable (HTTP 404)`.

### R12 — A file can be added to the library from a link, downloaded in the background by the companion

The Media Library page SHALL offer an Add from link button in its header actions — disabled
while the companion is unavailable — opening a modal where the operator pastes a link, asks
for its information, and begins the download. Parsing happens companion-side and is a
preview only: a Google Drive file link or a direct HTTPS file link answers with the declared
filename, content type, and size when the host offers them (a known size over 200 MB
disables Begin with the reason shown; a Drive folder link is refused with a direction to use
a file link), and a YouTube link is extracted without downloading media bytes, answering
with the title and the automatically chosen format — the best quality (resolution, then
frame rate, then codec/container suitability, then estimated size) whose estimated total is
at most 200 MB, labelled approximate. Downloading SHALL stream to a temporary file under the
companion's control, survive the modal closing, be cancellable from Transfers, and
re-resolve its download or stream URLs at start; the Transfers dialog and rail SHALL show
each link job's service (Google Drive, YouTube, or Direct link), its source link, and its
progress (a percentage against a known or estimated total, otherwise bytes downloaded). The
streamed bytes SHALL abort the transfer as failed the moment they exceed 200 MB — the limit
is unchanged on every path — and on completion the companion SHALL decide from the bytes'
content signatures, never the declared values: a supported file is imported into the library
through the existing import path (identical bytes already present are reused) and appears in
the list without a page reload, while an unsupported or malformed result fails the transfer
with nothing saved. Separated YouTube streams SHALL arrive as one merged file, downloaded
through yt-dlp's own session. Fetched URLs SHALL be HTTPS without embedded credentials,
every redirect re-validated, and destinations resolving to private, loopback, link-local, or
reserved addresses refused. No service entry is created by this flow and no bytes pass
through Django. (spec 284)

**Scenarios**

- **Given** the Media Library connected, **When** a Drive or direct link is parsed, **Then**
  the modal shows its declared filename, type, and size (or unknown) before any download.
- **Given** a YouTube link, **When** it is parsed, **Then** the modal shows the title and the
  chosen format estimated at or under 200 MB, with no stream URLs exposed.
- **Given** Begin download and the modal closed, **When** the companion finishes a supported
  file within 200 MB, **Then** the Transfers row completes with the file's fingerprint filled
  in and the file lists in the Media Library like an upload.
- **Given** a download exceeding 200 MB, an unsupported signature, a folder link, or a
  non-public destination, **Then** the refusal is named (modal or transfer row) and the
  library is unchanged.
- **Given** the companion unavailable, **When** the page loads, **Then** Add from link is
  disabled beside the other companion-only actions.

### R13 — A media entry save shows its progress on the Save button, checks the chosen file visibly, and cannot be cancelled or have its file replaced while it runs

While a media entry save moves bytes (companion import or online store) or registers the identity, the Save button of the entry modal SHALL be disabled and its own label SHALL show the saving state — no separate dialog, overlay or progress bar is added to the modal. From the moment Save is pressed, before any request is awaited, the label SHALL change to a working label that names the current phase until the dialog closes and SHALL NOT read `Save` again while the save runs: `Uploading… N%` (whole-number percentage of bytes sent against the file size) while the browser reports bytes against a total — on the companion import as on the online path — and `Saving…` for every phase without a total. After a file is chosen or dropped, while it is checked (the companion's `/v1/inspect`, or the in-page identification when the companion is unreachable), the drop area SHALL show that file's name with a `Checking…` state instead of the idle prompt and Save SHALL stay disabled until the check answers; the check SHALL stay cancellable and replaceable. While the save runs no control that replaces the chosen file SHALL respond: the Choose another file buttons, the file input and the Media Library picker rows SHALL be disabled, a dropped file SHALL be ignored, and switching tabs SHALL stay possible; those controls SHALL be enabled again when the save ends (success closes the modal; failure returns it editable with the chosen file intact). On failure the button SHALL read `Save` and be enabled, the error dialog SHALL name the cause, and the modal SHALL keep the chosen file; on success the modal SHALL close with the entry appearing as today. The progress SHALL show on both the new and the replace-file save, and a save that moves no bytes (a settled fill-in saved unchanged) SHALL NOT relabel the button. (spec 321)

**Scenarios**

- **Given** the New media dialog with a file chosen, **When** Save is pressed, **Then** within one frame the Save button is disabled and reads a working label, never `Save` again while the save runs.
- **Given** the companion reachable, **When** the save runs, **Then** the button reads `Uploading… N%` as the bytes go to `/v1/import`, then `Saving…` for the registration; on the online path it reads `Uploading… N%` during the PUT and `Saving…` before and after it; with a length not computable it reads `Saving…`.
- **Given** a file chosen and the companion inspecting it, **When** the check is held, **Then** the drop area shows the file's name with `Checking…` and Save is disabled; a second file replaces the first; when the check answers the file shows selected and Save is enabled.
- **Given** the saving state showing, **When** Cancel is clicked, the backdrop is clicked or Escape is pressed, **Then** nothing happens (no confirmation opens) and the save continues to completion; afterward the dialog behaves as before.
- **Given** the saving state showing, **When** a Choose another file button, the file input, a Media Library picker row or a dropped file is used, **Then** the chosen file is unchanged and the save completes with it; after a failed save the controls are enabled again.
- **Given** the upload or the save fails, **Then** the button reads `Save` enabled, the error dialog names the cause and the chosen file is intact; **given** it succeeds the modal closes and the entry appears.

### R14 — Share online answers at once and turns into the transfer's own ring

Clicking Share online SHALL replace the row's share button with an indefinite upload progress indicator before any network answer arrives; the indicator SHALL occupy the same control slot and the same box as the determinate ring it becomes (`.media-handoff__ring`, 40×40 in the shipped stylesheet), take no row height, keep the row's hover and focus rules, and ignore further clicks while it shows. When the companion reports the transfer for that file as `active`, the indicator SHALL become the determinate progress ring driven by the transfer's `bytes_done` against its size. When the share is refused or fails, the row SHALL return to the Share online button and the existing alert SHALL name the cause. The handoff's `share()` SHALL return what it started — `{online: true}` when the server reported the file already online, else the transfer's job id — so the row can keep its pending state until the transfer appears. (spec 321)

**Scenarios**

- **Given** a local file row showing Share online, **When** the button is clicked while the share-begin answer is held, **Then** the row shows the indefinite ring in the share slot at once and a second click starts nothing.
- **Given** the share request succeeded, **When** the companion reports the transfer active at 1024 of 2048 bytes, **Then** the ring is the determinate cancel ring at 50%.
- **Given** the share is refused (offline, no configuration, server error), **Then** the row returns to the Share online button and the alert names the cause.

### R15 — Cancelling an upload answers at once and stops it

Pressing an upload's cancel control (the ring in the row, or the stop button in the Transfers dialog) SHALL cancel the transfer in the companion, which SHALL observe the cancellation after sending at most 64 KB more of the file (the upload loop checks its cancel event per 64 KB block; its progress row keeps a one-megabyte write cadence) and mark the transfer `cancelled`. The cancel control SHALL answer the press at once (disabled, a cancelling state), and the row SHALL show the Share online button again as soon as the cancellation is acknowledged, without waiting for the next two-second poll; when the cancel request fails, the control SHALL return to its active state and the failure SHALL be named. A poll that advances an active upload's `bytes_done` SHALL update the ring in place without rebuilding the row. The companion's transfer endpoints, the poll cadence and the Transfers dialog's drawing and behaviour SHALL NOT change; its stop button cancels as the row does. (spec 321)

**Scenarios**

- **Given** an active upload, **When** its cancel is pressed, **Then** the control disables on the press, the companion sends at most 64 KB more and marks the transfer `cancelled`, and the row shows Share online without a poll cycle passing.
- **Given** an active upload and a poll advancing its bytes, **Then** the ring's progress moves in place and the cancel element is the same node.
- **Given** the cancel request fails, **Then** the control returns to its active state and the failure is named; **given** the upload already finished, cancelling changes nothing.

### R16 — The server answers whether it can share online

`GET /media-library/cloud/config/` SHALL answer `200 {"configured": true}` when the server has online sharing configured and `200 {"configured": false}` when it has not, `405` for any other method, and SHALL name no variable, value or secret. The media entry dialog SHALL read it only when the companion cannot be reached (never on the reachable local path), and SHALL use it for R8's unconfigured wording. (spec 321)

**Scenarios**

- **Given** no `GKPS_R2_*` values, **When** the config endpoint is read, **Then** it answers `{"configured": false}`; **given** all four values, `{"configured": true}`; a POST answers `405` and the body carries no value.

