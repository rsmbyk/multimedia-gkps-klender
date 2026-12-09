# Research: Rail tooltip delay

**Spec**: `specs/268-rail-tooltip-delay/spec.md` (Accepted at gate 1, 2026-12-06)
**Unknowns remaining**: 0

## D001 — Change one shared constant, not a rail-only copy

- **Decision**: `HOVER_DELAY` in `static/web/reading.js` moves from 600 to 150; both `bindTip` and
  `bindFloatTip` keep reading it.
- **Rationale**: the code already shares the constant at `reading.js:14`, with the rail timer at
  line 360 and the floating book-tip timer at line 418. Splitting it would create two numbers for one
  behaviour and leave the mini tip at the old value.
- **Alternatives considered**: a separate `RAIL_HOVER_DELAY` while the mini tip stays at 600 —
  rejected by the owner's gate-1 answer to the scope question.
- **Provenance**: `owner decision; research inconclusive` (scope preference), code trace of both
  binders.

## D002 — 150 ms is the value, with the dismissal paths untouched

- **Decision**: the hover delay is 150 ms. Keyboard focus stays immediate, touch stays without a
  hover tip, and pointerleave/blur/Escape keep their current behaviour.
- **Rationale**: the owner revised 250 ms to 150 ms at gate 1. Research found no source that names a
  correct universal delay; 150 ms is short enough to feel immediate and long enough to survive a
  pointer crossing a rail without raising every label. The existing guards already prevent stuck
  tips and do not need to move.
- **Alternatives considered**: 250 ms (the first proposal) — superseded by the owner's revision;
  instant-on-hover — rejected because sweeping across the rail would raise every label; a per-user
  setting — out of scope and adds a surface the request did not ask for.
- **Provenance**: `owner decision; research inconclusive` (value and scope); code trace of the focus,
  touch and dismissal branches.

## D003 — No style, template or configuration change

- **Decision**: the CSS tooltip block, the rail markup and the server context stay byte-identical;
  only the numeric constant changes.
- **Rationale**: `components.css:216-258` owns position, size, colour and the 130 ms fade; the delay
  is explicitly script-driven (its comment says so). The preview's before/after switch changes only
  the script's delay and leaves the paint the same.
- **Alternatives considered**: shortening the 130 ms fade as well — rejected because the accepted
  spec freezes it as unchanged; a CSS custom property for the delay — rejected because the script
  still has to read it, adding one write site for no gain.
- **Provenance**: research (stylesheet comment and preview comparison).

## D004 — New timing assertion beside the existing tooltip scenario

- **Decision**: add `test_rail_tooltip_opens_at_150ms_and_not_at_75ms` and
  `test_mini_book_tip_opens_at_150ms` to `tests/e2e/test_reading.py`; leave its existing 650 ms
  assertion untouched.
- **Rationale**: the repo declares user-visible acceptance as Playwright E2E through
  `LiveServerTestCase`. The existing scenario at `test_reading.py:1236-1241` waits 650 ms and still
  passes with a shorter delay, so it is the regression baseline, not a test to rewrite. Two timed
  reads (75 ms and 150 ms) prove both the delay and the open state without mocking the clock.
- **Alternatives considered**: a JS unit test on the constant — rejected because it cannot prove a
  tooltip opens in a browser; editing the 650 ms wait down — rejected by TDD-07 and by SC-003.
- **Provenance**: research (repo test conventions, existing scenario read at Plan).

## D005 — Fold as a new `reading/R76`, not a rewrite of R29

- **Decision**: the capability delta is an added requirement `reading/R76` for tooltip timing;
  `reading/R29` (rail marks and their names) stays as it is.
- **Rationale**: `docs/spec/reading.md` ends at R75 and has no requirement about when a tooltip
  appears. R29 governs which mark and name each rail destination draws, a different behaviour. A new
  number preserves what R29 shipped.
- **Alternatives considered**: modifying R29 in place — rejected because it would erase the record
  of the naming requirement and mix mark identity with timing.
- **Provenance**: research (capability tree read at Specify; highest R checked at Plan).

## D006 — Static preview is sufficient for this slice

- **Decision**: keep the static preview built from the real stylesheet, rail markup, book-tile markup
  and tooltip logic; no Django route is added for preview.
- **Rationale**: SDD-06 allows static pages assembled from the project's own materials. The slice
  changes a timer over existing DOM and CSS; it fetches nothing and changes no server-rendered
  context, so a static page can reach every accepted state, including the before/after comparison.
- **Alternatives considered**: a live Django route — rejected as a duplicate server for a change a
  static page can show; a screenshot — forbidden as a preview.
- **Provenance**: research (the accepted preview and SDD-06).

## D007 — Patch bump, stamped at delivery

- **Decision**: `bump: patch`; `VERSION` is `1.38.0` at Plan and the delivery target is `1.38.1`,
  re-checked against `origin/develop` before the stamp.
- **Rationale**: the change is a user-visible fix to existing behaviour, which SemVer maps to a patch.
  The version grammar applies it in the pre-merge commit, not at Plan.
- **Alternatives considered**: `bump: none` — rejected because the hover timing is observable by a
  reader; `minor` — rejected because no capability is added.
- **Provenance**: research (`VERSION` read at Plan; VER-10 and C-SDD-VER).

## D008 — Delivery chronology stays with the repo's flow

- **Decision**: no commit before Fold; the first commit carries the spec pack, code, card and
  capability delta together; merge follows the closing report; no push without a separate word.
- **Rationale**: C-SDD-GIT and GIT-06/07 bind this repo. The card stays in Backlog until the owner
  moves it — an agent cannot promote to `Speccing` or `Ready` (BRD-04).
- **Alternatives considered**: committing the spec now — rejected by the no-commit-before-Fold rule;
  moving the card to `Ready` at gate 1 — rejected because only the owner promotes it.
- **Provenance**: research (`docs/PROCESS.md`, C-SDD-GIT, C-SDD-BOARD).

## Open

None. Both Clarify answers were closed before gate 1 and the revision at gate 1 was applied at
Specify, so no question is deferred.
