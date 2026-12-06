# Quickstart: a converted deck keeps the fills its pictures paint

**Spec**: `specs/265-emf-cell-backgrounds/spec.md`

## Prerequisites

- Python 3.12 with `requirements.txt` (the patcher itself is stdlib-only).
- LibreOffice (`soffice`) for the conversion tests — they skip themselves when it is absent.
- No new dependencies, no services, no env vars beyond the repo's usual test vars.

## Setup

```sh
# from the repo root, on branch fix/265-emf-cell-backgrounds — the repo's usual test lane
uv run --with-requirements requirements.txt python manage.py test multimedia.test_local_media
```

## Run

```sh
DJANGO_DEVELOPMENT_MODE=True DJANGO_SECRET_KEY=test \
  uv run --with-requirements requirements.txt \
  python manage.py test multimedia.test_local_media
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Patcher unit tests (qualify / flip / fail-safe) | `python manage.py test multimedia.test_local_media` | OK — synthetic EMFs: qualifying flips, `ETO_OPAQUE` / mixed-colour / no-text / truncated stay byte-identical |
| `.pptx` end-to-end | same command (LibreOffice present) | patched temp copy converts; pages {2, 11, 13, 14} gain fills, others pixel-identical |
| `.ppt` round-trip | same command (LibreOffice present) | in-test `--convert-to pt` fixture converts; fills appear (SC-006) |
| Stored deck untouched | same command | source SHA equal before/after (US1-AC3) |
| Revision regenerates derivatives | unit test on `CONVERTER_REVISION` | key changes vs `'1'` (FR-003) |
| Preview pairs | open `specs/265-emf-cell-backgrounds/preview/index.html` | four before/after page pairs (Gate-1 preview, unchanged) |

## Not yet runnable

- The reported deck's pages cannot be re-rendered here (D008 — the deck stays out of the repo);
  its measurements are recorded in `research.md` and the spec instead.
- Fold-time steps (VERSION/CHANGELOG/tag) run later in the process, per `docs/PROCESS.md`.
