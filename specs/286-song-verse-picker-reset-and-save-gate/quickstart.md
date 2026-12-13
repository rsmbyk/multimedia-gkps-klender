# Quickstart: a same-song re-pick keeps the verses, and Save follows the ticked set

**Spec**: `specs/286-song-verse-picker-reset-and-save-gate/spec.md` ·
`contracts/none.md` · `data-model.md`

## Prerequisites

- The slice worktree
  `~/.hermes/worktrees/multimedia-gkps-klender/286-song-verse-reset-save-gate` on
  `fix/286-song-verse-picker-reset-and-save-gate`.
- The main checkout's virtualenv at
  `~/Projects/multimedia-gkps-klender/.venv/bin/python`.
- The compose Postgres service; build `DATABASE_URL` at run time from the container password and
  the published `127.0.0.1:59075` on the throwaway `gkps286` database. Do not write credentials
  to a file.
- Node (for `node --check`), Playwright, and a browser for the static preview.

## Setup

```sh
cd ~/.hermes/worktrees/multimedia-gkps-klender/286-song-verse-reset-save-gate
# Build DATABASE_URL from the container password and 127.0.0.1:59075/gkps286 at run time.
```

## Run

```sh
cd ~/.hermes/worktrees/multimedia-gkps-klender/286-song-verse-reset-save-gate
~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 0.0.0.0:8765 --noreload
```

Open `specs/286-song-verse-picker-reset-and-save-gate/preview/index.html` directly for the static
states, or the portable `song-verse-picker-preview.html` with no sibling files.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Preview script parses | `node --check specs/286-song-verse-picker-reset-and-save-gate/preview/preview.js` | no output, exit 0 |
| Portable preview is current | `python3 specs/286-song-verse-picker-reset-and-save-gate/preview/build_standalone.py` | file path and byte count |
| Preview states | `.../preview/probe_states.py` | 7/7 PASS (fresh, keep, edit, different, empty, no-verse, no-song) |
| Picker and save-gate pins | `manage.py test tests.e2e.test_song_entry_pickers tests.e2e.test_required_save_gate --keepdb` | 21/21 OK |
| Three-module run | `manage.py test tests.e2e.test_song_entry_pickers tests.e2e.test_required_save_gate tests.e2e.test_tatib_entry_controls --keepdb` | 49/51; the two failures are the base Tatib owed-ink color reds, reproduced on `75987246` |
| Unit suite | `manage.py test multimedia.tatib.tests multimedia.web.tests` | 5 failures + 6 errors pre-existing on base `75987246`, not this slice |

## Not yet runnable / notes

- The full E2E suite is deferred to the push step; the loop is the three modules above.
- `tests/e2e/test_entry_pickers.py` has a known backdrop race on unmodified `develop`; it is not
  a gate for this slice.
- The two Tatib color reds and the unit-suite reds are pre-existing on base; recorded, not fixed
  here.