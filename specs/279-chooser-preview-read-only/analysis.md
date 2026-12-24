# Analysis: a chooser text preview is read-only

**Date**: 2026-12-12 · **Slice**: `specs/279-chooser-preview-read-only` · **Card**: ITEM-303
**Pass**: 1 · **Scope**: `spec.md`, `plan.md`, `research.md`, `data-model.md`,
`contracts/README.md`, `quickstart.md`, `tasks.md`, `checklists/requirements.md`,
`preview/index.html`, `preview/README.md`

## Artifact SHAs

| Artifact | SHA-256 |
| --- | --- |
| `spec.md` | `d85a0c42ae8460f71fec164cc184c31b82a05c0cb550fa9e31c66d9acaec71d7` |
| `plan.md` | `02471619a9e10367f6f95ad51e418d10036b41c69afd21a60eacacd190a200be` |
| `research.md` | `030c929c1a5a4e3399389b034c785e1a490cf660caaf45fe6df383e54dcb46d5` |
| `data-model.md` | `07fd7fe382928c422825dc07d20033b02002222bc5efd466fdedae95bcf82d7b` |
| `contracts/README.md` | `c13eb8af9616989c5e2434d64f8166a8844b286152c39883b2d518edc591415e` |
| `quickstart.md` | `60cb06a1ec6dbded2d13a855a307c868e9e94aabcaff2785e538f6511f6d50f2` |
| `tasks.md` | `6cec6d1033ffe00c553b169d80a60473398ed2e2cdd0c5b91ff0a089f4aaa0f3` |
| `checklists/requirements.md` | `13eeed36530f4cd796c80fa817cd761b997a97ae0d918d2b2f361886087aa69f` |
| `preview/index.html` | `4b10f7dbc38c9af22f06a1ec25da2ef274b9f65724faedf9a4054730abfcc52c` |
| `preview/README.md` | `5c34ad52fbb72fca565e2a132d6f464aae0ccd70081ed6d8cfb9af25be00c472` |

## Metrics

- Stories 5; acceptance scenarios 11; FRs 5; SCs 6; traceability rows 15.
- Traceability coverage 15/15 (100%). Every FR and SC has a row; every story scenario is in a row.
- Checklist 13 items, presented unticked for the owner to tick.
- Verification split: 13 test · 2 inspection · 0 manual.
- CRITICAL 0; HIGH 0. The findings below are `partial`/`contradicts` items, not severity gates.

## Findings

| ID | Type | Finding | Recommendation | Cost of leaving it | Disposition |
| --- | --- | --- | --- | --- | --- |
| F1 | contradicts | The new e2e asserts the ordinary single-screen entry is editable (`canEdit='true'`, 2 gaps, footer > 60), but US5/SC-003 after the 2026-12-12 owner decision make it read-only (0 gaps, footer 44.5). The test is stale against the accepted spec. | Update the ordinary single-screen block to `canEdit='false'`, 0 gaps, footer 44.5, and reword the docstring. | One test edit; leaving it would make the new test a false green for the old rule and fail the spec. | Open — approved at Gate 2 2026-12-12; fix in T006 |
| F2 | partial | `research.md` still says "the editable single-screen case is untouched by that condition"; after the decision there is no editable single-screen case. | Reword to "there is no editable single-screen case after the owner's decision". | One sentence; leaving it implies an editable single-screen path exists. | Fixed (mechanical) — research.md reworded; SHA recorded above |
| F3 | partial | `multimedia/web/tests.py::test_viewer_can_read_preview_but_cannot_change_breaks` creates only a two-line multi-line entry. The spec requires viewer read-only for ordinary single-screen too; the e2e covers the editor ordinary single-screen, not the viewer. | Add a single-screen entry to the same viewer test and assert `data-can-edit="false"` in the HTML and 403 on save. | One extra entry and two assertions; leaving it leaves viewer ordinary single-screen on inspection only, not a command. | Open — approved at Gate 2 2026-12-12; fix in T008 |
| F4 | partial | `plan.md` traceability has SC-005 twice (row 12 with FR-005, and a separate row 16), overcounting the inspection column by one. | Remove the duplicate row and update the split to 13 test · 2 inspection · 0 manual. | One row and one split; leaving it overstates inspection by one. | Fixed (mechanical) — plan.md updated; SHA recorded above |

## Coverage by declared method

| Method | Rows | Notes |
| --- | --- | --- |
| test | 13 | The 11 story-scenario rows, the SC-006 test row, and the SC-004 neighbouring-suite row |
| inspection | 2 | FR-005/SC-005 and the SC-006 non-text/long-text row |
| manual | 0 | — |
| **Total** | **15** | Every row names a method; the split matches `plan.md` |

The F3 gap is test-level, not traceability-level: US5/AC2 has a method (app viewer + e2e), but
the current app viewer test does not reach the single-screen entry. The owner can fix it (recommended)
or accept the gap; the Gate 2 materials name both.

## History

- **2026-12-12 pass 1** — 4 findings (2 fixed mechanical, 2 approved at Gate 2 for fix: F1 in T006, F3 in T008); 15/15 traceability; 13 test · 2 inspection · 0 manual; 0 CRITICAL; 0 HIGH.
- **2026-12-12 Gate 2 accepted** — owner ticked CHK001–CHK013; F1/F3 approved for fix.

## Post-fold review (2026-12-12)

- D1 | contradicts | The read-only gap still drew its hover marker/label after the Fold; the Folded test asserted `editableGaps == 0` but did not hover. The owner's review saw the prompt. | Suppress the gap hover affordance in a read-only split (`border-top: 0; background: none; cursor: default`); the e2e now hovers the first gap and asserts the disabled label is 0 and the marker is none, forcing the gap enabled under the pointer (Chromium does not match `:hover` on disabled controls) then restoring disabled. The owner's second review saw the red hover line on a set read-only break with no click effect, so the gap is now also non-interactive: the template gives read-only gaps `pointer-events: none` and the CSS does the same, so the hover never fires; the test asserts the real gap's `pointer-events` is `none` and the forced CSS hover is clean. base.html bumps the CSS to `?v=7`. | The read-only preview still answered the pointer as if a break could be added/removed. | Fixed; 6/6 targeted; F5 remains the only accepted gap.