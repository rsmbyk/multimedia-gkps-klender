# Quickstart — Preview the current value in a service entry's new/edit modal

**Slice**: `specs/281-entry-modal-preview` · **Card**: ITEM-305
**Branch**: `feat/281-entry-modal-preview` (worktree
`/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/281-entry-modal-preview`)

## 1. Run the new endpoint tests

```bash
cd /home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/281-entry-modal-preview
export DATABASE_URL=$(docker exec multimedia-gkps-klender-web-1 printenv DATABASE_URL \
  | python3 -c 'import sys; from urllib.parse import urlsplit, urlunsplit; p=urlsplit(sys.stdin.read().strip()); p=p._replace(netloc=p.netloc.replace("db:5432","127.0.0.1:59075"), path="/gkps146"); print(urlunsplit(p))')
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  multimedia.web.reading.test_entry_preview --keepdb
```

Expected: `Ran 9 tests ... OK` (6.3 s on `gkps146`). The module covers the saved split, the reset
split plus notice, new text with the selected mode and no breaks, a missing entry falling back,
scripture ranges and the 400 cases, song tabs and the 400 cases, and the unknown kind.

## 2. Run the new modal E2E tests

```bash
cd /home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/281-entry-modal-preview
export DATABASE_URL=$(docker exec multimedia-gkps-klender-web-1 printenv DATABASE_URL \
  | python3 -c 'import sys; from urllib.parse import urlsplit, urlunsplit; p=urlsplit(sys.stdin.read().strip()); p=p._replace(netloc=p.netloc.replace("db:5432","127.0.0.1:59075"), path="/gkps146"); print(urlunsplit(p))')
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_entry_preview.EntryPreviewE2ETests.test_the_modal_preview_shows_each_kind_before_saving \
  tests.e2e.test_entry_preview.EntryPreviewE2ETests.test_the_modal_preview_shows_the_edited_text_before_saving \
  --keepdb
```

Expected: `Ran 2 tests ... OK` (26.3 s). The first opens Edit for a passage, a song and a media
entry and presses Preview (passage reference/verses, song heading/verses/tabs, a chosen PNG), then
closes the modals; the second edits the textarea, previews the unsaved words, closes, and checks
the stage still shows the old text.

## 3. Base comparison (new tests red before the slice)

Use a separate worktree at the base commit, not a stash:

```bash
cd /home/rsmbyk/Projects
git worktree add ../multimedia-gkps-klender-base-280 6408edfa
cp /home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/281-entry-modal-preview/tests/e2e/test_entry_preview.py \
   /home/rsmbyk/Projects/multimedia-gkps-klender-base-280/tests/e2e/
cp /home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/281-entry-modal-preview/multimedia/web/reading/test_entry_preview.py \
   /home/rsmbyk/Projects/multimedia-gkps-klender-base-280/multimedia/web/reading/
cd /home/rsmbyk/Projects/multimedia-gkps-klender-base-280
export DATABASE_URL=$(docker exec multimedia-gkps-klender-web-1 printenv DATABASE_URL \
  | python3 -c 'import sys; from urllib.parse import urlsplit, urlunsplit; p=urlsplit(sys.stdin.read().strip()); p=p._replace(netloc=p.netloc.replace("db:5432","127.0.0.1:59075"), path="/gkps146base"); print(urlunsplit(p))')
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_entry_preview.EntryPreviewE2ETests.test_the_modal_preview_shows_each_kind_before_saving \
  --keepdb
# expected: FAIL — no [data-entry-preview] button and no /editor/entry/preview/ route
```

Then run the same command in the slice worktree (with `/gkps146` above) and expect `OK`. The base
copy is test-only; the slice's source is what makes the tests pass.

## 4. Look at the preview

Open a service page (`/tatib/<pk>/`, e.g. `/tatib/100/` from the list), **Edit** or **Add** an
entry, and press **Preview** in the action row (left of Cancel/Save). The dialog is the stage's
`#previewModal`; Escape or an overlay click closes only it, and focus returns to Preview.

For the recorded geometry/media probes:

```bash
cd /home/rsmbyk/.hermes/cache/scratch
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python probe_slides.py
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python probe_icon.py
```

They need the dev server on `127.0.0.1:8765` running the worktree with a seeded service page and
current static. The recorded run (10 assertions) passed: Preview at the row's left edge 326px,
Save at 1114px, the media notice centred (dx=dy=0), and uploaded/library slides painting 1/2. A
re-run against the currently running 8765 fails at the first step (`FAIL no entry form` /
`FAIL no media form`) because that server predates the slice and `/tatib/` is the service list, not
a service page; restart the server on the worktree with a fresh DB (or open `/tatib/<pk>/` first)
before re-running.

## 5. Notes

- Tests need `--keepdb` for repeat runs. The full `test_entry_preview.py` module has three
  pre-existing errors (arrow-key/header-scroll, where `#chapters` intercepts the preview body)
  that reproduce on the base; they are not slice failures.
- The new E2E file needed a fixture fix: `ServiceEntry.verses` stores verse IDs, not numbers
  (spec 189), so the fixture now reads the created verses' own pks.
- The static preview needs no collectstatic. A live probe of the worktree uses its `static/`; after
  editing `static/web/preview.js`, run `collectstatic` and restart the dev server, or use the E2E
  (it serves the source through `StaticFilesStorage`).
- Not yet runnable: the full `test_entry_preview.py` module is green except its three pre-existing
  errors, and a clean probe re-run needs a restarted server/current static; the recorded 10-assertion
  results stand from the slice session.