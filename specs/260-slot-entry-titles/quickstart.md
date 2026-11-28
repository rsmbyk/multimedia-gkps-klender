# Quickstart: spec 260

All commands run from the slice worktree `~/Projects/multimedia-gkps-klender-260`. The compose
stack lives in the main checkout; `preview/db_url.py` reads its canonical URL at run time and never
writes a credential to disk.

## Live preview (already running at gate 1)

```sh
export DATABASE_URL=$(python specs/260-slot-entry-titles/preview/db_url.py)
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 0.0.0.0:8780 --noreload
```

Base comparison, from the detached worktree `~/Projects/gkps-260-base` at `335e82dd`, on port 8781
with the same `DATABASE_URL`. Both point at template pk 324.

## Seed the fixture (idempotent)

```sh
export DATABASE_URL=$(python specs/260-slot-entry-titles/preview/db_url.py)
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python specs/260-slot-entry-titles/preview/seed.py
```

Creates the four slot shapes: text fill-in `Doa Pembuka`, media fill-in `Liturgi`, text choice
`Penutup` (options `Ops A` / `Ops B`) and media choice `Gambar Penutup` (option `Gambar Opsi`).

## Frozen before/after numbers

```sh
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python specs/260-slot-entry-titles/preview/probe.py
```

One compact JSON object per line for base and slice: Title `value`, `readOnly`, `disabled`, value
after a real keyboard insertion, the 400 re-render, and the ordinary/Add-option forms. No injection
into either page; both are the real worktrees. Confirm both URLs return 200 first.

```sh
export DATABASE_URL=$(python specs/260-slot-entry-titles/preview/db_url.py)
(cd /home/rsmbyk/Projects/gkps-260-base && /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python \
  /home/rsmbyk/Projects/multimedia-gkps-klender-260/specs/260-slot-entry-titles/preview/check_generate.py)
(cd /home/rsmbyk/Projects/multimedia-gkps-klender-260 && /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python \
  specs/260-slot-entry-titles/preview/check_generate.py)
```

`check_generate.py` wraps the `Client().post()` in `transaction.atomic()` because the generate view
uses `select_for_update`.

## Targeted tests (fast, in-between evidence)

```sh
export DATABASE_URL=$(python specs/260-slot-entry-titles/preview/db_url.py gkps260tests)
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  multimedia.web.test_tatib_templates --keepdb
```

The throwaway database name keeps the run isolated from other sessions sharing this Postgres.
`preview/db_url.py gkps260tests` overrides only the database name.

Playwright acceptance (`tests.e2e.test_slot_title_field`) is **not yet runnable** — the module is
written during Implement and executed at the push step, as the owner requires. Its command will be:

```sh
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_slot_title_field --keepdb
```

## Interfaces

- [contracts/entry-modal.md](contracts/entry-modal.md) — `slot` parameter and readonly field.
- [contracts/generate.md](contracts/generate.md) — unchanged request, changed title source.
- [data-model.md](data-model.md) — fields and render context.
