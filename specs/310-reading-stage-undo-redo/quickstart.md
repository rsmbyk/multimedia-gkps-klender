# Quickstart: spec 310 reading-stage undo/redo

Links: `data-model.md` (stack/entry shapes), `research.md` (decisions D1–D10),
`plan.md` (traceability). This slice adds no endpoint (`contracts/` says so).

## Run it (after Implement)

From the slice worktree root (`../multimedia-gkps-klender-310`):

```bash
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8765
```

## Walk it manually

Open a dated service at `http://127.0.0.1:8765/tatib/<id>/` with editing on:

1. Edit an entry's text and Save — the pill morphs in top-centre (`Undo` on,
   `Redo` disabled after an undo only).
2. Press **Undo** — the entry returns to its prior words; **Redo** enables.
   Press **Redo** — the edit reapplies.
3. Delete an entry (confirm) — **Undo** brings it back at the same seam.
4. Drag a contents row to a new order — **Undo** restores the prior order.
5. Open a song, edit a verse — the same pill on the song's action line;
   undo/redo behave identically. No full-page reload should occur.
6. Navigate to another song/service/Bible page — the pill is gone; back on
   the first page it starts at rest.
7. Force a stale page (edit the same record in a second tab) — the
   "edited elsewhere" badge shows and the pill hides with it.

## Verify it

The two new labels are created by this slice's Tasks (TDD: failing test first),
so until Implement lands them they are **not-yet-runnable — files do not exist
yet**; the regression lane runs today:

```bash
# JS stack/morph/identity logic (Node VM harness, spec 302 pattern) — new in this slice
python manage.py test tests.test_history_js --noinput -v 1
# Browser acceptance per edit kind incl. freshness hiding (Playwright) — new in this slice
python scripts/run_e2e.py tests.e2e.test_reading_history -v 2
# Regression lanes the slice touches — runnable today, must stay green throughout
python manage.py test tests.test_freshness_js multimedia.web.reading.test_verses --noinput -v 1
```

The E2E lane needs the usual one-time `playwright install chromium`
(`docs/e2e-testing.md`); if the browser is unavailable the focused labels
above are marked not-yet-runnable for that reason only, never skipped silently.
