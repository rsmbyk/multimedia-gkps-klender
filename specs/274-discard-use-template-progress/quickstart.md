# Quickstart: Discard Use template progress from the leave confirmation

**Spec**: `specs/274-discard-use-template-progress/spec.md`
**Plan**: `specs/274-discard-use-template-progress/plan.md`

Links to `plan.md` (traceability), `data-model.md` (the record) and `contracts/none.md` (no
external interface) instead of duplicating them.

## Prerequisites

- Python 3.12 with the project venv (this worktree has none of its own; the main checkout's
  `.venv` at `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv` runs it).
- Playwright's Chromium for the E2E lane (already installed for the main checkout).
- `DJANGO_DEVELOPMENT_MODE=true` selects the local sqlite test database (settings.py); the
  test runner creates and destroys its own test database.

## Setup

None. No dependencies, migrations or environment changes in this slice.

## Run

Preview (static, no server): open
`specs/274-discard-use-template-progress/preview/index.html` in a browser.

Live page, once implemented: a template's page → **Use template**, settle a slot, **Cancel** —
the leave confirmation shows **Discard · Stay · Leave**.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| New Discard behaviour (red first, then green) | `DJANGO_DEVELOPMENT_MODE=true /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_use_template_progress.UseTemplateProgressE2ETests.test_discard_clears_the_saved_progress_and_closes tests.e2e.test_use_template_progress.UseTemplateProgressE2ETests.test_discard_leaves_another_templates_progress_untouched` | Both pass at Implement; both fail on the pre-slice tree (no Discard button) |
| Spec 253/255 behaviour unchanged | `DJANGO_DEVELOPMENT_MODE=true /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_use_template_progress tests.e2e.test_use_template_progress_persist` | Green, except any failure that reproduces identically on unmodified `develop` — named at Converge, not fixed here (SC-003) |

## Not yet runnable

- The two new E2E tests: they do not exist until Implement's red step writes them, and the
  behaviour they assert arrives with the implementation step after. Everything else above runs
  today.
