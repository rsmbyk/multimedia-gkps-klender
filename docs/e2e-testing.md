# Playwright E2E suite: runner, shared browser and waits

This page explains the E2E test harness added in slice 306, and how to work with it.
Read [`ARCHITECTURE.md`](ARCHITECTURE.md) Testing for the overall test lanes.

## Quick start

Run from the repository root after `playwright install chromium` and after installing
`requirements-dev.txt` (it includes `tblib`).

```bash
# All E2E tests: parallel workers, kept local test DB, e2e tag only
python scripts/run_e2e.py

# Focused module or test, with normal Django test options passed through
python scripts/run_e2e.py tests.e2e.test_reading -v 2

# Choose the worker count (serial debugging when 1)
python scripts/run_e2e.py --workers 2
python scripts/run_e2e.py tests.e2e.test_entries --workers 1

# Do not reuse the test database (use after model/migration changes)
python scripts/run_e2e.py --no-keepdb

# Show runner options
python scripts/run_e2e.py --help
```

### What `scripts/run_e2e.py` does

- Runs Django's `manage.py test` on `tests/e2e` when you pass no test labels.
- Adds `--tag=e2e` unless you pass a tag or exclude-tag option.
- Adds `--parallel=<workers>` with a default of `min(4, CPU)`; `--workers N` changes it,
  and `--workers 1` omits `--parallel`.
- Adds `--keepdb` and `--noinput` unless you pass them (`--no-keepdb` turns keepdb off).
- Sets `DJANGO_DEVELOPMENT_MODE=True` so tests use local SQLite when `DATABASE_URL` is
  not set. If `DATABASE_URL` is set, the runner uses that database as Django normally does.
- Passes every other argument and test label through to `manage.py test`.

With `--keepdb`, Django reuses the test database and its parallel clone files
(`test_*.sqlite3`, `default_*.sqlite3`) between runs. These files are git-ignored.
Use `--no-keepdb` when migrations or schema changes must be re-applied.

CI keeps its own lane and workflow; the runner is the local speed-up path.

## Shared warm browser per worker

Starting Playwright and Chromium in every `setUp` cost seconds per test. Each test
worker now keeps one Playwright driver and one Chromium process for the whole run
(`tests/e2e/browser.py`). Every test still gets a fresh browser context, so cookies
and storage do not leak between tests.

### How to use it in tests

Import the suite's `sync_playwright` instead of Playwright's own:

```python
from playwright.sync_api import expect
from tests.e2e.browser import sync_playwright, wait_for_animations
```

Keep the existing test pattern:

```python
def setUp(self):
    super().setUp()
    # finish ORM setup first, as usual
    self._playwright = sync_playwright().start()
    self.browser = self._playwright.chromium.launch()

def tearDown(self):
    self.browser.close()
    self._playwright.stop()
    super().tearDown()

def _page(self, url):
    page = self.browser.new_page(viewport={'width': 1440, 'height': 900})
    page.goto(self.live_server_url + url)
    page.wait_for_load_state('networkidle')
    return page
```

- `sync_playwright().start()` returns a handle backed by the worker's shared driver
  and Chromium.
- `browser.new_page(...)` or `browser.new_context(...)` creates a fresh context for
  that test. Do not share a context or page between tests.
- `browser.close()` and `playwright.stop()` close the test's own contexts and leave the
  shared driver and Chromium warm for the next test.
- A launch with custom options (`headless=False`, `executable_path`, `args`, etc.) or
  `launch_persistent_context` delegates to the real Playwright browser and closes with
  the handle.
- Every E2E test class must carry `@tag('e2e')`; `tests/test_ci_test_selection.py`
  guards this.
- `tests/e2e/conftest.py` provides `E2ECase`, a `StaticLiveServerTestCase` base that
  opens a fresh context/page per test. New classes may use it or follow the existing
  `setUp`/`tearDown` pattern above.

### Django async guard

Do not set `DJANGO_ALLOW_ASYNC_UNSAFE`. It is not acceptable in this repo (ITEM-013).

Playwright's sync API leaves its event loop registered on the thread between calls.
Django then thinks an async loop is running and raises `SynchronousOnlyOperation`
for ORM calls in tests. The shared browser patches `django.utils.asyncio.get_running_loop`
so Django ignores only Playwright's idle loop, and only in the main test greenlet.
Real async code and Playwright event callbacks still raise as before.

In practice: run ORM setup in `setUp` and ORM assertions in the test body as usual.
Do not call the ORM from Playwright event callbacks or other greenlets.

## Wait on state, not fixed sleeps

Use Playwright state waits and `expect(...)` assertions. They retry until the DOM or
network state holds, so passing tests finish sooner and flaky timing sleeps are not
needed.

```python
# Wait for a CSS animation or transition on an element to finish
wait_for_animations(locator, timeout=5000)
```

`wait_for_animations` checks `element.getAnimations()` until no animation is running.
Use it for hover-reveal controls and similar transitions.

Rules for waits:

- Do not add a new `wait_for_timeout` before a positive `expect` or state wait; the
  state wait already synchronizes.
- Keep intentional timing waits: audio/video playback length, debounce or hold delays
  (for example Escape/delete hold), and negative timing assertions.
- If a test needs a real delay, add a short comment saying why the delay is part of
  the behaviour being tested.

## Known-red tests

The suite has pre-existing red tests listed on the board (`backlog/board.md`, known-red
E2E cards). Parallel workers report the real failure traceback because `tblib` is in
`requirements-dev.txt`; without it Django's parallel runner shows
`TypeError: cannot pickle 'traceback' object` instead of the assertion.
