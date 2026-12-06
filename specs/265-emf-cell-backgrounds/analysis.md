# Analysis: a converted deck keeps the fills its pictures paint

**Spec**: `specs/265-emf-cell-backgrounds/spec.md`
**Plan**: `specs/265-emf-cell-backgrounds/plan.md`
**Tasks**: `specs/265-emf-cell-backgrounds/tasks.md`
**Date**: 2026-12-06

## Artifacts read (SHA-256, first 12)

| Artifact | SHA |
| --- | --- |
| `spec.md` | `cea628998209` |
| `plan.md` | `f24f37fdd8b8` |
| `research.md` | `5dcbd5f0fd31` |
| `data-model.md` | `89b51707c40e` |
| `tasks.md` | `984f73262db9` |
| `quickstart.md` | `079ae7e7492d` |
| `contracts/README.md` | `c4a6f373eb52` |

## Metrics

13 traceability rows (FR-001–004, SC-001–006, US1–US3) · 11 test · 1 inspection · 1 manual ·
20 tasks · 7 research decisions (1 owner decision) · 0 unknowns · quickstart run executed
(46 tests, OK) · **coverage 100 %** · **CRITICAL 0** · HIGH 0 · MED 1 · LOW 3.

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | MEDIUM | evidence | `research.md`, spec SC-002 | The headline numbers (changed pages {2, 11, 13, 14}, 0→21.4 % white on p11, 103→1453 fill operators) come from pre-implementation experiments run on the reported deck, which may not enter the repo (D008). No in-repo artifact reproduces them. | Disclosed at gate 2; SC-002's manual check (T016) re-verifies them on the deck at delivery. Owner decides whether that is sufficient evidence. |
| A2 | LOW | verification | `tasks.md` T004/T005 | The end-to-end fill assertions skip when LibreOffice is absent, so a bare run without `soffice` proves only the unit layer (SC-001, SC-006 would not execute). | Accepted — this is the repo's existing pattern (`test_real_impress_converts_verified_pptx_when_installed`); the suite stays green either way and the quickstart names the prerequisite. |
| A3 | LOW | consistency | `tasks.md` T008 vs T012 | FR-002's restore-pristine guard is implemented in the US1 wiring task while its tests sit in the US3 phase (story straddle). | No change — ordering is safe (T012 runs after T008) and coverage is intact; noted so Converge checks both sides of the straddle. |
| A4 | LOW | versioning | `plan.md`, `research.md` D007 | The plan fixes `CONVERTER_REVISION` at `'1'` → `'2'` assuming no sibling slice bumps it first while this branch is open. | Checked at the pre-merge commit, where VER-04 applies the bump against the base's actual `VERSION` and the constant's current value. |

## Coverage (read from Plan's traceability table)

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T003, T006, T007 (qualify + flip), T004/T005/T011 (proof) |
| FR-002 | ✅ | ✅ | T008 (guard), T012 (fail-safe tests) |
| FR-003 | ✅ | ✅ | T009, T010 |
| FR-004 | ✅ | ✅ | T015 (inspection row — no test task, per SDD-16) |
| US1 | ✅ | ✅ | T004–T008 |
| US2 | ✅ | ✅ | T009, T010 |
| US3 | ✅ | ✅ | T011–T013 |
| SC-001 | ✅ | ✅ | T004 |
| SC-002 | ✅ | ✅ | T016 (manual row — no test task, per SDD-16) |
| SC-003 | ✅ | ✅ | T011 |
| SC-004 | ✅ | ✅ | T009 |
| SC-005 | ✅ | ✅ | T014 |
| SC-006 | ✅ | ✅ | T005 |

**Coverage**: 100 % · **CRITICAL**: 0 · **HIGH/MED/LOW**: 4 (1 MED, 3 LOW).

Gate 2 opens: zero CRITICAL and 100 % coverage (SDD-17). A2–A4 are reported, never fixed
silently; A1's evidence question is the owner's to accept.

## Applied mechanically

- `tasks.md` task ID `T200` corrected to `T020` (duplicate-series typo).
- `quickstart.md` setup command corrected from `uv sync --with-requirements` to the repo's
  actual lane `uv run --with-requirements requirements.txt` (no `pyproject.toml`/`uv.lock`
  exists); the Run command was then executed: 46 tests, OK.
- `data-model.md` completed to cover all five spec Key Entities: OLE container
  (`DeckInput.container`), Derived PDF and Converter revision added as entities.
- `plan.md` exit-gate section rewritten to name SDD-14's seven checks explicitly rather than a
  paraphrase.

## Escalated

- A1 — is the pre-implementation measurement set (deck kept out of the repo) acceptable as the
  evidence for SC-002, with T016 re-verifying at delivery? Owner decides at gate 2.

## History

- **2026-12-06** — first run — SHAs above — 0 CRITICAL, coverage 100 %, 4 findings (1 MED,
  3 LOW) — gate 2 presented with all checklist items unticked.
