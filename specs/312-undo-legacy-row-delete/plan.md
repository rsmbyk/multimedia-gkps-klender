# Implementation Plan: Undo a deleted legacy Tata Ibadah row

**Spec**: `specs/312-undo-legacy-row-delete/spec.md`
**Branch**: `feat/312-undo-legacy-row-delete`
**Bump**: `minor` — a new user-visible capability (VER-10); declared here per
VER-03, applied at delivery per VER-04. Card ITEM-336 `bump:` set to match.
**Preview**: `specs/312-undo-legacy-row-delete/preview/` (static, gate-1 approved)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 / Django 4.0 (one new view + URL); vanilla JS (ES5-style IIFE in `static/web/`) |
| Primary dependencies | None added |
| Storage | Existing `TataIbadahItem` table; one new row on undo (no schema change) |
| Testing | Django runner: unit tests in `multimedia/web/tests.py` (`LegacyTatibItemEditorTests`) + Playwright E2E (`tests/e2e/test_reading_history.py`) |
| Target platform | Reading shell (Tata Ibadah stage), desktop/mobile |
| Project type | Server-rendered templates + static JS enhancements |
| Performance goals | The undo replay is one POST (the create) + the existing stage refresh; no polling |
| Constraints | Existing version guard (`expected_parent_version`); activity log CREATE; original `order_number` restored; no schema change |
| Scale / scope | One view + one URL in `multimedia/web/reading/views.py` / `urls.py`, one hidden input in `_old_item_form.html`, one modal data attribute, the capture/seam changes in `entries.js`, unit + E2E tests |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | Behaviour in `spec.md`/`docs/spec` at Fold; this plan decides how only |
| 2. Owner approves, agent never grants itself | pass | Gate 1 accepted by owner 2026-12-25; gate 2 stops before Implement |
| 3. Evidence beats assertion | pass | Every traceability row names a test/inspection |
| 4. The record keeps what it retracts | pass | Rejected alternatives stay in `research.md`; Clarify answers recorded in spec |
| 5. Reversible by default | pass | No force operations; a refused write leaves the pointer unchanged (FR-003) |
| 6. No names, no secrets | pass | Roles only; no credentials |
| 7. The smallest honest thing | pass | One view mirroring `old_item_save`; no new dependency/abstraction |

Re-checked after Phase 1: pass — `data-model.md` introduces no new persisted
entity, `contracts/` is the one new endpoint, `quickstart.md` commands are the
exact test labels Tasks will create. No principle required justification;
Complexity Tracking is empty.

## Phase 0 — Research

See `research.md` (D001 create write, D002 order restore, D003 capture, D004
seam lookup, D005 kind, D006 activity, D007 response, D008 replay, D009 URL
wiring, D010 tests). **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the recreated legacy row and the delete history entry. No
  new persisted entity.
- `contracts/` — the new `POST /editor/item/new/save/?tatib=<id>` endpoint.
- `quickstart.md` — run/verify commands for the slice.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `static/web/entries.js` (`captureDeleteForHistory`), `static/web/history.js` | `test` → `tests/e2e/test_reading_history.py::ReadingHistoryE2ETests::test_legacy_row_delete_undo_and_redo` | |
| FR-002 | `multimedia/web/reading/views.py` (`old_item_create`), `static/web/entries.js` | `test` → `multimedia/web/tests.py::LegacyTatibItemEditorTests::test_old_item_create_restores_the_original_order`, `test_old_item_create_keeps_kind` | |
| FR-003 | `multimedia/web/reading/views.py` (`old_item_create`), `multimedia/web/urls.py` (`web-old-item-save-new`) | `test` → `multimedia/web/tests.py::LegacyTatibItemEditorTests::test_old_item_create_guards` | 403/405/409; activity CREATE |
| SC-001 | `history.js` + `entries.js` + `old_item_create` | `test` → `tests/e2e/test_reading_history.py::ReadingHistoryE2ETests::test_legacy_row_delete_undo_and_redo` | |
| SC-002 | `old_item_create` | `test` → `multimedia/web/tests.py::LegacyTatibItemEditorTests::test_old_item_create_restores_the_original_order` | asserts `TataIbadahItem`, not `ServiceEntry` |
| SC-003 | — | `test` → `tests/e2e/test_reading_history.py::ReadingHistoryE2ETests` (existing suite) | |
| UI/UX | `components.css` `.reading-history` | `inspection` — the pill is the existing spec 310 surface; no new visual state | the label `delete row` already exists |

**Verification split**: 7 test · 1 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — | none | — |

## Project Structure

### Documentation

```
specs/312-undo-legacy-row-delete/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/  checklists/  preview/
```

### Source

```
multimedia/web/reading/views.py                       (old_item_create view)
multimedia/web/urls.py                                (web-old-item-save-new route)
multimedia/web/templates/reading/_old_item_form.html  (hidden kind + order_number)
multimedia/web/templates/reading/_editor_modal.html   (data-old-item-save-new-url)
static/web/entries.js                                 (capture legacy delete; seam lookup; create URL)
multimedia/web/tests.py                               (LegacyTatibItemEditorTests: create tests)
tests/e2e/test_reading_history.py                     (legacy row delete undo/redo E2E)
```

### Structure Decision

One new view mirrors `old_item_save` because the guards and the activity-log
contract are already there; the client capture reuses the existing
`captureDeleteForHistory` path and the delete-undo replay branch in `history.js`
(research D001/D008).
