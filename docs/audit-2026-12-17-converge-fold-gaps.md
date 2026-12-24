# Converge/Fold artifact gaps — 2026-12-17

Retroactive record. These six merged spec packs have no `converge.md` and/or `fold.md`. This file records the gap and the delivery path; it is not a convergence or fold pass and does not assert that either stage ran.

| Spec | Missing | Delivery |
| --- | --- | --- |
| 290-escape-closes-focused-sidebar | `converge.md` (has `fold.md`) | PR #740, merged 2026-12-11 |
| 292-note-entry-limit-preview | `converge.md`, `fold.md` | PR #742, merged 2026-12-11 |
| 295-consistent-placeholders | `converge.md`, `fold.md` | PR #749, merged 2026-12-16 |
| 302-stale-page-false-positives | `converge.md`, `fold.md` | PR #763, merged 2026-12-16 |
| 303-search-results-placeholder | `analysis.md`, `converge.md`, `fold.md` | direct merge `c358d63f`, 2026-12-16, no PR |
| 305-dependency-versions | `converge.md`, `fold.md` | PR #969, merged 2026-12-16 |

Also recorded: `specs/305-dependency-versions/spec.md` still carries `Status: Draft` / "Owner: not yet accepted (gate 1 pending)" although the slice was merged. The owner's gate-1 acceptance is not in the record; this file does not grant it.

`specs/303-search-results-placeholder` was merged by direct merge with no PR and no anchor until #970 was backfilled on 2026-12-17; its card carries the delivery note.