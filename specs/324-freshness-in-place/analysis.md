# Analysis: freshness updates the page in place (spec 324)

**Spec**: `specs/324-freshness-in-place/spec.md` (sha256 2977cd0a0fd7)
**Plan**: `plan.md` (af98cfc715b2) · **Tasks**: `tasks.md` (c678bb08e4bd)
**Research**: `research.md` (3f1f035b1807) · **Data model**: `data-model.md` (30f19197baf7)
**Quickstart**: `quickstart.md` (9152a7d80849)

## Coverage

| Set | Count | Covered | Test | Inspection | Manual |
| --- | --- | --- | --- | --- | --- |
| FR-001 – FR-012 | 12 | 12 (100%) | 11 | 1 (FR-011) | 0 |
| SC-001 – SC-007 | 7 | 7 (100%) | 7 | 0 | 0 |
| US scenarios (US1 5, US2 6, US3 4) | 15 | 15 (100%) | 15 | 0 | 0 |
| Edge cases | 10 | 10 (100%) | 9 | 1 (two tabs) | 0 |
| **Total rows** | **44** | **44 (100%)** | **42** | **2** | **0** |

Plus the one manual two-client look recorded at Converge (task T034), outside the row count.

- Orphan requirements: none — every FR, SC and story scenario maps to a row in `plan.md`'s
  traceability.
- Orphan tests: none — each named test or module serves at least one row; the guards (`R`,
  `test_navigation_freshness`, `test_sidebar_save_freshness`, `test_text_screen_breaks`, `U`)
  serve SC-006.
- Zero `[NEEDS CLARIFICATION]` markers in the spec (Clarify closed 2026-12-31); the skipped
  changed-entries question is recorded as an assumption and in I8.

## Consistency checks

| Check | Result |
| --- | --- |
| Spec FR ↔ plan traceability ids | match, FR-001 – FR-012 |
| Spec SC ↔ plan traceability ids | match, SC-001 – SC-007 |
| Plan modules ↔ quickstart commands | match (E1, E2, E3, R, U, guards) |
| Plan components ↔ data-model state | match (baseline, `updating`, badge text, `pageStale`, dialog check, captured values) |
| Freshness endpoints ↔ contracts | none exposed; the existing `/freshness/page/` is named unchanged |

## Findings

| ID | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| A1 | LOW | The being-updated badge notice is new wording; the fallback notice must stay the shipped sentence. | Applied in research D004: read the original sentence from the badge's initial markup, set the updating notice only while in flight, restore on hide. `plan` UI/UX carries the proposed wording. |
| A2 | INFO | `invalidate()` is not deleted. | Kept: it is the FR-006 fallback (and the FR-007 Reload path clears it). Named in D005. |
| A3 | INFO | The 409 handler in `editors.js` `submit()` is shared by sidebar editors too. | FR-012 names the entry dialog; the keep-text-and-re-open behaviour applies to any editor form whose 409 body is `error: conflict` (songbook/song/tatib editors included) — tested on the text entry (E3), noted here. |
| A4 | INFO | Existing `R` tests assert today's invalidation on a version mismatch. | Rewritten to the new rule (D010, T029); the fallback invalidation keeps its coverage in E2. |
| A5 | INFO | The "two tabs" edge is an inspection row. | Each page owns its own poll and no shared storage exists (data-model); inspection at INSP-1 instead of a flaky two-tab E2E. |
| A6 | INFO | The manual two-client look needs a second client / real network. | Recorded as not executable in this environment in `converge.md` (T034). |

## Verdict

- CRITICAL: 0 · HIGH: 0 · MEDIUM: 0 · LOW: 1 (A1, applied) · INFO: 5.
- Coverage: 100% of requirements, criteria, scenarios and edges.
- The plan pack is ready for **gate 2**.
