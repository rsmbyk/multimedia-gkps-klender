# Convergence: Hide pending sidebar controls, keep the row content

**Spec**: `specs/262-pending-row-date-overlap/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-11-30

Every task was re-assessed against the accepted spec and Plan; no checkbox was trusted as evidence.

| Check | Requirement | Evidence | Gap |
| --- | --- | --- | --- |
| CSS declaration present and served | FR-001 | `git diff` on `static/styles/design/components.css`; `curl` on the live preview returns `opacity: 0 !important; pointer-events: none !important` | none |
| Row marks untouched | FR-002 | no rule hides `.book__s` or `.book__today` on the pending class; `test_pending_service_row_keeps_its_marks` green | none |
| Settlement restores reveal | FR-003 | `test_controls_return_after_settlement` green twice, pointer parked off the row | none |
| Accessible label unchanged | FR-004 | template untouched in `git status`; E2E compares the label before and during the fetch | none |
| All sidebar levels | US1/AC5 | `test_other_sidebars_hide_controls` green on a songbook row; held-fetch probe green on a second-level song row | none |
| Cancellation and no-control rows | edge cases | only CSS and the new E2E module changed; JS and guard conditions byte-identical | none |
| Red before green | FR-001 | final test module: 4 failures at opacity `0.447…`–`0.45` with the base declaration; 5/5 green after the change, twice | none |
| No unrequested behaviour change | scope | `git diff` shows one declaration plus its comment; no template, JS, Python, schema or route touched | none |

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |

**Outcome**: Converged — nothing remains. Pass 2 was not needed.

## Accepted gaps

None. A1, A2 and A5 from `analysis.md` are owned by later delivery steps, not converged gaps; A3, A4, A6 and A7 were closed with recorded dispositions.

## Cap reached

Not applicable — pass 1 converged.
