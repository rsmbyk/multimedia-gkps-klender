# Quickstart: red-suite cleanup verification

Run from the slice worktree root. Use the main checkout's venv
(`/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python`) — the worktree has none —
and make sure `tblib` is installed in it (`uv pip install --python <venv> tblib==3.2.2`).

```bash
PY=/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python

# 1. Unit lane, intended Postgres shape (compose db on published port 59075)
DATABASE_URL=postgresql://multimedia:multimedia@127.0.0.1:59075/multimedia \
  $PY manage.py test --exclude-tag=e2e --noinput -v 1

# 2. Unit lane, local SQLite shape (FR-001)
env -u DATABASE_URL DJANGO_DEVELOPMENT_MODE=True \
  $PY manage.py test --exclude-tag=e2e --noinput -v 1

# 3. One E2E module (parallel inside the module)
env -u DATABASE_URL $PY scripts/run_e2e.py tests.e2e.test_entry_pickers --workers 4 -v 1

# 4. Serial fallback for a module whose failure traceback cannot be pickled
env -u DATABASE_URL $PY scripts/run_e2e.py tests.e2e.test_reading --workers 1 -v 1

# 5. Runner/tag sanity (fast)
env -u DATABASE_URL DJANGO_DEVELOPMENT_MODE=True $PY manage.py test \
  tests.test_run_e2e tests.test_ci_test_selection --noinput -v 1
```

Status: steps 1–2 runnable now (step 2 red on FR-001 until the vendor branch lands). Step 3 is
the per-family check; the full inventory is the per-module sweep over all `tests/e2e/test_*.py`
modules (each exit recorded), because one full parallel run aborts on an unpicklable traceback
(see `research.md` D001).
