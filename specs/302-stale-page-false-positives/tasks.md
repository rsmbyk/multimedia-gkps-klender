# Tasks: Prevent false-positive stale-page invalidation

**Spec**: [spec.md](spec.md) · **Plan**: [plan.md](plan.md)
**Verification split**: 29 test · 0 inspection · 0 manual

Execution order note: `[P]` marks independent test-authoring or harness tasks with no file/symbol conflict; when executing in a single session they run sequentially in numeric order (`T001` -> `T019`), always completing red test tasks before their paired implementation task (`C-SDD-TDD`).

## Phase 1 — Setup

- [x] T001 Confirm isolated worktree test baseline (`FreshnessEndpointTests`, `ServiceEntryReorderTests`, `VerseVerbTests`, `ReadingPositionTests` with `DJANGO_DEVELOPMENT_MODE=True`) and `node --version` in `C:/Users/Javan/.gemini/antigravity/worktrees/302-stale-page-false-positives/multimedia-gkps-klender`
- [x] T002 Create Node.js `vm` harness loader in `tests/test_freshness_js.py` and add `@tag('e2e')` plus `HAS_PLAYWRIGHT` / `@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')` import guard matching `tests/e2e/test_sidebar_save_freshness.py` to `tests/e2e/test_live_reading_freshness.py`

## Phase 2 — Foundational (Server Cache Directives & Template Page Kind)

- [x] T003 Write failing Django tests in `multimedia/web/tests.py` (`FreshnessEndpointTests`, `ReadingViewTests`) asserting `Cache-Control: no-store` on `/freshness/page/`, `/freshness/songbooks/`, `/freshness/songs/`, and `/freshness/services/` (including 404), HTTP 200 `{version}` on `GET /freshness/page/?kind=template&id=<template_id>` (and 404 when requested as `kind=service`), `data-page-kind="template"` with `data-kind="tatib"` on template detail HTML, `data-page-kind="service"` with `data-kind="tatib"` on dated service HTML, and preserved `ReadingPositionTests` (`FR-007`, `FR-009`, `US4/AC2`, `SC-004`, `SC-006`)
- [x] T004 Implement `_freshness_json(payload, status=200)` with `Cache-Control: no-store`, `kind == 'template'` handling in `freshness_page()`, and `'read_page_kind'` in `TatibView.get_context_data()` in `multimedia/web/reading/views.py`, plus `data-page-kind="{{ read_page_kind|default:read_kind }}"` on `#read` in `multimedia/web/templates/reading/base.html`, and verify `T003` tests pass (`FR-007`, `FR-009`, `US4/AC2`, `SC-004`, `SC-006`)

## Phase 3 — US1 (P1) 🎯 MVP: Live Stage Tracking & Stale Reset Across Navigation

- [x] T005 [P] [US1] Write failing Node JS unit tests in `tests/test_freshness_js.py` covering unconditional 10 s poll timer start when booting on non-versioned `/` or `/bible/...`, live connected `#read` lookup across stage replacements (`liveRead()`, `liveTarget()` normalizing legacy `tatib` -> `service` and supporting `template`/`song`), stale clear on all stage-swapping `shell:page` kinds (`refresh`, `service`, `song`, `chapter`, `result`, `more`, `search`, `results`, `media-library`, `tatib`, `template`), stale badge preservation on list-only `shell:page` kinds (`rail`, `mode`, `sync`, `bible-book`, `lists`), Reload baseline refresh, and external-edit invalidation (`FR-001`, `FR-002`, `US1/AC1`–`US1/AC4`, `SC-001`, `SC-005`, `SC-006`)
- [x] T006 [P] [US1] Add failing Playwright E2E tests in `tests/e2e/test_live_reading_freshness.py` (`LiveReadingFreshnessE2ETests`) covering navigation from `/` -> service -> external edit -> Reload -> clean subsequent polls, cross-kind stale badge clearing vs list-only preservation, and active template polling with `kind=template` (`US1/AC1`–`US1/AC4`, `SC-001`, `SC-005`, `SC-006`)
- [x] T007 [US1] Implement `liveRead()`, `liveTarget()`, `clearStale()`, `STAGE_RESET_KINDS`, and unconditional 10 s `pollPage` interval in `static/web/freshness.js`, and verify `tests/test_freshness_js.py` US1 tests pass (`FR-001`, `FR-002`, `SC-001`, `SC-005`, `SC-006`)

## Phase 4 — US2 (P1): Poll Generation Fences & Malformed Payload Rejection

- [x] T008 [P] [US2] Write failing Node JS unit tests in `tests/test_freshness_js.py` covering delayed `/freshness/page/` responses resolving after stage navigation or own-save `editor:saved` completion, suppression of `pollPage` ticks while `editor:saved` `detail.viewUpdate` is pending, `pollInFlight` cleanup across errors, HTTP 404/500/network rejection safety, and ignoring HTTP 200 `{}` / `{version: null}` / non-numeric `version` (`FR-003`, `FR-004`, `US2/AC1`–`US2/AC3`, `SC-002`)
- [x] T009 [P] [US2] Add failing Playwright E2E route-interception tests in `tests/e2e/test_live_reading_freshness.py` (`LiveReadingFreshnessE2ETests`) covering delayed `/freshness/page/` across navigation and `editor:saved` refreshes plus malformed HTTP 200 JSON responses (`US2/AC1`–`US2/AC3`, `SC-002`)
- [x] T010 [US2] Implement monotonic `pageGeneration`, `pendingRefreshes`, `pendingWrites`, `pollInFlight` guard, `trackRefresh(promise)`, `(kind, id, baseline, generation)` response verification, `editor:saved` gate, and `typeof data.version === 'number' && Number.isFinite(data.version)` check in `static/web/freshness.js`, and verify `tests/test_freshness_js.py` US1–US2 tests pass (`FR-003`, `FR-004`, `SC-002`)

## Phase 5 — US3 (P1): Reorder Baseline Synchronization

- [x] T011 [P] [US3] Write failing Django unit tests in `multimedia/web/tests.py` (`ServiceEntryReorderTests`) and `multimedia/web/reading/test_verses.py` (`VerseVerbTests`) asserting `POST /editor/entry/reorder/` returns `'version': service.version` and `POST /editor/verse/reorder/` returns `'version': song.version` (`FR-005`, `US3/AC1`, `US3/AC2`, `SC-003`)
- [x] T012 [P] [US3] Write failing Node JS unit tests in `tests/test_freshness_js.py` and failing Playwright E2E reorder + poll tests in `tests/e2e/test_live_reading_freshness.py` asserting entry reorders (`static/web/reorder.js`) and verse reorders (`static/web/songs_verse.js`) bracket requests with `freshness:write`, emit `freshness:baseline` (`{kind, id, version}`), update `#read.dataset.pageVersion`, advance `pageGeneration`, and never show `#freshnessBadge` across subsequent 10 s poll ticks (`FR-005`, `US3/AC1`, `US3/AC2`, `SC-003`)
- [x] T013 [US3] Return `'version': locked_service.version` from `entry_reorder()` in `multimedia/web/reading/views.py` and `'version': song.version` from `verse_reorder()` in `multimedia/web/reading/verses.py`; emit `freshness:write` and `freshness:baseline` in `static/web/reorder.js` and `static/web/songs_verse.js`; handle `freshness:write` and `freshness:baseline` in `static/web/freshness.js`; verify Django + Node US3 tests pass (`FR-005`, `SC-003`)

## Phase 6 — US4 (P1) & Cross-Section Sync: `no-store` Shell Fetch, `pageshow` Restore, & Kidung Stage Sync

- [x] T014 [P] [US4] Write failing Node JS unit tests in `tests/test_freshness_js.py` covering `fromServer()` passing `cache: 'no-store'` in `static/web/reading.js`, `window` `pageshow` with `event.persisted === true` (and no-op when `false` or on non-versioned `#read`) triggering `trackRefresh()` + quiet navigation via `window.gkpsNavigate(..., { kind: 'refresh', quiet: true })`, and cross-section `editor:saved` (`kind === 'song'`) while `service`/`template` is on stage and Kidung sidebar is active refreshing only `#read` via `refreshStageOnly()` and combining into `event.detail.viewUpdate` (`FR-006`, `FR-008`, `FR-010`, `US4/AC1`, `US4/AC3`, `SC-004`, `SC-007`)
- [x] T015 [P] [US4] Add failing Playwright E2E tests in `tests/e2e/test_live_reading_freshness.py` (`LiveReadingFreshnessE2ETests`) covering `fromServer` `cache: 'no-store'`, synthetic/persisted `pageshow` restore quiet refresh, and same-tab Kidung sidebar song edit keeping Kidung active while refreshing the open service stage and version (`US4/AC1`, `US4/AC3`, `SC-004`, `SC-007`)
- [x] T016 [US4] Update `fromServer()` in `static/web/reading.js` with `cache: 'no-store'`, add `refreshStageOnly(targetUrl)` in `static/web/reading.js` wired into `editor:saved` `detail.viewUpdate` for cross-section `kind === 'song'` saves over open `service`/`template` stages, and add the `window` `pageshow` listener in `static/web/freshness.js`; verify all unit tests pass (`FR-006`, `FR-008`, `FR-010`, `SC-004`, `SC-007`)

## Phase 7 — Polish, Convergence & Delivery

- [x] T017 Run full runnable local verification suite (`FreshnessEndpointTests`, `ServiceEntryReorderTests`, `ReadingViewTests`, `VerseVerbTests`, `ReadingPositionTests`, `tests.test_freshness_js` with `DJANGO_DEVELOPMENT_MODE=True`), verify `tests/e2e/test_live_reading_freshness.py` AST/syntax & `@tag('e2e')` compliance, and verify zero stray edits outside slice scope
- [x] T018 Converge: launch independent Spec, Code Quality, Security, and Performance review pass (`C-SDD-CONV`) against git diff + `spec.md` + `contracts/README.md`, fix any defects raised, re-run `T017` verification commands after final code edits, and append Phase 8 Convergence log
- [x] T019 Fold & Prepare Delivery: verify Gate 2 traceability (`29/29`), move `ITEM-324` to `## In review` in `backlog/board.md` (`status: in-review`, `updated: 2026-12-16`), update `docs/spec/reading.md` if contract notes require clarification, prepare single Fold commit on `fix/302-stale-page-false-positives` referencing `Refs #762` (`never Closes`), and present Gate 3 without pushing or deleting the worktree

## Phase 8 — Convergence

- **Date**: 2026-12-16
- **Reviewers**: Two independent subagents (`Spec and Traceability Auditor` and `Code Quality and Race Reviewer`) run against `fix/302-stale-page-false-positives`.
- **Findings resolved before Fold**:
  - Backend: bounded `_parse_pk` against Django backend integer range in `multimedia/web/reading/views.py`; moved `verse_reorder` live verse query (`select_for_update`) and length/version validation inside `transaction.atomic()` in `multimedia/web/reading/verses.py`.
  - Frontend: added `writeEpoch` + one-shot `releaseWrite()` + `shell:page` cancellation and post-success callback isolation in `static/web/reorder.js`; added serialized `inFlight`/`queuedArgs`/`writeEpoch` in `static/web/songs_verse.js`; added monotonic `freshness:baseline` check, positive `version > 0` check, `reloadBtn` fallback, and post-refresh `pageshow` `clearStale()` in `static/web/freshness.js`; added `stageRefreshToken` + `AbortController` + `finish(false)` fallback in `static/web/reading.js`.
  - Tests: fixed non-hymn titled song fixture (`number=None`), Playwright `expect_response` / fetch-gate overlap for `US2/AC1`, and added `US2/AC2` E2E test in `tests/e2e/test_live_reading_freshness.py`; added regression tests in `tests/test_freshness_js.py` and overflow PK checks in `multimedia/web/tests.py`.
- **Verification**:
  - `FreshnessEndpointTests`, `ServiceEntryReorderTests`, `ReadingViewTests.test_tatib_service_and_template_emit_distinct_page_kind_and_preserve_data_kind`, `ServiceVersionPropagationTests`, `DeleteReferenceGuardTests`, `multimedia.web.test_tatib_templates`, `VerseVerbTests`, `ReadingPositionTests`, and `tests.test_freshness_js`: **109/109 OK** after last edit.
  - Note: Full `ReadingViewTests` shows a pre-existing sub-millisecond `modified` tiebreak flake in SQLite tests on Windows (`test_song_rows_carry_last_modified_and_an_az_key_without_the_number` / `test_non_hymn_book_offers_the_sort_toggle`, verified reproducing identically on clean `develop`).
  - `tests.e2e.test_live_reading_freshness`: **12/12 tests** parsed and verified unique (`HAS_PLAYWRIGHT = False` on Windows host -> skipped locally; runs in Playwright CI via `@tag('e2e')`).
