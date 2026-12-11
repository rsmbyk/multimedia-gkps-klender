# Implementation Plan: upload a media entry file without the companion

**Spec**: `specs/273-upload-media-without-companion/spec.md`
**Branch**: `feat/273-upload-media-without-companion`
**Bump**: `minor`
**Preview**: `specs/273-upload-media-without-companion/preview/`

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 / Django 4.0 (existing, untouched); vanilla JS (ES2017-era style of `static/web/media-entry.js`) |
| Primary dependencies | None new. Browser: `Blob.slice`, `XMLHttpRequest` progress, `DecompressionStream` (inflate). Server: existing `boto3` R2 client via `multimedia/media_handoff.py` |
| Storage | Existing private R2 bucket (`GKPS_R2_*` env, `temporary-media/` prefix, 7-day expiry + lifecycle backstop); no new storage, no schema change |
| Testing | Django unit tests (`multimedia/web/test_media.py`, existing cloud classes reused as regression) + Playwright Python E2E (`tests.e2e.test_media_library`, new companion-down class) |
| Target platform | Editor browsers on operator computers: Chrome and OBS-dock Chromium (per `docs/local-media-companion.md`); server on Vercel |
| Project type | Server-rendered Django app; one static JS module added |
| Performance goals | Identification of a 200 MB file is a single streaming pass (hash + head/tail reads are slices of the same pass where possible); transfer is one PUT. No server bandwidth: bytes never pass through Django |
| Constraints | 200 MB ceiling; Vercel body limits untouched (no proxying); presigned URL lifetime 1 hour; bucket CORS prerequisite (research D007); seven-day expiry reused |
| Scale / scope | One file per save (as today); create + Edit; companion-present path unchanged |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| _(none)_ | pass | No `CONSTITUTION.md` exists; per SDD-01 it is optional and never auto-created, so there is no principle to violate. The binding quality bars applied here are `docs/PROCESS.md` (SDD/TDD/Git), which this plan follows stage by stage. |

Re-checked after Phase 1: pass — Phase 1 added no new technology surface (no endpoint, model, or dependency), so no violation could be introduced.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.** Decisions D001–D007 cover endpoint reuse and ordering, browser hashing, the detection port (incl. PPTX/OLE containers), fallback engagement and error taxonomy, transport/progress, the no-server-change boundary, and the R2 CORS operational prerequisite.

## Phase 1 — Design

- `data-model.md` — no schema change; lifecycle of the existing `MediaIdentity`/`MediaShare` rows on the new producer path.
- `contracts/` — `http.md` documents the four existing calls the browser now makes, in order, with their failure shapes.
- `quickstart.md` — what to run, the CORS/env prerequisites, and the verify matrix.

## Traceability

E2E names are the new `MediaEntryWithoutCompanionTests` class in `tests/e2e/test_media_library.py` (companion aborted via `page.route`, R2 host faked, boto client faked in-process for the real complete endpoint). Existing cloud unit cases are cited where they already verify a row.

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `static/web/media-identify.js` (streaming SHA-256 + size); `static/web/media-entry.js` choose path | `test` → `tests/e2e/test_media_library.py::MediaEntryWithoutCompanionTests::test_create_entry_by_upload_when_companion_unreachable` | Selected state shows name/family/size offline; Save enabled |
| FR-002 | `static/web/media-entry.js` save sequence (register → begin → PUT → complete → submit) | `test` → `::test_create_entry_by_upload_when_companion_unreachable` (asserts entry sha + bytes hash at fake R2) | Server semantics of begin/complete already unit-covered in `multimedia/web/test_media.py` |
| FR-003 | `static/web/media-entry.js` submit ordering | `test` → `::test_failed_transfer_creates_no_entry` | PUT aborted at the fake R2 host; no entry, file retained |
| FR-004 | `static/web/media-identify.js` detection port | `test` → `::test_families_detected_from_content_without_companion` | Real-byte fixtures: PNG, minimal PDF, minimal PPTX zip (renamed `.jpg` PDF refused under `::test_unsupported_and_empty_files_refused_when_companion_unreachable`) |
| FR-005 | `static/web/media-entry.js` existing size/empty guards (pre-branch) + `media-identify.js` filename rule | `test` → `::test_unsupported_and_empty_files_refused_when_companion_unreachable` | 200 MB bound is the shared guard before the branch; empty file exercises it end to end |
| FR-006 | `static/web/media-entry.js` companion path (unchanged) | `test` → existing companion-present cases in `tests/e2e/test_media_library.py` | Must pass unmodified; the fallback engages only on network failure (D004) |
| FR-007 | `static/web/media-entry.js` `renderLibrary` unavailable branch | `test` → `::test_library_tab_stays_unavailable_without_companion` | Heading copy unchanged; helper now offers the upload instead |
| FR-008 | `static/web/media-entry.js` error surface | `test` → `::test_unconfigured_online_sharing_refuses_save_and_keeps_file` | Real 503 from begin with `GKPS_R2_*` unset; error dialog names the configuration, file retained, no entry |
| FR-009 | `static/web/media-entry.js` edit path (spec 271 form) | `test` → `::test_replace_entry_file_by_upload_when_companion_unreachable` | Title/order preserved, old identity untouched |
| SC-001 | (FR-001/FR-002) | `test` → `::test_create_entry_by_upload_when_companion_unreachable` | Stage row shows the new entry |
| SC-002 | PUT capture in E2E fake R2 | `test` → `::test_create_entry_by_upload_when_companion_unreachable` | Captured bytes SHA-256 == entry sha (the browser hash is thus proven against an independent computation) |
| SC-003 | (FR-006) | `test` → existing `tests/e2e/test_media_library.py` companion-present cases | Unmodified assertions |
| SC-004 | (FR-004/FR-005) | `test` → `::test_unsupported_and_empty_files_refused_when_companion_unreachable` | Existing error wording; no identity created (asserted in DB) |
| SC-005 | (FR-003/FR-008) | `test` → `::test_failed_transfer_creates_no_entry` + `::test_unconfigured_online_sharing_refuses_save_and_keeps_file` | Dialog open, file selected, entry list unchanged |
| SC-006 | Whole slice | `test` → `multimedia.web.test_media`, `tests.e2e.test_media_library`, `tests.e2e.test_projector`, `tests.e2e.test_obs_dock` | Full matrix at the push step (quickstart Verify table) |
| US1/AC1 | Upload tab offline states | `test` → `::test_create_entry_by_upload_when_companion_unreachable` | Prompt offered, selected state, Save enabled |
| US1/AC2 | Save sequence | `test` → same as SC-001 | Entry points at the identity |
| US1/AC3 | Companion acquisition (existing spec 112 machinery) | `manual` — on a companion computer open the service, confirm the transfer completes and the file projects; if seven days pass unfetched, confirm the existing missing state | Existing behaviour; SC-002 covers byte integrity |
| US2/AC1 | Edit current-file strip offline | `test` → `::test_replace_entry_file_by_upload_when_companion_unreachable` | "Local library unavailable" strip, Upload accepts a file |
| US2/AC2 | Repoint on save | `test` → same as US2/AC1 | Title/order kept; old identity still resolvable |
| US3/AC1 | Companion-present upload | `test` → existing companion-present E2E cases | Local copy + note copy unchanged |
| US3/AC2 | Library tab offline | `test` → `::test_library_tab_stays_unavailable_without_companion` | No pick offered |
| UI/UX preview parity | `specs/273-upload-media-without-companion/preview/preview.html` vs live dialog | `inspection` — open the preview beside the implemented dialog in both themes at 1280×900 and 780×437; confirm geometry, note copy and refusal copy match §UI/UX | Fetch-dependent parts were simulated in the preview |

**Verification split**: 21 test · 1 inspection · 1 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| _(none)_ | No constitution exists to violate (SDD-01). The one non-obvious cost — a hand-written streaming SHA-256 instead of `crypto.subtle` — is a research decision (D002), not a principle violation. | — |

## Project Structure

### Documentation

```
specs/273-upload-media-without-companion/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/  checklists/  preview/
```

### Source

```
static/web/media-identify.js                     (new: streaming SHA-256 + detect_family port)
static/web/media-entry.js                        (fallback engagement, online save sequence)
multimedia/web/templates/reading/base.html       (one script tag before media-entry.js)
tests/e2e/test_media_library.py                  (new companion-down class + fake-R2 helpers)
docs/local-media-companion.md                    (fallback behaviour + CORS prerequisite)
```

### Structure Decision

Browser-only change: identification must happen where the `File` already is, and every server behaviour needed already exists and is tested (D001/D006), so the diff concentrates in `media-entry.js` plus one new sibling module that keeps the two testable algorithms (hashing, detection) out of the wiring. E2E lives in the existing media-library E2E file, which already owns the companion-stub patterns (`page.route` abort/fulfil) this slice reuses.
