# Quickstart: next-screen congregation cue

**Slice**: `specs/288-next-screen-cue` · **Card**: ITEM-311

## Links

- Spec: `specs/288-next-screen-cue/spec.md` · Checklist: `specs/288-next-screen-cue/checklists/requirements.md` · Plan: `specs/288-next-screen-cue/plan.md`
- Preview (real page): `http://127.0.0.1:8766/projector?service=336` (slice worktree, seeded service 336) — the approved preview.
- Preview (static mock): `specs/288-next-screen-cue/preview/index.html` — self-contained fallback; `probe.py` is its harness.
- Design: `docs/spec/projector.md`, `docs/spec/reading.md` (spec 059 voices), `docs/GLOSSARY.md`.
- Code: `multimedia/web/templates/reading/projector_controls.html`, `static/web/projector.js`, `static/styles/design/projector.css`.

## Run evidence

| Command | Runnable? | Result |
| --- | --- | --- |
| `.../multimedia-gkps-klender/.venv/bin/python specs/288-next-screen-cue/preview/probe.py` (from the worktree) | yes | 8/8 rows, no failures; 34×24 box, bright `rgb(232,228,220)`, 8px gap, plain state `display:none` |
| `.../.venv/bin/python /home/rsmbyk/.hermes/cache/scratch/gkps_real_cue_probe.py` (real page at 8766, service 336) | yes | `FAILURES: none`; mark 34×24 at x1332, `#keys` 34×24 at x1374, gap 8, bright vs muted keyboard, shown at `1/2`, hidden at `2/2` |
| `.../.venv/bin/python manage.py test tests.e2e.test_projector_cue` | **not yet** | the test file does not exist yet; it is the TDD deliverable and is written at Tasks, red-first, before the implementation |
| by-hand on the real page | yes | see below |

## By-hand

1. Open the real page (approved preview) with the seeded service 336.
2. At the `P: Marilah kita bangkit berdiri` screen, look at the bottom-right: the bright mark sits immediately left of the keyboard-shortcuts button, same row, 8px gap.
3. Step to the `J: Amin.` screen: the mark disappears; the cue text is unchanged.
4. Toggle plain (key **`p`**), return to projector (**`x`**): the cue is unchanged; the mark follows the next screen as before.
5. At 375×700, step to a congregational next screen: the mark and the next-entry button may come close — see plan finding F1; the reserved-space recommendation is a gate-2 decision, not yet applied.

## Seeded service

Service 336 is seeded by `/home/rsmbyk/.hermes/cache/scratch/gkps_seed_preview.py` (`P: Marilah…` → `J: Amin.`, rest, `Berdiri`, `P: Tuhan…`, `Persembahan`, `P: Kembalikan…`, `KJ 152` with `J: Amin.`). If the seed service id changes, reseed and update the preview URL; the repo e2e builds its own service and does not depend on this id.

## Not yet runnable

The repo e2e is the durable test; it is not run until `tests/e2e/test_projector_cue.py` exists at Tasks. The scratch probes measure the current implementation and are not repo deliverables.