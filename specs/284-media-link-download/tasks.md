# Tasks: Add a media file from a link

**Spec**: `specs/284-media-link-download/spec.md`
**Plan**: `specs/284-media-link-download/plan.md`
**Verification split**: 11 test · 2 inspection · 1 manual

## Phase 1 — Setup

- [X] T001 `Dockerfile`: add `ffmpeg` to the apt line and `yt-dlp` to the companion image's pip installs, with the rebuild-to-update note as a comment; verify both binaries run in the built image.

## Phase 2 — Foundational

- [X] T002 [US1] Failing unit tests in `multimedia/test_link_downloads.py` for URL validation/classification (HTTPS-only, credentials, Drive folder refusal, public-address resolution incl. redirects) and filename sanitization; run them red.
- [X] T003 [US1] Implement `multimedia/local_link_downloads.py`: `classify_link`, `validate_public_https` + guarded opener, `plain_filename`, Drive normalization, HEAD-based `parse_link` for Drive/direct; run T002 green.
- [X] T004 [US1] Extend the companion `transfers` schema in `multimedia/local_media.py` (`source_url`, `service` columns, migrated in place) and add the two handler routes (`/v1/link-downloads/parse`, `/v1/link-downloads`) behind the existing origin + write-token gate, with handler tests.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: A Drive/direct link goes from paste to an imported library file, visible in Transfers while it downloads.
**Independent test**: Unit-lane manager cases over a mocked fetcher (supported import, oversize abort, unsupported refusal) plus the e2e modal flow against the mock companion.

- [X] T005 [US1] Failing worker tests first (completed import and reuse, >200 MB abort with temp deleted, unsupported refusal, unknown-size progress), then `multimedia/local_transfers.py`: `start_link_download` + `_run_link` worker (stream to temp under the 200 MB cumulative cap, `import_stream` on completion, row filled with sha/name/size, dedupe of an active same-source job, cancellation through the existing registry).
- [X] T006 [US1] Media Library UI: Add from link button + dialog in `media_library.html`, modal wiring in `media-library.js` (parse → preview → begin, known-oversize disables Begin, button disabled while disconnected), transfers row rendering (service, source, progress, error) in `media-handoff.js`, styles in `components.css`, and the `media:status` file-inventory refresh.

## Phase 4 — US2 (P1)

**Goal**: A YouTube link previews its title and auto-chosen format, then downloads (merged when needed) into the library.
**Independent test**: Fixture-extraction unit cases for the choice rule and the yt-dlp download composition, with the worker completing through a fake process.

- [X] T007 [US2] Failing tests first for `extract_youtube_info` error naming, `choose_format` ranking (height, fps, codec suitability, size tiebreak; missing-size estimates; no-candidate refusal; https-protocol-only candidates), then implement both in `multimedia/local_link_downloads.py`.
- [X] T008 [US2] `download_youtube_streams`: yt-dlp subprocess download of the chosen formats with `--merge-output-format`, stdout to a log file, part-file polling for progress/cap/cancel without double-counting merge copies; wire the YouTube branch into `parse_link` (no stream URLs exposed) and into the worker (fresh extraction at start), with fake-process tests (success, cap kill, cancel, merge coexistence).

## Phase 5 — US3 (P2)

**Goal**: Every unsafe or impossible link fails by name with the library untouched.
**Independent test**: The T002/T005 refusal cases plus the disconnected-button e2e assertion.

- [X] T009 [US3] E2E cases in `tests/e2e/test_media_library.py`: modal happy path against the mock companion's link endpoints, known-oversize disables Begin with the reason, finished file listed without reload, Add from link disabled while the companion is down.

## Phase 6 — Polish

- [X] T010 `docs/local-media-companion.md`: a short "Adding files from a link" section (services, 200 MB rule, yt-dlp upkeep = rebuild the companion image, private-share behaviour).

## Phase 7 — Convergence

<!-- written by Converge only; absent until it runs -->
