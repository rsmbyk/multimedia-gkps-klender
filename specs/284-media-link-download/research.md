# Research: Add a media file from a link

**Spec**: `specs/284-media-link-download/spec.md`
**Unknowns remaining**: 0

## D001 — The download starts from the Media Library page, not the entry dialog

- **Decision**: A button on the Media Library page opens the downloader modal; a finished download is simply a new library file. No service entry is created by this flow.
- **Rationale**: A media entry must point at a `MediaIdentity` whose primary key is the file's SHA-256 (`multimedia/tatib/models.py:215`, enforced at `:263`), and that fingerprint only exists after the bytes are downloaded and hashed. Entry-first would need a placeholder identity later swapped for the real hash, with phantom entries for failed downloads — and it would break `media-library/R8`'s rule that an entry shall not be saved pointing at bytes that exist nowhere reachable. Library-first needs none of that: the existing picker attaches the file afterwards.
- **Alternatives considered**: A third "Link" tab in the New/Edit media dialog with the entry saved immediately (rejected: provisional identity problem above); the same tab but saving only after the download finishes inside the dialog (workable, but ties a multi-minute download to an open dialog and duplicates the library page's purpose).
- **Provenance**: owner decision in conversation, 2026-12-13.

## D002 — Declared metadata is a preview; content signatures decide

- **Decision**: Parse returns declared filename/type/size (Drive/direct HEAD) or extracted estimates (YouTube) for display only. Acceptance is the companion's existing streaming size cap plus `detect_family` over the staged bytes (`multimedia/local_media.py:185`, whose docstring distrusts filename and MIME), followed by the existing `import_stream` (`:458`).
- **Rationale**: The identity a file gets in this system is a SHA-256 over all its bytes plus head-and-tail signature checks, neither of which a HEAD response can supply. Declared values also lie in known ways: Drive returns an HTML virus-scan page for large files and a login page for private shares, both with successful status codes — the signature check is what catches them. A range request could preview some signatures but cannot produce the fingerprint, so it buys nothing binding.
- **Alternatives considered**: Trusting the declared MIME type from the parse (rejected: defeats the companion's whole verification posture and misfiles HTML error pages as media); range-probing head/tail bytes at parse time (rejected: still cannot hash the file, and many hosts ignore Range).
- **Provenance**: research.

## D003 — YouTube via yt-dlp extraction and download in the companion, merge by ffmpeg

- **Decision**: The companion runs `yt-dlp` as a subprocess (extraction for the preview; fresh extraction at download start because stream URLs are signed and expire), chooses formats itself from the extracted format list, and lets yt-dlp download the chosen formats and merge separated video+audio (`--merge-output-format`, ffmpeg stream-copy) while the companion polls the part files for progress, the cap, and cancellation. yt-dlp and ffmpeg are installed only in the local companion image (`Dockerfile`, beside LibreOffice), never in `Dockerfile.cloudrun` or the deployed server's requirements.
- **Rationale**: A YouTube watch URL has no file behind it; oEmbed offers only a title. The format list is the only source of per-format size/quality metadata, and its sizes are estimates for DASH streams. The companion already shells out to LibreOffice (`local_media.py:508`, `:1049`); the cloud image is deliberately slim (`Dockerfile.cloudrun:2`) and stays untouched. Choice rule (Clarify, 2026-12-13): among single-file and compatible-pair candidates estimating ≤ 200 MB, rank by height, then fps, then codec/container suitability (H.264/mp4 first for the OBS browser source), then estimated size. Evidence from live probing during design: downloading extracted googlevideo URLs with plain `urllib` drew HTTP 403s, while yt-dlp's own session downloaded the same format reliably (one transient 403 retry also observed) — so yt-dlp owns the transfer, not just the extraction.
- **Alternatives considered**: oEmbed-only preview with blind download (rejected: no size/format to preview and no way to honour the cap before downloading); letting yt-dlp pick and merge via its own format selector (rejected as the primary mechanism: its `--max-filesize` applies per format, not to the merged total, so the companion must choose from the list itself to enforce the cap on the sum); a manual format picker (rejected at Clarify).
- **Provenance**: owner decision in conversation, 2026-12-13; mechanism from research and live probing.

## D004 — One ceiling: 200 MB, enforced while streaming

- **Decision**: The limit stays 200 MB for every path. Link downloads abort as failed the moment received bytes exceed 200,000,000, with the temporary file deleted and nothing imported. A known declared size over 200 MB disables Begin at parse time (Clarify); the streaming abort is the binding rule for unknown or misdeclared sizes.
- **Rationale**: 200 MB is repeated at every handoff — companion import (`local_media.py:33`), R2 acquisition (`local_transfers.py:139`), `MediaIdentity` validation (`tatib/models.py:109`, enforced in `media_register` at `views.py:634`), and both browser guards. A grace tier for link downloads would either strand oversized files unusable for entries and cross-computer sharing, or force source tracking on `MediaIdentity`. Aborting mid-stream also avoids downloading the overage.
- **Alternatives considered**: 250 MB grace for estimate overshoot, and a global raise to 250 MB (both rejected by the owner).
- **Provenance**: owner decision in conversation, 2026-12-13.

## D005 — Link jobs extend the transfers table rather than a new job system

- **Decision**: A link download is a `transfers` row (`direction='download'`) with two added columns, `source_url` and `service`; `sha256` starts empty and `size` starts at the declared/estimated total (0 when unknown), both replaced by the imported identity and actual size on completion. The existing polling UI, cancellation endpoint, restart-failed rule, and dedupe-by-active-job are reused.
- **Rationale**: The Transfers dialog, rail, and 2-second poll already render exactly this shape (`media-handoff.js`); the companion schema already migrates in place by column addition (`local_media.py:278`). A parallel job table would mean a parallel UI for no benefit.
- **Alternatives considered**: A separate `link_downloads` table synthesised into the transfers list response (rejected: two update paths for status/progress/cancel, and synthesised rows would lack stable ids for cancellation).
- **Provenance**: research.

## D006 — Fetching pasted URLs is guarded as SSRF surface

- **Decision**: Both new endpoints sit behind the companion's existing origin allowlist + write token (`local_media.py:1193-1196`). Fetches are HTTPS-only with no URL credentials; the redirect handler re-validates every hop; a hostname resolving to any non-global address (private, loopback, link-local, reserved, multicast) is refused before connecting. Downloads stream with a socket timeout and the 200 MB cap.
- **Rationale**: This is the standard shape for server-side fetches of user-influenced URLs. The residual DNS-rebinding TOCTOU gap (resolve-check-connect race) is accepted for this surface: the companion runs on the operator's own computer, only an allowlisted app origin with the session write token can trigger a fetch, and the pasted URL comes from an authenticated editor — the guard's job is to stop accidents and malicious links aimed at the LAN, not to defend a multi-tenant service.
- **Alternatives considered**: Provider-host allowlist only (rejected as the sole control: direct links to arbitrary public file hosts are a stated requirement; the public-address check carries the direct-link case, while Drive/YouTube classification is by host pattern for parsing, not for permission); forbidding redirects outright (rejected: Drive and most file hosts redirect legitimately).
- **Provenance**: research, applying the security-and-hardening skill's SSRF pattern.
