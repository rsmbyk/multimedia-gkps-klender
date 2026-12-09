# Convergence: Rail tooltip delay

**Spec**: `specs/268-rail-tooltip-delay/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-06

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| — | — | — | — |

**Outcome**: Converged — no findings; no convergence tasks appended.

## Checks by declared method

| Requirement | Method | Evidence |
| --- | --- | --- |
| FR-001, SC-001, US1/AC1, US1/AC2 | `test` | `test_rail_tooltip_opens_at_150ms_and_not_at_75ms` red at ~623 ms, green after the constant edit; closed at 75 ms, open between 120 and 400 ms. |
| FR-002, SC-002, US2/AC1 | `test` | `test_mini_book_tip_opens_at_150ms` red at ~623 ms, green after the same edit; `#ftip.show` observed open. |
| SC-003 | `test` | `test_sim_codes_titles_labels_and_fallback_follow_selected_edition` passes unchanged with its 650 ms wait. |
| FR-003, FR-005 | `inspection` — checked by inspection | `git diff static/web/reading.js` is the single `HOVER_DELAY` line; `components.css` is untouched; `hideTip`/`hideTileTip` and Escape handling are unchanged. |
| FR-004, edge cases | `inspection` — checked by inspection | `pointerType === 'touch'` guard, `:focus-visible` branch and reduced-motion CSS are unchanged. |
| US2/AC2 | `inspection` — checked by inspection | `showTileTip` still starts with `if (root.dataset.nav !== 'mini') return;`. |
| No server surface | `inspection` — checked by inspection | `git diff --name-only` lists only `backlog/board.md`, `static/web/reading.js` and `tests/e2e/test_reading.py`; the card and pack are untracked additions. |

## Accepted gaps

None.

## Cap reached

Not reached; converged on pass 1.
