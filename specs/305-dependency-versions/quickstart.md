# Quickstart: dependency versions on supported releases

Commands from the slice worktree root. The environment probe below was run on 2026-12-16 and passed.

```bash
# 1. Environment with the target set (the repo's dev venv is not modified by this slice)
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt   # after the pins are edited

# 2. Settings load and system check is clean
DJANGO_SECRET_KEY=local DATABASE_URL=sqlite:////tmp/probe.db DJANGO_DEBUG=False \
  .venv/bin/python manage.py check

# 3. No schema drift from the dependency change
.venv/bin/python manage.py makemigrations --dry-run --check

# 4. Unit suite (needs the compose Postgres; see the repo's local stack notes)
.venv/bin/python manage.py test tests multimedia --keepdb

# 5. Build static assets, as the container does
.venv/bin/python manage.py collectstatic --noinput
```

Status: steps 1–3 are runnable and were probed (step 2: `System check identified no issues (0 silenced)`). Steps 4–5 are runnable once the pins are edited; they are executed during Implement and their results land in `analysis.md`, not asserted here.

The compose stack is started from the main checkout, not from this worktree: `docker compose` derives its project from the project directory, so a worktree copy reports the services as absent.