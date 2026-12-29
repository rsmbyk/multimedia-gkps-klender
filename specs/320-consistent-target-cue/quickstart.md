# Quickstart: One consistent target highlight cue

**Spec**: `specs/320-consistent-target-cue/spec.md`
Links: `contracts/README.md` (`none`), `data-model.md` (`none`).

## Prerequisites

- The project's Python environment (repo: Python 3.12 / Django 4.0; any
  existing environment with the project requirements is equivalent).
- Playwright Chromium installed once: `python -m playwright install chromium`.
- No new dependency.

## Setup

From the repo root on the slice branch (`feat/320-consistent-target-cue`):

```sh
python -m playwright install chromium
```

## Run

Static preview: open `specs/320-consistent-target-cue/preview/index.html`
directly in a browser, or serve the repo root on loopback so the relative
`static/styles/design/` links resolve:

```sh
python -m http.server 8137 --bind 127.0.0.1 --directory .
```

Then open `http://127.0.0.1:8137/specs/320-consistent-target-cue/preview/index.html`.
Six demos cover: contents row → stage entry, entry header → Bible passage,
entry header → song, item search result, in-place save flash, and a new target
flash triggered while a save flash is running. The reduced-motion checkbox
shows the answered behavior for each.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Server tests for song target links and marks (FR-005, FR-006, FR-007, FR-009) | `python manage.py test multimedia.web.tests --noinput -v 1` | All tests in `multimedia/web/tests.py` pass |
| Reading-shell E2E: contents, Bible, song, search targets (US1–US4, FR-001–FR-004, FR-006, FR-007, FR-012, SC-001–SC-004, SC-006) | `python scripts/run_e2e.py tests.e2e.test_reading --workers 1 -v 2` | All tests in `tests/e2e/test_reading.py` pass |
| Save E2E: shared cue timing and changed-row rules (US5, FR-008, FR-011, SC-005, SC-006) | `python scripts/run_e2e.py tests.e2e.test_inplace_updates --workers 1 -v 2` | All tests in `tests/e2e/test_inplace_updates.py` pass |
| Reorder flash regression (FR-002, FR-008) | `python scripts/run_e2e.py tests.e2e.test_reorder --workers 1 -v 2` | Pass |

Only these targeted modules are claimed; no full-suite result is claimed from
them.

## Not yet runnable

- The new E2E and server test functions named in `plan.md` do not exist until
  Implement adds them under TDD; their commands fail until then by design. The
  existing tests in those modules run today, with the spec 075 ignore test and
  the in-place timing pins updated during Implement.
