# Analysis: in-place list updates (spec 293)

**Date**: 2026-12-14 · **Run**: 1
**Artifacts read** (SHA-1 of working-tree files at analysis time):

- `spec.md` `cb892ec0cea36f4edc71d5101614edf64e966af0`
- `plan.md` `4604ec517a38dfc3dd3e2edb7b25bd90483470ab`
- `tasks.md` `538a4f941fe22a35bf4392d987e0825a6ff3affc`
- `checklists/requirements.md` `87a7421aed8f78838c14beeb4f182596a36fccc2`
- `research.md` `81df822a71925f63a06c2dbb2295f3741b5589a1`

**Metrics**: coverage 12/12 traced rows (8 FR · 4 SC); verification split
11 test · 1 inspection · 0 manual (per `plan.md`); CRITICAL 0; HIGH 0;
MEDIUM 1; LOW 2.

## Findings

| # | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| A1 | MEDIUM | On the entry-delete refresh path the leaving entry itself gets no fade: the reconcile removes it and only its neighbours FLIP (research D3). Sidebar rows (local `applyDelete`) and library rows (own reconciler) fade-then-remove; a deleted stage entry vanishes at removal time. FR-003's "shall exit" is met by the FLIP on both surfaces, but the motions differ by surface. | Accepted as scoped by the owner at Gate 2 (2026-12-14): entries leave FLIP-only; sidebar and library rows fade-then-remove. |
| A2 | LOW | `bump: patch` is arguable as `minor` (VER-10: a new capability is minor). Precedent spec 283 declared `patch` for the same class of change (existing surface, behaviour fix, no new surface), and FR-008 adds no capability. | Shown at Gate 2 with the plan; owner may flip it there. |
| A3 | LOW | FR-004's sidebar-row flash partly duplicates `restoreRequestedFocus`, which already adds `row-flash` to the saved row's link when focus is restored. Re-adding the class restarts nothing (same class, animation already running from the restore), but Converge must confirm no test counts on exactly one flash start. | Accepted; Converge checks `test_editor.py`'s row-flash assertions. |

No CRITICAL and no HIGH findings, so Gate 2 may open. 100% of FR/SC rows
trace to a component and a verification method; every `test` row has its
two TDD tasks (T003/T004–T006 pattern: test task precedes implementation
in each story phase); terminology matches `docs/GLOSSARY.md` (Songbook,
Song, Service order/item) and the folded R61/R62/R64/R73 wording.

## Applied mechanically

- `plan.md` FR-006 traceability pointed at `test_editor.py` for R64 group
  retirement; the R64 tests live in `tests/e2e/test_empty_date_group.py`
  (spec 252). Corrected in `plan.md`, `tasks.md` T012 and `quickstart.md`.
- `research.md` D3's decision text said entry-delete removal is deferred
  while its own rationale argued the opposite; decision text aligned to
  the rationale (finding A1 records the consequence for Gate 2).

## Escalated

- A1 (entry self-fade on the refresh path) — presented at Gate 2 with its
  cost; the owner's tick decides.

## History

- 2026-12-14 — Run 1: 0 CRITICAL, 100% coverage, findings A1–A3, two mechanical fixes above
