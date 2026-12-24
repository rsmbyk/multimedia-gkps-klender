# Convergence: a chooser text preview is read-only

**Date**: 2026-12-12 · **Slice**: `specs/279-chooser-preview-read-only` · **Card**: ITEM-303
**Pass**: 1 of 3

## Checks

- Traceability: 15/15 rows, each checked by its declared method; the split is 13 test ·
  2 inspection · 0 manual.
- Tests: 6/6 targeted — the new e2e (four options including custom `[1,3]`, ordinary
  multi-line and ordinary single-screen), two neighbouring E2E tests, and three app tests
  (viewer ordinary single-screen, ordinary save, viewer chooser). `manage.py check` is clean.
- Base comparison: the new test is red on the unmodified base at `canEdit=true` for Doa Damai
  and green on the slice.
- Code scope: `_generate_modal.html`, `_preview_src.html`, `tatib.html`, `views.py`,
  `preview.js`, the e2e/app tests, the spec pack, card/board. No route, server view, model
  field, payload key or colour literal.
- Save guard: `static/web/preview.js` `saveBreaks` returns unless
  `split.dataset.canEdit === 'true'`; the viewer POSTs are 403 server-side; the e2e leaves
  the generate modal open after Escape.
- F5: the slice spec's Key Entities still describes the page-level option source as
  `preview_readonly=item.option_of`; the implementation supplies the flag from the view
  (option or ordinary single-screen). The behavior and traceability rows are correct; the
  entity description is stale.
- F6/F7: the viewer chooser and the two-break option now have assertions; no finding.

## Findings

| ID | Type | Finding | Recommendation | Cost of leaving it | Disposition |
| --- | --- | --- | --- | --- | --- |
| F5 | partial | The spec's Key Entities says the page-level option source uses `preview_readonly=item.option_of`; the view supplies the flag for an option or an ordinary single-screen entry. The FR-003 behavior and traceability rows are correct. | Update the spec's Key Entities to the view-supplied flag; cost: one paragraph. | The entity description is stale; the behavior and traceability are correct. | Accepted documentation gap — no code change; Fold folds the behavior and records F5 as not folded. |

## Outcome

Converged with accepted gap F5 (documentation). The behavior is converged; the slice spec's
Key Entities is not re-opened. 0 CRITICAL; 0 HIGH.

## Post-fold defect (2026-12-12)

- D1 | contradicts | The read-only gap still drew its hover marker/label after the Fold; the Folded
  test read `editableGaps == 0` but did not hover. The owner's review saw the prompt. | Suppress
  the gap hover affordance in a read-only split (`border-top: 0; background: none; cursor:
  default`); the e2e hovers the first gap and asserts the disabled label is 0 and the marker is
  none (forcing the gap enabled under the pointer because Chromium does not match `:hover` on
  disabled controls, then restoring disabled). The owner's second review saw the red hover line
  on a set read-only break with no click effect, so the gap is now also non-interactive: the
  template gives read-only gaps `pointer-events: none` and the CSS does the same, so the hover
  never fires; the test asserts the real gap's `pointer-events` is `none` and the forced CSS
  hover is clean. base.html bumps the CSS to `?v=7`. | The read-only preview still answered the pointer
  as if a break could be added/removed. | Fixed; 6/6 targeted; F5 remains the only accepted gap.