# Convergence: next-screen congregation cue (spec 288)

**Spec**: `specs/288-next-screen-cue/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-13

**Checked**: every row of `plan.md`'s traceability table against the working
tree — `static/web/projector.js` (`renderCue()`, `beginGotoLoad()` /
`endGotoLoad()`), `multimedia/web/templates/reading/projector_controls.html`,
`static/styles/design/projector.css`, `tests/e2e/test_projector_cue.py`, the
static mock probe (`preview/probe.py`) and the real-page probe at 1440×700 —
by the method each row declared.

**Evidence**

- `test` rows (US1 AC1–AC3, FR-001/FR-002/FR-005, SC-001–SC-004):
  `test_mark_shows_before_congregational_screen_and_hides` passes on a fresh
  throwaway database: the mark shows on the screen before a `J:` screen,
  hides on the congregational screen itself, hides before song / passage /
  blank-rest next screens, and shows when the immediate next screen starts a
  new text entry with a congregational line.
- `test` row (FR-006 reservation half, SC-006): `test_mark_layout_at_375`
  passes — mark 34×24 bright `rgb(232,228,220)`, 8px left of `#keys`, the
  cue's computed right constraint is 145.5px at 375 (`66 + 10vw + 42`), the
  next-entry button's painted right edge is clipped by the cue ellipsis left
  of the mark (no overlap), and the cue does not overflow.
- `inspection + manual` rows (US2 AC1, FR-003, SC-005): the mock probe is
  8/8 at 1440/900/600/375 (34×24, bright, 8px gap, plain state
  `display: none`, no overflow); the real-page probe at 1440×700 measures
  mark x1332–1366, `#keys` x1374–1408, gap 8px, mark colour
  `rgb(232,228,220)` against `#keys` muted `rgb(81,77,71)`.
- `inspection` rows (US2 AC3, FR-004): the span is a sibling of `#keys`,
  outside `#corner-cue` and outside the button, carries `role="img"` and
  `aria-label="Next screen has a line for the congregation"`, has no
  click/hover/focus handler, and `[hidden]` forces `display: none`; the
  `controls-idle` rule fades it with the rest of the controls.
- FR-006 Go To half (SC-006): implemented — `beginGotoLoad()` adds
  `body.goto-busy` (mark `display: none`, ring remains), `endGotoLoad()`
  removes it and re-runs `renderCue()` — but **not live-verified**: the
  e2e driving a delayed detour fetch hangs the Playwright driver in this
  environment (route delay + driver EPIPE at the run cap), so
  `test_mark_hides_while_goto_loads` is skipped with that reason recorded
  in the test.

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| G1 | verification (accepted) | FR-006 / SC-006 Go To half | Live detour e2e skipped: the delayed `/goto/chapter/` fetch hangs the Playwright driver in this environment before any assertion. The hide/re-evaluate behaviour is implemented in `projector.js` + CSS and inspected; the 1440/375 halves of SC-006 pass live. |

**Verdict**: converged with one accepted verification gap (G1). No code
gap: every FR/SC behaviour is implemented; only the live Go To detour
observation is missing. T002 (base lane record) and T014 (glossary term)
were evaluated and left unticked: the targeted lane ran on the slice tree
with the repo's known-reds on the board, and no new canonical glossary
term is introduced — the mark is described in spec 288's own vocabulary.
