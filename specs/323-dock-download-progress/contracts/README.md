# Contracts: dock download state, in-place list updates and the stale-screen sweep

**Spec**: `specs/323-dock-download-progress/spec.md` (Accepted — gate 1, 2026-12-31)

## Interfaces exposed by this slice

none — the slice adds no endpoint, route, model field, payload key, message type or companion
route. Every interface it uses already exists and keeps its shape:

| Existing interface | Owner | Used for |
| --- | --- | --- |
| `GET /v1/files` (companion) | `multimedia/local_media.py` | local file list → `available` (FR-001) |
| `GET /v1/transfers` (companion) | `multimedia/local_transfers.py` `TransferManager.list` | `transfers` (`bytes_done`, `size`, `status`, `error`, `sha256`) and `retrying` (`sha256`, `next_attempt`) → `downloading` / `failed` (FR-003, FR-004, FR-005) |
| `POST /v1/auto-downloads/sync` (companion) | `local_media.py` | sync the manifest's hash set so the companion prunes stale auto-download rows (FR-005) |
| `POST /v1/transfers` `{direction: 'download', automatic: true, eligible_until, …permission}` (companion) | `local_transfers.py` `start_download` | ask the companion to auto-download a file (FR-005) |
| `GET /media-library/cloud/manifest/` (server) | `views.py` `media_manifest` | online eligibility + `eligible_until` (FR-001, FR-005) |
| `GET /media-library/cloud/<sha>/download/` (server) | `views.py` `media_download` | the signed download permission for one SHA (FR-005) |
| display channel `{type: 'update'}` | `static/web/display.js` `update()`/`changed()` | same-browser re-read signal the reading shell will now send on every save (FR-015) |
| `GKPSDisplayTransitions.decide(old, fresh, screen)` | `static/web/display-transitions.js` | the shared decision the overlay, media source and dock call (FR-013, FR-014) |

## Not exposed

The download-state mark, the in-place reconciliation and the corrected-screen write-back are
page-local behaviour: no external caller reads them, so no interface document is needed.
