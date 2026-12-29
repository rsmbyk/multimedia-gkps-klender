# Research: Escape minimizes the Bible book sidebar

**Spec**: `specs/319-escape-minimizes-bible-sidebar/spec.md`
**Unknowns remaining**: 0

## D001 — The base handler closes the first list; the mini state is reached only from the chevron

- **Decision**: Read the document-level Escape handler in `static/web/reading.js`. The
  `sidebar === 'panel'` branch calls `closePanel()` unconditionally; the Alkitab `mini`
  state is set by `#panelCollapse` / `#panelExpand`, not by Escape. The two filter
  `keydown` handlers clear and stop propagation when the filter holds text, and let the
  empty case through to the document handler.
- **Rationale**: The document handler is the only place that sees Escape before any list's
  own handler, and it already knows which sidebar holds focus. The fix belongs in its
  `panel` branch: on Alkitab at `open`, minimize; otherwise close. No filter handler
  changes are needed for the empty case — it already delegates.
- **Alternatives considered**: per-list `keydown` handlers — duplicates the close logic and
  still needs the filter exceptions; a focus-tracking variable — drifts after re-renders and
  section swaps, and `document.activeElement` is already the authority the keyboard
  navigation uses; changing `closePanel()` globally — would make Kidung/Tata Ibadah minimize
  too, which they must not.
- **Provenance**: `static/web/reading.js` (document Escape block, filter handlers),
  `multimedia/web/templates/reading/base.html` (`#panelCollapse`/`#panelExpand`), spec 090 /
  `reading/R98` (the mini state), E2E `tests/e2e/test_bible_mini_tile_alignment.py`.

## D002 — The Alkitab three-state machine and the 1272px boundary

- **Decision**: The Alkitab first list has `open` → `mini` → `closed`; the collapse
  control maps `open` → `mini`; Escape maps `open` → `mini` and, from `mini`, `closed`.
  Kidung/Tata Ibadah have no `mini`; their Escape closes. The new rule applies above
  1272px; below it the existing whole-stack branch (`mqOverlay`) stays. The preview
  simulates the narrow branch with a `data-narrow` stand-in; the real page uses the
  existing media query.
- **Rationale**: R20 is an above-1272px rule; R14's whole-stack rule is scoped below it.
  One breakpoint (`mqOverlay`) keeps the two rules from drifting. The mini state is the
  existing spec 090 / R98 state, not a new width.
- **Alternatives considered**: applying the three-state rule at every width — the phone
  drawer has no mini control and would close the wrong level; a second hard-coded
  breakpoint — a second number that can drift from the CSS and `mqOverlay`.
- **Provenance**: spec 290 / `reading/R20`, spec 138 / `reading/R14`, `static/styles/design/components.css`
  (`#panelCollapse`/`#panelExpand`/mini rules), spec 090 / `reading/R98`, E2E
  `test_bible_mini_tile_alignment.py`.

## D003 — The E2E file and the preview probe

- **Decision**: Add three new cases to `tests/e2e/test_drawer_shell.py` (Alkitab open + row,
  Alkitab mini + row, empty filter) and one book-index edge case; update
  `test_search_icon_exclusive_to_closed_sidebars` so its first Escape expects `mini` and its
  second closes. The static preview (`preview/index.html` + `probe.py`) covers the same
  states without a server, and its 9 checks pass.
- **Rationale**: The behaviour is observable in the shell's state attributes and
  `document.activeElement`, which the existing drawer tests already assert. The file has the
  page fixture, the service/songbook data and the state/box helpers; a new file would
  duplicate that setup. The repo's TDD scope makes user-visible acceptance Playwright E2E.
  The preview is a static specimen of the same state machine.
- **Alternatives considered**: a new E2E file — duplicates the fixture and adds a second
  harness; unit tests on the DOM — the repo has no JS unit harness for this module;
  manual-only — the repo requires E2E for user-visible acceptance.
- **Provenance**: `tests/e2e/test_drawer_shell.py`, `tests/e2e/test_reading.py`,
  `docs/PROCESS.md` (TDD scope), spec 290 FR/SC rows, the preview probe.

## D004 — The process path, board and anchor

- **Decision**: Spec 319 / card `ITEM-350` on branch `fix/319-escape-minimizes-bible-sidebar`,
  anchor issue #1021 (`board:item`), gate 1 accepted by the owner. The card stays in
  `Backlog` until the owner promotes it; the agent does not move it. No commit before Fold;
  `bump: patch` is declared at Plan and applied in the pre-merge delivery commit; the board
  ships in the same PR; `Refs #1021`, never `Closes`.
- **Rationale**: BRD-04 gives card promotion to the owner; BRD-10 makes the anchor per card;
  C-SDD-GIT opens the branch at the change request and commits at Fold; C-SDD-VER applies
  the bump pre-merge; the repo's PR template requires the Refs section.
- **Provenance**: `docs/PROCESS.md`, `docs/adr/0005-github-issues-anchor.md`,
  `backlog/board.md`, `backlog/items/ITEM-350-escape-minimizes-bible-sidebar.md`,
  `.github/pull_request_template.md`.

## Open

(empty — Phase 0 exits at zero unknowns)