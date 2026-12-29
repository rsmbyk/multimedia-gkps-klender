# Research: the projector page and the reading page select only the texts the owner named

**Spec**: `specs/318-projector-selection/spec.md`
**Unknowns remaining**: 0

## D001 — the reading rules are one marked block at the end of `components.css`

- **Decision**: append one section to `static/styles/design/components.css`
  carrying the accepted preview's `<style id="proposed318">` selectors verbatim
  (each declaration in the `-webkit-user-select` + `user-select` pair):
  the shell group (`.rail, .panel, .chapters, .search-sheet` set to `none`,
  their `input, textarea` re-allowed to `text`), `.read__head` with
  `.read__eyebrow, .read__title` re-allowed, `.entry__start, .entry__add,
  .slot__add-row, .entry__acts, .sheet__actions`, and
  `.preview__gap, .preview__screen-mode, .preview__mode-readonly`. No other
  declaration changes.
- **Rationale**: the gate-1 accepted preview is that exact block, so the
  design follows what was approved selector for selector (`SDD-13`). One
  block is one reviewable diff line and cannot silently reach a region the
  map did not name. The existing spec-138 rule at `components.css:4003`
  (`.rail, .topbar, .drawer-backdrop`, spec 138) also sets
  `-webkit-touch-callout: none` and `-webkit-tap-highlight-color:
  transparent`; adding `.panel`, `.chapters`, `.search-sheet` there would
  change touch behaviour the owner never asked for, so the new rule is
  separate and carries only the selection declarations.
- **Alternatives considered**: (a) extend the spec-138 rule — rejected for
  the touch-callout and tap-highlight side effects above. (b) scatter each
  declaration beside its component's rules (`.read__head` near line 1593,
  `.entry__acts` near line 2607, `.preview__gap` near line 2991,
  `.search-sheet` near line 6247) — rejected: a cross-cutting owner map
  reviews as one block, and scattering invites drift between the preview
  and the shipped selectors. (c) drop the duplicate `.rail` selector from
  the block — rejected: keeping the accepted block verbatim is simpler, and
  re-declaring `user-select: none` on `.rail` changes nothing.
- **Provenance**: research; selectors fixed by the owner-accepted preview
  (gate 1, 2026-12-29).

## D002 — the projector rules go into `projector.css` on `body.projector`

- **Decision**: in `static/styles/design/projector.css`, immediately after
  the existing `body.projector { … }` block (line 25–46), add the two
  preview rules:
  `body.projector { -webkit-user-select: none; user-select: none; }` and
  `body.projector input, body.projector textarea { -webkit-user-select:
  text; user-select: text; }`. No change to `projector.html`,
  `projector_controls.html` or `projector.js`.
- **Rationale**: the projector page is standalone — it links `fonts.css`,
  `tokens.css` and `projector.css` only (`projector.html:17–19`), and its
  body already carries the class `projector` (`projector.html:21`). A scan
  of `projector.css` finds no `user-select` rule today, so the root rule
  has nothing to override; the two fields are `input[type="search"]`
  (`#entry-list-search`, `#projectorFindInput`), which the second rule
  restores. `user-select` is not an inherited property, but `auto`
  resolves through the parent, so the `text` rule on the fields is enough
  for them and everything else resolves to `none` from the body.
- **Alternatives considered**: (a) `body { … }` instead of `body.projector` —
  no benefit; `projector.css` is not loaded elsewhere, and the preview's
  selector is `body.projector`. (b) adding the rule to `components.css` —
  never loaded on the projector page. (c) a copy/Ctrl+A handler — rejected
  by the spec (CSS only, no copy handler).
- **Provenance**: research.

## D003 — boundary selectors deliberately not in the block

- **Decision**: the block carries exactly the approved selectors; these
  nearby elements stay as they are today:
  - `.entry__empty-actions` (the empty-service add tiles) stays selectable —
    FR-011 names the start bar, the seam add rows, the "+ Add option" slot
    rows and the action sheet, not the empty-service tiles, and the
    accepted preview never showed that state.
  - `.entry__plus` (the phone-only dashed "+" row, `tatib.html:71/143`,
    `components.css:4550–4568`) has no text label — only an `<svg>` and an
    `aria-label` — so `none` would have nothing to act on; it is not in the
    block.
  - `.sheet__title` (the action sheet's entry title) stays selectable:
    FR-011 names the action labels, not the sheet's title.
  - `.search-aside` (the desktop filter panel) stays selectable (FR-009);
    it is deliberately absent from the block.
- **Rationale**: the spec is frozen at Accept; adding a `none` to an
  element the accepted text does not name would be an undeclared behaviour
  change (`SDD-23`, CRITICAL at Fold). Each boundary can be widened later
  by one selector if the owner asks — a new card, not a silent edit here.
- **Alternatives considered**: proactively including `.entry__empty-actions` —
  rejected: it would make text unselectable that the spec never names, and
  it is unmeasured in the preview.
- **Provenance**: research; the owner's map and the gate-1-accepted spec
  define the boundary.

## D004 — verification is two new Playwright E2E modules

- **Decision**: two new modules in the repo's E2E suite:
  `tests/e2e/test_projector_selection.py` (`ProjectorSelectionE2ETests`)
  and `tests/e2e/test_reading_selection.py` (`ReadingSelectionE2ETests`),
  each `@tag('e2e')`, `StaticLiveServerTestCase`,
  `@override_settings(STATICFILES_STORAGE=…)`, importing
  `sync_playwright` from `tests.e2e.browser` and launching the shared
  Chromium with `chromium.launch()` (no hard-coded browser path), the way
  `test_unified_text_screen_mode.py` and `test_mobile_tatib_stage.py` do.
  They measure `getComputedStyle(el).userSelect` on the named selectors and
  the real selection after real gestures (`page.mouse` drag/double-click,
  `page.keyboard.press('Control+A')`, `Control+C` with the context granted
  `clipboard-read`/`clipboard-write` permissions, `tap()` on the phone
  viewport). Control rows (fields, stage text) assert the selection is
  unchanged; the reading module's read-only modal case uses the
  `@override_settings(SIDEBAR_EDITORS_REQUIRE_LOGIN=True)` method decorator
  from `test_unified_text_screen_mode.py`.
- **Rationale**: the repo's TDD scope declares user-visible acceptance as
  Playwright (Python) E2E, and `tests/test_ci_test_selection.py` requires
  every E2E test class to carry the `e2e` tag. The behaviour is a computed
  CSS property resolved by the browser engine, so a CSS-text assertion
  would test the spelling of the rule, not the behaviour; the preview
  probes already showed the Chromium behaviour, and these modules keep it
  from regressing. The shared browser (`tests/e2e/browser.py`) avoids one
  Chromium launch per test.
- **Alternatives considered**: (a) a static CSS contract test — rejected,
  asserts text rather than rendered `user-select`/selection. (b) one module
  for both pages — rejected: different routes, fixtures and apps, and the
  suite is organised per page/feature. (c) relying on the preview probes
  only — rejected: they live outside the repo and guard nothing.
- **Provenance**: research.

## D005 — states the E2E does not drive, and the manual rows

- **Decision**: the Go To loading lock and the media screens stay
  `inspection` (the rule sits on `body.projector`, so every child state
  inherits it; the existing `test_projector.py` /
  `test_projector_media_loading.py` suites stay green as the behaviour
  guard), and the real context-menu **Select all / Copy** path is a
  `manual` row on each page. Everything else is `test`.
- **Rationale**: the loading lock needs a held network response and a
  media screen needs a stored media identity on disk; both add fixture
  weight for a rule that applies at the page root by construction. The
  context menu cannot be opened through the automation API; its Select
  all runs the same selection path as `Ctrl+A`.
- **Alternatives considered**: driving the held-fetch state with a route
  interceptor (as `test_projector.py` does for Go To) — possible, but the
  root rule makes it a duplicate assertion; kept as inspection.
- **Provenance**: research.

## D006 — the E2E asserts names, not the preview's character counts

- **Decision**: the new tests assert what is selected and what is not —
  length 0 for the unselectable surfaces, the stage words present and the
  named chrome words absent from `Ctrl+A`, the field value selected and
  copied — rather than the preview's exact lengths (506/198/207/427 etc.).
  The preview's counts remain the recorded before/after evidence in the
  spec's `## UI/UX` tables.
- **Rationale**: the preview pages carry a fixed sample text; the live
  routes paint fixtures the tests create, so exact character counts differ.
  The invariant is the word set and the zero, both of which the tests
  assert directly.
- **Alternatives considered**: reproducing the preview's sample copy in
  fixtures to match the counts — rejected: brittle and beside the point;
  the counts are design evidence, not a contract on server data.
- **Provenance**: research.

## Open

(empty — Phase 0 finished, zero unknowns)
