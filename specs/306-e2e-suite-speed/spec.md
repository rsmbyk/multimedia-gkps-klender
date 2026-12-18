# Feature Specification: Faster Playwright E2E suite

**Slice**: `specs/306-e2e-suite-speed`
**Branch**: `feat/306-e2e-suite-speed`
**Created**: 2026-12-17
**Status**: Draft
**Input**: "read the repo docs and conventions first before proceeding. then, do the recommended fixes in order. for number 5, we will fix it in the next slice. focus on 1-4 on this slice"

## User Scenarios & Testing

### US1 — Run the browser suite in parallel with a reusable test DB (P1)

**Why this priority**: The full E2E suite took more than two hours because 132 classes ran serially and every test setup flushed the database. A parallel runner with a kept local test database makes the suite usable for every slice.

**Independent Test**: `python scripts/run_e2e.py` starts `tests/e2e` with `--tag=e2e`, `--parallel=<workers>`, `--keepdb`, `--noinput`, and local SQLite when `DATABASE_URL` is unset; a second run reuses the kept database and workers.

**Acceptance scenarios**

1. **Given** a checkout with no `DATABASE_URL` **When** the runner is invoked with no labels **Then** it runs all `tests/e2e` E2E-tagged tests in parallel with `--keepdb` against local SQLite.
2. **Given** focused test labels and Django options **When** the runner is invoked **Then** those labels and options are preserved and the default tag, worker count, and keepdb flag are added only when absent.
3. **Given** the suite is run a second time **When** the local test database exists **Then** Django reuses the kept database and its parallel clones.

### US2 — Reuse one warm browser per worker with fresh per-test state (P1)

**Why this priority**: Starting Playwright and Chromium in every `setUp` cost ~1,640 ms + ~830 ms before any test step, 1,443 times. One warm driver and browser per worker keeps every test isolated in a new context without paying that cost each time.

**Independent Test**: A worker calls `sync_playwright().start()` for each test; the module returns a handle backed by one shared driver/browser, `browser.close()` and `playwright.stop()` close only that handle's contexts and special launches, and the next test gets a fresh context.

**Acceptance scenarios**

1. **Given** one E2E worker process **When** two test methods start and stop Playwright **Then** both reuse the same driver and Chromium process while each gets a fresh browser context and page.
2. **Given** a test launches with custom kwargs (`executable_path`, `args`, non-headless) or `launch_persistent_context` **Then** the real Playwright launch path runs and that resource is closed with the handle.
3. **Given** Django's async-safety guard is enabled **When** test code in the main test greenlet uses the ORM while the shared browser is open **Then** the ORM call works without setting `DJANGO_ALLOW_ASYNC_UNSAFE`; a real async loop or Playwright event greenlet still raises `SynchronousOnlyOperation`.

### US3 — Wait on application state instead of fixed sleeps (P1)

**Why this priority**: 923 `wait_for_timeout` calls summed to ~405,785 ms nominally. Waiting for the same DOM/network/transition state with Playwright state waits removes blind delays and makes tests less flaky.

**Independent Test**: Fixed waits immediately followed by a positive state wait are removed; hover-reveal waits use the shared animation helper; intentional timing waits remain.

**Acceptance scenarios**

1. **Given** a fixed `wait_for_timeout` followed by a positive `expect` or state wait **When** the suite runs **Then** the state wait provides the synchronization and the fixed sleep is gone.
2. **Given** a hover-triggered CSS transition **When** a test reveals controls **Then** it waits for the element's animations to finish with `wait_for_animations` instead of a fixed millisecond sleep.
3. **Given** a timing-sensitive wait (audio/video playback, debounce/hold delay, negative assertion) **Then** it stays as an explicit wait.

### Edge Cases

- **When** all E2E classes must be selected by `--tag=e2e` **Then** every class in `tests/e2e/` carries the `e2e` tag, including the previously untagged companion, live-transition and verse-notice classes.
- **When** a parallel worker test fails **Then** the runner reports the real failure traceback instead of `TypeError: cannot pickle 'traceback' object`.
- **When** the suite has pre-existing red tests **Then** this slice records them and does not silence or fix them; known-red cleanup is the next slice.
- **When** the runner is given `--workers 1` **Then** it runs in-process without adding `--parallel=1`.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Provide a cross-platform runner (`scripts/run_e2e.py`) that defaults to all `tests/e2e` tests with `--tag=e2e`, parallel workers (default `min(4, CPU)`, `--workers N`), `--keepdb`, `--noinput`, and local SQLite when `DATABASE_URL` is unset; extra labels/options pass through to `manage.py test`. | `new: testing` (internal tooling) |
| FR-002 | Every E2E test class in `tests/e2e/` SHALL carry the Django `e2e` tag so the tagged parallel run selects the whole browser suite. | `new: testing` (internal tooling) |
| FR-003 | Provide a shared browser wrapper (`tests/e2e/browser.py`) that keeps one Playwright driver and one Chromium per worker process and gives each `sync_playwright().start()` handle its own context/page leases, closing contexts on `browser.close()`/`playwright.stop()` while keeping the shared process warm; custom launches and persistent contexts delegate to the real browser and close with the handle. | `new: testing` (internal tooling) |
| FR-004 | Keep Django's async-safety guard enabled: allow ORM calls from the main test greenlet when only Playwright's idle loop pointer is set, without `DJANGO_ALLOW_ASYNC_UNSAFE`; reject genuine async loops and Playwright event greenlets. | `new: testing` (internal tooling) |
| FR-005 | Replace fixed sleeps with state waits where a positive `expect`/state wait already follows, and add a `wait_for_animations` helper for hover-reveal transitions; keep intentional timing waits (audio/video timers, debounce/hold delays, negative timing assertions). | `new: testing` (internal tooling) |
| FR-006 | Add `tblib` to `requirements-dev.txt` so parallel workers can report real failure tracebacks. | `new: testing` (internal tooling) |
| FR-007 | Document the parallel/keepdb runner, shared warm browser, async-guard rule, state waits and test-writing rules for future maintainers in `docs/e2e-testing.md`, linked from `docs/ARCHITECTURE.md` Testing and `README.md`. | `new: testing` (internal tooling) |
| FR-008 | No product-visible behaviour SHALL change; only test harness, tests, dev dependency, ignore rules and docs change. | `new: testing` (internal tooling) |

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Runner command composition defaults are correct and options are not duplicated. | Unit tests in `tests/test_run_e2e.py` pass. |
| SC-002 | Tagged selection covers every E2E test class. | `tests.test_ci_test_selection` passes. |
| SC-003 | One warm browser per worker with fresh contexts; special launches and persistent contexts keep working. | Focused E2E run (`scripts/run_e2e.py` with 2 workers) shows the shared-browser path working; code inspection of `tests/e2e/browser.py`. |
| SC-004 | ORM in test setup/test body works with the shared browser without disabling Django's async guard. | Focused runs of `tests.e2e.test_app_settings` (signin) and `tests.e2e.test_entries.EntryModalE2ETests.test_add_after_first_entry_from_home_inserts_before_second` pass; `DJANGO_ALLOW_ASYNC_UNSAFE` is absent. |
| SC-005 | Fixed waits reduced where a state wait follows; intentional waits preserved. | Diff shows 67 fixed waits removed across 20 files (~28.8 s nominal) and `wait_for_animations` used in `_reveal`; focused affected green modules pass. |
| SC-006 | Parallel failure reporting shows the underlying assertion, not a pickle error. | `scripts/run_e2e.py tests.e2e.test_mobile_verses tests.e2e.test_hymn_verse_owner_edit --workers 2` reports the geometry assertion instead of `TypeError`. |
| SC-007 | Documentation matches the runner and harness. | Inspection of `docs/e2e-testing.md`, `docs/ARCHITECTURE.md` Testing and `README.md` links. |

## UI/UX

n/a — no user-visible surface; test harness, tests, dev dependency and docs only.

## Assumptions

- The Windows machine lacks the repo's pinned Python 3.12; verification uses the worktree `.venv` Python 3.11 with the installed Django 5.2.17/Playwright 1.47.0 and local SQLite. CI remains the arbiter for the pinned 3.12/Postgres lane.
- Default worker cap is 4 to avoid excessive Chromium memory on small machines; `--workers` overrides it.
- Pre-existing red E2E tests (known-red board cards and local baseline failures such as geometry/Playwright glob assertions) stay out of scope; item 5 is the next slice.
- The full suite is not run in this slice's checks because it is long and contains known pre-existing reds; focused parallel runs cover the changed paths.

## Clarifications

- None — owner instruction was to implement fixes 1–4 and defer item 5 to the next slice.
- Follow-up during the slice: the developer guide `docs/e2e-testing.md` was added for future maintainers and recorded in FR-007/SC-007, `plan.md`, `tasks.md`, `converge.md`, `fold.md` and ITEM-330.
