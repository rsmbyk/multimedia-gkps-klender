# Quickstart: Only changed rows flash after an in-place update

**Spec**: `specs/311-in-place-changed-row-flash/spec.md`
Links: `contracts/README.md` (`none`), `data-model.md` (`none`).

## Prerequisites

- The project's Python environment (repo: Python 3.12 + Django 4.0; any
  existing environment with the project requirements is equivalent).
- Playwright Chromium installed once: `python -m playwright install chromium`.

## Setup

No new dependency. From the repo root on the slice branch:

```sh
python -m playwright install chromium
```

## Run

Static preview: open `specs/311-in-place-changed-row-flash/preview/index.html`
directly in a browser. The page loads the real design tokens and
`components.css` by relative path; demos 1–4 cover a songbook edit, a stage
entry edit, a stage entry add (new entry and contents row enter then flash) and
a contents list renumbering.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| New and existing in-place E2E cases (US1, US2, FR-001–FR-005, SC-001–SC-004) | `python scripts/run_e2e.py tests.e2e.test_inplace_updates --workers 1 -v 2` | All tests in `tests/e2e/test_inplace_updates.py` pass |
| Focus restoration regression (FR-006, SC-005) | `python scripts/run_e2e.py tests.e2e.test_editor.EditorE2ETests.test_a_created_template_restores_focus_to_its_row --workers 1 -v 2` | Pass |
| Sidebar keyboard navigation regression (FR-006, SC-005) | `python scripts/run_e2e.py tests.e2e.test_sidebar_keyboard --workers 1 -v 2` | Pass |
| Sort, buckets and quiet destination regressions (FR-006, SC-005) | `python scripts/run_e2e.py tests.e2e.test_song_sort_retained tests.e2e.test_empty_date_group tests.e2e.test_navigation_pending --workers 1 -v 2` | Pass |

Only these targeted modules are claimed; no full-suite result is claimed from
them.

## Reproduction of the defect (before the fix)

1. Open a songbook with three songs, edit one song and save: every song row
   receives `row-flash`; only the edited row should.
2. Open a service with several entries, edit one entry and save: every stage
   entry receives `tatib__flash`; only the edited entry should.
3. Add an entry to an open service: existing entries and renumbered contents
   rows flash; only the new entry and its new contents row should flash after
   entering, and unchanged or renumbered rows should stay calm.

## Not yet runnable

- The ten new tests named in `plan.md` do not exist until Implement adds them;
  the command above fails until then by design (TDD red step). The existing
  tests in that module and the regression modules run today.
