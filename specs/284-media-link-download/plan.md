# Implementation Plan: Add a media file from a link

**Spec**: `specs/284-media-link-download/spec.md`
**Branch**: `feat/284-media-link-download`
**Bump**: `minor`
**Preview**: live preview at `http://127.0.0.1:8767/` via `python3 specs/284-media-link-download/preview/probe.py` (simulated fetch states; implemented page at `/media-library/`)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 (companion, stdlib HTTP server); vanilla JS (Media Library page) |
| Primary dependencies | yt-dlp + ffmpeg, installed only in the local companion image (`Dockerfile`); everything else is stdlib (`urllib`, `subprocess`, `sqlite3`) |
| Storage | Companion SQLite index (`transfers` gains `source_url`, `service`); file bytes in the existing `files/` store by SHA-256 |
| Testing | Django test runner unit lane for the companion (`multimedia/test_local_media.py`, new `multimedia/test_link_downloads.py`); Playwright (Python) E2E for the modal (`tests/e2e/test_media_library.py`) |
| Target platform | The projector/operator computer's companion container; the deployed server is untouched |
| Performance goals | Parse answers in one HEAD round-trip (direct/Drive) or one extraction (YouTube, seconds); downloads stream in 1 MiB blocks with progress writes, never holding a file in memory |
| Constraints | 200 MB ceiling unchanged everywhere; bytes never pass through Django; no service entry created by this flow; HTTPS-only, credential-free, redirect-revalidated, non-public destinations refused |
| Scale / scope | One file per link job; the preview carries metadata only, bytes stream to disk |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| _(no `CONSTITUTION.md` in this repo — SDD-01 makes it optional and never auto-created)_ | n/a | Nothing to check against; the rules that bind this slice are PROCESS.md's parts, honoured in the traceability table below |

Re-checked after Phase 1: pass — no violations; the only new external tools (yt-dlp, ffmpeg) sit in the companion image by the same precedent as LibreOffice, justified in research D003.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the extended `transfers` row; preview and format choice deliberately not modelled.
- `contracts/` — companion endpoints `POST /v1/link-downloads/parse` and `POST /v1/link-downloads`, plus the `source_url`/`service` additions to the existing transfers list and cancel.
- `quickstart.md` — unit/e2e/image verification commands.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `multimedia/web/templates/reading/media_library.html` (button + dialog), `static/web/media-library.js` | `test` → e2e link-modal cases in `tests/e2e/test_media_library.py` | Button joins the existing head-actions cluster |
| FR-002 | `multimedia/local_link_downloads.py` (`parse_link`, Drive/direct HEAD path) | `test` → `multimedia/test_link_downloads.py` parse cases over a mocked fetcher | Known >200 MB ⇒ `fits: false` |
| FR-003 | `multimedia/local_link_downloads.py` (`extract_youtube_info`, `choose_format`) | `test` → fixture-format choice cases | Ranking quantified at Clarify |
| FR-004 | `multimedia/local_transfers.py` (`start_link_download`, `_run_link`), handler routes in `multimedia/local_media.py` | `test` → manager cases (start, dedupe, cancel, restart-failed inherited) | Fresh re-extraction at start |
| FR-005 | `static/web/media-handoff.js` (`renderTransfers`), `static/styles/design/components.css` | `test` → e2e transfers-row assertions; `inspection` for the row's look against the preview | Bytes shown when no total is known |
| FR-006 | `multimedia/local_link_downloads.py` (`stream_to_file` cap, `download_youtube_streams` polling cap) | `test` → oversize aborts, temp deleted, no file row | Cap checked per block / per poll, cumulative across merged streams without double-counting merge copies |
| FR-007 | `multimedia/local_media.py` (`detect_family`, `import_stream`) via the link worker | `test` → supported import + reuse, unsupported refusal | Same gates as uploads |
| FR-008 | `multimedia/local_link_downloads.py` (`download_youtube_streams` via yt-dlp + ffmpeg merge) | `test` → download composition with a fake process; `manual` — a real YouTube merge on a companion (external service, see quickstart) | yt-dlp owns the transfer (research D003) |
| FR-009 | `multimedia/local_link_downloads.py` (`validate_public_https`, guarded opener) | `test` → scheme/credential/private/redirect cases | Runs at parse and again per download hop; token gate pre-existing |
| FR-010 | `multimedia/local_link_downloads.py` (`plain_filename`) | `test` → sanitization cases (separators, controls, length, fallbacks) | — |
| FR-011 | `static/web/media-library.js` (`media:status` handler accepts the polled file inventory) | `test` → e2e: finished file listed without reload | — |
| FR-012 | Whole diff | `inspection` — no Django model/URL/view changes; endpoints only on the companion | Library-only flow |
| SC-001 | FR-001+002+004+007 | `test` → e2e | — |
| SC-002 | FR-003+008 | `test` → unit choice/download fixtures | Live YouTube is `manual` (quickstart) |
| SC-003 | FR-006+007+009 | `test` → unit refusal cases | — |
| SC-004 | FR-012 | `inspection` | — |
| US1/AC1–AC4, US2/AC1–AC4, US3/AC1–AC4 | per FR rows above | `test` | Scenarios map 1:1 onto the FRs cited |

**Verification split**: 11 test · 2 inspection · 1 manual (the manual row is FR-008's live-YouTube merge leg, external by nature; FR-008 also carries a `test` row for its composition)

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| New external tools (yt-dlp, ffmpeg) in the companion image | YouTube extraction and stream downloading/merging have no stdlib equivalent that reliably works | oEmbed gives no formats/sizes; plain urllib on extracted stream URLs drew live 403s |

## Project Structure

### Documentation

```
specs/284-media-link-download/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/http.md  checklists/requirements.md  preview/
```

### Source

```
multimedia/local_link_downloads.py   new: classify/validate/parse/extract/choose/stream/download (+ tests in multimedia/test_link_downloads.py)
multimedia/local_transfers.py        link jobs on the transfers table (start, worker, cancel reuse)
multimedia/local_media.py            transfers schema columns; two handler routes
multimedia/web/templates/reading/media_library.html   button + dialog markup
static/web/media-library.js          modal wiring; refresh-on-complete via media:status files
static/web/media-handoff.js          transfers rows: service, source, sized/unsized progress, error text
static/styles/design/components.css  modal/source-line styles in the existing token language
Dockerfile                           ffmpeg apt package; yt-dlp pip install (companion image only)
docs/spec/media-library.md           R11 folded at Fold; docs/local-media-companion.md gains a section
tests/e2e/test_media_library.py      link-modal cases against the mock companion
CHANGELOG.md + VERSION               bump minor applied in the delivery commit (C-SDD-VER)
```

### Structure Decision

Link logic lives in its own companion module beside `local_transfers.py` because parsing/validation/streaming/choosing have nothing to do with the R2 state machine, while job persistence reuses the transfers table and manager the R2 code already owns. Touching the deployed server would buy nothing — bytes must never proxy through Django (research D001/D003) — so the sheet stays on the one computer that already owns the bytes.
