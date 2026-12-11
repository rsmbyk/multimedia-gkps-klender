# Research: upload a media entry file without the companion

**Spec**: `specs/273-upload-media-without-companion/spec.md`
**Unknowns remaining**: 0

## D001 — Reuse the existing register → begin → PUT → complete sequence, browser-direct

- **Decision**: The companion-free path calls the endpoints that already exist, in this order: `POST /editor/media/register/` (metadata → `MediaIdentity`), `POST /media-library/cloud/<sha>/begin/` (editors + CSRF; returns either `{online: true, expires_at}` when a live share already exists, or `{url, complete_url, completion_token}` with a one-hour presigned PUT URL), a browser `PUT` of the file bytes to that URL, then `POST /media-library/cloud/<sha>/complete/` with `Authorization: Bearer <completion_token>`. Only then does the entry form submit.
- **Rationale**: `multimedia/media_handoff.py` already implements exactly this state machine for the companion (`begin_share` / `complete_share`), and the views already shape the responses for a same-origin browser client: `media_share` gates on `editors_allowed` and answers 503 with the error message when R2 is unconfigured; `media_complete` is CSRF-exempt Bearer auth (the token is the credential, as it is for the companion). Reuse means zero Django changes, zero migrations, and the seven-day expiry, pending-upload cleanup (abandoned pendings are deleted after a day by `cleanup_expired`), and companion acquisition all behave as spec 112 built them.
- **Alternatives considered**: Uploading before registering (rejected: `begin_share` needs the identity row, and orphan R2 objects would accumulate with no cleanup owner); saving the entry first and uploading after (rejected by FR-003 — an entry whose bytes exist nowhere); new dedicated endpoints (rejected: the current pair already distinguishes already-online, unconfigured, and wrong-size outcomes the spec needs).
- **Provenance**: owner decision at Clarify (byte home, scope, engagement, unconfigured behaviour); endpoint fitness confirmed by reading `multimedia/web/reading/views.py` and `multimedia/media_handoff.py`.

## D002 — SHA-256 computed in the browser, incrementally, over the chosen `File`

- **Decision**: A small streaming SHA-256 in the new identification module processes the file in 1 MiB slices (`Blob.slice` reads) and produces the lowercase hex fingerprint without ever holding the whole file in memory. The same pass yields the size. Vectors: known-answer tests (empty-adjacent small inputs, a 1 MiB-pattern input) run in the E2E suite before any upload assertion relies on the hash.
- **Rationale**: `crypto.subtle.digest` is one-shot — it needs the entire message as an `ArrayBuffer`. At the 200 MB ceiling that means the file materialised (and copied) in memory on whatever computer the operator happens to use, which is exactly the unmanaged-machine case this slice serves. An incremental implementation bounds memory to one slice, and its correctness is checkable against fixed vectors plus the companion's own fingerprint for the same fixture bytes in E2E.
- **Alternatives considered**: whole-buffer `crypto.subtle.digest` (rejected: unbounded memory at the size ceiling); hashing server-side after upload (rejected: the identity must exist before `begin`, and `complete_share` deliberately verifies size only); trusting size+name as identity (rejected: the whole library is keyed by fingerprint).
- **Provenance**: research.

## D003 — Family detection is a faithful browser port of `detect_family`

- **Decision**: The identification module mirrors `multimedia/local_media.py: detect_family`: read the first 256 bytes and the last 4096 bytes (`slice(max(0, size-4096))` to end, as the companion does) and apply the same signature table in the same order — PDF, PNG/JPEG/GIF/WebP/BMP/TIFF images, ID3/clicksync audio forms, Ogg (theora → video, else audio), RIFF WAVE/AVI, Matroska, `ftyp` brands (avif/heic family → image, M4A → audio, else video), MPEG programme streams, ZIP-based slides, and OLE slides.
- **Rationale**: FR-004 requires content-based detection identical in outcome to the companion's. Head/tail slices cover every branch except the two container types: PPTX needs the ZIP central directory (parse the end-of-central-directory from the tail window, read entry names and uncompressed sizes, then inflate `[Content_Types].xml` and `ppt/presentation.xml` — via `DecompressionStream('deflate-raw')` — checking the same two conditions the companion checks: both parts present at ≤ 2 MB, and the `presentationml.presentation.main+xml` content type declared); legacy `.ppt` needs a streaming scan for the UTF-16LE `PowerPoint Document` marker with overlap between slices, as the companion's 1 MiB-block scan does.
- **Alternatives considered**: extension mapping (rejected at Clarify); omitting the container checks and accepting any ZIP/OLE (rejected: a renamed archive or document would register as slides and fail only when a companion later refuses it — the refusal must happen here, with the existing "File not supported" wording); server-side re-detection from the stored object (rejected at Clarify as the authority — the browser must know the family before registering).
- **Provenance**: owner decision at Clarify (browser mirror); port scope from reading `detect_family`.

## D004 — Engagement: network failure falls back, companion error responses still refuse the file

- **Decision**: In `media-entry.js`, a fetch that *cannot reach* the companion (rejected promise: connection refused/unroutable) at `/status`, `/inspect`, or `/import` engages the companion-free path for that file. A companion that *answers* with an error (unsupported/malformed file, oversize) keeps today's behaviour — the existing error dialog wording, no fallback. When the fallback engages at save time for a file already inspected by the companion, the file is re-identified locally and its fresh SHA-256 must match the inspected one, else the existing "file changed since inspection — choose it again" refusal fires.
- **Rationale**: The spec's any-failure rule (Clarify) must not change the meaning of a companion refusal: a malformed file refused by the companion would otherwise be mirrored locally and refused again — same outcome, but the upload attempt would waste a hash of up to 200 MB and confuse the error path. Re-identification at save mirrors the check the companion path already performs after `/import` (sha/family equality), preserving "the entry never points at an identity its bytes do not hash to" (FR-003, Edge Cases).
- **Alternatives considered**: fallback on any failure including companion error responses (rejected above); upfront-only engagement (rejected at Clarify).
- **Provenance**: owner decision at Clarify (any-failure engagement); error taxonomy from reading `media-entry.js` `choose()`/`responseJson`.

## D005 — Upload transport: XHR PUT with progress into the Save label; no new UI element

- **Decision**: The byte transfer uses `XMLHttpRequest` (fetch has no upload-progress events) to the presigned URL with `Content-Type: application/octet-stream`; the Save button label shows `Uploading…` and the percentage while it runs, and is disabled throughout identification and transfer. Identification itself (hashing a large file) runs before the file enters the selected state, Save disabled — the same shape as today's awaited `/inspect`.
- **Rationale**: One-object PUTs to R2 are single requests; against the presigned URL already returned by `begin`, XHR progress is the only browser mechanism, and the Save label is the one always-visible surface the spec's states already name ("identifying/transferring (Save disabled)"). No new element keeps the preview geometry (SDD-06 numbers) unchanged.
- **Alternatives considered**: multipart/resumable upload (rejected: R2 presigned single-PUT is what `begin_share` signs; chunking would need a different signing flow); a progress bar element (rejected: new geometry for no new information — the dialog is modal and short-lived).
- **Provenance**: research.

## D006 — No server changes; the slice is browser identification + fallback wiring

- **Decision**: Implementation touches `static/web/media-entry.js`, adds `static/web/media-identify.js` (hashing + family detection), loads it beside the script that already loads `media-entry.js`, and documents the fallback in `docs/local-media-companion.md`. No model, migration, endpoint, or template-shape change.
- **Rationale**: D001 shows every server behaviour this slice needs already exists and is already unit-tested (`multimedia/web/test_media.py` cloud classes). The risk concentration is therefore the browser port (D002/D003) and the fallback wiring (D004), which is where the E2E tasks aim.
- **Alternatives considered**: a thin Django proxy endpoint for identification (rejected: bytes through Vercel defeat the architecture and hit platform body limits for 200 MB files).
- **Provenance**: research.

## D007 — Operational prerequisite: R2 bucket CORS must allow browser PUTs from app origins

- **Decision**: Recorded as a deployment prerequisite (quickstart + gate-2 flag), not code: the private bucket needs a CORS rule allowing `PUT` (and `Content-Type` request header) from the production and local origins, or the browser-direct PUT is blocked by the browser itself. The companion's server-side PUTs never needed CORS, so nothing today configures it.
- **Rationale**: Presigned URLs authorise the object operation but do not waive CORS for browser XHR. Without the rule the fallback fails in every real browser while working in tests that stub the network — the worst failure shape, hence flagged at gate 2 rather than discovered in production.
- **Alternatives considered**: Routing the PUT through the companion when present (already the primary path — CORS only matters on the fallback); proxying through Django (rejected in D006).
- **Provenance**: research; configuration itself is the owner's dashboard action, like the lifecycle rule spec 112 already requires. Owner ruling 2026-12-11: the permanent policy lists only the Compose port (63404, both localhost names) plus the production and staging origins (`https://multimedia-gkps-klender-web-production.up.railway.app`, `https://multimedia-gkps-klender-staging.up.railway.app`); test-port origins (e.g. 63505) are temporary and must be removed from the policy when this slice's branch/worktree is finished. R2 origins cannot wildcard ports, so each test port is its own entry while it exists.

## Open

- None. The title-only Edit case (a media entry edited with no file change while the companion is down stays Save-disabled, as today) is pre-existing behaviour outside the spec's FRs; it is recorded as a finding in `analysis.md`, not an unknown.
