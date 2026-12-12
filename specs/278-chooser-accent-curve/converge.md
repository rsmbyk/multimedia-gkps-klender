# Converge: The Generate chooser's chosen-option accent curves with the row

**Spec**: `specs/278-chooser-accent-curve/spec.md`
**Plan**: `specs/278-chooser-accent-curve/plan.md`
**Tasks**: `specs/278-chooser-accent-curve/tasks.md`

## Pass 1 — 2026-12-12

**Checked**: every row of Plan's traceability table, by its declared method, against the
Implement tree on `feat/278-chooser-accent-curve` (uncovered until the Fold commit; the CSS and
the new test were in the worktree from the preview).

| Row | Method declared | Evidence | Verdict |
| --- | --- | --- | --- |
| US1/AC1, FR-001, SC-001 — chosen row geometry | `test` | New `test_chooser_accent_curves_with_the_row_corner` green on the slice (4.244s): before `440 × 63.4062` vs row `440 × 63.40625` (static preview), 3px left border only, 10px radius, transparent, opacity 1. Base copy of the same test fails `3 != 531` at the width assertion | checked by test |
| US1/AC2, FR-002, SC-002 — unchosen rows | `test` + `inspection` | Existing marker test reaches the unchosen opacity assertions and passes them, then fails its pre-existing ink assertion; preview Ops C measured opacity 0 / no painted accent; Ops B (pending) opacity 0 with its own tint | checked by test, inspection |
| US1/AC3, FR-002, SC-002 — pending selection | `inspection` | Preview Ops B: opacity 0, no accent, own accent tint/border unchanged | checked by inspection |
| US1/AC4, SC-003 — toast parity | `inspection` | Preview pixel profile at 1440×900: accent starts at x+4 at the row top and reaches x+0 by y+10, tapers at the bottom; the notification `.edit-toast` (560 × 65.38, 3px/10px) has the same profile within 1px | checked by inspection |
| US2/AC1, FR-001, SC-001 — before box equals row box | `test` | New test: before width/height equal the row within 0.5px; border `[0,0,0,3]px`; radius `10px`; background `rgba(0, 0, 0, 0)` | checked by test |
| US2/AC2, FR-001 — radius override | `inspection` | The rule uses `border-radius: inherit`, so it tracks the row's radius; no hard-coded 10px in the marker rule. No radius-override fixture in the preview/e2e (A2 gap) | checked by inspection |
| US2/AC3, FR-002, SC-002 — unchosen opacity | `test` + `inspection` | Existing test unchosen opacity `0`; preview Ops C `0`; no painted accent | checked by test, inspection |
| FR-003, SC-004 — no route/server/colour/layout change | `inspection` | `git diff` touches `generate.css`, the new test, the pack, `VERSION`, `CHANGELOG.md`, `docs/spec/reading.md`, and the card/board; no route, view, model or colour literal; row boxes unchanged (440 × 63.40625 both rows) | checked by inspection |
| SC-004 — base vs slice | `test` | Base copy (`c3c0c245` + the new test) fails `3 != 531`; slice passes. The existing marker test fails the same line-828 ink assertion on base and slice (`rgb(124,156,240)` vs expected `rgb(28,92,60)`) | checked by test |
| Board/verifier | `inspection` | `verify-board-card.py ITEM-302`: one card, key order, ID, one Backlog row, link OK; one pre-existing sort failure (`ITEM-184` above `ITEM-156`) not touched or repaired | checked by inspection |

**Findings**:

- No `missing`, `contradicts` or `unrequested` gaps in this slice's own requirements.
- The existing marker test is red on the slice and on the unmodified base at the same line-828
  ink assertion; it is pre-existing, not this slice's behaviour. Its opacity assertions before
  that line pass.
- The full `test_tatib_templates` module is deferred to the push step by the owner's heavy-suite
  preference; only the new test and the existing marker test were run, each on its own
  throwaway database (`gkps139` / `gkps140`). This is a deferred, pre-existing suite item, not
  a `partial` against any FR/SC.
- **A1** (images/static preview): the owner accepted the `.edit-toast` reference and the static
  preview at Gate 1; the e2e is the real-page evidence. If another strip/route is named, the
  slice reopens at Specify.
- **A2** (computed geometry only, no pixel e2e): accepted as the verification method; the
  1px profile is a preview measurement. A pixel e2e can be added at Gate 2/rev. 2 if the owner
  wants it.
- **A3** (patch vs minor): the plan records patch per the 277 precedent; the Gate 2 `accept`
  carries it. If the owner wants minor, the VERSION/changelog/tasks/PR line change before push.
- **No further pass needed** because the only red is the pre-existing marker-test ink assertion,
  proven on the base, and every slice-specific row is checked by its declared method. Pass 1 of 1.

**Outcome**: Converged — pass 1 of 1. The code matches the traceability table; the full module
is deferred per the owner's push-step preference; the known marker-test ink failure is named
and pre-existing. The capability delta folds `reading/R82` as a modified block with a
regression note; no new R number. VERSION is 1.41.2; the CHANGELOG carries the line.
