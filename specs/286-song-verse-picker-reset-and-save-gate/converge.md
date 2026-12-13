# Converge: the verse keep and the Save gate

**Date**: 2026-12-13
**Base**: `75987246` (develop)
**Diff**: `static/web/entries.js` (keep on a same-song re-pick, drop missing IDs, re-dispatch
`change` after every programmatic render), the two E2E modules, the spec pack, the
`docs/spec/reading.md` fold, the card and board row.
**Passes**: Pass 1.
**Outcome**: Converged pass 1 — zero gaps, zero accepted gaps; Fold may run.

## Traceability check

| Row | Method | Evidence | Result |
| --- | --- | --- | --- |
| US1-AC1 · FR-286-01 · SC-286-01 | test | `test_repicking_same_song_keeps_the_selection` — 1, 2, 4 ticked, summary `Bait 1–2, 4`, Save enabled | pass |
| US1-AC2 · FR-286-05 · SC-286-04 | test | `test_edit_repicking_same_song_keeps_the_selection` — stored 1, 3, 5, summary `Bait 1, 3, 5`, Save enabled | pass |
| US1-AC3 · FR-286-01 · SC-286-05 | test | `test_song_save_disabled_after_clearing_all_verses` — clear all, re-pick the same song, still 0 ticks and Save disabled | pass |
| US1-AC3 missing IDs | inspection | `loadVerses` filters the kept IDs to the returned list; the empty half is pinned above; the filter is deterministic and needs no own test | pass |
| US1-AC4 · FR-286-02 · SC-286-04 | test | `test_different_song_starts_at_verse_one` — a different song starts at 1 only | pass |
| US2-AC1 · FR-286-03 · SC-286-02 | test | `test_song_save_enabled_after_auto_verse_one` — Save enabled immediately after the pick | pass |
| US2-AC2 · FR-286-03 · SC-286-03 | test | `test_song_save_disabled_after_clearing_all_verses` — clear all disables, tick one enables | pass |
| US2-AC3 · FR-286-03 · SC-286-03 | test | the same pin's Clear + re-pick block — empty kept set stays empty, Save disabled | pass |
| US2-AC4 · FR-286-05 · SC-286-04 | test | the Edit 1, 3, 5 and different-song pins above | pass |
| FR-286-04 · SC-286-01 | test + inspection | the numeric/summary pins; the diff shows no template, model or payload change | pass |
| FR-286-06 | inspection | the diff touches `entries.js` and the tests only; no endpoint, model or template | pass |
| SC-286-05 | inspection + test | the filter (inspection) and the empty half of `test_song_save_disabled_after_clearing_all_verses` (test) | pass |

## Verification runs

- `node --check static/web/entries.js` and `python -m py_compile` on both E2E modules: OK.
- `tests.e2e.test_song_entry_pickers` + `tests.e2e.test_required_save_gate`: **21/21 OK** (96.6 s
  after correcting the hidden/muted pin to spec 235's visible summary row; the earlier run had
  asserted spec 210's superseded whole-section hide).
- All three modules: **49/51**, 198.2 s. The two failures are
  `test_every_fill_in_and_choice_control_wears_the_owed_face` and
  `test_the_row_controls_belong_to_their_own_families` in `test_tatib_entry_controls`, both the
  owed-ink color (`rgb(156, 154, 145)` vs `rgb(100, 99, 87)`), reproduced on the pristine
  `75987246` worktree `/tmp/gkps286base` (2/2). They are pre-existing and outside this slice.
- The preview probe: **7/7 states PASS** (fresh, keep, edit, different, empty, no-verse, no-song),
  including the Save disabled on the empty/no-verse/no-song states.

## Gaps

- None.

## Accepted gaps

- None. The two base Tatib reds are not this slice's gaps; they are pre-existing and recorded.

## Decisions

- None new. The empty kept set stays empty; missing IDs are dropped; a different song starts at
  verse 1 — all already settled at Clarify.

## Escalated

- None.

## Next

Fold: `docs/spec/reading.md` R30 gains the re-pick/empty/different-song/Save-gate paragraph and
five scenarios; the header's slice list gains `286-song-verse-picker-reset-and-save-gate`.