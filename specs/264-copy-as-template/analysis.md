# Analysis: Copy as template works again

**Date**: 2026-12-04
**Artifacts read**: `specs/264-copy-as-template/spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `contracts/README.md`, `quickstart.md`, `research.md`, `checklists/requirements.md`; `docs/spec/reading.md` (R37); code `multimedia/web/reading/views.py`, `multimedia/web/reading/versions.py`; tests `multimedia/web/test_tatib_templates.py`.

## Metrics

- Requirements (FR/SC): 7 (4 FR + 3 SC)
- Requirements with a plan row: 7/7
- Requirements with verification: 7/7 (5 test, 2 inspection)
- Tasks: 7 (5 done, 2 pending gate/owner action)
- CRITICAL: 0
- HIGH: 0
- MEDIUM: 2
- LOW: 1

## Findings

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| F-001 | MEDIUM | Process deviation: the code+regression test were committed (`e35654c4`) before this SDD spec pack/gate 2 existed and before the slice was named per SDD. The fix is correct and green, but the order violated GIT-06/SDD-19/SDD-20 (commits start at Fold; gates precede implementation). | Reported. Kept as honest record; no history rewrite. Owner may accept the deviation for this hotfix or ask to repackage. |
| F-002 | LOW | FR-003's stale-version refusal is covered by inspection (unchanged conflict branch) rather than a direct copy-endpoint stale-version test. Other guarded endpoints cover the pattern, and the code path is unchanged. | Accepted risk / reported. A direct stale-version copy test would harden it but is not required to prove the defect fix. |
| F-003 | MEDIUM | `bump: patch` was not declared in the plan at gate 2 (the closing report wrongly said no bump). VER-03/VER-10 require a fix to be patch. | Correction at delivery: declaration added to `plan.md`; applied in the pre-merge delivery commit (VERSION + changelog + card close). Disclosed to owner. |
| F-004 | MEDIUM | The first delivery squash-merged the slice into `develop` (PR #682, `73f130ae`) as if it were a normal slice. A hotfix goes to `main` with a merge commit, a tag on `main`, then a back-merge to `develop`. | Corrected by the owner: redelivered on `hotfix/1.37.23` → `main` (#683, `9269deb4`), signed `v1.37.23`, back-merged to `develop` (#684, `46d4f6a2`). Published history was not rewritten; the earlier squash remains on `develop`. |

## Coverage

All FR-001..FR-004 and SC-001..SC-003 map to plan rows and tasks. No uncovered requirement. No `[NEEDS CLARIFICATION]` markers.

## Gate 2 readiness

No CRITICAL findings. 100% requirement coverage. Gate 2 may open with F-001/F-002 disclosed.

## History

- 2026-12-04 — initial analysis; 0 CRITICAL, 0 HIGH, 1 MEDIUM (process-order deviation), 1 LOW.
- 2026-12-04 — delivery correction recorded: 0 CRITICAL, 0 HIGH, 2 MEDIUM (F-003 late bump declaration, F-004 wrong merge path), 1 LOW.
