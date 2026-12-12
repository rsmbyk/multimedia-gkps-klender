# Contracts: OBS media source

**Spec**: `specs/276-obs-media-source/spec.md` · **Plan**: `specs/276-obs-media-source/plan.md`

Three surfaces, all pre-existing shapes except the route and the profile
records. No server API changes: the islands, the companion and the cloud
handoff endpoints are consumed as they stand.

## Route

`GET /obs/source/media` (sibling of `/obs/source/overlay`, spec 119) →
`reading_views.obs_media` → `reading/obs_media.html`. A listen-only page:
no controls, no focusable elements, no server data of its own; it fetches
`/projector?service=<id>` islands exactly as the overlay does.

## Browser-profile records (OBS profile only)

| Key | Owner | Readers | Shape |
| --- | --- | --- | --- |
| `gkps-display` | dock (existing) | source, dock | unchanged; the source reads `service`/`screen`/`on` only |
| `gkps-media` | dock | source | D004 command record (`data-model.md`) |
| `gkps-media-info` | source | dock | held entry, page count, playing, position, overflow |
| `gkps-media-memory` | source | source | per-entry page/position/fit/pan |
| channel `gkps-media-channel` | both | both | transient pan-rate + command nudges (`storage` carries the persistent fields) |

Cross-surface tolerance mirrors `display.js`: foreign or partial records
are read as absent, never as errors.

## Companion HTTP (existing, consumed)

- `GET http://127.0.0.1:63174/v1/files/<sha>` — verified bytes (image,
  audio-family excluded here, video); `GET /v1/slides/<sha>` — converted
  deck pages (via `GKPSMediaPDF.loadSlides`).
- Session token + transfer endpoints as used by `media-handoff.js`
  (`/v1/session` pattern, `/v1/transfers`, `/v1/auto-downloads/sync`):
  the dock's reconcile (FR-006) calls the same shapes; the source page
  itself never writes to the companion.
- Origin allowlist behaviour is unchanged: the source origin must be
  recorded on the companion's own page before any fetch succeeds
  (quickstart spike verifies).

## Django HTTP (existing, consumed)

- `GET /media-library/cloud/manifest/` — eligible today/future files.
- `GET /media-library/cloud/<sha>/download/` — signed permission;
  `POST /media-library/cloud/<sha>/complete/` — settle after transfer.
- `GET /freshness/page/?kind=service&id=<id>` — the dock's poll (existing).
- `GET /projector?service=<id>` — islands with `*_sha256` screens and
  `entry_index`/`key` boundaries (existing `_projector_data`).
