# Quickstart — the Generate chooser's text preview is read-only

**Slice**: `specs/279-chooser-preview-read-only` · **Card**: ITEM-303
**Branch**: `feat/279-chooser-preview-read-only` (worktree
`/home/rsmbyk/Projects/multimedia-gkps-klender-279`)

## 1. Run the new e2e

```bash
cd /home/rsmbyk/Projects/multimedia-gkps-klender-279
export DATABASE_URL=$(docker exec multimedia-gkps-klender-web-1 printenv DATABASE_URL \
  | python3 -c 'import sys; from urllib.parse import urlsplit, urlunsplit; p=urlsplit(sys.stdin.read().strip()); p=p._replace(netloc=p.netloc.replace("db:5432","127.0.0.1:59075"), path="/gkps139"); print(urlunsplit(p))')
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_a_chooser_text_preview_is_view_only \
  --keepdb
```

Expected: `OK`. The test builds a template with a four-option text choice (default multi-line,
single-screen, custom `[1]`, custom `[1,3]`) and two ordinary entries (multi-line and
single-screen), previews all four options and both ordinary entries, and asserts the
read-only/footer/escape/close sequence and the editable ordinary states.

## 2. Run the neighbouring preview/chooser and app tests

```bash
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_escape_closes_the_preview_not_the_dialog_under_it \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_the_chooser_shows_a_text_options_words \
  multimedia.web.tests.ServiceEntryViewTests.test_viewer_can_read_preview_but_cannot_change_breaks \
  multimedia.web.tests.ServiceEntryViewTests.test_preview_breaks_save_and_reset_without_editing_the_text \
  multimedia.web.tests.ServiceEntryViewTests.test_viewer_chooser_option_is_read_only \
  --keepdb
```

Expected: `OK` (6 tests).

## 3. Base comparison (new test red before the slice)

Use a separate worktree at the base commit, not a stash:

```bash
cd /home/rsmbyk/Projects
git worktree add ../multimedia-gkps-klender-base-279 4532b0ce
cp /home/rsmbyk/Projects/multimedia-gkps-klender-279/tests/e2e/test_tatib_templates.py \
   /home/rsmbyk/Projects/multimedia-gkps-klender-base-279/tests/e2e/
cd /home/rsmbyk/Projects/multimedia-gkps-klender-base-279
export DATABASE_URL=$(docker exec multimedia-gkps-klender-web-1 printenv DATABASE_URL \
  | python3 -c 'import sys; from urllib.parse import urlsplit, urlunsplit; p=urlsplit(sys.stdin.read().strip()); p=p._replace(netloc=p.netloc.replace("db:5432","127.0.0.1:59075"), path="/gkps139base"); print(urlunsplit(p))')
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_tatib_templates.TataIbadahTemplateE2ETests.test_a_chooser_text_preview_is_view_only \
  --keepdb
# expected: FAIL — the option source is editable (canEdit=true)
```

Then run the same command in the slice worktree (with `/gkps139` above) and expect `OK`. The
base copy is test-only; the slice's source is what makes the test pass.

## 4. Look at the preview

Open `specs/279-chooser-preview-read-only/preview/index.html` directly (or use the desktop
chat's preview directive). Five panels: read-only default multi-line, read-only custom `[1]`,
read-only single-screen option (no gap rows), editable multi-line ordinary entry, and
read-only ordinary single-screen entry. The toolbar toggles light/dark. The README records the
measured footer heights and gap counts; the e2e is the real-page evidence.

## 5. Notes

- Tests need `--keepdb` for repeat runs. The full `TataIbadahTemplateE2ETests` module has
  pre-existing failures on develop (dark-theme ink assertions and the copy-confirmation layout);
  run the new and neighbouring tests, not the whole module, in this slice.
- The static preview needs no collectstatic. A live probe of the worktree uses its `static/`;
  after editing `static/web/preview.js`, run `collectstatic` and restart the dev server, or use
  the e2e (it serves the source through `StaticFilesStorage`).