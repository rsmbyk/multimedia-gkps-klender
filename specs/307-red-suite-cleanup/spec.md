# Feature Specification: Fix the red test suite

**Slice**: `specs/307-red-suite-cleanup`
**Branch**: `fix/307-red-suite-cleanup`
**Created**: 2026-12-18
**Status**: Draft (owner instruction of 2026-12-18 is the change request and approval for this
cleanup slice: "can you fix all red/failing tests, including e2e?")
**Input**: "can you fix all red/failing tests, including e2e?"

Baseline on `develop` (`32f82b8b`, this machine): unit lane 934 tests OK on Postgres; on local
SQLite one error (`SongSearchSoftDeleteTests`, Postgres FTS on SQLite). E2E lane: 195 unique
failing tests in 56 of 124 modules (per-module sweep; a single parallel run aborts on an
unpicklable traceback — see `research.md` D001). Spec 306 deferred this cleanup as its item 5.

## User Scenarios & Testing

### US1 — The unit lane is green in both supported shapes (P1)

**Why this priority**: the fast lane is the gate every slice runs; a lane that is red in the
local SQLite shape trains everyone to ignore it.
**Independent Test**: `manage.py test --exclude-tag=e2e` passes with `DATABASE_URL` pointing at
Postgres and with `DJANGO_DEVELOPMENT_MODE=True` (local SQLite).

**Acceptance scenarios**

1. **Given** local SQLite **When** `GET /api/search/songs?q=alpha bravo charlie` runs **Then**
   it answers 200 with the active verse only (deleted song/book/verse filtered), same payload.
2. **Given** Postgres **When** the same request runs **Then** phrase full-text ranking is
   unchanged.

### US2 — Drawer-backdrop interception family (P1)

**Why this priority**: 22+ tests across `test_entry_pickers`, `test_entry_preview`,
`test_immediate_editor_open`, `test_mobile_pickers` die before reaching their assertion
(ITEM-174): at ≤1272px the panel is a drawer over a dimming backdrop, and the helpers hover
the stage without dismissing it.
**Independent Test**: those modules pass with product drawer behaviour unchanged (spec 138;
`test_drawer_shell` still green).

**Acceptance scenarios**

1. **Given** a service page at 1200px with the panel drawer open **When** a helper dismisses
   the drawer via the backdrop **Then** stage items are hoverable/clickable again.
2. **Given** the drawer actually open **Then** it still dims and blocks the page (unchanged
   product behaviour, guarded by `test_drawer_shell`).

### US3 — Strict-mode editor-dialog family (P1)

**Why this priority**: ~35 failures share one shape — unscoped `.editor__save`/`.editor__cancel`
locators resolving to several always-present hidden dialogs.
**Independent Test**: `test_sidebar_save_freshness`, `test_editor`, `test_entries`,
`test_immediate_editor_open`, `test_edit_request_feedback` pass with locators scoped to the
open dialog.

**Acceptance scenarios**

1. **Given** several editor dialogs in the DOM, one open **When** a test clicks Save/Cancel
   **Then** it clicks the open dialog's control only.

### US4 — Stale expectations after deliberate spec changes (P1)

**Why this priority**: the largest family — geometry, colours, counts and copy that moved when
specs 266/272/277/281/287/296/301/303 and the Find shortcuts landed, while slices verified only
their focused modules.
**Independent Test**: each affected module passes with expectations that match the numbers in
`docs/spec/` (the capability fold of the changing spec), measured on the running page.

**Acceptance scenarios**

1. **Given** spec 296's stage-below-toolbar layout (R88) **Then** `test_deleted_stage`,
   `test_home_search_center`, `test_mobile_toolbar` assert the 58px-offset geometry.
2. **Given** the button-family/token changes (specs 266/287) **Then** colour expectations use
   the current tokens, and `test_tatib_preview_parity` compares against a preview refreshed to
   the same tokens.
3. **Given** a failure whose measurement contradicts its capability spec **Then** the product
   is fixed, not the test (FR-005).

### US5 — Remaining module families (P2)

**Why this priority**: projector, media library, reading, templates and the long tail —
attributed one module at a time during Implement (stale vs product vs harness), each ending
green or with the attribution recorded on its board card.
**Independent Test**: the per-module sweep is green for every module red at baseline.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The song-search endpoint SHALL answer on SQLite (dev mode) with the same filtering and payload, and SHALL keep Postgres phrase ranking on Postgres. | `new: search` (dev-mode behaviour only; production unchanged) |
| FR-002 | Picker/preview test helpers SHALL dismiss an open drawer (backdrop click) before stage interaction at overlay widths; product drawer behaviour SHALL NOT change. | `testing` (internal) |
| FR-003 | Editor-dialog locators in E2E tests SHALL be scoped to the open dialog (`dialog[open]`), never to every `.editor__*` control in the DOM. | `testing` (internal) |
| FR-004 | Every moved expectation SHALL cite the spec/fold that deliberately changed the behaviour and SHALL be measured on the running page, not guessed. | `testing` (internal) |
| FR-005 | Where a measurement contradicts the capability spec, the product SHALL be fixed to the spec; the test SHALL NOT be loosened to match an undocumented behaviour. | per-case capability |
| FR-006 | No test SHALL be deleted, skipped or quarantined without a recorded reason and owner (TDD-07/09); known-red board cards absorbed here SHALL be closed or re-scoped with evidence. | `testing` (internal) |
| FR-007 | The full E2E inventory SHALL be re-verified by per-module sweep (parallel inside each module, serial fallback) because one parallel run aborts on an unpicklable traceback. | `testing` (internal) |

### Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Unit lane green on Postgres and on SQLite. | both commands in `quickstart.md` report OK (934 tests) |
| SC-002 | All 56 baseline-red E2E modules pass. | per-module sweep summary: every module exit 0 |
| SC-003 | No silent weakening. | diff review: every changed assertion cites its spec/fold in `research.md` notes per family |
| SC-004 | No product-visible change beyond restoring spec'd behaviour (and FR-001's dev-mode answer). | diff inspection; `bump: none` |

## UI/UX

n/a — no visible surface changes by design; where a product fix restores spec'd behaviour, the
spec's own preview/numbers are the reference (recorded per family in `research.md`).

## Assumptions

- The owner's 2026-12-18 instruction is the gate approval for this cleanup slice (as spec 306
  treated its input); `bump: none` (test-only plus behaviour-restoring fixes, VER-05).
- Verification shape on this machine: `.venv` (Python 3.12, Django 5.2, Playwright Chromium),
  `tblib` installed from `requirements-dev.txt`; unit lane on compose Postgres (port 59075) and
  on local SQLite. CI remains the arbiter for the pinned lane.
- Fonts: display faces are bundled (spec 119); UI text uses the system stack, so a geometry
  expectation that only differs by platform font metrics is attributed as such and rewritten to
  assert the behaviour (wrap/centre/clearance) rather than a platform-specific pixel — recorded
  per case.
