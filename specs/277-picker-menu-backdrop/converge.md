# Converge: Picker menus inside the entry modal get the modal's backdrop

**Spec**: `specs/277-picker-menu-backdrop/spec.md`
**Plan**: `specs/277-picker-menu-backdrop/plan.md`

## Pass 1 — 2026-12-11

**Checked**: every row of Plan's traceability table, by its declared method, against the Implement
tree on `feat/277-picker-menu-backdrop`.

| Row | Method declared | Evidence | Verdict |
| --- | --- | --- | --- |
| US1/AC1, FR-001/002/003, SC-001 — Book light/dark | `test` | New E2E green: computed `::backdrop` equals `dialog.editor::backdrop` in light and dark; red with the rule removed (`rgba(0,0,0,0)` vs `rgba(20,20,18,.52)`) | checked by test |
| US1/AC2, FR-001/002/003, SC-001 — Chapter light/dark | `test` | Same E2E green for Chapter | checked by test |
| US1/AC3, FR-001/002/003, SC-001 — Song | `inspection` | Live probe on 8766: Song menu `rgba(0,0,0,.68)` in dark, same class rule | checked by inspection |
| US1/AC4, FR-001 — closed menu | `inspection` | Probe: closed menu paints no picker backdrop; dialog scrim unchanged | checked by inspection |
| US2/AC1/2/3, FR-004/006, SC-002 — Escape/outside/option | `test` | Existing `test_outside_click_closes_only_the_book_menu` and `test_new_passage_opens_with_the_book_filter_open` green with the new test; probe: outside click closes only the menu, modal stays, TB/SIM toggles and book selection still work | checked by test |
| US3/AC1, FR-003, SC-003 — reduced motion | `inspection` | Probe: `animation: none`, `duration: 0s`, scrim colour kept | checked by inspection |
| US3/AC2, FR-003 — no preference | `inspection` | Probe: `modal-backdrop-in 190ms ease both` | checked by inspection |
| Edge narrow/flip, FR-004/005, SC-002/004 | `inspection` | Probe: menu box unchanged (`431 × 462.125` at `(502, 429.875)`), scrim full viewport, date calendar untouched by the diff | checked by inspection |
| SC-004, FR-004 — visual region / menu unchanged | `inspection` + `manual` | Before/after luminance dark `7812.6 → 2638.9`, light `59765.6 → 33115.9`; no vision tool in this environment, so the owner's visual check of the preview is the manual row | checked by inspection, manual pending owner |

**Findings**:

- No `missing`, `contradicts` or `unrequested` gaps in this slice's own requirements.
- **The full `test_entry_pickers` module is deferred to the push step** by the user's heavy-suite
  preference. The 1200×900 capped-menu test is the known ITEM-174 red (drawer backdrop),
  identical on unmodified develop; the 1440 targeted tests are green. This is not this slice's
  behaviour and is not a `partial` against any FR/SC; it is a deferred, pre-existing suite item.
- **A1/A2/A3** are the Analyze findings: numeric visual evidence (no vision tool), probe-only
  Song/From/To coverage, and patch-vs-minor. None is a code gap; A1/A2 are verification-method
  choices for the owner, A3 a versioning judgement. They are recorded, not silently fixed.
- **No further pass needed** because the only red is the deferred, pre-existing full-suite item and
  every slice-specific row is checked by its declared method. Pass 1 of 3.

**Outcome**: Converged. The code matches the traceability table; the full module is deferred per
the owner's push-step preference; the known ITEM-174 red is named and not this slice's. The
capability delta folds R59 only; nothing else changed.

## Pass 2 — 2026-12-11 rev. 2 (half strength)

**Checked**: every row of Plan's traceability table against the rev. 2 implementation (the half
`color-mix` rule, the renamed E2E, the updated docs/spec/reading.md R59) on `feat/277-picker-menu-backdrop`.

| Row | Method declared | Evidence | Verdict |
| --- | --- | --- | --- |
| US1/AC1, FR-001/002/003, SC-001 — Book light/dark | `test` | New E2E green: alpha is half and RGB same as `dialog.editor::backdrop`; red with the full-strength rule (`rgba(20,20,18,.52)` / `rgba(0,0,0,.68)`) and green with the half rule | checked by test |
| US1/AC2, FR-001/002/003, SC-001 — Chapter light/dark | `test` | Same E2E green for Chapter; outside click closes only the menu, modal stays | checked by test |
| US1/AC3, FR-001/002/003, SC-001 — Song | `inspection` | Live probe on 8766: Song menu `rgba(0,0,0,0.339216)` in dark (half of `0.68`), same class rule | checked by inspection |
| US1/AC4, FR-001 — closed menu | `inspection` | Probe: closed menu paints no picker backdrop; the dialog's own scrim stays `.68`/`.52` | checked by inspection |
| US2/AC1/2/3, FR-004/006, SC-002 — Escape/outside/option | `test` | Existing `test_outside_click_closes_only_the_book_menu` and `test_new_passage_opens_with_the_book_filter_open` green with the new test; probe: outside click closes only the menu, modal stays, TB/SIM toggles and book selection still work | checked by test |
| US3/AC1, FR-003, SC-003 — reduced motion | `inspection` | Probe: `animation: none`, `duration: 0s`, half scrim colour (`color(srgb 0 0 0 / 0.339216)`) | checked by inspection |
| US3/AC2, FR-003 — no preference | `inspection` | Probe: `modal-backdrop-in 190ms ease both` | checked by inspection |
| Edge narrow/flip, FR-004/005, SC-002/004 | `inspection` | Probe: menu box unchanged (`431 × 462.125` at `(502, 429.875)`); scrim half viewport; date calendar untouched by the diff | checked by inspection |
| SC-004, FR-004 — visual region / menu unchanged | `inspection` + `manual` | Before/after luminance: full d1d07caa `2638.93` dark / `33115.9` light → half rev. 2 `3443.08` / `39667.3`; no backdrop `7812.6` / `59765.6`. The drop is not linear in alpha because the scrim covers the modal panel. The owner's visual check of the preview is the manual row | checked by inspection, manual pending owner |

**Findings**:

- No `missing`, `contradicts` or `unrequested` gaps in this slice's own requirements.
- **The full `test_entry_pickers` module is deferred to the push step** by the user's heavy-suite
  preference. The 1200×900 capped-menu test is the known ITEM-174 red (drawer backdrop),
  identical on unmodified develop; the 1440 targeted tests are green. This is not this slice's
  behaviour and is not a `partial` against any FR/SC; it is a deferred, pre-existing suite item.
- **A1/A2/A3** are the Analyze findings: numeric visual evidence (no vision tool), probe-only
  Song/From/To coverage, and patch-vs-minor. None is a code gap; A1/A2 are verification-method
  choices for the owner, A3 a versioning judgement. They are recorded, not silently fixed.
- **The d1d07caa full-strength pass is superseded** by the half rule; its full-strength evidence
  remains visible in the spec/plan history as the "before". The full-strength commit is not
  rolled back; it is a superseded revision of the same slice.
- **No further pass needed** because the only red is the deferred, pre-existing full-suite item and
  every slice-specific row is checked by its declared method. Pass 2 of 3.

**Outcome**: Converged — pass 2 of 3. The half rule is the current implementation; the
d1d07caa full-strength pass is superseded by it. The capability delta folds R59 at half strength;
nothing else changed.