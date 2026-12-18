# Research: Faster Playwright E2E suite

**Spec**: `specs/306-e2e-suite-speed/spec.md`
**Unknowns remaining**: 0

## D001 — Parallel workers with `--keepdb` and local SQLite fallback

- **Decision**: Add `scripts/run_e2e.py` that invokes `manage.py test` with `tests/e2e`, `--tag=e2e`, `--parallel=<workers>` (default `min(4, CPU)`), `--keepdb`, `--noinput`, and sets `DJANGO_DEVELOPMENT_MODE=True` when `DATABASE_URL` is unset. `--workers N` and `--no-keepdb` are runner options; all other arguments pass through.
- **Rationale**: Django 5.2 supports parallel test runners; with SQLite it creates file clones (`default_1.sqlite3`, `default_2.sqlite3`) which `--keepdb` reuses on later runs (measured: second 2-worker run reported “Using existing clone” and skipped migrations). Unit tests pin command construction.
- **Alternatives considered**: A Django management command — rejected because scripts already hold repo tooling and the runner needs to launch a subprocess with environment setup. Shell script — rejected for Windows/POSIX portability.
- **Provenance**: research; measured CLI run on this machine.

## D002 — One warm Playwright driver/browser per worker, per-test leases

- **Decision**: `tests/e2e/browser.py` exposes a drop-in `sync_playwright()` whose `.start()` returns a handle backed by a process-global driver and Chromium. Each handle keeps leases for contexts/pages created through it; `browser.close()`/`playwright.stop()` closes those contexts and the lease but leaves the shared process warm. Custom launch kwargs and `launch_persistent_context` delegate to the real browser and are closed with the handle.
- **Rationale**: Driver start measured ~1.64 s, Chromium launch ~0.83 s, page ~0.64 s; originally repeated in every `setUp` (132 classes / 1,443 tests). Fresh context per test keeps cookies/storage isolated.
- **Alternatives considered**: Session-scoped single context — rejected because tests would leak storage/cookies. Stopping Playwright per test — rejected because it preserves the startup cost.
- **Provenance**: research; measured startup probes and focused runs.

## D003 — Keep Django async guard enabled without `DJANGO_ALLOW_ASYNC_UNSAFE`

- **Decision**: When the shared Playwright starts, patch `django.utils.asyncio.get_running_loop` so it raises `RuntimeError` (Django's “no loop” path) only when the reported loop is Playwright's loop and execution is in the main test greenlet; all other cases call the original. Do not set `DJANGO_ALLOW_ASYNC_UNSAFE`.
- **Rationale**: Playwright leaves its event loop registered as the thread's running loop between sync calls, making Django raise `SynchronousOnlyOperation` from test main-greenlet ORM calls even though the loop is paused in another greenlet. The repo explicitly rejects `DJANGO_ALLOW_ASYNC_UNSAFE` (ITEM-013). Guarding by loop identity and main greenlet keeps genuine async contexts and Playwright event handlers protected.
- **Alternatives considered**: `DJANGO_ALLOW_ASYNC_UNSAFE=true` — rejected by repo rule. Patching Playwright internals to clear/re-set the loop per call — tried and rejected because it broke Playwright sync helpers (`expect_response`/event greenlets deadlocked).
- **Provenance**: research; measured probes and focused runs (`test_entries` add-entry, `test_app_settings` signin).

## D004 — Selective fixed-sleep replacement with state waits

- **Decision**: Remove `wait_for_timeout` lines whose next non-comment line is a positive `expect` or state wait; add `wait_for_animations(locator)` using `element.getAnimations()` for hover-reveal transitions and use it in `test_entries._reveal`. Keep intentional timing waits (audio/video timers, debounce/hold delays, negative assertions, layout timing).
- **Rationale**: 923 calls summed to ~405,785 ms nominal; 66 waits followed directly by state waits can be removed without weakening synchronization, and a 250 ms hover sleep becomes a real animation wait. Playwright `expect` retries until the state holds, so removing preceding blind sleeps speeds passing runs and reduces flakes.
- **Alternatives considered**: Blanket replacement of every sleep with `wait_for_function` — rejected because intentional delays (Escape hold, debounce, audio length, negative timing) would change test meaning. Replacing only in one module — rejected as too narrow; 20 files touched via conservative rule.
- **Provenance**: research; diff and focused green module runs.

## D005 — `tblib` for parallel failure reporting

- **Decision**: Add `tblib==3.2.2` to `requirements-dev.txt`.
- **Rationale**: Django's parallel runner needs picklable exception tracebacks; without `tblib`, any failing test in a worker surfaces as `TypeError: cannot pickle 'traceback' object` instead of the real assertion. After adding it, a parallel run reported the real geometry assertion.
- **Alternatives considered**: Serial-only failures — rejected; parallel suite must report failures honestly.
- **Provenance**: research; measured parallel run before/after install.

## Open

None.
