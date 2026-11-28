# Convergence: live display transitions

**Spec**: `specs/259-live-display-transitions/spec.md`
**Passes**: 2 of 3

## Pass 1 — 2026-11-28

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| Song content encoded verse ids but not lyric text | `missing` | FR-002, FR-009 | the payload now carries each selected verse's id, number and lyric |
| Reflow updated JS state but left the two data-island nodes stale | `partial` | FR-003, FR-004 | reflow now writes the fresh JSON back into both islands |
| The dock test opened state globally instead of through the picker | `partial` | FR-011 | the E2E clicks the service row before showing it |
| No assertion that a Go To detour survives a version change | `missing` | FR-014 | added the detour test with a stamped display session |
| The plan named `obs-overlay.js`; the dock surface is `obs-dock.js` | `contradicts` | Plan | corrected in the plan before delivery |

**Outcome**: 5 gaps fixed; no requirement changed.

## Pass 2 — 2026-11-28

**Outcome**: Converged — nothing remains.

## Verification evidence

- 17 new Playwright tests: OK.
- 444 app tests: 7 failures, all reproduced on unmodified develop — scripture fragment placeholder (ITEM-261), shortcuts sheet, legacy tatib list, image projection and three slot endpoints (ITEM-217).
- 130 existing projector/dock E2E tests: 6 failures and 8 errors. Thirteen of those fourteen were reproduced on unmodified develop. `test_the_toggle_swaps_instantly_under_reduced_motion` failed once in the long combined run but passes alone and in the full 16-test dock suite on this branch — flaky under load, not a regression.
- Preview probe: nine states, keyboard stepping and deep link all measured; 180 ms stage swap.

## Accepted gaps

| Gap | Type | Severity | Accepted on |
| --- | --- | --- | --- |
| Seven unit-lane failures identical on develop | `contradicts` | known red | 2026-11-28 — ITEM-217 and ITEM-261 |
| Thirteen projector/dock E2E failures identical on develop | `contradicts` | known red | 2026-11-28 — reproduced by targeted run on develop |
| One reduced-motion dock test flaky only in the long combined run | `partial` | low | 2026-11-28 — passes alone and in the dock-only suite |

## Cap reached

<!-- not reached -->
