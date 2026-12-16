# Feature Specification: Media Library row buttons hide again after the preview closes

**Slice**: `specs/304-media-row-preview-focus`
**Branch**: `fix/304-media-row-preview-focus`
**Created**: 2026-12-16
**Status**: Accepted (gate 1, 2026-12-16)
**Input**: Owner report — "when you close the preview modal in media library page, the action buttons of the row which was displayed in the preview modal becomes visible and wont hide until i click something else"

## User Scenarios & Testing

### US1 — A pointer-opened preview leaves no stuck buttons behind (P1)

**Why this priority**: This is the reported defect. The operator clicks a
file row, the Preview dialog opens, and closing it leaves that row's Share
and Remove buttons painted and clickable until an unrelated click blurs the
row — every preview leaves litter on the list behind it.
**Independent Test**: On the Media Library page, click a file row to open
its Preview, close the dialog with Escape, move the pointer off the row,
and measure the row's buttons: opacity 0 and no pointer response, with no
further click.

**Acceptance scenarios**

1. **Given** the Media Library list at rest **When** a row is clicked and
   its Preview closes and the pointer is moved off the row **Then** that
   row's cloud and remove buttons paint at opacity 0 with
   `pointer-events: none`, exactly as at rest before the preview.
2. **Given** the same closed preview **When** the pointer is still over the
   row **Then** the buttons remain visible by hover alone, and hide when
   the pointer leaves — hover behaviour is unchanged.
3. **Given** a row whose preview was closed **When** any other row is
   hovered or focused **Then** only that row's buttons show; the previewed
   row shows none.

### US2 — A keyboard-opened preview returns real focus to the row (P1)

**Why this priority**: R9's one-Tab-stop list model depends on the row
itself holding focus. A keyboard operator who opens a preview with Enter
and closes it with Escape must land back on the row — buttons visible,
focus ring available, Arrow keys walking rows — not on an invisible shim.
**Independent Test**: Tab to a file row, press Enter to open its Preview,
press Escape, and confirm the row is the focused element (Arrow Down moves
to the next row) with its buttons painted.

**Acceptance scenarios**

1. **Given** a focused file row **When** Enter opens the Preview and Escape
   closes it **Then** the row itself is focused, its buttons paint at
   opacity 1, and Arrow Down/Up move focus to the neighbouring rows.
2. **Given** the row focused after a keyboard-opened preview **When** Tab
   is pressed **Then** focus enters that row's action buttons as R9
   specifies, with the buttons visible throughout.

### Edge Cases

- **When** the preview is closed by its Close button, an overlay click, or
  Escape **Then** the same focus restoration applies — all three funnel
  through the dialog's `close` handling.
- **When** the row was rebuilt by a list poll while the preview was open
  **Then** no focus restoration targets a detached node; the existing
  contains-check keeps today's behaviour.
- **When** the device has no hover (touch) **Then** the buttons stay
  painted outright as R9 already requires; this slice changes nothing
  there.
- **When** a Tata Ibadah entry, the Generate chooser, or an entry editor
  preview closes **Then** its existing focus restoration is unchanged —
  only a Media Library row's hidden opener is retargeted.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | When a Preview opened by pointer from a Media Library row closes, the row's action buttons SHALL return to their resting state (opacity 0, no pointer response) once the pointer is off the row, without any intervening click or blur action by the operator. DOM focus may remain on the row, held quietly (the `focus-restore-quiet` contract of spec 058). | `media-library/R9` (modified) |
| FR-002 | When a Preview opened by keyboard from a Media Library row closes, focus SHALL be restored visibly to the row itself (the list's one Tab stop), the row's buttons SHALL be painted, and Arrow-key row walking SHALL work immediately. | `media-library/R9` (modified) |
| FR-003 | The row's buttons SHALL still paint on hover, on real (non-quiet) focus anywhere inside the row, and outright where there is no hover; quiet focus restoration SHALL NOT by itself paint them. No box geometry, size, or resting opacity changes. | `media-library/R9` (modified) |
| FR-004 | Focus restoration for every non-media-row preview trigger (Tata Ibadah entry controls, chooser, entry-editor Preview) SHALL be unchanged. | `reading/R81` (unchanged neighbour) |

### Key Entities

- **Row opener shim** — the hidden `[data-row-opener]` button each Media
  Library row carries so `preview.js` can reuse its delegated
  `[data-preview-open]` handling. It is `display: none`, so it can never
  actually receive the focus `preview.js` restores to it on close; the
  browser's native dialog-close restoration instead lands focus,
  non-quietly, on the row the click/Tab had focused — which plain
  `:focus-within` then reads as "show the buttons" indefinitely.
- **Quiet restoration** — `window.gkpsFocus.restoreQuietly` marks its
  target `.focus-restore-quiet` before focusing it: DOM focus is kept for
  keyboard continuity without the visual impersonation of hover/focus
  (spec 058, the contract Tata Ibadah rows already honour via
  `:focus:not(.focus-restore-quiet)` / `:has(:focus:not(.focus-restore-quiet))`).

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | After a pointer-opened preview closes and the pointer leaves the row, the cloud and remove buttons measure opacity 0 / `pointer-events: none` with no extra click; before the fix they measure opacity 1 / `auto` while the row is not hovered. | Playwright E2E `test_closing_a_pointer_opened_preview_hides_the_row_buttons_again` in `tests/e2e/test_media_row_actions.py` (red before the fix: opacity `'1'`, row focused, not hovered) |
| SC-002 | After a keyboard-opened preview closes, the row is `document.activeElement`, its buttons measure opacity 1 without hover, and Arrow Down moves focus to the next row's SHA. | Playwright E2E `test_closing_a_keyboard_opened_preview_keeps_the_row_buttons_visible` |
| SC-003 | Resting, hover, programmatic-focus, touch, and protected-row button behaviour is unchanged. | The pre-existing cases in `tests/e2e/test_media_row_actions.py` (spec 282 US1/US2) pass unchanged |
| SC-004 | The row box, button boxes (36×36px, side by side), and list layout are identical before and after the fix. | The pre-existing box measurements in `tests/e2e/test_media_row_actions.py:test_the_row_buttons_sit_side_by_side_at_desktop_and_narrow_widths` |

## UI/UX

Live preview at `http://127.0.0.1:8765/media-library/` (preview README for
the run command; the companion must be reachable for rows to list). Numbers
at the owner's review sizes, before → after, measured in Chromium by the
E2E probe against the real page:

- **Layout / position**: unchanged — no box moves; the row grid
  (42px icon / main / actions), the actions group, and every row height are
  identical before and after.
- **Size / spacing**: unchanged — cloud and remove buttons stay 36×36px side
  by side at the row's right; their space stays reserved at rest.
- **Colour / typography**: unchanged tokens and copy.
- **States**: resting buttons opacity 0 / `pointer-events: none` → hover or
  real keyboard focus opacity 1 / `auto` (unchanged) → after a
  pointer-opened preview closes, opacity **1 stuck** → **0** once the
  pointer leaves the row. After a keyboard-opened preview closes, opacity
  1 with the row focused (unchanged outcome, now by restoring the row
  itself rather than an unfocusable shim). Touch (`hover: none`): buttons
  painted outright, unchanged. Protected remove: hidden and disabled,
  unchanged.
- **Motion**: the existing 200ms opacity transition (`--ease`) carries the
  hide/show; none added.
- **Responsive**: no breakpoint rules change; at phone width the sheet
  still replaces row actions as spec 296 set out.

## Assumptions

- The two E2E cases in `tests/e2e/test_media_row_actions.py` were written
  and run before this spec (diagnosis first): the pointer case fails on
  unmodified code with the measured state in SC-001, and the keyboard case
  passes and must keep passing. They stay uncommitted until Fold.
- The fix retargets restoration only when the trigger is a Media Library
  row opener (`[data-row-opener]`), restoring its enclosing
  `.media-library__file` row — quietly for pointer, visibly for keyboard —
  and changes the row's reveal rule from plain `:focus-within` to the
  spec 058 quiet-excluding pair the Tata Ibadah rows use. No other preview
  surface is retargeted (FR-004).
- The E2E harness's companion mock gains a `200` answer for `/transfers`
  (the real companion's shape): without it every handoff poll fails,
  dispatches `files=[]`, and exits every row on a 2-second cadence, which
  is what made the pre-existing focus cases race locally. This touches the
  test mock only.
- The candidate fix (row-targeted restoration in `preview.js`, the
  quiet-excluding reveal in `components.css`) is applied in this worktree
  for the live preview before gate 1, per the preview-first order for
  visible changes; it stays uncommitted until Fold. Both new E2E cases
  pass with it; the pointer case fails without it (SC-001).
- Locally, the pre-existing available-online glyph case fails its 10s
  wait identically on unmodified code (measured with this slice's changes
  stashed); it is a local timing failure in the poll/cloud-status path,
  not an effect of this fix, and CI remains its arbiter.
- Bump is `patch` (declared formally at Plan): a fix restoring R9's stated
  hover/focus reveal, no new behaviour.
- Zero `[NEEDS CLARIFICATION]` markers remain: the mechanism is measured
  (hidden opener cannot take focus; native restoration lands non-quiet
  focus on the row; plain `:focus-within` holds the buttons), and the only
  scope choice — retarget the row vs blur on close — follows spec 058's
  established quiet-restoration contract and is put to the owner at gate 1.

## Clarifications

### Session 2026-12-16

- None required — root cause measured before drafting (pointer case red
  with `activeElement` = the non-quiet row, `hovered: false`, opacity 1);
  zero `[NEEDS CLARIFICATION]` markers remain.
