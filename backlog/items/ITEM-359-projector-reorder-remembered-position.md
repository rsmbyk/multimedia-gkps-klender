---
id: ITEM-359
status: backlog
title: 'The projector keeps its remembered entry position across a reorder'
type: fix
priority: P2
effort: S
created: 2026-12-31
updated: 2026-12-31
spec:
branch:
pr:
issue:
closed_at:
closed_reason:
bump:
release_version:
---

# ITEM-359: The projector keeps its remembered entry position across a reorder

## Summary

Spec 322 remembers where each entry was left in the projector page's memory, but after a
reorder of the service entries the page lands on the entry that now sits at the old screen
index instead of the entry that was on air. Found while merging spec 322 into spec 323: the
spec 322 E2E test `test_pdf_entry_reorder_and_title_edit_keep_remembered_page` fails with
origin/develop's own `projector.js` and `display-transitions.js` (not caused by the merge).

## Notes

- Failing on develop: `tests/e2e/test_projector_entry_position.py::ProjectorEntryPositionE2ETests::test_pdf_entry_reorder_and_title_edit_keep_remembered_page` (US6/AC3: reorder and title-only edit keep page 2). At the reorder the projector lands on the passage entry's first screen (raw screen index now names the passage) rather than the PDF's remembered page 2.
- Cause: `static/web/display-transitions.js` `decide` takes `fallen = newScreens[current] || oldScreens[current]` and uses `fallen.entry_key` (the entry that now occupies the old index) rather than the entry that was on air in the old layout (`oldScreens[current].entry_key`), so a reorder follows the wrong entry. `reconcilePositions` / `landingForEntry` then can't restore the remembered position.
- Reproduce: with origin/develop's files alone, run that single test; it times out waiting for the PDF page `2/3`.
- Not fixed in spec 323: spec 323's scope is the dock's in-place updates and the stale-screen sweep; the shared decision's passage/song/title rules were left untouched (FR-014).

## Acceptance sketch

- With a PDF entry at page 2, reorder the service entries so the PDF moves: the projector stays on the PDF at its remembered page 2 (never another entry's screen).
- A title-only edit keeps the remembered page; a content edit starts at page 1 (unchanged from spec 322).
- `tests/e2e/test_projector_entry_position.py` passes on develop; the other spec 322 tests stay green.

## Links

- Spec: specs/322-projector-entry-position-memory/spec.md
- Related items: ITEM-355
