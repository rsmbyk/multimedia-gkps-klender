# Quickstart: align the mini Bible book and chapter tiles

**Spec**: `specs/317-mini-bible-tile-alignment/spec.md`

## Prerequisites

- The repo venv (`.venv/bin/python`) with Django + Playwright; local
  Chrome at `/usr/bin/google-chrome` (the E2E module launches it
  explicitly, as spec 237's module does).
- No database service: `scripts/run_e2e.py` uses SQLite when
  `DATABASE_URL` is unset.

## Setup

```sh
git worktree list   # slice lives in ../multimedia-gkps-klender-317 on fix/317-mini-bible-tile-alignment
```

## Run

```sh
# static preview (no server): open specs/317-mini-bible-tile-alignment/preview/index.html
# targeted E2E (after the Implement tasks create the module):
.venv/bin/python scripts/run_e2e.py tests.e2e.test_bible_mini_tile_alignment -v 2
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Preview numbers | open `preview/index.html`, toggle the button | after: tops 83/83, delta 0px; before: 80/83, delta +3px |
| Tile alignment at rest (SC-001/002) | targeted E2E module | delta 0px, 44px tiles, 60px pitches (62px at the seam) |
| `reading/R52` reserve (SC-003) | targeted E2E module | `.ch__body` computed `padding-top` = 3px |
| Scope guards (SC-004) | inspection per plan traceability | expanded list and ≤720px grid readouts unchanged |

## Not yet runnable

- The targeted E2E module does not exist until the US1 test task lands
  (red first, per TDD-01); the preview above is runnable now and
  carries the same readouts.
