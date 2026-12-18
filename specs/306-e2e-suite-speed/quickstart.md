# Quickstart: Faster Playwright E2E suite

Commands from the slice worktree root. Verification on this machine uses the worktree `.venv` (Python 3.11.9, Django 5.2.17, Playwright 1.47.0, local SQLite because Docker/Postgres is unavailable and `.python-version` is 3.12).

```bash
# 1. Fast runner/tag checks
DJANGO_DEVELOPMENT_MODE=True .venv/Scripts/python.exe manage.py check
DJANGO_DEVELOPMENT_MODE=True .venv/Scripts/python.exe manage.py test tests.test_run_e2e tests.test_ci_test_selection --keepdb --noinput -v 1

# 2. Focused parallel E2E run (local SQLite default, keepdb, warm browser)
env -u DATABASE_URL .venv/Scripts/python.exe scripts/run_e2e.py \
  tests.e2e.test_confirmation_button_lock \
  tests.e2e.test_entry_delete_accept_lock \
  tests.e2e.test_preview_mode_confirm_lock \
  tests.e2e.test_sidebar_delete_confirm_lock \
  tests.e2e.test_media_remove_confirm_lock \
  --workers 2 -v 1

# 3. Full tagged suite (parallel workers, reusable test DB)
python scripts/run_e2e.py

# 4. Schema drift check
DJANGO_DEVELOPMENT_MODE=True .venv/Scripts/python.exe manage.py makemigrations --check --dry-run
```

Developer guide for future maintainers: [`docs/e2e-testing.md`](../../docs/e2e-testing.md) (runner, shared browser, waits, async guard).

Status: steps 1–4 are runnable. Step 3 is intentionally not run in this slice: the suite is long and contains pre-existing red tests (including the board's known-red E2E cards), which item 5 handles in the next slice. Focused runs cover the changed harness and state-wait paths; CI remains the arbiter for the full suite.
