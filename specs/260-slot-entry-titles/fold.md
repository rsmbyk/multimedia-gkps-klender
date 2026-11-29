# Fold: Generated entries carry the slot's title

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-11-29

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `R36` | The complete replacement block now lives under `### R36` in `docs/spec/reading.md`: the original two-step template-create rule is retained verbatim, then the slot-title rule is added — a text/media generated entry carries its fill-in's or choice's title, `Set` on a text/media fill-in prefills and locks the Title field (also after a validation error), and ordinary Add/Edit and Add option stay editable — with three new scenarios (`a settled slot names its generated entry`, `a choice names its generated entry`, `the Set title is fixed`) and the provenance `slot-title rules added by spec 260`. |

Header: `last folded` moved to 2026-11-29 and `260-slot-entry-titles` was prepended to `slices`.

## Drift guard

- **Files changed in this capability**: `multimedia/web/reading/views.py`,
  `multimedia/web/templates/reading/_entry_form.html`, `static/web/entries.js`; test pins in
  `multimedia/web/test_tatib_templates.py`, `tests/e2e/test_tatib_templates.py`,
  `tests/e2e/test_use_template_progress.py`, `tests/e2e/test_use_template_progress_persist.py` and
  the new `tests/e2e/test_slot_title_field.py`.
- **Declared no behaviour change**: no — the generated title source and the Set modal's Title field
  change, and R36 carries both.

## Operations

1. Spec 260 was cut from `origin/develop` at `335e82dd` (local `develop` was behind); the preview
   compared that commit with the slice worktree on one database.
2. `ITEM-280` was reserved in `Speccing`; gate 1 accepted the pack with the card in that column and
   a timed-out Clarify question recorded as assumption 8.
3. `reading/R36` was modified, not duplicated. No new R number was taken.
4. `patch` was declared in Plan and is stamped in this first commit; the merge that renumbered it is recorded here: the slice shipped `VERSION` **1.37.16** and, after sibling 259 landed on `develop` with the same number, was renumbered to **1.37.17** in the pre-merge merge commit — the changelog line moved with it under `## [Unreleased]` → `### Fixed`, and nothing else changed.
5. Convergence completed in two passes; the two `partial` findings were fixed and recorded as T032
   and T033. No accepted gaps.
6. Nothing is pushed; this is the first commit and the branch remains local.

## Evidence

- Seven new Django tests fail by name on unmodified `335e82dd` (`HACKED`/`Ops A`/`Gambar Opsi`,
  empty/unlocked Title fields) and all nine pass on the slice.
- `multimedia.web.test_tatib_templates`: 50 tests, all green on `gkps260tests`.
- `tests.e2e.test_slot_title_field`: one test green on `gkps260e2e` as targeted verification; the
  wider browser suite is deferred to the push step.
- `preview/probe.py`: base Title `""`/`false` → slice `Doa Pembuka`/`Liturgi` with `readOnly true`;
  keyboard `TYPED` leaves the value unchanged; validation re-render `HACKED`/`false` →
  `Liturgi`/`true`; ordinary Add/Add option `""`/`false` on both sides.
- `preview/check_generate.py`: base `HACKED`/`HACKED`/`Ops A`/`Gambar Opsi` → slice
  `Doa Pembuka`/`Liturgi`/`Penutup`/`Gambar Penutup`, with text, media identity and order unchanged.
