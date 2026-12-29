# Quickstart: the projector page and the reading page select only the texts the owner named

**Spec**: `specs/318-projector-selection/spec.md`
**Contracts**: none (`contracts/README.md`); **Data model**: n/a, invariants only (`data-model.md`)

## Prerequisites

- Static previews: any desktop browser; nothing to install.
- E2E modules (after Implement): the repo venv with Django 4.0.1 and
  Playwright (Python) plus its Chromium (`pip install -r requirements-dev.txt`,
  `playwright install chromium`). The new modules use
  `tests.e2e.browser.sync_playwright` and `chromium.launch()`, so they do
  not need a system Chrome path.
- No database service: `scripts/run_e2e.py` uses SQLite when `DATABASE_URL`
  is unset.

## Setup

```sh
git worktree list   # the slice lives in the feat/318-projector-selection worktree
```

## Run

```sh
# static previews (no server): open either file directly
#   specs/318-projector-selection/preview/index.html    (projector page)
#   specs/318-projector-selection/preview/reading.html  (reading page)
# targeted E2E after the Implement tasks create the modules:
.venv/bin/python scripts/run_e2e.py tests.e2e.test_projector_selection tests.e2e.test_reading_selection -v 2
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Preview numbers (`## UI/UX`) | open `preview/index.html` and `preview/reading.html`, toggle "See production (before)" | projector `Ctrl+A` 157/245/237/355/93 → 0; reading `Ctrl+A` 684/400/640/427 → 506/198/207/427; Filter sheet 64 → 0 (clipboard unchanged); action sheet 51 → 17; preview modal 194 → 145, read-only 183 → 145; phone 143 → 73, 378 → 207 |
| Projector selection (SC-001–SC-004) | `.venv/bin/python scripts/run_e2e.py tests.e2e.test_projector_selection -v 2` | green after T003; red before (computed `auto`, `Ctrl+A` non-empty); both fields `selectionStart/End` and copy unchanged |
| Reading selection (SC-006–SC-013) | `.venv/bin/python scripts/run_e2e.py tests.e2e.test_reading_selection -v 2` | green after T014; red before on the computed `none` rows and the label words in `Ctrl+A` |
| Neighbouring guards (SC-005, SC-014) | `.venv/bin/python scripts/run_e2e.py tests.e2e.test_projector tests.e2e.test_projector_cue tests.e2e.test_projector_keys tests.e2e.test_projector_media_loading tests.e2e.test_reading tests.e2e.test_reading_history tests.e2e.test_reading_project tests.e2e.test_live_reading_freshness tests.e2e.test_targeted_reading_updates -v 1` | green, unchanged |
| Context-menu rows (manual) | projector: open `/projector?service=<pk>`, right-click the stage → Select all, then Copy; reading: Bible chapter `/bible/<pk>/<n>/` → Select all, `/search?q=<q>` at 390×844 → open the Filter sheet → Select all, open a Tata Ibadah entry preview → Select all | projector selection stays empty and the clipboard keeps the sentinel; Bible takes the stage alone, the Filter sheet selects nothing, the preview modal takes the entry text and reference alone |

## Not yet runnable

- Nothing outstanding: both E2E modules exist (`tests/e2e/test_projector_selection.py`,
  `tests/e2e/test_reading_selection.py`) and ran green on 2026-12-29 (6/6 and 12/12).
- On the machine that ran the slice the lane used Python 3.11.9 with a temporary venv
  holding Django 5.2.9 and Playwright 1.66.1 (Chromium 161.0.8219.4), because no venv for
  the pinned `requirements.txt` (Django 6.1.4, Playwright 1.47.0) exists there; re-run the
  commands in CI's pinned environment before merge.
