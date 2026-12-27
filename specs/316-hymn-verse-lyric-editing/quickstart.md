# Quickstart: Edit hymn-book verse lyrics for the signed-in owner

**Spec**: `specs/316-hymn-verse-lyric-editing/spec.md` · See [`data-model.md`](data-model.md) and [`contracts/endpoints.md`](contracts/endpoints.md).

## Prerequisites

- The project venv in the main checkout
  (`~/Projects/multimedia-gkps-klender/.venv/bin/python`) — slice
  worktrees share it.
- `DJANGO_DEVELOPMENT_MODE=True` for the test lane (sqlite; no compose
  database needed for these classes).
- No `APP_SETTINGS_TOTP_SECRET` needed for tests: the owner session in
  tests is established by posting to `/settings/` password mode or by
  `totp.totp_code` against the RFC test secret (see
  `multimedia/app_settings/tests.py` helpers).

## Setup

From this worktree root:

```sh
export DJANGO_DEVELOPMENT_MODE=True
```

## Run

Targeted domain lanes:

```sh
~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  multimedia.web.reading.test_verses \
  multimedia.api.songs.tests \
  multimedia.web.reading.test_verse_add_gate.HymnOwnerSongPageTests
```

Live preview (owner vs locked hymn song page) — see
[`preview/README.md`](preview/README.md) for the fixture and the
runserver command from this worktree.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Owner hymn lyric edit + refusals (web) | targeted lane above | `test_verses` OK, incl. new `HymnOwnerVerseEditTests` |
| API hymn-write refusals + ordinary controls | `multimedia.api.songs.tests` | `HymnApiWriteRefusalTests` OK (one pre-existing baseline failure in another test of the file — see plan traceability) |
| Song-page owner context | `HymnOwnerSongPageTests` | pencil flag only under owner session; lyric-only modal |
| Visible flow | `tests/e2e/test_hymn_verse_owner_edit.py` | sign in at `/settings/`, edit a hymn verse on its page, pencil gone after sign-out (Playwright; run when the browser lane is up) |

## Not yet runnable

- The E2E browser lane on a machine without Playwright/Chromium — the
  domain lanes above carry the contract; the E2E follows the repo's
  usual skip-unless-available pattern.
- Production verification (real `/settings/` sign-in on the deployed
  host) — waits until the slice merges to `develop` and deploys.
