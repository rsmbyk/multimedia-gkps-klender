# Contracts: Faster Playwright E2E suite

**Spec**: `specs/306-e2e-suite-speed/spec.md`

External contracts: **none**. No HTTP endpoint, API payload, route, DOM contract, or stored shape changes.

Internal tooling contract for orientation:

- `scripts/run_e2e.py` accepts `--workers N`, `--no-keepdb`, and passes all other arguments to `manage.py test`; defaults add `tests/e2e`, `--tag=e2e`, `--parallel=<workers>`, `--keepdb`, `--noinput`, and local SQLite mode when `DATABASE_URL` is unset.
- `tests/e2e/browser.py::sync_playwright()` mirrors Playwright's `.start()`/`.stop()` and context-manager API for the Chromium browser; `wait_for_animations(locator)` waits for CSS animations/transitions on one locator.
