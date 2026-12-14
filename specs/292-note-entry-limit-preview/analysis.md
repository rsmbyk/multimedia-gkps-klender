# Analysis: Note entry text limit, note modal preview removal, untruncated reading stage

**Date**: 2026-12-14 · **Run**: 1
**Artifacts read** (SHA-256 of working-tree files at analysis time):

| Artifact | SHA-256 |
| --- | --- |
| `spec.md` | `6603b0d40a493fa1954451c1cf4b737964e97223b7529eea498ac064a81d0026` |
| `plan.md` | `25a659d7df7951ada6d915d0adfa6d43f5a42a10b9e8ba4c7e04303d8da8b24a` |
| `research.md` | `8d890c396681cb040287858836047eb40a597fcaee3ad7f6c06f791dba3f4936` |
| `data-model.md` | `519b279a324b77d4b417c2f5bff34247e7a684d4d6efb8e495c2546252142793` |
| `quickstart.md` | `b85e394f2b99e027ff20ec18915b8d180affa1efcbc2b996a504f0ff49073e22` |
| `contracts/none.md` | `556685c68dc1299febfa83a689719dff7270bd2850609bad24ac61fda430a62f` |
| `checklists/requirements.md` | `ef84d45b028f3567da69333a25ef2eadec9e5678fa1975046ed09749f6d56738` |
| `preview/README.md` | `a4e16ba46a8fea85f93d3626fafee6b4bb68987205734ff4222988ba58c5e9cb` |
| `preview/probe.py` | `ebf72192316899653aa7de1597fc35dfe66d6e415f05ee120cd16a73f5f6bd05` |
| `tests_env.py` | `6226cf8c650117f68fb1631fa79736c88a85f9aa75e5b5cb6f9965dd5587db0d` |
| `tasks.md` | `e605be202b419afc6f8aa435179e46dc4e46640902c2e163683f52b3a4d472b3` |

**Metrics**: 18 traceability rows · 18 unit · 2 E2E · 1 live probe · 1 inspection ·
0 manual · 0 CRITICAL · 0 HIGH · 2 LOW · 2 INFO.

## Findings

| # | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| A1 | LOW | The 64 cap is form-level, not a column constraint: a note created through ORM/shell/import can exceed 64. The stage still shows it whole (FR-003) and the form refuses 65 (FR-001/FR-005). | Accepted, declared in `data-model.md`/`research.md` D004; the form is the only editor path. |
| A2 | LOW | The note-only stage exemption lives in the view branch; a future refactor that moves the note branch after the generic clamp, or routes notes through it, could reintroduce the clamp/Preview without the single-paragraph 64 test catching it. The four-paragraph and 64 tests plus the code comment guard the branch. | Accepted with the code comment citing specs 287/289/292; no task change. |
| A3 | INFO | The live fixture's pks (pk4–pk7) are dev-DB-specific; the probe/README/spec name them, and the E2E uses its own fixtures. | No action. |
| A4 | INFO | `test_entry_preview` and three unit tests are red on develop for known hover/geometry and UI-contract reasons; the three unit failures were verified on base with this slice's source stashed. | No action — known board/develop reds, not note-related. |
| A5 | INFO | The 64-character stage unit is a regression guard (green on base and after); the four-paragraph stage unit is the discriminating red-first test. | Accepted; the plan/tasks say so. |

No requirement lacks a task, no FR duplicates another, terminology follows
`docs/GLOSSARY.md` ("note entry" is the spec 287 term), and every path named in
plan/tasks exists or is created by its task. Mechanical fixes this run: none
required — no duplicate requirement/statement, no stale path or ID found; A1/A2
are declared deltas, not drift.

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001…FR-005 | ✅ | ✅ | traceability rows FR-001–FR-005 |
| SC-001…SC-004 | ✅ | ✅ | traceability rows SC-001–SC-004 |
| US1 (3 scenarios) | ✅ | ✅ | T003–T005 |
| US2 (3 scenarios) | ✅ | ✅ | T003–T005 |
| US3 (3 scenarios) | ✅ | ✅ | T003–T006 |

**Coverage**: 100% · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0/0/2 · **INFO**: 2.

## Applied mechanically

- none required this run (see findings intro).

## Escalated

- None. A1/A2 are accepted with the rationale above and are available for the
  owner to reject or amend at gate 2; the owner's acceptance decides.

## History

- 2026-12-14 — Run 1: 0 CRITICAL, 100% coverage, findings A1–A5 above; no
  mechanical fixes needed. Gate 2 may open.