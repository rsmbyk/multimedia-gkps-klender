# Feature Specification: Media Library file-row actions and click-to-preview

**Slice**: `specs/282-media-row-hover-preview`
**Branch**: `feat/282-media-row-hover-preview`
**Created**: 2026-12-12
**Status**: Accepted
**Input**: "can you fix the buttons on the media library item rows? the layout is broken. also add hover effect on the item rows and make the action buttons appear only when the row is hovered. also can you make clicking the item to open the preview modal for that file?"
**Demand**: `ITEM-345` (new card)
**Capability**: `media-library/R9` (new)
**Preview**: live preview at `http://127.0.0.1:8767/media-library/` — open `/`, click the Media Library rail. If the server is down, run `DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8767 --noreload` from this worktree. The candidate change is applied in the worktree for the preview (repo practice, spec 239); nothing is committed before Fold.

The Media Library's file rows are drawn by `static/web/media-library.js` (`row()`), which appends
three children — the file icon, the main cell, and one `.media-library__acts` group holding the
cloud control (share / cancel-upload ring / available-online glyph) and the remove button. The
stylesheet still grids the row for four children, `42px minmax(0,1fr) 66px 42px`
(the *Temporary media handoff* `.media-library__file` override in `components.css`, and its
`40px … 44px 38px` form under 600px), and no rule anywhere styles
`.media-library__acts`. The group therefore lands in the 66px cloud column with its two buttons
stacked, and the fourth column stands empty — the reported broken layout. This slice repairs the
row grid around the group, gives the row the app's hover treatment (the shared `--icon-hover-bg`
fill of spec 239 and the neighbouring controls), reveals the row's buttons only while the row is
hovered or holds focus — the `.entry__acts` contract the Tata Ibadah entries already ship — and
opens the file in the existing entry Preview dialog (`#previewModal`, `static/web/preview.js`,
already present on this page through `reading/base.html`) when the row itself is clicked.

## User Scenarios & Testing

### US1 — The row's buttons sit side by side where the grid puts them (P1)

**Why this priority**: this is the reported breakage. Until the row's columns match the markup
the script draws, the share and remove buttons cannot be read as a pair, and every later
behaviour in this slice is built on a mislaid row.

**Independent Test**: on the live page with the companion mocked (the E2E pattern), measure the
first row's icon, cloud button and remove button boxes at 1440px and 390px; the two buttons are
36×36px, level with each other, inside the row's right edge, and the row is no taller for them.

**Acceptance scenarios**

1. **Given** the Media Library with files listed **When** a row is measured **Then** the cloud
   button and the remove button sit side by side at the row's right, their centres on one line,
   and no empty column stands between the main cell and them.
2. **Given** the same row **When** its height is measured **Then** it is the height of its
   tallest cell (icon or main text), with no added height from the stacked buttons.
3. **Given** the page at 390px **When** a row is measured **Then** the same side-by-side pair
   holds, 36×36px buttons included.

### US2 — A hovered row fills and shows its buttons; a resting row does neither (P1)

**Why this priority**: the owner asked for the row hover and for buttons that appear only on
hover, matching the entry rows elsewhere in the editor. Without the fill the reveal has no
affordance tying the buttons to the row under the pointer.

**Independent Test**: measure a row's background and its buttons' opacity and hit-testing at
rest, under a real mouse hover, and after Tabbing into the row's buttons, in both themes; the
box of nothing moves.

**Acceptance scenarios**

1. **Given** a file row at rest **When** it is measured **Then** its action buttons paint at
   opacity 0 and do not answer the pointer.
2. **Given** the pointer over the row **When** it is measured **Then** the row's background is
   `--icon-hover-bg`, its buttons paint at opacity 1, and every box (row, icon, buttons) is
   where it was at rest.
3. **Given** a row whose buttons are reached by Tab **When** one takes focus **Then** the
   buttons appear, as the entry actions do.
4. **Given** a device with no hover (`hover: none`, coarse pointer) **When** the list is shown
   **Then** the buttons are painted outright, as `.entry__acts` already behaves.
5. **Given** an unused file's row (tinted, 3px left border) **When** it is hovered **Then** it
   takes the same hover fill and keeps its left border.
6. **Given** a protected file (remove disabled and hidden) **When** its row is hovered **Then**
   the remove button stays hidden and disabled, exactly as at rest.

### US3 — Clicking a row opens that file in the Preview dialog (P1)

**Why this priority**: the owner asked for click-to-preview by name. The dialog, its per-family
loaders and its unavailable states already exist for service entries; a library file is the same
identity (SHA-256, family, filename) the entry preview consumes, so the row reuses that dialog
rather than growing a second viewer.

**Independent Test**: click a mocked PDF file's row and an image file's row; the Preview dialog
opens with that file's payload (`data-preview-pdf` / `data-preview-image` carrying its SHA-256),
and Escape closes it. Clicking the row's share button and a service-use link opens nothing.

**Acceptance scenarios**

1. **Given** a PDF or slides row **When** its icon or text area is clicked **Then** `#previewModal`
   opens showing that file's pages/slides, headed by its filename.
2. **Given** an image row **When** it is clicked **Then** the dialog opens in its image sizing
   with that image, or its existing unavailable state when the companion cannot serve the bytes.
3. **Given** an audio or video row **When** it is clicked **Then** the dialog opens with that
   family's player and its existing unavailable state on failure.
4. **Given** any row **When** its share, cancel-upload or remove button is clicked, or one of
   its service-use links is followed **Then** that control acts and the Preview dialog does not
   open.
5. **Given** the dialog opened from a row **When** Escape is pressed or the backdrop is clicked
   **Then** it closes by the dialog's existing rules, and playback stops with it.
6. **Given** the list reached by Tab **When** the first row takes focus **Then** it is the
   list's only row stop (every other row sits at `tabindex="-1"`); Arrow Down/Up move the
   focus (and the stop) between rows, and Enter or Space opens the focused row's preview.
7. **Given** a focused row **When** Tab is pressed **Then** focus lands on that row's first
   action button; Arrow Left/Right walk the row's buttons, and the other rows' buttons take
   no Tab stop at all.

### Edge Cases

- The click target is the row's icon and main text; a click landing on a `<button>` or a
  service-use `<a>` inside the row never opens the preview.
- A file with an upload in flight shows the cancel ring in place of the share button; the ring
  stays a button (clicking it cancels, never previews), and it follows the same hover reveal.
- Keyboard path (Clarify 2026-12-12): the row itself is focusable and the whole list is one
  Tab stop — arrows Up/Down move between rows, Enter/Space opens the focused row's preview,
  and Tab again enters that row's action buttons, walked with Left/Right. There is no Preview
  button in the actions group.
- The available-online glyph and its remaining-days count stay painted at rest (Clarify
  2026-12-12); only the buttons hide. The glyph's seat stays reserved either way.
- The hover rule is a plain `:hover` selector, not wrapped in `@media (hover: hover)`; the
  machine's Playwright Chromium reports that media feature as false on a localhost origin
  (spec 239's finding), so a wrapper would make the shipped rule untestable there. The
  touch reveal keeps the established `(hover: none) and (pointer: coarse)` form.
- The buttons' space stays reserved at rest (opacity, not `display`/visibility layout), so a
  row never changes height or shifts its neighbours when the pointer arrives. The protected
  remove button keeps its existing inline `visibility: hidden`.
- No new motion beyond the opacity/background transitions the neighbouring controls already
  use; reduced-motion behaviour follows theirs.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The file row SHALL grid as icon, main cell and one actions group; the cloud control and remove button SHALL sit side by side, 36×36px, centres aligned, at 1440px and at 390px. | `media-library/R9` |
| FR-002 | A resting row's action buttons SHALL paint at opacity 0 and SHALL NOT answer the pointer; on row hover or while a row button holds focus they SHALL paint at opacity 1 and answer the pointer, with no box geometry changing. | `media-library/R9` |
| FR-003 | Under `@media (hover: none) and (pointer: coarse)` the row's action buttons SHALL be painted outright. | `media-library/R9` |
| FR-004 | A hovered row SHALL take `background: var(--icon-hover-bg)`; an unused row SHALL keep its 3px left border while hovered. | `media-library/R9` |
| FR-005 | Clicking a row outside its buttons and service-use links SHALL open `#previewModal` with a payload for that file — its filename as title and its SHA-256 under the family's `data-preview-*` host — for all five families (image, audio, video, pdf, slides), reusing the entry Preview dialog and its loaders. | `media-library/R9` |
| FR-006 | A click on any button or service-use link inside a row SHALL NOT open the Preview dialog. | `media-library/R9` |
| FR-007 | The existing row behaviours SHALL NOT change: share online, cancel upload, remove (with its confirmation and protected state), service-use links, filters, sorting and age buckets. | `media-library/R9` |
| FR-008 | The file list SHALL be one keyboard stop: the focused row carries `tabindex="0"` and every other row `tabindex="-1"`; Arrow Up/Down (and Home/End) SHALL move focus and the stop between rows; Enter/Space on the focused row SHALL open its preview; Tab from a row SHALL enter that row's action buttons (the only row whose buttons are Tab stops), walked with Arrow Left/Right (and Home/End). This supersedes spec 276's per-row actions-group stop for this list only. | `media-library/R9` |
| FR-009 | The available-online glyph and remaining-days count SHALL stay painted at rest; only the row's buttons follow FR-002's reveal. | `media-library/R9` |
| FR-010 | No surface outside the Media Library file rows SHALL change. | `media-library/R9` |

### Key Entities

- **`.media-library__file`** — one file row: icon cell, main cell (filename, meta, service uses
  or unused label), and `.media-library__acts`.
- **`.media-library__acts`** — the `role="group"` actions cell the script already draws; this
  slice gives it layout (flex row) and the hover/focus reveal. It holds `.media-library__cloud`
  (share button, cancel ring, or available-online glyph + days) and `.media-library__remove`.
- **`.entry__preview-src`** — the payload template `preview.js` copies into the dialog; the row
  builder supplies one per file, mirroring `reading/_preview_src.html`'s media branches with the
  filename as title.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Buttons side by side, no stacked column, no empty column | bounding boxes of cloud button, remove button and row at 1440px and 390px |
| SC-002 | Rest hides the buttons, hover and focus show them, nothing moves | computed opacity / pointer-events and boxes at rest, hovered and focused, both themes |
| SC-003 | Row hover fill is the shared token, unused border survives | computed background of a used and an unused row at rest and hovered |
| SC-004 | Touch shows the buttons without a hover | computed opacity under a coarse-pointer emulation |
| SC-005 | Row click opens the file's preview; button/link clicks do not | dialog open state and payload host (`data-preview-*` + SHA) after each click target |
| SC-006 | Existing row actions still work | share/remove/cancel handlers fire as before (mocked companion), protected remove stays hidden |

## UI/UX

Live preview at `http://127.0.0.1:8767/media-library/`, 1440 × 900 and 390 × 844,
`device_scale_factor: 1`, both themes. Measured by
`specs/282-media-row-hover-preview/preview/probe.py` against the mocked companion (files:
`notes.pdf` unused + protected, `photo.jpg` used + available online, `hymn.mp3`), before (the
shipped page) and after (this slice's candidate in the worktree). Themes are set through
`:root[data-theme]`, the selector the tokens key on.

| Surface / state | Before | After |
| --- | --- | --- |
| Row grid at 1440px | `42px 847px 66px 42px`, actions group 66×76px in the cloud column, 42px column empty | `42px 844px 124px`, actions group 124×40px |
| Cloud + remove buttons at 1440px | stacked: cloud (1172, 274), remove (1157, 312), 38px apart vertically | side by side on one line: cloud (1198, 288) 36×36, remove (1242, 288) 36×36, 8px gap |
| Row height at 1440px | 105px (both sample rows) | 97px unused row, 101px used row (its service-use link) |
| Buttons at rest | opacity 1, `pointer-events: auto` | opacity 0, `pointer-events: none`; space reserved |
| Row hovered (used row) | background `rgba(0,0,0,0)`, buttons unchanged | background light `rgba(31,31,29,.08)`, dark `rgba(255,255,255,.09)` — the `--icon-hover-bg` tokens; buttons opacity 1 / `auto`; every box identical to rest |
| Row hovered (unused row) | background the unused tint, buttons unchanged | hover fill as above replacing the tint; 3px left border `rgb(198,165,112)` kept; buttons opacity 1 |
| Buttons focused, pointer away | (already visible) | opacity 1 / `auto` via `:focus-within`; row background stays transparent |
| Touch (390px, coarse pointer) | buttons visible, stacked | buttons visible outright at rest, opacity 1 |
| Row at 390px | grid `40px 190px 44px 38px`; heights 105px / 119px, buttons stacked 76px tall | grid `40px 198px 80px`; heights 97px / 119px — at or below the shipped heights, buttons side by side |
| Row click | nothing opens | `#previewModal` opens, `is-image-preview`, host carries the file's SHA-256, image loads (`naturalWidth > 0`), unavailable state hidden; Escape closes it |
| Share-button click (not a row click) | no preview | no preview (dialog stays closed); the click acts as share |
| Keyboard: list stop | one stop per row's actions group (spec 276) | one stop for the whole list: row `tabindex` values `[0,-1,-1]` on three rows; Arrow Down moves focus to the next row; Enter opens its preview; Tab from a row lands on its first action button (`media-library__cloud-button`), Arrow Right/Left walk to the remove button and back. Home/End ride along as in stage-nav's groups. (In the probe's first context the Enter sample raced the previous dialog's close; the same Enter was re-run in isolation and opened the dialog, and it passed in the other three contexts.) |
| Available-online glyph at rest | painted, inside the stacked column | painted at rest as decided: 21×21px glyph box with its days count, buttons hidden around it |

States reachable by hand on the live preview: rest, hover (point at a row), focus (Tab into a
row's buttons), touch (buttons shown outright — emulate a coarse pointer), disabled/protected
(the `notes.pdf` sample's remove stays hidden and disabled under hover), and the dialog's
Escape/backdrop close. The dialog's loading and unavailable states are its existing ones.
Motion is the neighbouring controls' own: `opacity var(--ease)` on the buttons, `background-color
var(--ease)` on the row, nothing else added. Typography does not change. The focused row
carries a 2px `--focus` outline inset by 2px (the song-row list's own anti-clip seat, spec 223),
painted on `:focus-visible`.

## Assumptions

- The hover fill is the shared `--icon-hover-bg` token and the reveal contract is `.entry__acts`'
  (opacity + pointer-events, focus reveals, touch always shows), because the owner asked for the
  rows to behave like the app's other rows; no new colour or motion is introduced.
- The buttons' space stays reserved while hidden, so revealing them never moves a row or its
  neighbours — the same reason the protected remove button already reserves its seat.
- An unused row's hover fill replaces its resting tint (the left border, which carries the
  unused signal at a glance, stays), rather than painting a second tint over the first.
- The preview is the existing `#previewModal` fed a per-file `.entry__preview-src` payload built
  by the row script, because the dialog and its five family loaders already handle sizing,
  unavailable states, Escape/backdrop close and playback teardown; a second viewer would
  duplicate all of it.
- The payload's title is the file's own filename — the library row has no entry title to show.
- Home/End ride along with the owner's Up/Down and Left/Right, as they do in every stage-nav
  group — the same helper pattern, no new keys to learn.
- Service-use links keep their own Tab stops (spec 276), reached after the focused row's
  actions: the script appends the cells icon, actions, main and the grid places them in their
  columns, so Tab from a row meets its buttons before its links.
- The actions group opts out of stage-nav's group marking for this list; stage-nav would keep
  a holder stop in every row, and the owner's model keeps exactly one stop in the list.
- The row carries `tabindex` and key handling only — no new ARIA role in this slice; whether
  listbox semantics belong is a Plan research question, not a preview decision.
- `bump: patch` is expected for a user-visible fix-plus-feature; the level is declared at Plan
  and reviewed at gate 2, not fixed here.
- The card is new (`ITEM-345`); the owner promotes it to `Ready` after gate 1.

## Clarifications

### Session 2026-12-12

- Q: How should a keyboard user open a file's preview? → A: "row itself focusable. the list is
  one stop which then navigable with up/down arrows. then pressing tab again will go to that
  row's action buttons which navigable with left/right arrows" — the Preview-button candidate
  was dropped, the row became the stop, and the probe was re-run against this model.
- Q: Should the available-online glyph and days stay visible at rest while the buttons hide?
  → A: keep the glyph visible (recommended option chosen).

No `[NEEDS CLARIFICATION]` markers remain.
