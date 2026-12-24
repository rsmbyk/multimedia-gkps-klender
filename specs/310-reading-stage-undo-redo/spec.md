# Feature Specification: Undo and redo on the open service and song reading stage

**Slice**: `specs/310-reading-stage-undo-redo`
**Branch**: `feat/310-reading-stage-undo-redo`
**Created**: 2026-12-24
**Status**: Accepted (gate 1, 2026-12-24)
**Input**: "add some kind of undo and redo actions/history on the currently open
services and songs on the reading stage. these buttons/controls should be hidden at
rest by default and only be visible if there are undo/redo history on the current
page. the history only survives until the page is changed (moving to another
service/song/bible/page) or the tab is closed. the controls should be displayed
floating at the top center of the reading stage, at the same line as the page's
action buttons. and it should be hidden if the freshness notification badge shows
up."

## User Scenarios & Testing

### US1 — Undo/redo an edit on the open service (P1)

**Why this priority**: the service order is the surface an operator shapes live,
minutes before a service; a mistaken add, delete or reorder there is the edit most
worth taking back without redoing it by hand.
**Independent Test**: open a dated Tata Ibadah, make one stage edit, undo it, redo
it — stage and server return to the exact before/after states each time.

**Acceptance scenarios**

1. **Given** a service open on the reading stage at rest **When** the operator
   adds, edits, deletes or reorders an entry and the save succeeds **Then** a
   floating Undo/Redo cluster appears top-centre on the action line, Undo enabled
   and naming that edit, Redo disabled.
2. **Given** that state **When** the operator presses Undo **Then** the entry/verse
   state is the pre-edit one on stage and server, the cluster stays, Redo becomes
   enabled, and Undo disables if no earlier edit remains.
3. **Given** an undone edit **When** the operator presses Redo **Then** the edit is
   reapplied on stage and server and Undo is enabled again.
4. **Given** an undone edit **When** the operator makes a new edit instead **Then**
   the redo branch is discarded and Redo disables.
5. **Given** any history **When** the operator navigates to another service, song,
   Bible page, search or Media Library **Then** the history and the cluster are
   gone and the new page starts at rest.

### US2 — Undo/redo an edit on the open song (P1)

**Why this priority**: the owner named songs alongside services; song verses are
edited on the same stage with the same mistake profile (wrong words, wrong order,
accidental delete).
**Independent Test**: open a song, edit/add/delete/reorder a verse, undo and redo
each — the verse list returns to each prior state.

**Acceptance scenarios**

1. **Given** a song open on the reading stage **When** a verse save succeeds
   **Then** the same top-centre cluster appears on the song page's action line
   (the Add verse / Project line) with the same enable/disable behaviour as US1.
2. **Given** verses changed in several steps **When** the operator undoes twice
   **Then** both steps are walked back in reverse order, newest first.
3. **Given** the song page **When** the operator opens a different song or book
   **Then** the history is discarded as in US1/AC5.

### US3 — At rest invisible, under the freshness badge hidden (P2)

**Why this priority**: the cluster floats over the stage's busiest line; painted
when there is nothing to undo it is decoration over the date/Project controls, and
painted under the freshness badge it would fight the one top-centre pill the page
already has.
**Independent Test**: load a service with no edits — no cluster in the layout or
the accessibility tree; force the freshness badge — a page with history shows the
badge and not the cluster.

**Acceptance scenarios**

1. **Given** a freshly opened service or song page **Then** no Undo/Redo control is
   rendered visible or focusable.
2. **Given** a page with undo history **When** the freshness badge appears
   ("This page was edited elsewhere.") **Then** the cluster hides for as long as
   the badge shows, and the stale lock's disabling of stage buttons is unchanged.
3. **Given** the badge cleared without a page change **When** it disappears
   **Then** a surviving history's cluster reappears with its prior state.

### Edge Cases

- **When** a save is rejected (validation, version guard, network) **Then** no
  history entry is recorded and the cluster does not appear.
- **When** an undo/redo write itself fails or is refused by the version guard
  **Then** the stage keeps the state it had, the history pointer does not move, and
  the failure is reported through the existing save-feedback surface.
- **When** a dialog is open **Then** the cluster is not reachable behind it; no
  undo fires from inside an editor.
- **When** the viewer cannot edit (no editor session, hymn corpus read-only for
  them) **Then** they can make no history and never see the cluster.
- **When** the tab is closed or fully reloaded **Then** the history is gone (the
  reload half is the recorded assumption below).
- **When** the stage is at phone width (≤720px) **Then** the cluster keeps the same
  line and centre position and never reflows the header (see UI/UX).

Every successful stage save joins the history (Clarify, 2026-12-24): entry and
verse create/edit/delete/reorder on the open page, template-page slot/choice
entries, media entries, hymn lyric edits, and sidebar-originated edits of the
open record.

No keyboard shortcuts in this slice (Clarify, 2026-12-24): only the floating
buttons drive the history, and Ctrl/⌘+Z, Ctrl/⌘+Shift+Z and Ctrl+Y keep their
native behaviour everywhere, in fields and dialogs included.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The history SHALL live in the page's memory only, keyed to the currently open page (kind + id); it SHALL be discarded on any stage-changing navigation — another service, template, song, songbook, Bible chapter, search, results or Media Library — and SHALL NOT be written to any storage or shared across tabs. | `new: reading` |
| FR-002 | A history entry SHALL be recorded only for a stage save the server accepted and the stage then reflected; rejected or failed saves SHALL record nothing. | `new: reading` |
| FR-003 | Undo SHALL apply the inverse of the newest recorded edit through the same editor write paths the edit itself used, under the page's current version baseline, and SHALL refresh the stage in place with no placeholder. | `new: reading` |
| FR-004 | Redo SHALL reapply the most recently undone edit the same way; a new successful edit after an undo SHALL discard the redo branch. | `new: reading` |
| FR-005 | The cluster SHALL be hidden while both directions are empty, SHALL appear as soon as either direction is non-empty, and SHALL render the direction with no history as a disabled button. Each button SHALL carry a visible text label ("Undo" / "Redo") beside its glyph (Gate 1 feedback, 2026-12-24), while its accessible name and tooltip name the edit it would undo/redo (e.g. "Undo edit entry"). | `new: reading` |
| FR-006 | While the freshness badge (`#freshnessBadge`) is visible the cluster SHALL be hidden regardless of history; when the badge hides without a page change, a surviving history SHALL show the cluster again unchanged. | `new: reading` (modifies the spec 258 freshness surface) |
| FR-007 | The cluster SHALL float at the top centre of the reading stage on the same line as the page's action buttons (`.read__head-top`: eyebrow left, Add verse/Project or Use template right), without reflowing the header. | `new: reading` |
| FR-008 | An undo/redo whose write fails SHALL leave stage, server and history pointer unchanged and SHALL report the failure; it SHALL NOT record a new history entry. | `new: reading` |
| FR-009 | Bible reading pages SHALL never paint the cluster: they have no stage saves to record, and arriving at one discards any prior page's history (FR-001). | `new: reading` |
| FR-010 | Only the floating buttons SHALL drive undo/redo; no keyboard shortcut SHALL be bound, and the platform's native undo/redo shortcuts SHALL behave exactly as today in every focus context. | `new: reading` |

### Key Entities

- **History entry** — one recorded stage save on the current page: what kind of
  edit it was (create/edit/delete/reorder of an entry or verse), the inverse
  payload that restores the prior state, and the payload that reapplies it.
  Lifecycle: created by a successful save; consumed/moved by undo/redo; discarded
  wholesale on page change or tab close.
- **History pointer** — the boundary between undoable (older) and redoable
  (newer) entries on the current page. A new save truncates everything redoable.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Every recorded edit kind on the open service/song page can be undone and redone to the exact prior observable state (stage rows, order, numbers, server rows). | E2E per edit kind: save → undo → stage+server equal the pre-edit snapshot; redo → equal the post-edit snapshot. |
| SC-002 | At rest the cluster occupies no layout and takes no Tab stop; with history it is one Tab stop for the cluster or two buttons, reachable in the stage's keyboard order. | E2E/DOM assertions at 1440px and 390px (hidden attribute, visibility, tab order). |
| SC-003 | Page change and tab reload start from empty history in 100% of the navigations exercised, including shell (in-page) navigation. | E2E across service→song, song→Bible, service→search and a full reload. |
| SC-004 | While the freshness badge is showing, the cluster is not visible in every exercised stale state; the badge's own reload path is unchanged. | E2E forcing a stale page (spec 258 harness) with prior history. |

## UI/UX

Static preview: `specs/310-reading-stage-undo-redo/preview/index.html` (built from
the project's real `tokens.css`/`components.css` and the real header markup).

- **Layout / position**: absolutely positioned in `.read__head` (`position:
  relative`), `left: 50%; transform: translateX(-50%); top: 0` — centred over the
  reading column, its 34px height on the `.read__head-top` line (34px action
  buttons; eyebrow line-height 27.2px). Never in flow: the eyebrow/actions row
  keeps its measures with and without the cluster.
- **Size / spacing**: cluster height 34px, padding 3px, gap 4px between buttons;
  buttons 28px tall, padding 0 10px, radius 8px, glyph 15px optically centred
  (path bounding-box centre at 12.5 of the 24-unit box, `display: block` — the
  first preview's glyphs sat ~1px low and were redrawn, Gate 1 feedback
  2026-12-24), visible label
  "Undo"/"Redo" at 600 12px with a 5px glyph-to-label gap; the cluster's width
  fits its labels (no fixed width). Container radius 10px, 1px
  `var(--divider)` border, `var(--canvas)` fill, shadow
  `0 6px 24px rgba(0,0,0,.16)` — the freshness badge's exact pill (spec 258).
- **Colour / typography**: 600 12px labels in `var(--head-ink)` at rest with
  their glyphs, `var(--ink)` on hover over `var(--icon-hover-bg)`, and pressed
  (`:active`, enabled buttons only, Gate 1 feedback 2026-12-24) filled with
  the primary colour itself, `var(--active-bg)`, and `var(--active-ink)`
  text, scaled to .94; background,
  colour and transform transition 120ms (`var(--ease)` / the morph easing), so
  release springs back. Disabled at opacity .45 with `not-allowed` cursor (the
  stale-lock tone) and no hover/pressed response. Focus-visible: 2px
  `var(--focus)` outline, 2px offset.
- **States**: hidden at rest (`hidden`, no layout, no Tab stop) · undo-only
  (redo disabled) · both enabled · redo-only (after undoing everything, undo
  disabled) · hidden while the freshness badge shows · unreachable while a dialog
  is open · failed undo/redo keeps the prior state and reports via the existing
  feedback surface.
- **Motion** (Gate 1 feedback, 2026-12-24): the pill morphs from its centre
  point — appearance 220ms `cubic-bezier(.2,.8,.2,1)`: opacity 0→1,
  `translateX(-50%) translateY(-4px) scaleX(.72)` → `translateX(-50%) scaleX(1)`,
  transform-origin centre. Disappearance is the reverse morph, 180ms
  `cubic-bezier(.4,0,1,1)`, shrinking to `scaleX(.72)` while fading, and only
  then leaving layout; when the freshness badge forces the hide it runs in
  120ms. Enable/disable flips between the two buttons do not morph (the pair's
  width never changes). Rapid show/hide toggles settle on the latest state with
  no stuck pill. No animation under `prefers-reduced-motion: reduce`.
- **Responsive**: ≥1440px and 390px phone width keep the same centre/line
  position; the header never reflows (absolute, out of flow). z-index 25 — under
  the freshness badge's 30 and under every dialog.
- **Dark mode** (`[data-theme="dark"]`, Gate 1 feedback 2026-12-24): no extra
  rules — every colour above is a token, so the pressed accent resolves to the
  dark primary `--active-bg` #7C9CF0 with `--active-ink` #0D1838, hover to
  `--icon-hover-bg` rgba(255,255,255,.09), all measures unchanged. The preview
  carries a Dark mode toggle wired to the same attribute the app uses.

## Assumptions

- Multi-level history (a stack walked newest-first), not a single last-action
  undo — "history" in the request, and redo only makes sense against a stack.
- A full reload counts as the page being left: history starts empty after one,
  same as after navigation. (Tab close is the request's own words.)
- The unavailable direction renders disabled inside a shown cluster rather than
  the cluster shrinking to one button: the pair's place on the line never moves.
- Sidebar-originated edits of the open record and template/hymn surfaces join
  the history like any stage save (Clarify, 2026-12-24).
- Undo/redo writes are ordinary writes under the spec 254 version guard: the
  current page-version baseline (the `freshness:baseline` events) is the expected
  version, and a refusal is FR-008's failure path, never a force.
- No server endpoint changes are promised by this spec; whether the inverse
  payloads fit the existing editor endpoints is a Plan research question.

## Clarifications

### Session 2026-12-24

- Q: Which edits should Undo take back? → A: Every successful stage save on the
  current page (entries and verses create/edit/delete/reorder, template-page
  entries, media entries, hymn lyric edits, sidebar edits of the open record).
- Q: Keyboard shortcuts in scope? → A: Buttons only; no shortcut is bound and
  native undo/redo behaviour is untouched everywhere.
- Gate 1 preview feedback (2026-12-24): "add some labels on the buttons" → A:
  applied; each button carries a visible "Undo"/"Redo" text label beside its
  glyph (FR-005, UI/UX). Gate 1 re-presented after the revision.
- Gate 1 preview feedback (2026-12-24): "add some morph animations when the
  pill appears and disappears" → A: applied; centre-origin scaleX morph, 220ms
  in / 180ms out (120ms when the freshness badge forces it), none under
  reduced motion (UI/UX Motion).
- Gate 1 preview feedback (2026-12-24): "the icons are not center vertically
  on the pill" → A: confirmed by the glyphs' bounding box (centre ≈13.75/24);
  redrawn centred (12.5/24) with `display: block` (UI/UX Size).
- Gate 1 preview feedback (2026-12-24): "add hover and pressed effects on the
  buttons" → A: hover kept as specified; pressed state added — active fill,
  scale .94, 120ms transitions, enabled buttons only (UI/UX Colour).
- Gate 1 preview feedback (2026-12-24): "use the primary color for the accent"
  → A: pressed accent fill is the primary colour token `var(--active-bg)`
  with `var(--active-ink)` (UI/UX Colour). A first cut used the darker
  `var(--p-press)` derivative; corrected on the owner's "thats not the primary
  color when you press it" — the pressed fill is the primary colour itself.
- Gate 1 preview feedback (2026-12-24): "thats not the primary color when you
  press it" → A: `var(--p-press)` replaced by `var(--active-bg)` (above).
- Gate 1 preview feedback (2026-12-24): "lemme see it in dark mode" → A: dark
  values frozen from the tokens (UI/UX Dark mode) and a Dark mode toggle added
  to the preview, flipping `[data-theme]` exactly as the app does.
