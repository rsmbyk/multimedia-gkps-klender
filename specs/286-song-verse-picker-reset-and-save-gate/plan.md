# Implementation Plan: a same-song re-pick keeps the verses, and Save follows the ticked set

**Spec**: `specs/286-song-verse-picker-reset-and-save-gate/spec.md`
**Branch**: `fix/286-song-verse-picker-reset-and-save-gate`
**Bump**: `patch` — a fix to two existing behaviors, not a new capability or a break.
**Preview**: `specs/286-song-verse-picker-reset-and-save-gate/preview/index.html`

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0, DRF; vanilla ES5-style JS in `static/web/entries.js` |
| Primary dependencies | Django forms, Playwright (Python), no new packages |
| Storage | Existing `Song`, `Verse`, `ServiceEntry` rows; no migration in this slice |
| Testing | Django `manage.py test` plus `tests/e2e/` Playwright over `StaticLiveServerTestCase`; classicist, real collaborators |
| Target platform | Chromium on Linux and the deployed reading shell, dark and light themes, 560px–960px widths |
| Project type | Server-rendered Django templates with progressive vanilla JS |
| Performance goals | The song query stays capped at 200 options; no extra round trip on focus, click or drag; the re-pick reuses the existing verse request |
| Constraints | Keep verse IDs as submitted values, keep the `{id, number}` payload, keep the fixed viewport-capped menu, no framework or icon library |
| Scale / scope | One JS module, two E2E modules, one spec pack; capability `reading` only |

## Constitution Check

No `CONSTITUTION.md` exists in this checkout, so there are no project principles to test
against. Nothing to justify; the Complexity Tracking table is empty.

Re-checked after Phase 1: pass — no new dependency, no new model, no backend interface change.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — no persistent entity changes; the ephemeral kept-ID array and the gate
  re-run are described.
- `contracts/none.md` — the existing endpoints and payloads are unchanged.
- `quickstart.md` — local verification commands and their current runnability, including the
  two base-level reds that are not this slice's.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1-AC1 · FR-286-01 · SC-286-01 | `static/web/entries.js` `wireSongPicker` `choose`/`currentVerseIds`/`loadVerses` + `renderVerses` | `test` → `tests/e2e/test_song_entry_pickers.py::SongEntryPickerE2ETests::test_repicking_same_song_keeps_the_selection` | New entry, ticks 1/2/4, re-pick same song, assert `[1, 2, 4]` and `Bait 1–2, 4` |
| US1-AC2 · FR-286-05 · SC-286-01 | same picker + the Edit form's server-rendered checkboxes | `test` → `tests/e2e/test_song_entry_pickers.py::SongEntryPickerE2ETests::test_edit_repicking_same_song_keeps_the_selection` | Edit with saved 1/3/5, re-pick same song, assert `[1, 3, 5]` and `Bait 1, 3, 5`, Save enabled |
| US1-AC3 (empty stays empty) · FR-286-01 · SC-286-05 | `loadVerses` explicit empty array + `renderVerses` no-fallback | `test` → `tests/e2e/test_required_save_gate.py::RequiredSaveGateE2ETests::test_song_save_disabled_after_clearing_all_verses` | Clear all, re-pick same song, assert 0 ticks and Save disabled |
| US1-AC3 (missing IDs dropped) · FR-286-01 · SC-286-05 | `loadVerses` keep filter against the returned IDs | `inspection` — the filter is five lines; the empty-stays-empty pin covers the no-fallback rule; no test mutates a song's verse list mid-flight | The filter drops IDs absent from the response; an empty result stays empty |
| US1-AC4 · FR-286-02 · SC-286-04 | `choose` keeps only when the option ID equals `#id_song`; otherwise no kept set | `test` → `tests/e2e/test_song_entry_pickers.py::SongEntryPickerE2ETests::test_different_song_starts_at_verse_one` | KJ 152 ticks 1/2/4, pick "Lainnya", assert only verse 1 and `Bait 1` |
| US2-AC1 · FR-286-03 · SC-286-02 | `loadVerses` → `renderVerses` → `notifyVerseChange` (form `change`) → `entryRequired` | `test` → `tests/e2e/test_required_save_gate.py::RequiredSaveGateE2ETests::test_song_save_enabled_after_auto_verse_one` | New entry, pick song, assert Save enabled with one tick and no second action |
| US2-AC2 · FR-286-03 · SC-286-03 | Clear handler + gate rerun | `test` → `tests/e2e/test_required_save_gate.py::...::test_song_save_disabled_after_clearing_all_verses` | Clear all, assert disabled and `No verses: keep at least one`; tick one, assert enabled |
| US2-AC3 · FR-286-03 · SC-286-03 | Same Clear/All/drag gate rerun | `test` → same test's tick-one assertion; `test_song_entry_pickers.py` All/Clear pins | The gate follows the ticked set, not the pick event |
| US2-AC4 · FR-286-05 · SC-286-04 | Edit saved IDs; different song fresh set | `test` → `test_edit_repicking_same_song_keeps_the_selection` and `test_different_song_starts_at_verse_one` | Edit opens with 1/3/5; a different song starts at 1 |
| FR-286-04 · SC-286-01 | `renderVerses` values/`data-number`, `verseSummary`, the submitted `name="verses"` | `test` → the two re-pick pins assert numbers and ticks; `inspection` → the diff shows no template/payload change | IDs and numbers unchanged; the summary still prints numbers |
| FR-286-06 | Diff file list: `static/web/entries.js`, two E2E modules, this spec pack, `docs/spec/reading.md` | `inspection` — no endpoint, model, template, CSS or migration in the diff | No backend change |
| SC-286-05 (missing IDs) | `loadVerses` filter | `inspection` — see US1-AC3 | The filter is deterministic; the empty half is pinned |

**Verification split**: 9 `test` · 3 `inspection` · 0 `manual` (counting the table rows;
the three inspection rows are the missing-ID filter, the no-backend diff and the missing-ID
success criterion).

## Plan exit checks

- Requirement coverage: FR-286-01–06 and SC-286-01–05 each have a row and a component.
- Entity coverage: no persistent entity; the ephemeral kept-ID array is in `data-model.md`.
- Interface coverage: `contracts/none.md`; no existing interface changes.
- Decision provenance: `research.md` records the decision, alternatives and provenance.
- Constitution conformance: no constitution exists; the Complexity Tracking table is empty.
- Zero unknowns: `research.md` reports 0.
- Verification declared: 9 test · 3 inspection · 0 manual, with the commands in `quickstart.md`.
- `quickstart.md` runnability: the commands are runnable on the worktree; the two base-level
  reds are recorded, not hidden.