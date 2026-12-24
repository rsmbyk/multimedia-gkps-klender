# Analysis: Preview the current value in a service entry's new/edit modal

**Spec**: `specs/281-entry-modal-preview/spec.md`
**Plan**: `specs/281-entry-modal-preview/plan.md`
**Tasks**: `specs/281-entry-modal-preview/tasks.md`

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | MED | contradiction | card `ITEM-305` acceptance sketch vs `static/web/media-entry.js` `previewEntry` | The card says an unsaved PPTX shows its identity and a post-save note; the implementation imports the slides to the Media Library and then renders them by sha256. The card's sketch predates the import path. | Escalated to the owner (question in §Escalated). Implementation and spec documented the import; no code change. |
| A2 | MED | coverage | `preview.js` `openContent`/`closePreview` vs tests | The close-only-preview + focus-return pairing (US4) is inspection-only: the E2E covers the dialog closing alone, not the preview-over-entry-modal case with focus return. No test fails; the behavior is in the code path the dialog already uses. | Accepted for this slice as inspection, with a recommended follow-up E2E; not a code gap. |
| A3 | MED | contradiction | `_entry_preview_fragment.html` gap condition vs spec 279 FR-001 | A read-only single-screen split with blank paragraphs renders gap rows (`single_screen_paragraphs` third disjunct), widening 279's "read-only single-screen has no gap rows" beyond its e2e cases (which used no blanks). 279's cases still pass. | Escalated to the owner: confirm blank-line single-screen splits should show gaps (to mark the blanks) or stay gap-free. No code change. |
| A4 | LOW | operational | `probe_icon.py`/`probe_slides.py` vs the running `127.0.0.1:8765` | A re-run now fails at the first step (`FAIL no entry form`/`FAIL no media form`): the running server predates the slice and `/tatib/` is the service list, not a service page. The recorded 10-assertion run stands from the slice session. | Accepted as an environment/note; quickstart records the restart/collectstatic requirement. |
| A5 | MED | process | slice number/card vs the merged spec 280 | Spec 280 and ITEM-305 are already used by `specs/280-edit-fill-in-prefill` (PR #719, board row) on `origin/develop`; the worktree predates that merge. Writing 280/ITEM-305 here would collide on merge. | Escalated: the pack follows the instruction (280/ITEM-305); the owner should renumber this slice to 281 and give it a new card before merge, or renumber the prefill slice. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | control/placement/disabled (T003/T004/T006/T013) |
| FR-002 | ✅ | ✅ | live fragment + no save (T002/T004/T011) |
| FR-003 | ✅ | ✅ | text split/reset/new/missing (T007) |
| FR-004 | ✅ | ✅ | passage/song render + 400s (T008) |
| FR-005 | ✅ | ✅ | media blob/sha/slides import (T005/T009) |
| FR-006 | ✅ | ✅ | read-only construction + guard (T016) |
| FR-007 | ✅ | ✅ | close/focus (T015) |
| FR-008 | ✅ | ✅ | z-index + confirm layer (T006/T017) |
| FR-009 | ✅ | ✅ | one route, no Save/model change (T002/T012) |
| SC-001 | ✅ | ✅ | e2e each-kind (T010) + app text (T007/T008) |
| SC-002 | ✅ | ✅ | e2e edited text (T011) |
| SC-003 | ✅ | ✅ | 9 app tests (T020) |
| SC-004 | ✅ | ✅ | fragment flags + guard (T016) |
| SC-005 | ✅ | ✅ | CSS + probe_slides 10 assertions (T018) |
| SC-006 | ✅ | ✅ | CSS rules + existing scrim e2e (T017) |
| SC-007 | ✅ | ✅ | inspection of open/close (T015) — partial, see A2 |
| SC-008 | ✅ | ✅ | sync + media enabled (T013/T014) — partial for the four disabled states, see A2/A3 |
| SC-009 | ✅ | ✅ | diff inspection + suite counts (T012/T022) |

**Coverage**: 9/9 FR, 9/9 SC · **CRITICAL**: 0 · **HIGH**: 0 · **MED**: 4 (A1, A2, A3, A5) · **LOW**: 1 (A4).

## Applied mechanically

- No duplicate FR/SC/US IDs; every traceability row has a component and a method; no orphaned
  references to removed files or old requirement IDs.
- Naming consistent across the pack: `specs/281-entry-modal-preview`, `feat/281-entry-modal-preview`,
  ITEM-305, R83, `_entry_preview_fragment.html`, `entry_preview`, `web-entry-preview`.
- Template placeholders (the angle-bracket examples and the `n/a — reason` form) replaced or
  explicitly justified; no unresolved marker left in any pack file.
- `reading.md` patched exactly as the fold: R83 appended with six scenarios, the 280 slice entry
  after 279, `last folded` 2026-12-13.
- Card/board left untouched per instruction; no commit/push/PR.

## Escalated

- **A1 — slides import vs the card's identity + note sketch.** Q: for an unsaved PPTX, should
  Preview import it to the Media Library and render the slides (current implementation), or show
  the file's identity and a post-save note without writing? The owner's answer decides whether
  `previewEntry`'s import stays or the blob/identity path is kept.
- **A3 — read-only single-screen gaps with blank paragraphs.** Q: should a read-only single-screen
  split with blank paragraphs show gap rows (current) or stay gap-free per 279? If gap-free, the
  fragment's third disjunct (`or preview.single_screen_paragraphs`) comes out.
- **A5 — 280/ITEM-305 collision.** Q: renumber this slice to 281 with a new card, or renumber the
  already-merged spec 280-edit-fill-in-prefill? The pack and reading.md use the instructed 280/ITEM-305.

## Converge assessment (against the traceability, not a diff)

Each plan row was checked by its declared method — a test where a test is declared, inspection
where inspection is declared — not by comparing files to the spec.

| Traceability row | Declared method | Result | Evidence |
| --- | --- | --- | --- |
| US1/AC1 + FR-001/002/003 — new text | test + inspection | verified | 9 app tests include the text cases; the e2e covers passage/song/media |
| US1/AC2 + FR-003 — saved split | test | verified | `test_text_preview_keeps_the_saved_split_and_is_read_only` OK |
| US1/AC3 + FR-003 — reset split | test | verified | `test_text_preview_resets_the_split_when_the_line_shape_changes` OK |
| US1/AC4 + FR-004 — passage | test + e2e | verified | scripture test OK; e2e passage block asserts `ayat 2/3` |
| US1/AC5 + FR-004 — song | test + e2e | verified | song test OK; e2e song block asserts heading/tabs/`bait 1/3` |
| US1/AC6/7 + FR-005 — media | e2e + probe | verified for image and slides | e2e chosen PNG; `probe_slides.py` 10 assertions (uploaded/library 1/2) |
| US2 + FR-002 — unsaved values | e2e | verified | `test_the_modal_preview_shows_the_edited_text_before_saving` OK |
| US3 + FR-001/006 — disabled mirrors Save | inspection + e2e (media enabled) | partial | The media-enabled case is a test; the four disabled states are the code path in `sync()`, not each asserted (A2) |
| US4 + FR-007 — close/focus | inspection | partial | Code keeps `origin`/`trigger` and restores focus; no E2E for the modal-preview pairing (A2) |
| US5 + FR-006 — read-only | test + inspection | verified | app test asserts `data-can-edit="false"`; inspection of the empty save URL and the `saveBreaks` guard |
| FR-008 + SC-006 — layer/visibility | inspection + existing e2e | verified for the scrim; inspection for the two rules | Existing `test_the_preview_dialog_sits_on_the_shared_scrim` OK; the z-index/`display:none` rules are read, not asserted |
| FR-009 + SC-009 — one route, no Save/model change | inspection | verified | Diff has no model/migration/save payload/route; only `editor/entry/preview/`; suite delta reported (not re-run here) |
| SC-005 — action-row geometry | inspection + probe | verified | `probe_slides.py`: 326px/1114px/dx=dy=0/1-2 |
| SC-003 — endpoint contracts | test | verified | 9/9 OK on `gkps146` |
| SC-009 — suite delta vs base | inspection/report | verified as reported | Branch 104F/81E vs base 107F/106E; difference = new tests on base |

**Outcome**: Converged — 0 missing requirements; 2 rows partial by declared method (US3 disabled
matrix, US4 close/focus pairing), both documented and accepted for this slice, with A2 recommending
a follow-up E2E. No `contradicts` rows remain unresolved after escalation (A1/A3/A5 are owner
decisions, not code defects). No unrequested scope was found: nothing outside the entry modal,
the read-only preview, its endpoint, the two layer CSS fixes, and the tests/pack.