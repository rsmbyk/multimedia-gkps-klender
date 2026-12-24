# Implementation Plan: Faster Playwright E2E suite

**Spec**: `specs/306-e2e-suite-speed/spec.md`
**Branch**: `feat/306-e2e-suite-speed`
**Bump**: `none` — test-only/internal tooling; no user-visible behaviour change (VER-05)
**Preview**: `n/a — no visible surface; test runner and test harness only`

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 pinned; verified locally on 3.11.9 |
| Primary dependencies | Django 5.2.17, Playwright 1.47.0, `tblib==3.2.2` (dev) |
| Storage | Local SQLite via `DJANGO_DEVELOPMENT_MODE=True` when `DATABASE_URL` is unset; Postgres via compose/env otherwise |
| Testing | Django test runner, `tests/test_run_e2e.py`, `tests/test_ci_test_selection.py`, focused Playwright E2E runs |
| Target platform | Windows and POSIX developer machines; CI Linux |
| Project type | Django web app with Playwright E2E suite |
| Performance goals | Parallel workers; one warm Playwright driver/Chromium per worker process; fixed waits replaced by state waits where safe |
| Constraints | Keep Django async-safety guard enabled; no `DJANGO_ALLOW_ASYNC_UNSAFE`; no product code changes; intentional timing waits kept |
| Scale / scope | E2E test harness, 123 modified E2E imports, 20 files with sleep reductions, dev dependency, ignore rules, docs |

## Constitution Check

No `CONSTITUTION.md` exists (SDD-01). The repo bar is the suite plus no unwanted behaviour change. No violation claimed.
Re-checked after Phase 1: pass.

## Phase 0 — Research

See `research.md` — five decisions (parallel/keepdb runner, shared warm browser + leases, Django async guard approach, selective state-wait conversion, `tblib` for parallel failures). **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — n/a — no domain entities; thread-local browser lease objects only.
- `contracts/` — `none.md` — no external interface.
- `quickstart.md` — commands to check runner, tags, focused parallel E2E runs; links to the developer guide.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `scripts/run_e2e.py` | `test` → `tests/test_run_e2e.py::RunE2ECommandTests` | defaults, pass-through, no duplicate flags, SQLite env |
| FR-001 | `scripts/run_e2e.py` | `manual` — run focused parallel command | observed 2 tests in 16.715 s with 2 workers, keepdb reused |
| FR-002 | `tests/e2e/test_*.py` tags | `test` → `tests/test_ci_test_selection.py::E2ETaggingTests` | 6 previously untagged classes now tagged |
| FR-003 | `tests/e2e/browser.py` | `test` → focused E2E run + `manual` — probe/inspection | shared process, per-test lease, custom launches delegated |
| FR-004 | `tests/e2e/browser.py` (`_install_django_async_guard`) | `test` → `tests.e2e.test_app_settings` signin + `tests.e2e.test_entries` add entry | ORM in setup/test body works; env override absent |
| FR-005 | `tests/e2e/browser.py` (`wait_for_animations`), 20 E2E files | `test` → focused green modules (`test_confirmation_button_lock`, `test_entry_delete_accept_lock`, `test_preview_mode_confirm_lock`, `test_sidebar_delete_confirm_lock`, `test_media_remove_confirm_lock`) | 67 waits removed; intentional waits kept |
| FR-006 | `requirements-dev.txt` | `test` → parallel run with a failing geometry test reports real assertion | `tblib==3.2.2` installed |
| FR-007 | `docs/e2e-testing.md`, `docs/ARCHITECTURE.md`, `README.md` | `inspection` — guide covers runner flags, kept SQLite clones, shared browser, async guard, state waits and known-reds; linked from ARCHITECTURE Testing and README | |
| FR-008 | changed files | `inspection` — only tests, test harness, dev requirements, `.gitignore`, docs | no product code diff |
| SC-001 | `tests/test_run_e2e.py` | `test` | 5 tests pass |
| SC-002 | `tests/test_ci_test_selection.py` | `test` | 1 test passes |
| SC-003 | `tests/e2e/browser.py` | `inspection` + focused run | wrapper reviewed |
| SC-004 | `tests/e2e/browser.py` | `test` | focused runs pass |
| SC-005 | E2E files | `inspection` + focused tests | 66 removed + `_reveal` helper replacement |
| SC-006 | `requirements-dev.txt` / runner | `test` | parallel failure shows assertion |
| SC-007 | `docs/e2e-testing.md`, `docs/ARCHITECTURE.md`, `README.md` | `inspection` — guide exists, covers the harness, and both links resolve | |
| US1/AC1–AC3 | `scripts/run_e2e.py` | `test` + `manual` | unit tests + focused run |
| US2/AC1–AC3 | `tests/e2e/browser.py` | `test` + `inspection` | focused runs + review |
| US3/AC1–AC3 | E2E files | `inspection` + focused tests | selective conversion |

**Verification split**: 14 test · 7 inspection · 1 manual

## Complexity Tracking

None — zero Constitution exceptions.

## Project Structure

### Documentation

```text
specs/306-e2e-suite-speed/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  analysis.md  converge.md  fold.md
  contracts/none.md  checklists/requirements.md
```

### Source

```text
scripts/run_e2e.py                 # cross-platform parallel E2E runner
tests/e2e/browser.py               # shared warm browser, leases, Django guard, wait_for_animations
tests/e2e/conftest.py              # E2ECase shared base imported by spec 303 layout tests
tests/e2e/test_*.py                # shared browser imports, missing e2e tags, state-wait cleanup
tests/test_run_e2e.py              # runner command composition tests
requirements-dev.txt               # tblib for parallel tracebacks
.gitignore                         # SQLite test clones
docs/ARCHITECTURE.md               # Testing section, links to the guide
docs/e2e-testing.md                # developer guide: runner, shared browser, waits, async guard
README.md                          # docs link to the guide
backlog/items/ITEM-330-e2e-suite-speed.md + backlog/board.md
```

### Structure Decision

`scripts/` is the existing home for repo helper scripts; `tests/e2e/browser.py` sits beside the suite it serves; tests live in `tests/` per TDD repo notes.
