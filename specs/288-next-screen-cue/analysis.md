# Analysis: next-screen congregation cue (spec 288)

**Date**: 2026-12-13 · **Run**: 1 (+ delivery refresh below)
**Artifacts read** (SHA-256 of working-tree files; refreshed at delivery after the gate-2 spec/plan/tasks corrections — run 1 read SHA-1):

- `spec.md` `2344440908a0ea8cc33983d832c03640ab58254fbf3eb9bd291cbd03404d8140`
- `plan.md` `4f58c7f843baca86f0948289602d4fe922ee693357b9311ca969dcdd1a395646`
- `research.md` `9e2dc89cf1704916c3e31e3cb66ba9812aba48df1d784c4befea5832bbfc0c7c`
- `data-model.md` `8ac3d4fddd1edb40d9192d6001045896e149620ad6eb2df434e9908285eee14d`
- `contracts/README.md` `805b1e97e57f819b246e1188c6a49bb365b1b4d3f976fc84409fa9b2a1749242`
- `quickstart.md` `932fb97f423630e542360e2231ef315a90f22a0644d831eb918dbd1d4d9c7cb8`
- `tasks.md` `4d20e7a846842e0b8931e58ff73d576e54405d89a827ca1643a2f42c8234341b`
- `checklists/requirements.md` `ed123e5ab2f343243c6d17513c3aac47591a682d9398f934765848aebde7e30b`

**Metrics**: coverage 22/22 requirement rows (5 FR · 5 SC · 3 US1 scenarios · 3 US2 scenarios · 6 edge rows) plus 5 inspection/manual rows (US2 AC1/AC3, FR-003, FR-004, SC-005 handled by inspection/manual in the traceability); verification split 15 test · 2 test+inspection · 5 inspection+manual · 0 manual (per `plan.md`); CRITICAL 0.

## Findings

| # | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | MEDIUM | gap | `plan.md`/`research.md` D9/F1 | At 375px the 34×24 mark at `right: 74px` starts at x267 while the cue's right edge and the next button's right edge are at 271.5, so the mark overlaps the next button's right ~4.5px; SC-005's "next-entry button is visible" is visually compromised at that width | Escalated to gate 2: accept the recommendation (reserve 42px in the cue's right constraint when the mark shows, or move the mark) and reopen Specify for FR-006/SC-006, or direct otherwise |
| A2 | MEDIUM | gap | `plan.md`/`research.md` D8/F2 | The Go To spinner (`.cue-loading` 14×14 at `right: 74px; bottom: 25px`) occupies the mark's slot (`right: 74px; bottom: 20px`, 34×24); while a Go To fetch is active and the next screen is congregational, the spinner covers/obscures the mark | Escalated to gate 2: accept hiding the mark while `gotoBusy` (body class in the Go To load begin/end), or direct otherwise |
| A3 | LOW | harness | `tasks.md` T007 / probe | The mock probe asserts the 8px gap to `#keys`, the 34×24 box and cue overflow, but not cue↔mark overlap; the real-page probe runs at 1440 only, so the 375 geometry is measured on the mock | Recorded in this analysis and the plan's F1; no task change; the 375 E2E will assert the owner's chosen rule at Tasks |
| A4 | LOW | note | `static/web/projector.js` `renderCue()` | `renderCue()` early-returns when `#cue` is absent; the mark stays hidden. No cue means no projector page state to mark, so this is not a gap | No change; noted for Converge |
| A5 | LOW | harness | `preview/index.html` / `preview/probe.py` | The 375 mock cue width 239.5 and mark x267 are the same geometry as the real page at 375; the real-page probe's 1440-only coverage does not duplicate the 375 mock row | Accepted; F1 covers the decision; no task change |

No requirement lacks a task, no FR duplicates another, terminology follows `docs/GLOSSARY.md` (canonical **service item**; the mark is operator-facing), and every path named in plan/tasks exists or is created by its task. Mechanical fixes this run: capability anchors corrected from the invented `reading/projector-cue/R1–R5` to `projector` (new at Fold; `docs/spec/projector.md` carries R1–R21 on `develop`); card retaken 309→311 because ITEM-309 is taken on `develop` by spec 287 and ITEM-310 is claimed by the sibling spec 289 worktree; spec clarification appended for the retake; no duplicate requirement/orphan path found.

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001…FR-005 | ✅ | ✅ | traceability rows 13–17 |
| SC-001…SC-005 | ✅ | ✅ | traceability rows 18–22 |
| US1 (3 scenarios) | ✅ | ✅ | rows 1–3 |
| US2 (3 scenarios) | ✅ | ✅ | rows 4–6 |
| Edges (6: last, blank rest, leader-only, labels, new entry, refresh/move) | ✅ | ✅ | rows 7–12 |

**Coverage**: 22/22 (100%) · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0/0/5 (A1/A2 MEDIUM, A3/A4/A5 LOW)

## Applied mechanically

- Card retake 309→311 (ITEM-309 taken on `develop` by spec 287; ITEM-310 claimed by the sibling spec 289 worktree); spec 288 free, patch 1.45.1 declared.
- Capability anchors corrected to `projector` (new at Fold) in all five FR rows.
- Spec clarification appended for the retake.
- Tasks/analysis created; the checklist file stays unticked in-tree (owner ticks at gate 2; spec 282's merged precedent).

## Escalated

- A1/A2 (F1/F2) — presented at gate 2 with the plan pack; the owner's acceptance, or their note on the gate-2 choice, decides the recommendations and whether the spec reopens at Specify for FR-006/SC-006. Recorded here before Implement starts.

## History

- 2026-12-13 — Run 1: 0 CRITICAL, 22/22 coverage, findings A1–A5; no requirement lacks a task; no mechanical drift beyond the retake/anchor corrections. Gate 2 may open.
- 2026-12-13 — Delivery refresh: gate 2 accepted A1/A2 into FR-006/SC-006 (spec reopened at Specify); hashes refreshed to SHA-256 after the spec/plan/tasks corrections; patch retaken 1.45.1→1.45.2 (`develop` reached 1.45.1 via spec 289). Converge pass 1 records one accepted verification gap (live Go To detour e2e skipped in this environment).