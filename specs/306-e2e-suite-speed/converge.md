# Convergence: Faster Playwright E2E suite

**Spec**: `specs/306-e2e-suite-speed/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-17

**Checked**: code against Plan's traceability table by each declared method.

| Row | Method | Evidence | Outcome |
| --- | --- | --- | --- |
| `FR-001`, `SC-001`, `US1/AC1–AC3` | test | `tests.test_run_e2e` + `tests.test_ci_test_selection`: 6 tests OK; focused runner with 2 workers ran 2 tests OK in 16.715 s using existing clones | met |
| `FR-002`, `SC-002` | test | `tests.test_ci_test_selection` passes after tagging six classes | met |
| `FR-003`, `SC-003`, `US2/AC1–AC3` | test + inspection | Shared browser/lease code inspected; focused parallel run (2 workers) passes `test_app_settings` signin + `test_entries` add-entry with ORM in setup/test body | met |
| `FR-004`, `SC-004` | test | Focused ORM runs pass with `DJANGO_ALLOW_ASYNC_UNSAFE` absent; guard only ignores Playwright loop in main greenlet | met |
| `FR-005`, `SC-005`, `US3/AC1–AC3` | test + inspection | Diff shows 66 waits removed in 20 files + `_reveal` fixed sleep replaced by `wait_for_animations`; `test_confirmation_button_lock` 9 tests OK; four confirm-lock modules 11 tests OK; `test_hymn_verse_owner_edit` 3 tests OK | met |
| `FR-006`, `SC-006` | test | Parallel run of `test_mobile_verses` + `test_hymn_verse_owner_edit` with 2 workers reported `AssertionError: 313.5625 not greater than or equal to 320` (real failure) after `tblib==3.2.2` | met |
| `FR-007`, `SC-007` | inspection | `docs/ARCHITECTURE.md` Testing names runner defaults, `--workers`, focused labels and warm browser | met |
| `FR-008` | inspection | Changed paths: `.gitignore`, `docs/ARCHITECTURE.md`, `requirements-dev.txt`, `scripts/run_e2e.py`, `tests/`, `specs/306-e2e-suite-speed/`, `backlog/`; no product app/static/template code | met |

**Baseline reds observed (out of scope, item 5 next slice)**:

- `tests.e2e.test_mobile_verses.MobileVersesE2ETests.test_add_verse_button_is_full_width_on_phone` — width `313.5625` vs `>= 320` geometry assertion; test body not materially touched (only two unrelated sleeps removed elsewhere in module).
- `tests.e2e.test_entries` — multiple failures/errors in this environment: strict-mode locators for `.editor__save`/`.editor__cancel` resolving to multiple always-present hidden dialogs, empty-service tile count, add-control opacity, verse-less song copy, picker bounding-box timeouts; not introduced by shared browser (single tests fail alone; wrapper only changes driver reuse).
- `tests.e2e.test_app_settings.test_activity_logs_in_header_multiselect_filters_pagination_and_mobile_drawer` — `wait_for_url('**page=2**')` pattern does not match `/settings/activity-logs/?page=2` under Playwright 1.47 `URLMatcher`; pre-existing test bug; not fixed here.
- Known-red board items ITEM-184 / ITEM-215 / ITEM-217 / ITEM-137 / ITEM-153 etc. remain untouched.
- Full `python scripts/run_e2e.py` suite not run in this slice; focused parallel checks cover the harness; full suite remains CI's job once item 5 lands.

**Findings**: none attributable to this slice. Baseline out-of-scope reds recorded above.

**Outcome**: Converged (pass 1). Every row checked by its declared method; no accepted gaps.

## Pass 2 — 2026-12-18

**Checked**: follow-up developer documentation added after pass 1.

| Row | Method | Evidence | Outcome |
| --- | --- | --- | --- |
| `FR-007`, `SC-007` | inspection | `docs/e2e-testing.md` covers runner usage and flags, kept SQLite clones and `--no-keepdb`, shared browser imports and fresh contexts, the no-`DJANGO_ALLOW_ASYNC_UNSAFE` rule and guard scope, `wait_for_animations` and intentional timing waits, and `tblib`/known-reds. `grep -n "e2e-testing" docs/ARCHITECTURE.md README.md` confirmed both links. | met |
| `FR-008` | inspection | Follow-up adds `docs/e2e-testing.md` and docs links only; no product code changed. | met |

**Findings**: none. The pass-1 documentation row was narrower than the guide now in the repo; this pass records the wider guide.

**Outcome**: Converged (pass 2). No accepted gaps.
