# Feature Specification: Add a media file from a link

**Slice**: `specs/284-media-link-download`
**Branch**: `feat/284-media-link-download`
**Created**: 2026-12-13
**Status**: Accepted
**Input**: "add a method option to upload a media entry from a link (lets say youtube, google drive, etc)?" — designed with the owner in conversation the same day: an Add from link button on the Media Library page opens a downloader modal (paste link, parse declared information, begin download); progress shows in the Transfers dialog with the service and source link; the companion then reads the actual file type and, if allowed, saves the file into the library. YouTube in-slice; format auto-picked at best quality estimating ≤ 200 MB; arriving over 200 MB fails the transfer.
**Demand**: `ITEM-307` (new card)
**Capability**: `media-library/R12` (new)
**Preview**: live preview at `http://127.0.0.1:8767/` — run `python3 specs/284-media-link-download/preview/probe.py` from the worktree root; the state buttons at the top switch the modal's states (fetch results are simulated in the preview; the live page after implementation is `/media-library/`).

The companion today accepts files only from the operator's disk: the media entry dialog's Upload tab sends bytes to the loopback companion (or, when it is unreachable, to the temporary online store under spec 273), and the Media Library tab picks what is already there. Operators therefore download a file elsewhere first — from a WhatsApp group, an online YouTube downloader, or Google Drive — and then upload it. This slice adds the missing source: paste a link, and the companion fetches the bytes itself, verifies them the same way it verifies an upload, and files them in the library. The entry dialog is untouched; the downloaded file is attached to entries later through the existing Media Library picker, so no entry ever points at an unidentified file.

## User Scenarios & Testing

### US1 — Add a file from a Google Drive or direct link (P1)

**Why this priority**: It removes the manual download-then-upload round trip for files already in online storage, and proves the whole modal → background download → verify → import path.
**Independent Test**: Paste a Drive file link, see its declared filename/type/size, begin, watch the Transfers dialog, and find the finished file in the Media Library list.

**Acceptance scenarios**

1. **Given** the Media Library connected to its companion, **When** the operator pastes a Google Drive file link (or a direct HTTPS file link) and asks for its information, **Then** the modal shows the declared filename, declared content type, and size when the server offers them, before any bytes are downloaded.
2. **Given** Begin download, **When** the operator closes the modal, **Then** the download continues in the companion and its progress, service name ("Google Drive" / "Direct link"), and source link show in the Transfers dialog.
3. **Given** a completed download within 200 MB whose bytes pass the companion's content-signature check, **When** the transfer finishes, **Then** the file is in the Media Library with its detected family, exactly like an uploaded file (identical bytes already present are reused, not duplicated).
4. **Given** a completed download whose bytes are not a supported family (for example an HTML login or virus-scan page), **Then** the transfer fails naming the unsupported type and no file is saved.

### US2 — Add a video from a YouTube link (P1)

**Why this priority**: Worship videos most often start as YouTube links; extracting the information before downloading is what makes a sensible preview possible there at all.
**Independent Test**: Paste a YouTube watch link, see the title and the chosen format, begin, and find the merged video file in the Media Library.

**Acceptance scenarios**

1. **Given** a YouTube link, **When** the operator asks for its information, **Then** the companion extracts the video's metadata (no media bytes yet) and the modal shows the title, duration when known, and the chosen format with its estimated size.
2. **Given** the extracted formats, **When** the companion chooses, **Then** it automatically picks the best combination estimating at most 200 MB — ranked by resolution, then frame rate, then codec/container suitability for the projector (H.264/mp4 first), then estimated size — with no manual picker in this slice, and streams that arrive separately are merged into one file before the signature check.
3. **Given** Begin download, **When** the transfer runs, **Then** fresh stream URLs are extracted at that moment (signed URLs are never persisted), progress follows the combined bytes against the estimate in the Transfers dialog, and the finished file is signature-checked and imported as in US1.
4. **Given** a private/unavailable video or a failed extraction, **Then** the refusal is named in the modal (parse) or the transfer row (download), and no file is saved.

### US3 — Unsafe or impossible links fail safely (P2)

**Why this priority**: The companion sits on the church LAN and would fetch operator-pasted URLs; a pasted link must never become a way to probe the local network or to smuggle an unbounded or undetected file into the library.
**Independent Test**: Paste a non-HTTPS link, a link with embedded credentials, a link resolving to a private address (including via redirect), a Drive folder link, and a file over 200 MB; each is refused or fails by name, and the library is unchanged.

**Acceptance scenarios**

1. **Given** a pasted URL that is not HTTPS, carries credentials, or resolves — directly or after any redirect — to a private, loopback, link-local, or reserved address, **When** it is parsed or downloaded, **Then** it is refused with a named reason and no request to the internal target is made.
2. **Given** a Google Drive folder link, **When** it is parsed, **Then** the modal refuses it and directs the operator to copy a link to the file itself.
3. **Given** the companion is unavailable, **When** the operator is on the Media Library page, **Then** the Add from link button is disabled, as the settings button already is.
4. **Given** any completed or failed link download, **Then** no service entry is created or changed by this flow: the file only joins the library and is attached to entries through the existing Media Library picker.

### Edge Cases

- **When** a server declares no size (chunked response), **Then** the preview shows the size as unknown and the streaming 200 MB cap is the binding limit.
- **When** a server misdeclares its size or type, **Then** the declared values remain a preview only; the streamed byte count and content signatures decide acceptance.
- **When** the declared or estimated size is known at parse time to exceed 200 MB, **Then** Begin stays disabled with the reason shown; **when** the size is unknown or misdeclared, **then** the download starts and fails the moment the streamed bytes pass 200 MB.
- **When** the companion restarts mid-download, **Then** the transfer follows the existing rule: marked failed ("Companion restarted"), resumable only by starting again.
- **When** the same link is begun twice while its first download is still active, **Then** the existing active job is the one shown, not a duplicate.
- **When** a declared filename is missing, unsafe (paths, control characters), or over 255 characters, **Then** a sanitized plain filename is derived (declared name cleaned, URL tail, or service-plus-title with the detected extension) and stored.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The Media Library page SHALL offer an Add from link button in its header actions, disabled while the companion is unavailable, opening a modal with a URL field, a parse action, a preview area, and a Begin download action. | `new: media-library` |
| FR-002 | Parsing a Drive or direct link SHALL return the declared filename, declared content type, and declared size (each possibly unknown), obtained companion-side; a known declared size over 200 MB SHALL leave Begin disabled with the reason shown, as SHALL a declared type the companion cannot accept (its verdict travels as `supported`: true/false, or unknown for octet-stream/missing types). Begin SHALL also open the Transfers dialog so the job is visible at once. | `new: media-library` |
| FR-003 | Parsing a YouTube link SHALL extract metadata without downloading media bytes and SHALL return the title and the automatically chosen format — best quality (resolution, frame rate, codec/container suitability, then estimated size) whose estimated total is at most 200 MB — with the size labelled approximate. | `new: media-library` |
| FR-004 | Begin download SHALL start a durable companion-side job for the pasted URL that survives the modal closing, can be cancelled from Transfers, and re-resolves fresh download/stream URLs at start-up. | `new: media-library` |
| FR-005 | Link jobs SHALL appear in the Transfers dialog and rail with their service (Google Drive, YouTube, or Direct link), the source link, and progress — a percentage when a total is known or estimated, otherwise bytes downloaded. | `new: media-library` |
| FR-006 | Downloading SHALL stream to a temporary file and abort as failed the moment the received bytes exceed 200 MB; the temporary file SHALL be deleted and nothing imported. The 200 MB limit is unchanged for every other path. | `new: media-library` |
| FR-007 | On completion the companion SHALL determine the family from the downloaded bytes' content signatures (never the declared type); a supported file SHALL be imported into the library through the existing import path, reusing an identical file already present, and an unsupported or malformed file SHALL fail the transfer with nothing saved. | `new: media-library` |
| FR-008 | Separated YouTube video/audio streams SHALL be merged into a single playable file before the signature check, downloaded through yt-dlp's own session with ffmpeg doing the merge. | `new: media-library` |
| FR-009 | Fetched URLs SHALL be HTTPS with no embedded credentials; every redirect hop SHALL be re-validated, and any destination resolving to a private, loopback, link-local, or reserved address SHALL be refused before the request is made. Both endpoints SHALL keep the companion's existing origin allowlist and write-token gate. | `new: media-library` |
| FR-010 | Stored filenames SHALL be plain (no path separators or control characters), at most 255 characters, derived from the declared name cleaned, the URL tail, or the service/title plus the detected extension. | `new: media-library` |
| FR-011 | When a link job completes, the Media Library list SHALL show the new file without a page reload. | `new: media-library` |
| FR-012 | This flow SHALL NOT create or modify any service entry and SHALL NOT route file bytes through Django; it only adds files to the companion's library. | `new: media-library` |

### Key Entities

- **Link download (transfer row)** — a `transfers` row whose source is a pasted link: `source_url` (as pasted), `service` (Google Drive / YouTube / Direct link), `name` (declared or title-derived, replaced by the imported name on completion), `size` (declared/estimated total, 0 while unknown, replaced by the actual size on completion), `sha256` (empty until import fills it), `bytes_done`, `status` (`active → completed | failed | cancelled`). Lives only in the companion's SQLite index.
- **Parsed preview** — a transient response, never persisted: service, filename, declared type, size or estimate, and (YouTube) title, duration, and chosen-format label.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A Drive/direct file can be added from its link without leaving the Media Library page | E2E + unit: paste → parse preview → begin → file row present in the companion library |
| SC-002 | A YouTube video is added as one playable file chosen at ≤ 200 MB estimated | Unit tests over fixture format lists (choice under cap, merge download with a fake process) |
| SC-003 | Nothing over 200 MB, nothing of an unsupported signature, and nothing from a private/non-HTTPS destination is ever imported | Unit tests for the streaming cap, signature refusal, and SSRF validation |
| SC-004 | Bytes never pass through Django and no entry is harmed | Inspection: endpoints live only on the companion; no Django model/URL changes in the diff |

## UI/UX

Live preview at `http://127.0.0.1:8767/` while running `python3 specs/284-media-link-download/preview/probe.py` from the worktree root. Numbers below are the preview's existing component values, measured on the Media Library page's own classes:

- **Layout / position**: new icon button joins the existing `.media-library__head-actions` cluster at the page head; the modal reuses `.media-library__dialog` (490px wide at desktop, `min(490px, calc(100vw - 32px))`): title, one-line explanation, URL field with **Get info** on the same row, preview rows, error line, then Cancel / Begin download right-aligned.
- **Size / spacing**: button is the existing 36×36px head icon button; input and action buttons are the dialogs' existing 38px height; preview rows are the status-popup rows (13px text, 10px vertical padding).
- **Colour / typography**: existing tokens only — `--ink` values, `--head-ink` labels, `--focus` focus outline shared with neighbouring dialogs, `--danger` reserved for the refusal line; service is a text label, no brand marks.
- **States**: button disabled while disconnected; Get info disabled until the URL is non-empty; "Getting info…" while parsing; Begin disabled until a preview is computed and re-disabled on URL change; refusal line with `role="alert"`; hover/focus/active follow the shared button family; empty preview hidden until parsed.
- **Motion**: the shared 150ms dialog close; nothing new.
- **Responsive**: the 490px dialog already caps to the viewport in the existing stylesheet; no new breakpoints.

## Assumptions

- The library-first placement (no entry exists before the file's identity is known) is settled — owner decision in conversation, 2026-12-13; it keeps `media-library/R8`'s "no entry pointing at unreachable bytes" rule intact.
- YouTube in-slice, with yt-dlp + ffmpeg in the companion image only, is settled — owner decision, 2026-12-13.
- The 200 MB ceiling is unchanged on every path — owner decision, 2026-12-13 (a 250 MB grace for downloads was considered and dropped).
- Only Drive files shared "anyone with the link" are fetchable; private shares fail as an HTTP error or unsupported-type refusal, which is correct without credential handling.
- WhatsApp files still arrive by manual save-and-upload: a group chat exposes no per-file downloadable link.
- Updating yt-dlp means rebuilding the companion image, as with any companion change; the deployed server image is untouched.

## Clarifications

### Session 2026-12-13

- Q: YouTube format choice — automatic best only, or a manual picker in the modal? → A: Automatic best only (recommended); no picker in v1.
- Q: Google Drive folder links — refuse with direction, list to pick, or download a default file? → A: Refuse with direction (recommended); single-file links only.
- Q: Known declared size over 200 MB — disable Begin at parse, or start and fail at the streamed cap? → A: Disable Begin at parse (recommended); the streamed cap remains the backstop for unknown or misdeclared sizes.

Zero `[NEEDS CLARIFICATION]` markers remain; no question was skipped, so there are no skipped-question assumptions to reopen.
