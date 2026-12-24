# Quickstart — spec 295

Links: `research.md` (D1–D4), `data-model.md` (`none`), `contracts/README.md` (`none`),
`preview/index.html` (After/Now matrix).

## Run the slice's tests (after Implement)

Targeted first (repo convention: full browser matrix deferred to push):

```bash
python manage.py test tests.e2e.test_pending_consistency --noinput -v 1
python manage.py test tests.e2e.test_navigation_pending --noinput -v 1
python manage.py test tests.e2e.test_inplace_updates --noinput -v 1
```

E2E needs a Chromium for Playwright (`python -m playwright install chromium` once). These
commands are marked not-yet-runnable until Implement lands
`tests/e2e/test_pending_consistency.py` and updates
`test_media_library_direct_load_shows_a_loading_state` for the three-row skeleton; the
sibling modules run today.

## Manual smoke

1. Open `/bible/1/1/`, click `/bible/1/2/` in the sidebar: the stage placeholder is seeded
   “Kejadian 2”. Refresh that chapter in place (the freshness badge, or
   `window.gkpsNavigate(location.href, {kind:'refresh'})` in the console): the same anatomy
   and seed appear, not a generic “Loading…”.
2. Search a song and a service, click each result with a slow response: the song placeholder
   shows the song title/eyebrow and the service placeholder shows the service name — neither
   is a Bible skeleton.
3. Open `/media-library/` directly and click the Media Library rail tile: both show the same
   three file-row skeletons and “Loading files…” until they resolve.
4. Edit a song and save: the row updates in place with no placeholder, bar or `aria-busy`
   (spec 293 regression).
5. Static preview: open `preview/index.html`, use `After`/`Now` and the case buttons; the
   probe prints 15/15.