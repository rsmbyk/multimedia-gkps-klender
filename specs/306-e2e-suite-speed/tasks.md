# Tasks: Faster Playwright E2E suite

**Spec**: `specs/306-e2e-suite-speed/spec.md`
**Plan**: `specs/306-e2e-suite-speed/plan.md`
**Verification split**: 14 test · 7 inspection · 1 manual

## Phase 1 — Setup

- [X] T001 [P] `tests/test_run_e2e.py` — add failing command-composition tests for defaults, labels, explicit options, `--no-keepdb`, and local SQLite env fallback.
- [X] T002 `scripts/run_e2e.py` — implement parallel/keepdb/local-SQLite runner with `--workers` and pass-through args.

## Phase 2 — Foundational

- [X] T003 `tests/e2e/browser.py` — shared warm Playwright driver/Chromium, per-test `BrowserLease`, custom launch delegation, `wait_for_animations`, Django async guard that ignores only Playwright's idle loop in the main test greenlet without `DJANGO_ALLOW_ASYNC_UNSAFE`.
- [X] T004 `tests/e2e/conftest.py` — add `E2ECase` shared base imported by the spec 303 layout tests; tag `e2e`, fresh context/page per test.
- [X] T005 `requirements-dev.txt` — add `tblib==3.2.2` so parallel worker failures report real tracebacks.
- [X] T006 `.gitignore` — ignore kept SQLite parallel clone files.

## Phase 3 — US1 (P1) Parallel runner and tags

**Goal**: Whole tagged E2E suite can run in parallel with a reusable test DB.
**Independent test**: `tests/test_run_e2e.py` + `tests/test_ci_test_selection.py` pass; focused `scripts/run_e2e.py --workers 2` reuses kept DB.

- [X] T007 [P] [US1] `tests/e2e/test_companion_page.py`, `test_live_display_transitions.py`, `test_verse_reference_notice.py`, `test_app_settings.py`, `test_media_library.py` — tag all previously untagged E2E classes with `e2e`.
- [X] T008 [US1] `scripts/run_e2e.py` — wire defaults and pass-through; verify 2-worker focused run uses `--keepdb` clones and passes.
- [X] T009 [P] [US1] `docs/ARCHITECTURE.md` — document runner defaults, warm browser, focused-label usage, and link to `docs/e2e-testing.md`.

## Phase 4 — US2 (P1) Warm browser per worker

**Goal**: One Playwright driver/Chromium per worker with fresh context per test and enabled async guard.
**Independent test**: Focused E2E run passes `test_app_settings` signin and `test_entries` add-entry; special/persistent launch paths inspected.

- [X] T010 [P] [US2] `tests/e2e/test_*.py` — point `sync_playwright` imports at `tests.e2e.browser` while keeping `expect` from Playwright.
- [X] T011 [US2] `tests/e2e/browser.py` — implement leases, shared process, loop guard; verify ORM in setup/test body and teardown work with async guard enabled.
- [X] T012 [US2] Verify focused shared-browser paths (`test_app_settings` signin, `test_entries` add-entry); record pre-existing failures in `converge.md` rather than fixing them.

## Phase 5 — US3 (P1) State waits

**Goal**: Remove blind waits where a state wait follows; wait on hover animations; keep intentional timing waits.
**Independent test**: 67 fixed waits removed across 20 files; focused green modules pass.

- [X] T013 [P] [US3] `tests/e2e/test_*.py` (20 files) — remove 66 `wait_for_timeout` calls immediately followed by positive `expect`/state waits.
- [X] T014 [US3] `tests/e2e/test_entries.py` — replace 250 ms `_reveal` sleep with `wait_for_animations`.
- [X] T015 [US3] Verify focused modified green modules: `test_confirmation_button_lock`, `test_entry_delete_accept_lock`, `test_preview_mode_confirm_lock`, `test_sidebar_delete_confirm_lock`, `test_media_remove_confirm_lock`.

## Phase 6 — Polish

- [X] T016 `specs/306-e2e-suite-speed/*` and `backlog/items/ITEM-330-e2e-suite-speed.md` + `backlog/board.md` — complete spec pack, card and board row (`bump: none`).
- [X] T017 Run `manage.py check`, `makemigrations --check --dry-run`, runner/tag tests, and focused parallel E2E checks; record real results in `analysis.md`/`converge.md`.

## Phase 7 — Convergence

- [X] T018 Run convergence pass against plan traceability; record findings and baseline pre-existing reds in `converge.md`.
- [X] T019 [P] `docs/e2e-testing.md` + links from `docs/ARCHITECTURE.md` Testing and `README.md` — add the full developer guide (runner flags, kept SQLite clones, shared browser, async-guard rule, `wait_for_animations`, state-wait rules, known-red notes); verified by inspection and link check.
