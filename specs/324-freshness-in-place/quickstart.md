# Quickstart: freshness updates the page in place (spec 324)

**Spec**: `specs/324-freshness-in-place/spec.md`
**Branch**: `feat/324-freshness-in-place`

Run from the worktree root. On this machine the E2E lane runs under the Python 3.11 / Django 5.2
/ Playwright 1.66 venv (the pinned venv is not installed here); the repo's pinned CI lane is
unchanged. Set `DJANGO_DEVELOPMENT_MODE=True` for the E2E modules.

## New modules (red first, then green)

```powershell
$env:DJANGO_DEVELOPMENT_MODE='True'
$py = 'C:\Users\Javan\projects\multimedia-gkps-klender-306\.venv\Scripts\python.exe'
& $py manage.py test tests.e2e.test_freshness_in_place -v 1     # E1 — US1, US2 (in place, badge, dialog, place)
& $py manage.py test tests.e2e.test_freshness_fallback -v 1     # E2 — US3 (failed fetch → invalidation, retry, Reload)
& $py manage.py test tests.e2e.test_editor_conflict_reopen -v 1 # E3 — FR-012 (409 → text kept → one more Save)
```

## Rewritten and guard suites (SC-006)

```powershell
& $py manage.py test tests.e2e.test_live_reading_freshness -v 1      # rewritten invalidation tests + existing fences
& $py manage.py test tests.e2e.test_navigation_freshness -v 1        # guard
& $py manage.py test tests.e2e.test_sidebar_save_freshness -v 1      # guard (R73)
& $py manage.py test tests.test_freshness_js tests.e2e.test_text_screen_breaks -v 1   # unit pins + target cue guard
```

## Preview check

Open `specs/324-freshness-in-place/preview/index.html` directly. Spec 324 mode: **Another
computer edits the service** → badge `… — updating…`, then new text, badge hidden, controls
enabled. **Edit "Votum" (entry 1)** open, then the edit → page updates behind the dialog, typed
text kept. **Save** → conflict re-opens the entry with the fresh content and the typed text; a
second **Save** applies it. **Another computer removes entry 1** with the dialog open → the
dialog closes. **The update fetch fails** → today's invalidation; **Poll now** with the toggle
off retries and clears it. **Today — invalidate (spec 258)** shows the old behaviour for
comparison.

## Manual look (recorded at Converge; not executable without a second client)

Two browsers on the same reading page: edit in one, watch the other update in place with the
badge. A dialog open during the edit stays open with its typed text; a save from it is refused
and re-opens with the fresh content. Block the browser's network for one poll → the page falls
back to the stale badge; unblock → the next poll updates it.
