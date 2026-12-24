---
id: ITEM-330
status: done
title: 'Speed up the Playwright E2E suite'
type: chore
priority: P1
effort: M
created: 2026-12-17
updated: 2026-12-18
spec: 306-e2e-suite-speed
branch: feat/306-e2e-suite-speed
pr: 974
issue: 973
closed_at: 2026-12-18
closed_reason: merged into develop via #974
bump: none
release_version: 1.52.0
---

# ITEM-330: Speed up the Playwright E2E suite

## Summary

The full Playwright E2E suite took more than two hours: 1,443 tests ran serially, each `setUp` started a fresh Playwright driver and Chromium, the test DB was flushed per test, and 923 fixed sleeps added ~405 s nominal. This slice adds parallel execution with `--keepdb` and local SQLite fallback, reuses one warm browser per worker with fresh context per test, keeps Django's async guard enabled, and replaces fixed sleeps with state waits where a state wait already follows.

## Notes

- Item 5 (known-red E2E tests) is deferred to the next slice; pre-existing failures are recorded in `specs/306-e2e-suite-speed/converge.md`.
- `DJANGO_ALLOW_ASYNC_UNSAFE` is not used; the shared browser wrapper lets Django ignore only Playwright's idle loop in the main test greenlet.
- `tblib==3.2.2` added to dev requirements so parallel workers report real failure tracebacks.
- Developer guide: `docs/e2e-testing.md` explains the runner, kept SQLite clones, shared browser, async guard and state waits; linked from `README.md` and `docs/ARCHITECTURE.md` Testing.

## Acceptance sketch

- `python scripts/run_e2e.py` defaults to all E2E tests with parallel workers, `--keepdb`, `--noinput`, and local SQLite when no `DATABASE_URL`.
- One driver/Chromium per worker; fresh context/page per test; custom launches and persistent contexts still close with their handle.
- Fixed waits removed where positive state waits follow; intentional timing waits kept.
- Runner/tag tests and focused parallel E2E checks pass; no product behaviour changes.

## Links

- Spec: [306-e2e-suite-speed](../../specs/306-e2e-suite-speed/spec.md)
- Related items: [ITEM-184](./ITEM-184-known-red-e2e.md), [ITEM-215](./ITEM-215-dock-follow-known-red.md), [ITEM-217](./ITEM-217-unit-lane-known-red.md), [ITEM-013](./ITEM-013-ci-e2e-harness.md)
