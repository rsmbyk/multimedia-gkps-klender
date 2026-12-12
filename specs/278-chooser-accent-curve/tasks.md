# Tasks: The Generate chooser's chosen-option accent curves with the row

**Slice**: `specs/278-chooser-accent-curve` · **Card**: ITEM-302 · **Bump**: patch 1.41.2

## US1 — The chosen option's accent curves with the row (P1)

- [x] T001 Confirm the numbers: spec 266 FR-021, `.edit-toast`, the current `::before`, and
      the 1440×900 row/toast boxes. (preview)
- [x] T002 Write the spec pack and the static preview from the real modal markup. (preview)
- [x] T003 Replace the clipped 3px slab with the full-size border layer in `generate.css`
      (`overflow:visible`, `border-radius:inherit`, transparent background, 3px left only).
      (preview — uncommitted)
- [ ] T004 Add `test_chooser_accent_curves_with_the_row_corner` to
      `tests/e2e/test_tatib_templates.py` with the geometry/opacity assertions. (preview — added, uncommitted)
- [ ] T005 Run the new test and the existing marker/opacity test on the throwaway `gkps139`
      database; record pass/fail names. (Implement)

## US2 — The marker is the row's border, not a clipped box (P2)

- [x] T006 Measure the preview rows (chosen/pending/unchosen) in light and dark; record the
      440×63.40625 row, 440×63.4062 before, 3px left, 10px radius, transparent bg, opacity
      1/0/0. (preview)
- [ ] T007 Re-run the targeted module, fix any red, and record the base comparison
      (new test red on base, green on slice). (Converge)
- [ ] T008 Converge: add a numbered pass, update the analysis hashes/coverage, and fold the
      `reading/R82` modified block with a regression note. (Converge → Fold)
