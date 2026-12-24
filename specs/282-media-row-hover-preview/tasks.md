# Tasks: Media Library file-row actions and click-to-preview (spec 282)

**Spec**: `specs/282-media-row-hover-preview/spec.md` · **Plan**: `plan.md` (Bump: minor)
**Order run**: sequential, one agent one thread (no `[P]` batches taken). The candidate CSS/JS
from the gate-1 live preview is already in the tree, uncommitted; each story's test task is
proven red by stashing the two static files (`git stash push -- static/styles/design/components.css
static/web/media-library.js`), then the make-pass task restores and reviews that candidate
against the failing test before keeping it.

## Setup

- [X] T001 Verify the preview harness still runs from this worktree: dev server on
  `127.0.0.1:8767`, `preview/probe.py` labelled `after` reproduces the gate-1 numbers.

## US1 — Buttons side by side (P1)

- [X] T002 [US1] Write failing E2E `test_the_row_buttons_sit_side_by_side_at_desktop_and_narrow_widths`
  in `tests/e2e/test_media_row_actions.py` (mocked companion: used, unused+protected and plain
  files); run it against the shipped static files and confirm red on boxes/height.
- [X] T003 [US1] Make T002 pass: row grid `42px minmax(0,1fr) auto` (40px ≤600px), acts flex
  row, explicit cell placement in `static/styles/design/components.css`; confirm green, then
  the same boxes at 390px.

## US2 — Hover fill and hover/focus/touch reveal (P1)

- [X] T004 [US2] Write failing E2E in `tests/e2e/test_media_row_actions.py`:
  `test_a_resting_row_hides_its_buttons_and_hover_reveals_them`,
  `test_focus_reveals_the_buttons_without_a_hover`,
  `test_touch_shows_the_buttons_without_a_hover`,
  `test_an_unused_row_keeps_its_left_border_under_the_hover_fill`,
  `test_a_protected_remove_stays_hidden_under_hover`; confirm red against shipped files.
- [X] T005 [US2] Make T004 pass: `--icon-hover-bg` row fill, rest opacity 0 + pointer-events
  none, `:hover`/`:focus-within` reveal, `(hover: none)` touch reveal in `components.css`.

## US3 — Click/Enter opens the file's preview (P1)

- [X] T006 [US3] Write failing E2E in `tests/e2e/test_media_row_actions.py`:
  `test_clicking_a_row_opens_that_files_preview`,
  `test_every_family_carries_a_preview_payload`,
  `test_buttons_and_service_links_do_not_open_the_preview`,
  `test_escape_closes_a_row_preview`,
  `test_the_available_online_glyph_stays_visible_at_rest`; confirm red against shipped files.
- [X] T007 [US3] Make T006 pass: per-file preview payload + hidden opener + row-click guard
  in `static/web/media-library.js` (`previewMarkup`, escaped filename), reusing `#previewModal`.
- [X] T008 [US3] Write failing E2E `test_the_list_is_one_tab_stop_walked_with_the_arrows`
  (roving tabindexes, Arrow Down, Enter opens, Tab into actions, Left/Right walk) in the same
  module; confirm red against shipped files.
- [X] T009 [US3] Make T008 pass: roving row stops (`syncRowStops`, `focusedSha`), row and
  actions key handling, acts' stage-nav opt-out and icon/actions/main append order with grid
  placement in `media-library.js` + `components.css`.

## Polish

- [X] T010 Re-point the suites this slice supersedes: `tests/e2e/test_stage_keyboard.py`
  US4.4 media-library case to the one-stop model; hover-first at the resting-button click
  sites in `tests/e2e/test_media_library.py`; run targeted suites
  (`test_media_row_actions`, `test_media_library`, `test_stage_keyboard`) green plus
  `manage.py check`.
- [X] T011 Converge pass against `plan.md`'s traceability table, written up in `converge.md`
  (one pass, `checked by inspection` where the probe froze the numbers).
- [X] T012 Fold (own stage rules): typed delta into `docs/spec/media-library.md` (new R9) and
  the spec 276 keyboard note in `docs/spec/reading.md`, `fold.md`, board/card moves, first
  commit at Fold with the targeted suite green. No push without the owner's word.
