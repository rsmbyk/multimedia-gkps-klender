# Analysis: Show service media in the OBS media scenes

**Date**: 2026-12-12
**Artifacts read**: `spec.md` `c34af14a9b9e4f50` · `plan.md` `9fe857983f159912` ·
`research.md` `2e75791af4a2775c` · `data-model.md` `acf45a536eb9d627` ·
`contracts/README.md` `93a6d4d90e24d6cd` · `quickstart.md` `253f90fadb63abdf`
(SHA-256 prefixes, computed at analysis time; a mismatch means a stale report)
**Metrics**: FR coverage 19/19 · SC coverage 6/6 · verification split
21 test · 1 inspection · 3 manual · CRITICAL 0

## Findings

| # | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| A1 | LOW (mechanical, fixed) | Terminology drift: research D004 said "standby media" where the spec's settled vocabulary is held/cued media (the owner's word for the concept never survived into FR text). | Fixed in `research.md` ("held media"); no other occurrence in spec/plan. |
| A2 | LOW (mechanical, fixed by design) | "Next strip" in FR-014 vs the dock's own term. The dock calls the up-next band a band (`nextband`); the spec says "next-entry strip" once and "below the next-entry strip" consistently otherwise. | Left as-is: reader-facing words match the owner's own phrase; the class name is an implementation detail, recorded in D005's enumeration. |
| A3 | INFO | Paths cited in plan/quickstart all exist on the slice tree (`obs_overlay.html`, `obs-overlay.js`, `display.js`, `media-handoff.js`, `projector.js`, the three design stylesheets) — verified by listing at analysis time. | None needed. |
| A4 | INFO | No same-statement duplicate requirements: FR-008 (behaviour) and SC-003 (criterion) intentionally pair, as in spec 274's convention; the verification split counts each row once per ID. | None needed. |
| A5 | INFO | Capability home for the dock half (`overlay` vs `reading`) is left to Plan by the spec's own assumption; the plan's traceability assigns every FR an owner file regardless, so coverage does not depend on the fold-time choice. | Decided at Fold (T014), not silent. |

No CRITICAL findings; no requirement lacks a task, no task lacks a
requirement, and no terminology drift survives A1. HIGH and below are
reported above, not silently fixed beyond A1's one-word repair.

## History

- 2026-12-12 — first run against the gate-1 pack above; gate 2 opens at
  zero CRITICAL with 100% coverage.
