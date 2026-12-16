# Quickstart: Prevent false-positive stale-page invalidation

**Spec**: [spec.md](spec.md)

## Prerequisites

- Python 3.11+ with project dependencies installed (`DJANGO_DEVELOPMENT_MODE=True` for local SQLite test runs).
- Node.js (v24.18.0 verified on this host) on `PATH` for executing real client JS modules in `tests/test_freshness_js.py`.
- Optional (for browser E2E suite): `playwright` Python package + Chromium binary (`pip install playwright && playwright install chromium`).

## Setup

From the slice worktree root (`C:/Users/Javan/.gemini/antigravity/worktrees/302-stale-page-false-positives/multimedia-gkps-klender`):

```powershell
$env:DJANGO_DEVELOPMENT_MODE = "True"
```

## Run

Start the local development server if inspecting manually in a browser:

```powershell
py -3.11 manage.py runserver
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Freshness endpoints, template view attrs & entry reorder JSON | `py -3.11 manage.py test multimedia.web.tests.FreshnessEndpointTests multimedia.web.tests.ServiceEntryReorderTests multimedia.web.tests.ReadingViewTests` | Passes all endpoint `no-store`, `kind=template`, `data-page-kind`, and reorder `version` assertions |
| Reading HTTP cache parity (`/` middleware) | `py -3.11 manage.py test multimedia.web.test_reading_position.ReadingPositionTests` | Passes unchanged `PrivateHtmlCacheMiddleware` assertions |
| Verse reorder JSON & version bump | `py -3.11 manage.py test multimedia.web.reading.test_verses.VerseVerbTests` | Passes including updated parent `version` in JSON response |
| Client JS freshness/race/bfcache/sync logic | `py -3.11 manage.py test tests.test_freshness_js` | Passes all Node-executed unit tests for `freshness.js`, `reading.js`, `reorder.js`, and `songs_verse.js` |

## Not yet runnable

- **Playwright E2E suite (`tests/e2e/test_live_reading_freshness.py`)**: `playwright` is not installed in the Python 3.11 environment on this Windows host (`ModuleNotFoundError: No module named 'playwright'`). During implementation and verification here, `tests/e2e/test_live_reading_freshness.py` carries `@tag('e2e')` and `@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')` (matching `tests/e2e/test_sidebar_save_freshness.py`), and `tests.test_ci_test_selection` fails on pre-existing unguarded E2E modules (`tests/e2e/test_companion_page.py`) in the local environment without Playwright. Run the full E2E check in CI or an environment with Playwright installed:
  - `python manage.py test tests.e2e.test_live_reading_freshness`
  - `python manage.py test tests.test_ci_test_selection`
