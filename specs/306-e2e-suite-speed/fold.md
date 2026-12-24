# Fold: Faster Playwright E2E suite

**Slice**: `306-e2e-suite-speed`
**Date**: 2026-12-17
**Outcome**: Converged (pass 1, `converge.md`), no accepted gaps.

## Capabilities touched

None — this slice changes test harness, tests, a dev dependency, ignore rules and docs only. No product capability or requirement in `docs/spec/<capability>.md` changes.

## Operations

| Capability | Operation | Requirement | Summary |
| --- | --- | --- | --- |
| — | `no behaviour change` | — | Parallel E2E runner, warm shared browser per worker with per-test leases, Django async-guard compatibility, state-wait cleanup, `tblib` dev dependency. No product surface, endpoint, template, static asset or stored shape changed. |

## Counts

- Before: no `testing` capability file in `docs/spec/`; existing capability files unchanged.
- After: unchanged. No requirement added, modified, removed or renumbered.

## Drift guard

- **Files changed in this capability**: none (no product files changed).
- **Declared no behaviour change**: yes — test tooling and tests only (FR-008); `docs/ARCHITECTURE.md` Testing, `README.md` and the new `docs/e2e-testing.md` developer guide updated for maintainers (2026-12-18 follow-up).
- **Not folded — out of scope**: pre-existing red E2E tests listed in `converge.md` and board known-red items; deferred to item 5 next slice.
