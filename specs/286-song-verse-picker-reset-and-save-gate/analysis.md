# Analyze: a same-song re-pick keeps the verses, and Save follows the ticked set

**Date**: 2026-12-13
**Artifacts read**: `spec.md` (`143bf5194b840924477c9f45479860613aa68c316f42241ba2bb7ca935d7f8d5`),
`plan.md` (`6710476a4dc1c8d23419c24cd64da244328a59f03df80d4f3ef01a77efbeedd1`),
`tasks.md` (`dfb55bcab9f8ed9237cf900c7b9e279e2e8a1b1c00d23402e30c8809f2a889e4`),
`checklists/requirements.md` (`d269cc4c17e18084fae03723a04297d6d4e0ed3529f80e88246ca7146ee1fcb8`),
`preview/README.md` (`eee057dc47e57354d136fa169e6046d3645440467688178e38a354b4387350df`)
**Metrics**: 6 FR · 5 SC · 8 acceptance scenarios · 4 edge cases · 12 traceability rows ·
14 checklist items · coverage 12/12 (100%) · 0 CRITICAL · 1 MEDIUM · 4 LOW

## Findings

| ID | Severity | Dimension | Finding | Disposition |
| --- | --- | --- | --- | --- |
| F1 | MEDIUM | Verification | The full `tests/e2e/test_song_entry_pickers` and `tests.e2e.test_required_save_gate` are green (21/21), but the full 51-test run of these three modules has two pre-existing failures in `tests.e2e.test_tatib_entry_controls` (`rgb(156, 154, 145)` vs `rgb(100, 99, 87)`). Both reproduce byte-identically on unmodified `75987246` in a separate worktree. | **Accepted, guarded** — the slice's pins are green (21/21 for the two pin modules, 49/51 for the three-module run). The base reds are recorded in `quickstart.md` and `converge.md`, not quarantined and not fixed here; they are outside this slice's scope. |
| F2 | LOW | Implementation | The first `renderVerses` compared the kept checkbox IDs (strings) with the API verse IDs (numbers) with `indexOf`, so every same-song re-pick dropped all kept verses even when the filter kept them. The new re-pick pin caught it; both sides now normalize to strings. | **Fixed before analysis** — the re-pick pins are green; the spec pins the observable result, not the JS types. No requirement change. |
| F3 | LOW | Provenance | The card ID `ITEM-307` was already used by the share-unregistered-media fix on `origin/develop`; the new card is renumbered `ITEM-308` and the board row/card follow. | **Corrected before gate 2** — no ID was invented; the next free ID was taken from `origin/develop`. |
| F4 | LOW | Scope | The preview is static: it presents the resulting states, not the verse fetch/keep logic, because a static page cannot show a fetch. The live path is pinned by the E2E tests. | **Accepted, recorded** — the preview README and the spec's preview note say so; the E2E pins are the live evidence. |
| F5 | LOW | Verification | `test_a_failed_save_keeps_the_tile_grid` clicked Save with every verse cleared, but the Save button is disabled by the gate, so the click timed out; the test enabled the button for the server-400 attempt and left the disabled state to the dedicated pin. | **Fixed** — the new module is 15/15; the full three-module run is 49/51 with only the two base Tatib reds. |

## Coverage

| Group | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-286-01–06 | ✅ 6/6 | ✅ | Every functional requirement has a named component and verification method |
| SC-286-01–05 | ✅ 5/5 | ✅ | The keep, empty-stays-empty, different-song and Save criteria are pinned or inspected |
| US1–US2 acceptance | ✅ 8/8 | ✅ | Four scenarios per story; each is a traceability row |
| Edge cases | ✅ 4/4 | ✅ | Fetch failure, missing IDs, different song, server re-render |
| Checklist | ✅ 14/14 | n/a | Reviewer-owned; generation only, none ticked |

**Coverage**: 100% · **CRITICAL**: 0 · **MEDIUM**: 1 · **LOW**: 4

## Applied mechanically

- Corrected the plan/tasks verification split to 9 `test` · 3 `inspection` · 0 `manual` after
  counting the traceability rows (the first draft said 16/2).
- Fixed `preview/probe_states.py`: the `noverses` and `nosong` expectations had the save-disabled
  and panel-hidden values swapped; the preview itself was correct. The probe now reports 7/7.
- Renumbered the card from `ITEM-307` to `ITEM-308` after the `origin/develop` check; the board
  row and card frontmatter follow.
- Fixed `test_a_failed_save_keeps_the_tile_grid`: it clicked Save while the gate disabled it; the
  test now enables the button for the server-400 attempt and leaves the disabled state to the
  dedicated pin.
- Corrected `test_hidden_and_muted_states`: it asserted spec 210's whole-section hide for a
  verse-less pick, but spec 235 supersedes that; the pin now expects the visible section, label
  and summary row with the quick/tiles hidden and Save disabled. The two pin modules are 21/21.

## Escalated

- None. F1 is reported with its base evidence and does not change intent; F2–F4 are corrected or
  recorded and F5 is fixed. No owner decision is needed before gate 2.

## History

- 2026-12-13 — first analysis; 12/12 covered, zero CRITICAL, one MEDIUM reported with its guard.
- 2026-12-13 — mechanical delta after Converge: the verification split corrected, the probe
  expectations fixed, the card renumbered. No requirement or finding changed.
- 2026-12-13 — final delta: the tile-grid test's disabled-Save click fixed; the two pin modules
  are 21/21 and the three-module run is 49/51 with the two base Tatib reds. No requirement or
  finding changed.
- 2026-12-13 — the hidden/muted pin corrected to spec 235's visible summary row (it had asserted
  spec 210's superseded whole-section hide); the two pin modules re-ran 21/21. No requirement or
  finding changed.