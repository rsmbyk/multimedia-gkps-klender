# Data Model: Add a media file from a link

**Spec**: `specs/284-media-link-download/spec.md`

## Entities

### Link download (a `transfers` row in the companion's SQLite index)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `id` | integer | primary key, autoincrement (existing) | FR-004 |
| `direction` | text | `'download'` for link jobs (existing column) | FR-004 |
| `source_url` | text | the URL exactly as pasted; set at start, never changed | FR-005 |
| `service` | text | `Google Drive` \| `YouTube` \| `Direct link`; set at start | FR-005 |
| `sha256` | text | `''` while downloading; the imported file's fingerprint on completion (existing column, `NOT NULL` kept) | FR-007 |
| `name` | text | declared/title-derived filename at start; the imported library name on completion | FR-010 |
| `size` | integer | declared or estimated total at start (`0` = unknown); actual byte count on completion | FR-005, FR-006 |
| `bytes_done` | integer | streamed bytes so far, updated per block (counted once across parts and merge outputs) | FR-005 |
| `status` | text | `active → completed \| failed \| cancelled` (existing lifecycle; a companion restart marks active rows `failed`) | FR-004 |
| `automatic` | integer | always `0` for link jobs (operator-started, cancellable) | FR-004 |
| `started_at` / `ended_at` / `error` | text | existing; `error` carries the named refusal reason on failure | FR-006, FR-007 |

**Relationships**: On completion the row's `sha256` names the same fingerprint as the imported `files` row in the companion index (or an already-present identical file, FR-007's reuse). No Django entity is created or changed by this slice.
**Validation**: Filenames pass through the same plain-filename rule as uploads (no separators or control characters, ≤ 255 chars) — FR-010. A second begin for a URL with an active link job returns the existing job instead of inserting a duplicate — FR-004.
**State transitions**: `active → completed` (imported), `active → failed` (oversize, unsupported signature, HTTP/extraction/merge error, or companion restart), `active → cancelled` (operator cancel from Transfers). Terminal rows keep their `source_url`/`service` for the dialog's history.

## Invariants

- No file enters the companion's `files` table from a link without passing the streamed 200 MB cap and the `detect_family` signature check (FR-006, FR-007) — the same two gates as an upload.
- A transfer row never shows a fingerprint for bytes that were not imported under that fingerprint (FR-007).
- Stream URLs extracted from YouTube are never persisted anywhere; only the pasted watch URL is stored (FR-004, research D003).
- The 200 MB ceiling is a single global rule; this slice adds no second-tier limit anywhere (FR-006).

## Not modelled

- **Parsed preview** — transient response only. The modal may be closed between parse and begin, at which point the operator simply parses again; persisting previews would invite acting on stale signed URLs.
- **Format choice** — recomputed at download start from a fresh extraction; the preview's choice is display text, not a stored decision.
- **Link provenance on library files** — the `files` row records name/family/size as uploads do; where a file came from lives on its transfer row, not on the file.
