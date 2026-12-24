# Implementation Plan: Undo and redo on the open service and song reading stage

**Spec**: `specs/310-reading-stage-undo-redo/spec.md`
**Branch**: `feat/310-reading-stage-undo-redo`
**Bump**: `minor` — a new user-visible capability (VER-10); declared here per
VER-03, applied at delivery per VER-04. Card ITEM-335 `bump:` set to match.
**Preview**: `specs/310-reading-stage-undo-redo/preview/` (static, gate-1 approved
with labels, centre morph, centred glyphs, primary pressed accent, dark values)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 / Django (unchanged; no server code planned), vanilla JS (ES5-style IIFEs as in `static/web/`) |
| Primary dependencies | None added. Existing: jQuery/RxJS presence untouched; new module uses the platform (`fetch`, `MutationObserver`, `DOMParser`, `CustomEvent`) only |
| Storage | None. History is module memory in one tab (FR-001); no server model, no browser storage |
| Testing | Django runner: Node-VM JS tests (`tests/test_history_js.py`, spec 302 pattern) + Playwright (Python) E2E (`tests/e2e/test_reading_history.py`) |
| Target platform | Reading shell in desktop/mobile browsers; stage widths 1440px and 390px exercised |
| Project type | Server-rendered templates + static JS enhancements (`multimedia/web/templates/reading/`, `static/web/`, `static/styles/design/`) |
| Performance goals | Recording adds one `FormData` snapshot per save already being posted (no extra fetch on the save path; delete-capture adds one edit-form GET the modal family already performs). Replay costs the original write's POSTs. No polling added |
| Constraints | In-memory tab-lifetime history (request); existing endpoints only (research D2); spec 254 version guard honoured with refreshed values; spec 258 stale lock untouched; gate-approved preview numbers frozen in spec UI/UX |
| Scale / scope | One new JS module (~stack/UI/replay), instrumentation dispatches in 5 existing JS files, one markup block in `base.html`, one CSS block in `components.css`, two test files. No migrations, no settings, no API change |

## Constitution Check

Run at Plan entry (before Phase 0):

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | Behaviour in `spec.md`/`docs/spec` at Fold; this plan decides how only |
| 2. Owner approves, agent never grants itself | pass | Gate 1 accepted by owner 2026-12-24; gate 2 stops before Implement |
| 3. Evidence beats assertion | pass | Every traceability row below names a test/inspection; risks R1–R4 have proof obligations, not assurances |
| 4. The record keeps what it retracts | pass | Rejected alternatives stay in `research.md`; Gate 1 revisions (labels, morph, glyphs, accent, dark) are recorded in spec Clarifications |
| 5. Reversible by default | pass | No force operations; replay failures never force a write past the guard (FR-008) |
| 6. No names, no secrets | pass | Roles only in all artifacts; no credentials anywhere |
| 7. The smallest honest thing | pass | No new dependency/endpoint/storage; instrumentation reuses existing seams instead of a new framework (research D1/D2 alternatives rejected on record) |

Re-checked after Phase 1: pass — `data-model.md` introduces no persisted
entity, `contracts/` is an explicit `none`, `quickstart.md` commands are the
exact test labels Tasks will create. No principle required justification;
Complexity Tracking is empty.

## Phase 0 — Research

See `research.md` (D1 capture seam, D2 replay/guards/id-remap, D3 verse reload
removal, D4 choice-group replay, D5 identity-matched recording, D6
identity-keyed clearing, D7 badge observer, D8 shell component, D9
absence-of-surfaces, D10 feedback). **Unknowns remaining: 0.** Risks R1–R4 are
verification obligations assigned to traceability rows below.

## Phase 1 — Design

- `data-model.md` — stack, pointer, idMap, per-op entry payloads, derived
  cluster state, lifecycle. No server entity.
- `contracts/` — `none`, stated explicitly: no external interface changes;
  the intra-page `history:record` event is specified in `data-model.md`.
- `quickstart.md` — run/walk/verify commands for the slice.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `static/web/history.js` (key + `shell:page` identity check) | `test` → `tests/e2e/test_reading_history.py::test_history_dies_on_page_change` (+reload leg) | research D6 |
| FR-002 | save-site dispatches in `editors.js`, `entries.js`, `reorder.js`, `songs_verse.js`, `preview.js` | `test` → `tests/test_history_js.py::test_rejected_save_records_nothing` | 400/409 paths record nothing |
| FR-003 | `history.js` replay (undo branch) | `test` → `tests/e2e/test_reading_history.py::test_undo_restores_each_edit_kind` | per-kind snapshots stage+server |
| FR-004 | `history.js` (pointer/replay redo; truncate on record) | `test` → `tests/test_history_js.py::test_new_edit_truncates_redo_branch` + E2E redo leg | |
| FR-005 | `base.html` cluster markup + `history.js` render | `test` → `tests/e2e/test_reading_history.py::test_cluster_labels_and_states` | visible Undo/Redo labels; aria names the edit |
| FR-006 | `history.js` badge `MutationObserver` | `test` → `tests/e2e/test_reading_history.py::test_cluster_hides_under_freshness_badge` | badge forced via spec 258 harness |
| FR-007 | `base.html` + `components.css` `.reading-history` | `test` → `tests/e2e/test_reading_history.py::test_cluster_position_on_action_line` | centre/line at 1440px and 390px; header measures unchanged |
| FR-008 | `history.js` replay failure path (+`feedback.js`) | `test` → `tests/e2e/test_reading_history.py::test_failed_undo_keeps_pointer_and_state` | forced 409 via second-tab edit |
| FR-009 | `history.js` (no recordable sites on Bible pages; identity discard) | `test` → `tests/e2e/test_reading_history.py::test_history_dies_on_page_change` (Bible leg) | cluster never painted there |
| FR-010 | (absence) no keydown binding in `history.js` | `test` → `tests/e2e/test_reading_history.py::test_native_undo_untouched_in_fields` | Ctrl+Z in a verse textarea keeps native behaviour |
| SC-001 | all replay paths | `test` → `tests/e2e/test_reading_history.py::test_undo_restores_each_edit_kind` | incl. R1 verse-no-reload, R2 screen-breaks, R3 choice group, R4 media recreate |
| SC-002 | `base.html`/`components.css`/`history.js` | `test` → `tests/test_history_js.py::test_rest_cluster_has_no_layout_or_tab_stop` + E2E tab-order leg | |
| SC-003 | `history.js` identity clearing | `test` → `tests/e2e/test_reading_history.py::test_history_dies_on_page_change` | service→song, song→Bible, service→search, reload |
| SC-004 | badge observer | `test` → `tests/e2e/test_reading_history.py::test_cluster_hides_under_freshness_badge` | |
| US1/AC1–AC5 | service entry sites + `history.js` | `test` → `tests/e2e/test_reading_history.py` (service class) | AC5 navigation leg in SC-003 row |
| US2/AC1–AC3 | `songs_verse.js` (+D3 reload removal) | `test` → `tests/e2e/test_reading_history.py::test_verse_undo_redo_without_reload` | R1 proof obligation lives here |
| US3/AC1–AC3 | cluster render + badge observer | `test` → `tests/e2e/test_reading_history.py::test_cluster_hides_under_freshness_badge`, `test_rest_cluster_has_no_layout_or_tab_stop` | AC3 = badge clears, cluster returns |
| UI/UX morph + pressed + dark | `components.css` `.reading-history` | `inspection` — hold Undo in dark mode on the live page (quickstart step 7): pressed fill is the dark primary #7C9CF0, morph in/out reads as centre-grow/shrink at 220/180ms | pixel feel is the one thing geometry assertions can't feel; numbers themselves are E2E-asserted in FR-007's row |

**Verification split**: 17 test · 1 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — | none | — |

## Project Structure

### Documentation

```
specs/310-reading-stage-undo-redo/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/  checklists/  preview/
```

### Source

```
static/web/history.js                              (new: stack, cluster, replay)
static/web/editors.js                              (capture at load/submit; record dispatch; delete capture)
static/web/entries.js                              (entry-delete capture)
static/web/reorder.js                              (settled→sentOrder record)
static/web/songs_verse.js                          (verse capture; reload → editor:saved; reorder record)
static/web/preview.js                              (screen-breaks record)
multimedia/web/templates/reading/base.html         (cluster markup in .read__head)
static/styles/design/components.css                (.reading-history pill/morph/pressed, by the freshness badge)
tests/test_history_js.py                           (new: Node-VM stack/UI logic)
tests/e2e/test_reading_history.py                  (new: browser acceptance per edit kind)
```

### Structure Decision

One new module owns the feature because the stack, pointer, identity and
badge rules are one behaviour (research D1); the five save sites only
*report* — they keep their own submit/reload/etc. semantics, with the single
D3 exception (verse saves stop reloading so the module can exist at all).
Markup lives in the shell template, not per-page templates (D8), so the
Bible/search pages get FR-009's "never painted" from the recorder's silence
rather than from template guards. CSS sits beside the freshness pill it
mirrors and mostly reuses its tokens, which is what makes dark mode free.
