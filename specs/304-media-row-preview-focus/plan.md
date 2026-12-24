# Implementation Plan: Media Library row buttons hide again after the preview closes

**Spec**: [spec.md](spec.md) · **Branch**: `fix/304-media-row-preview-focus` · **Card**: [ITEM-326](../../backlog/items/ITEM-326-media-row-preview-focus.md)
**Created**: 2026-12-16
**Bump**: patch
**Preview**: live preview at `http://127.0.0.1:8765/media-library/` (preview README for the run command and the walk); before/after numbers in `spec.md` §UI/UX.

## Technical Context

- **Language / Runtime**: Python 3.12 + Django 4.0 (unchanged, server-rendered); browser JavaScript IIFE modules in the repo's ES5 style (`static/web/preview.js`); CSS in `static/styles/design/components.css`.
- **Storage / Models**: none — no schema, migration, endpoint, or template change.
- **Testing**: Playwright (Python) E2E through Django's `StaticLiveServerTestCase` in `tests/e2e/test_media_row_actions.py` (spec 282's suite), companion and references mocked at the route layer. Per the repo TDD block, user-visible acceptance is Playwright E2E.
- **Constraints**: Preserve `media-library/R9` (hover/focus reveal, one Tab stop, touch outright, protected remove hidden) and spec 058's quiet-restoration contract; no other preview surface changes its restoration.

## Constitution Check

- **Single source of truth**: focus signalling stays with the one existing mechanism (`window.gkpsFocus` quiet marker, spec 058); button reveal stays the one CSS rule. No new class, flag, or listener channel.
- **Simplicity & scope**: two production files, one selector pair and one target-resolution branch; the only test-harness change mirrors the real companion's `/transfers` answer.
- **Classicist TDD & Verification**: both behaviours have failing-first E2E cases at the real seam (real click/Enter, real dialog, real CSS); the pointer case was observed red on unmodified code for the right reason (opacity 1, row focused non-quiet, not hovered).
- **Git & Board discipline**: work isolated in the `fix/304-media-row-preview-focus` worktree off `origin/develop`; card ITEM-326 moved Backlog → Speccing → Ready at gate 1 with anchor issue #766; no commit before Fold, no push without the owner's word.

## Phase 0 — Research

All design questions resolved with `0` unknowns in [research.md](research.md):

- `D001` restore to the row (the focusable stop) instead of the hidden opener — CSS-only and blur alternatives measured/rejected.
- `D002` quiet-excluding reveal pair mirroring the Tata Ibadah rows; `:focus-visible` alternative rejected.
- `D003` `/transfers` 200 in the E2E mock, mirroring the real companion.

## Phase 1 — Design

- Focus/paint state and invariants: [data-model.md](data-model.md).
- Internal DOM contract (external contracts: none): [contracts/README.md](contracts/README.md).
- Run commands: [quickstart.md](quickstart.md).

### Component Changes

1. **Focus restoration** (`static/web/preview.js`, dialog `close` handler): resolve the restoration target — a trigger with `data-row-opener` restores to its enclosing `.media-library__file` row; every other trigger restores to itself, unchanged. Flavour unchanged: quiet via `gkpsFocus.restoreQuietly` unless `keyboardOpened`, then plain focus. The existing `document.contains(trigger)` guard still gates restoration.
2. **Button reveal** (`static/styles/design/components.css`, Media Library file-row block): replace `.media-library__file:focus-within` with `.media-library__file:focus:not(.focus-restore-quiet)` and `.media-library__file:has(:focus:not(.focus-restore-quiet))`; hover rule and the `hover: none` outright rule untouched. Comment updated to name the spec 058 exclusion.
3. **E2E harness** (`tests/e2e/test_media_row_actions.py`): the mock companion answers `/transfers` with `{transfers: [], retrying: []}`; two new cases — pointer-opened close hides again, keyboard-opened close keeps buttons with row focus and working arrows.

## Traceability

| Requirement | Component / file | Verified by |
| --- | --- | --- |
| `FR-001` | `static/web/preview.js` (row-targeted quiet restore), `components.css` (non-quiet reveal) | `tests/e2e/test_media_row_actions.py`, `test_closing_a_pointer_opened_preview_hides_the_row_buttons_again` |
| `FR-002` | `static/web/preview.js` (row-targeted visible restore) | `tests/e2e/test_media_row_actions.py`, `test_closing_a_keyboard_opened_preview_keeps_the_row_buttons_visible` |
| `FR-003` | `static/styles/design/components.css` (hover / non-quiet focus / touch rules) | `tests/e2e/test_media_row_actions.py`, spec 282 US1/US2 cases (resting, hover, focus, touch, protected) |
| `FR-004` | `static/web/preview.js` (branch scoped to `data-row-opener`) | `tests/e2e/test_media_row_actions.py` (all cases) + neighbouring preview suites at Converge |
| `SC-001` | `static/web/preview.js`, `components.css` | `test_closing_a_pointer_opened_preview_hides_the_row_buttons_again` |
| `SC-002` | `static/web/preview.js` | `test_closing_a_keyboard_opened_preview_keeps_the_row_buttons_visible` |
| `SC-003` | `components.css` | spec 282 US1/US2 cases in `tests/e2e/test_media_row_actions.py` |
| `SC-004` | `components.css` | `test_the_row_buttons_sit_side_by_side_at_desktop_and_narrow_widths` |
| `US1/AC1` | `preview.js`, `components.css` | `test_closing_a_pointer_opened_preview_hides_the_row_buttons_again` |
| `US1/AC2` | `components.css` (`:hover` unchanged) | `test_closing_a_pointer_opened_preview_hides_the_row_buttons_again` (pointer leaves) + `test_a_resting_row_hides_its_buttons_and_hover_reveals_them` |
| `US1/AC3` | `components.css` | `test_closing_a_pointer_opened_preview_hides_the_row_buttons_again` (only the previewed row measured) + hover/focus cases |
| `US2/AC1` | `preview.js` | `test_closing_a_keyboard_opened_preview_keeps_the_row_buttons_visible` |
| `US2/AC2` | `preview.js`, `media-library.js` (unchanged Tab order) | `test_the_list_is_one_tab_stop_walked_with_the_arrows` |

**Verification split**: 13 test · 0 inspection · 0 manual

## Complexity Tracking

None — zero Constitution exceptions.

## Project Structure

### Documentation

```text
specs/304-media-row-preview-focus/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── tasks.md
├── analysis.md
├── contracts/
│   └── README.md
├── checklists/
│   └── requirements.md
└── preview/
    └── README.md
```

### Source

```text
static/web/
└── preview.js                        # row-targeted focus restoration on dialog close

static/styles/design/
└── components.css                    # quiet-excluding Media Library row reveal

tests/e2e/
└── test_media_row_actions.py         # /transfers mock answer + two preview-close cases

backlog/
├── board.md                          # ITEM-326 row
└── items/ITEM-326-media-row-preview-focus.md
```

### Structure Decision

Extend the two production seams the bug lives at (`preview.js` restoration, the row's CSS reveal) and spec 282's existing E2E suite — no new files in production, no new abstractions.
