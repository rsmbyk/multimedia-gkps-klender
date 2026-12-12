# Plan: The Generate chooser's chosen-option accent curves with the row

**Slice**: `specs/278-chooser-accent-curve`
**Card**: ITEM-302
**Branch**: `feat/278-chooser-accent-curve`
**Base**: `c3c0c245` (`origin/develop`), 2026-12-12
**Bump**: patch 1.41.1 → 1.41.2 (declared at Plan)

## Traceability

| Story / requirement | In plan | In tasks | Accounted by |
| --- | --- | --- | --- |
| US1/AC1–AC4 (chosen accent curves; unchosen none; selected unchanged; toast parity) | ✅ | ✅ | T003 (CSS), T004 (test), T005 (run), T006 (measure) |
| FR-001 (3px left border on full-size layer, inherited radius) | ✅ | ✅ | T003; T004 geometry assertions |
| FR-002 (unchosen/selected no accent) | ✅ | ✅ | T003; T004 opacity assertions |
| FR-003 (no layout/route/server/colour change) | ✅ | ✅ | T003 diff inspection; T005 run |
| FR-004 (existing e2e green + new geometry test) | ✅ | ✅ | T004; T005 targeted run |
| SC-001 (geometry within 0.5px) | ✅ | ✅ | T004; T005 |
| SC-002 (opacity 0 for unchosen/selected) | ✅ | ✅ | T004; T005 |
| SC-003 (profile matches toast within 1px) | ✅ | ✅ | T006 pixel profile |
| SC-004 (base/slice red-for-red, no new surface) | ✅ | ✅ | T005; T007 diff |
| US2/AC1–AC3 (any size/radius override; before box) | ✅ | ✅ | T003; T004; T006 |

Coverage: 2 stories, 4 FRs, 4 SCs, 7 acceptance scenarios, 11 traceability rows.

## Technical Context

- Files: `static/styles/design/generate.css` (`.choose__item` / `::before`,
  lines ~720–745); `static/styles/design/components.css` (`.edit-toast`,
  lines ~3410–3470); `tests/e2e/test_tatib_templates.py` (new geometry test).
- The marker is a border, not a background: `::before` is `top:-1px; left:-1px;
  width:calc(100% + 2px); height:calc(100% + 2px); box-sizing:border-box;
  background:transparent; border:3px solid var(--active-bg);
  border-top/right/bottom:0; border-radius:inherit; opacity:0/1; pointer-events:none`.
  The row's `overflow` changes from `hidden` to `visible`; the layer is the row's own border
  box, so the outer edge is the row's corner and the inner edge the border's inner curve.
- No template, route, view, model or colour literal changes. The `--active-bg` token and the
  existing `transition: opacity var(--ease)` are reused.
- Test: new `test_chooser_accent_curves_with_the_row_corner` in
  `tests/e2e/test_tatib_templates.py::TataIbadahTemplateE2ETests`, on a throwaway database
  (`gkps139` → `test_gkps139`), with `--keepdb`.
- Preview: static page built from the real spec 266 modal markup and the slice's rule; the
  live `/tatib/332/` in this DB is the service list, so the e2e is the real-page evidence.

## Exit Gate

- Targeted e2e new test green; the existing marker/opacity test green or its known light-theme
  ink failure proven pre-existing on the base.
- Pixel profile matches the toast within 1px; unchosen rows opacity 0; no layout shift.
- `git diff` shows only `generate.css`, the test, and the pack; no route/server/colour literal.
- Fold writes the `reading/R82` modified block with a regression note, bumps VERSION to
  1.41.2, adds the changelog line, and closes ITEM-302 on the board.

## Risks

- The before box may not equal the row box if the row's border/padding changes; the test
  allows 0.5px and the spec states the measured box.
- The static preview is not the live page; the e2e is the real-page evidence. If the owner
  wants a live service-detail URL, the preview re-enters at Specify.
- The patch/minor judgment is a review call; the plan records patch per the 277 precedent.
