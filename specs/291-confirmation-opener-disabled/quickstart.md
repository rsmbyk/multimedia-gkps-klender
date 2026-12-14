# Quickstart: Confirmation buttons stay enabled while their dialog is open

**Spec**: `specs/291-confirmation-opener-disabled/spec.md`
**Branch**: `fix/291-confirmation-opener-disabled`

## Prerequisites

- The main checkout's venv: `../multimedia-gkps-klender/.venv/bin/python`
  (this slice's worktree has no venv of its own).
- `DJANGO_DEVELOPMENT_MODE=True` selects the throwaway SQLite database.
- Playwright's Chromium installed for the E2E lane (as in spec 280's
  quickstart). The Media Library tests stub the companion at the loopback
  boundary; no running companion is needed.

## Setup

None beyond the prerequisites. For the static preview, open
`specs/291-confirmation-opener-disabled/preview/index.html` directly.

## Run

```sh
# New browser acceptance, one file per surface
DJANGO_DEVELOPMENT_MODE=True ../multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_confirmation_button_lock \
  tests.e2e.test_sidebar_delete_confirm_lock \
  tests.e2e.test_preview_mode_confirm_lock \
  tests.e2e.test_media_remove_confirm_lock \
  tests.e2e.test_entry_delete_accept_lock --keepdb -v 2

# Neighbours that must stay green (all touched dialogs and exclusions)
DJANGO_DEVELOPMENT_MODE=True ../multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_copy_as_template_asks_and_copies \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_a_fill_in_and_a_choice_settle_then_create \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_escape_closes_the_confirmation_and_not_the_dialog \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_dirty_escape_raises_guard_then_dismisses_it \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_cancel_closes_only_the_confirmation \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_the_scrim_closes_the_confirmation \
  --keepdb -v 1

# Syntax of the changed scripts
node --check static/web/editors.js && node --check static/web/generate.js \
  && node --check static/web/entries.js && node --check static/web/preview.js \
  && node --check static/web/media-library.js
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Opener + accept state across routes and failed accepts | new E2E files above | `OK` — every assertion green; each function red before its fix (recorded in `converge.md`) |
| Neighbouring dialog behaviour | neighbours above | `OK` |
| Excluded controls unchanged | targeted verse-delete / OBS-prompt / delete-modal neighbours in the E2E files | `OK` |
| No schema change | `DJANGO_DEVELOPMENT_MODE=True ../multimedia-gkps-klender/.venv/bin/python manage.py makemigrations --check --dry-run` | no changes |
| No CSS change | `git diff --name-only` after Implement | no `static/styles/**` paths |
| Script syntax | `node --check` above | clean |

## Not yet runnable

- Nothing. The static preview opens directly; the E2E runs against the
  development-mode test database with no companion.
