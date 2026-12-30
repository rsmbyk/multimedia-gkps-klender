# Fold: Escape minimizes the Bible book sidebar

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-29

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `reading/R20` | Above 1272px Escape on the Alkitab first list now minimizes (`data-nav=mini`) while open and closes from `mini`; Kidung/Tata Ibadah first lists still close; the contents list, stage/body/rail no-op, dialog guard and ≤1272px whole-stack rule are unchanged. The filter's text branch is unchanged; its empty branch minimizes the Alkitab first list (or closes on the other sections). |
| — | `reading/R14` | Preserved verbatim (guard): the ≤1272px whole-stack rule and the below-1272 focus rules are untouched |

## Drift guard

- **Files changed in this capability**: `static/web/reading.js` (the document Escape `panel` branch); `tests/e2e/test_drawer_shell.py` (4 new cases; the search-rail test updated); `tests/e2e/test_reading.py` (the search-rail ladder); `docs/spec/reading.md` (R20 typed delta); the spec pack `specs/319-.../` (spec/plan/research/data-model/quickstart/contracts/checklist/tasks/analysis/converge/fold/preview). Card/board rows (`ITEM-350`, `backlog/board.md`) are delivery records and move in the pre-merge commit after the PR number.
- **Declared no behaviour change**: no — the behavior is declared in `reading/R20` above; every changed file is covered by the delta
- Counts: `reading` requirements 98 → 98 (one modified, none added/removed)
- The abandoned 318 draft is not folded: the docs header carries 319, not 318; the 318 artifacts stay in their separate worktree/branch.

## Collision recheck (analysis A1)

No other local or remote branch carries spec 319, ITEM-350 or the R20 ladder at Fold (2026-12-29); the 318 branch is a separate abandoned draft for spec 318/ITEM-349 and is not folded. Rechecked again in the closing report before any push.