# Fold: Editing a settled fill-in reopens its form filled

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-12

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `R36` | Added: **Edit** on a settled fill-in reopens its kind's form filled with the slot's settled values (dialog-held validated data, restored draft included) under an `Edit <kind>` heading — text words/mode, song label + ticked verses, passage book/chapter/from/to in its settled edition, media file named as currently set and preselected; unchanged re-save settles the same again, a media re-save sends no upload/register; honoured only for that fill-in on that template; first Set stays blank; choice Change unchanged. New scenario `a settled fill-in reopens filled`. |

Header: `last folded` stays 2026-12-12; slice `280-edit-fill-in-prefill` prepended to the
header's slice list. Count: R36 modified in place — no requirement added or removed
(82 R-sections before and after; `R<n>` numbering untouched).

## Drift guard

- **Files changed in this capability**: `multimedia/web/reading/views.py`,
  `multimedia/web/templates/reading/_entry_form.html`, `static/web/generate.js`,
  `static/web/entries.js`, `static/web/editors.js`, `static/web/media-entry.js`,
  `multimedia/web/test_tatib_templates.py`, `tests/e2e/test_generate_fill_in_edit_prefill.py`
  — each maps to the R36 delta above (bound rendering, dialog wiring, picker seeding, tests).
- **Declared no behaviour change**: no — this is a behaviour change, folded as `modified`
  above; every changed file is accounted for in the delta.

## Versioning / changelog

- Bump declared `patch` at Plan (VER-03); applied pre-merge per VER-04 (this Fold does not move
  `VERSION`). One `## [Unreleased]` Fixed line appended (VER-07).
