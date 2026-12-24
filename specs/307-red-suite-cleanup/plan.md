# Implementation Plan: Fix the red test suite

**Spec**: `specs/307-red-suite-cleanup/spec.md`
**Branch**: `fix/307-red-suite-cleanup`
**Bump**: `none` — test-only plus behaviour-restoring fixes; no user-visible change beyond
FR-001's dev-mode answer (VER-05)
**Preview**: `n/a — no visible surface; test harness, tests, and restoration fixes only`

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 (`.venv`), Django 5.2.20, Playwright Chromium |
| Primary dependencies | `tblib==3.2.2` (dev, for parallel tracebacks) |
| Storage | Postgres via compose (unit lane, published port 59075); local SQLite via `DJANGO_DEVELOPMENT_MODE=True` (E2E lane + SQLite unit check) |
| Testing | Django runner; E2E per-module sweep `scripts/run_e2e.py <module> --workers 4` |
| Target platform | Linux dev machine (this session); CI remains arbiter |
| Performance goals | Sweep, not serial: ~124 module runs, parallel inside each |
| Constraints | No skipped/deleted/weakened tests without recorded reason (TDD-07/09); every moved expectation cites its spec/fold; product fixed where measurement contradicts `docs/spec/` |
| Scale / scope | 195 failing E2E tests / 56 modules + 1 unit-shape error at baseline |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document one job | pass | behaviour stays in `docs/spec/` folds; this pack records test-side attribution only |
| 2. Owner approves | pass | owner's 2026-12-18 instruction is the approval for this slice (recorded in spec/card) |
| 3. Evidence beats assertion | pass | every family re-measured on the running page; sweep is the evidence |
| 4. Record keeps what it retracts | pass | baseline inventory + per-family notes kept in `research.md`/`converge.md` |
| 5. Reversible by default | pass | slice worktree; no push without owner's word; no branch deletion |
| 6. No names, no secrets | pass | local compose credentials stay in `docker-compose.yml` (already the repo's dev default) |
| 7. Smallest honest thing | pass | vendor branch only where the endpoint truly 500s; helpers fixed where the harness is wrong |

Re-checked after Phase 1: pass (no violations claimed).

## Phase 0 — Research

See `research.md` — D001 sweep method, D002 Postgres lane + SQLite fallback, D003 drawer
dismissal, D004 locator scoping, D005 stale-vs-product rule. Per-family attributions appended
during Implement. **Unknowns remaining: 0** for method; per-module causes are Implement work.

## Phase 1 — Design

- `data-model.md` — n/a — no domain entities.
- `contracts/` — `none.md` — internal only (FR-001 keeps the existing API contract).
- `quickstart.md` — the exact verification commands.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `multimedia/api/search/views.py` | `test` → `multimedia.api.search.tests.SongSearchSoftDeleteTests` (SQLite + Postgres runs) | vendor branch; Postgres ranking unchanged |
| FR-002 | `tests/e2e/test_entry_pickers.py`, `test_entry_preview.py`, `test_immediate_editor_open.py`, `test_mobile_pickers.py` helpers | `test` → those modules green; `test_drawer_shell` still green | backdrop-click dismissal in helpers |
| FR-003 | editor locators across `test_editor`, `test_entries`, `test_sidebar_save_freshness`, `test_immediate_editor_open`, `test_edit_request_feedback`, others as found | `test` → those modules green | scope to `dialog[open]` |
| FR-004 | per-module expectations (56 modules) | `test` → module green + `inspection` of `research.md` attribution notes | cite spec/fold per family |
| FR-005 | product files per case found | `test` → the module that caught it, plus capability's other guards | enumerated in `converge.md` as found |
| FR-006 | `backlog/` cards absorbed | `inspection` → card statuses vs sweep evidence | close or re-scope with evidence |
| FR-007 | sweep script + summary | `manual` — per-module sweep run, summary recorded in `converge.md` | parallel-run pickle abort documented in D001 |

**Verification split**: 6 test · 1 inspection · 1 manual (FR-007's sweep is both the method and
its own evidence run).

## Complexity Tracking

None — zero Constitution exceptions.

## Project Structure

```text
specs/307-red-suite-cleanup/   spec, plan, research, quickstart, tasks, converge/fold at the end
backlog/items/ITEM-331-red-suite-cleanup.md + board row
multimedia/api/search/views.py       FR-001 vendor branch (only planned product change)
tests/e2e/*                          helpers, locators, expectations per family
docs/spec/search.md                  created at Fold only if FR-001 folds as new capability
```
