# Converge: Discard Use template progress from the leave confirmation

**Spec**: `specs/274-discard-use-template-progress/spec.md`
**Plan**: `specs/274-discard-use-template-progress/plan.md`

## Pass 1 — 2026-12-11

**Checked**: every row of Plan's traceability table, by its declared method, against the
Implement tree on `feat/274-discard-use-template-progress`.

| Row | Method declared | Evidence | Verdict |
| --- | --- | --- | --- |
| US1/AC1, FR-001, FR-002, SC-002 | `test` | `test_discard_clears_the_saved_progress_and_closes` green: Discard visible, filled `--danger`, box left of Stay | checked by test |
| US1/AC2, FR-003, SC-001 | `test` | same test green: record `None`, modal hidden, reopen 0 settled | checked by test |
| US1/AC3, FR-005 (isolation) | `test` | `test_discard_leaves_another_templates_progress_untouched` green | checked by test |
| US1/AC4, FR-005 (no write), SC-004 | `inspection` | diff inspection: the Discard branch calls only `clearSaved()`/`close()`; no `fetch`, form or URL in the slice diff | checked by inspection |
| US2/AC1–AC3, FR-004 (behaviour), FR-006 | `test` | existing Stay/Leave/clean-close tests green (T006, 3 OK); seven-day copy tests green in the full run below | checked by test |
| FR-004 (copy sentence) | `test` | new Discard test asserts "Discard clears the saved progress." in the card text | checked by test |
| SC-003 | `test` | both progress modules in full (T007): 34 tests, 1 failure — the T002 baseline failure, identical before and after this slice | checked by test, with accepted gap G1 |

**Findings**:

- **G1 — accepted gap (pre-existing, not this slice's code)**: `test_cancel_backdrop_and_
  escape_each_show_the_leave_confirm` subTest `how='escape'` fails with the leave layer hidden
  on Escape, identically on the untouched baseline (T002, 32 tests) and after Implement (T007,
  34 tests). Typed `partial` against FR-001's Escape route appearance only; the Discard click
  itself is route-independent (one delegated handler on the one card). Disposition per A3/SC-003,
  accepted at Gate 2: named, not fixed here; becomes a new card (ITEM-294) per C-SDD-BOARD.
  Root cause from code — code at fault would have become a task; spec-at-fault would reopen at
  Specify — is deliberately not chased in this slice: the failure predates it (the abandoned
  direct attempt showed the same single failure), so it is tracked as its own demand.
- No `missing`, `contradicts` or `unrequested` gaps in this slice's own requirements.

**Outcome**: Converged with one accepted gap (G1). All of this slice's FRs, SCs and scenarios
are checked by their declared methods; G1 folds nothing (it is not this slice's behaviour to
fold — R67's Escape route was already specified before, and remains unspecified-by-this-slice).
Pass 1 of 3; no further pass needed because the only red is the accepted, baselined gap.
