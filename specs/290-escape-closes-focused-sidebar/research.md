# Research: Escape closes the focused sidebar

**Spec**: `specs/290-escape-closes-focused-sidebar/spec.md`
**Unknowns remaining**: 0

## D001 — One document-level handler, target read from `document.activeElement`; the filter delegates its empty case

- **Decision**: Replace the current unconditional `closeAllPanels(); closeRail(); panelOwner().focus();`
  in the document `keydown` handler with a focus-derived branch. Above 1272px: if `activeElement`
  is inside `#chapters`, `closeChapters(false)` + `panelOwner().focus()`; if inside `#panel`,
  `closePanel()` + `panelOwner().focus()`; otherwise return. Below 1272px: keep the existing
  whole-stack calls. The two filter `keydown` handlers keep their text branch (clear + stop
  propagation); their empty branch stops propagating instead of calling `closeAllPanels()`, so the
  document handler closes the list that holds the filter.
- **Rationale**: The document handler is the only place that sees Escape before any list's own
  handler, and the filter is inside the list it belongs to, so "the list that holds focus" and
  "the list the filter is in" are the same thing. One decision point, no duplicated close logic,
  and the filter keeps its existing "clear first, then close" order. A focus-tracking variable was
  rejected because every re-render, focus restore and section swap would have to maintain it;
  `document.activeElement` is already the authority the spec 276 keyboard navigation uses.
- **Alternatives considered**: per-element `keydown` handlers on `#panel`/`#chapters` — duplicates
  the close logic and still needs the filter exceptions; a `focusin` tracker — drifts after
  re-renders and fails exactly when the DOM swaps; closing on `focusout` — fires on every focus
  move, not only Escape.
- **Provenance**: owner decision 2026-12-14 (both clarifications); code read of `static/web/reading.js`
  (document handler at the Escape block, the two filter handlers).

## D002 — Width boundary at 1272px, reusing the shell's existing `mqOverlay`

- **Decision**: The new focus-based rule applies above 1272px; below it, the existing whole-stack
  branch runs. Use the same `(max-width: 1272px)` query the shell already keeps as `mqOverlay`
  (`reading.js`), not a second hard-coded breakpoint.
- **Rationale**: R14's whole-stack rule is scoped below 1272px, and the phone drawer stack is one
  layer with no tab list inside it. One breakpoint means the two rules cannot drift.
- **Alternatives considered**: applying the new rule at every width — would leave a contents drawer
  open behind a closed panel on a phone; hard-coding 1272 again — a second number that can drift
  from the CSS and `mqOverlay`.
- **Provenance**: spec 138 / `docs/spec/reading.md` R14; code (`mqOverlay` in `reading.js`).

## D003 — Four new E2E cases, the existing 1024px case kept, preview inspection

- **Decision**: Add four cases to `tests/e2e/test_drawer_shell.py`: contents focused, first list
  focused, stage focused, and the filter clear/empty pair. Keep the existing 1024px
  `test_escape_closes_the_stack` as the below-breakpoint guard. Inspect the static specimen for
  the rail/body states and the tooltip edge case.
- **Rationale**: The behaviour is observable in the shell's own state attributes and
  `document.activeElement`, which is what the existing drawer tests already assert. The file has
  the page fixture, the service/songbook data and the state/box helpers; a new file would duplicate
  that setup. The repo's TDD scope makes user-visible acceptance Playwright E2E. The preview
  covers the same states without a server.
- **Alternatives considered**: unit tests on the DOM — the repo has no JS unit harness for this
  module; manual-only — the repo requires E2E for user-visible acceptance, and the four cases are
  cheap with the existing fixture.
- **Provenance**: repo convention (`docs/PROCESS.md` TDD scope: user-visible acceptance is
  Playwright E2E); spec 290 FR/SC rows.

## Open

(empty — Phase 0 exits at zero unknowns)