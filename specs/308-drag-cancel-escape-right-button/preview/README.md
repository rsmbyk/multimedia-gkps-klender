# Live preview — spec 308

**Spec**: `specs/308-drag-cancel-escape-right-button/spec.md`
**Shape**: `live`
**Open**: a dated service at `/tatib/<id>/` (contents sidebar) and an ordinary song at `/songs/<id>/` (verse list), served by the project itself.

The change adds no pixels — it adds an exit from a state that already exists — so
the preview is the real screens in their current drag anatomy. A static page
cannot show the grab, the ghost or the write, so this slice previews live
(SDD-06).

## Run

From the slice worktree root:

```bash
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8765
```

## Walk it

On a service's contents list (`/tatib/<id>/`, 1440×900):

1. Press and hold a row's grip (or the row itself) and drag it over another row:
   the ghost copy rides the pointer 1:1, the real row stays as a tinted
   placeholder, the other rows part one slot at a time, and the numbers follow
   (spec 081).
2. **After this slice:** press Escape — or click the right mouse button — before
   letting go. The ghost disappears and every row, number and stage section is
   back where the drag found it; nothing was saved. Letting go of the buttons
   afterwards changes nothing and does not jump to the row's entry.
3. Drop it with the left button instead: the order writes at once, as today.

On an ordinary song (`/songs/<id>/`, 1440×900):

1. Hover a verse, grab its grip: the verses collapse to 44px one-line rows, the
   ghost rides the pointer, and the number in hand reads `from→now` (R40).
2. **After this slice:** Escape or the right button puts the verse back — full
   lyric lines, the add row, and the 1…n numbers all return; nothing was saved.
3. At phone width (390×844) there is no grip: hold the verse to drag it (R90).
   That gesture is unchanged; an interrupted hold now restores instead of
   saving a half-dragged order.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| dragging (entries) | hold a contents row, move >3px | ghost at pointer 1:1, placeholder row tinted, numbers follow the slot |
| dragging (verses) | hold a verse grip on hover | 44px rows, add row hidden, number reads `from→now` |
| cancelled | Escape or right button mid-drag | pre-drag order, numbers and full lines restored, no save |
| dropped | release the left button | one write, both lists in the dropped order |
| phone hold | press and hold a verse 500ms at 390px | same collapse and ghost; interrupt it and the order restores |

Measurements are frozen in `spec.md` §UI/UX; the E2E suites
(`tests/e2e/test_reorder.py`, `tests/e2e/test_verse_reorder.py`) measure the
cancelled and dropped states against the server order.
