# Feature Specification: Confirmation buttons stay enabled while their dialog is open

**Slice**: `specs/291-confirmation-opener-disabled`
**Branch**: `fix/291-confirmation-opener-disabled`
**Created**: 2026-12-14
**Status**: Accepted (Gate 1 re-entry, 2026-12-14)
**Input**: "in copy as template and create generate confirmation dialog, can you
keep the button disabled until the dialog is closed?" — owner request
2026-12-14, followed by "read the repo docs and processes again and redo it
properly" and the Gate 2 note "can you also look for buttons with similar
behavior and apply it to them?" (scope: design-system confirmations only).
**Demand**: `ITEM-313` (Ready from Gate 1; returns to Specify on the Gate 2
scope change, SDD-25)
**Capability**: `new: reading/R86` — confirmation buttons hold their disabled
state until the dialog closes. Contexts already specified (otherwise
unchanged): `reading/R36`, `reading/R41`, `reading/R47`, `media-library/R9`.
**Preview**: static preview at
`specs/291-confirmation-opener-disabled/preview/index.html` (opened directly;
real button markup and the product stylesheets' disabled rules, per the spec
280/289 practice)

Two confirmation dialogs share the reported defect. **Copy as template**
(Edit modal header, `[data-copy-open]`) opens a native `<dialog>` confirmation
(spec 215, `reading/R47`); its click handler in `static/web/editors.js` only
calls `showModal()` and never disables the header button, so the button reads
live under the scrim for as long as the confirmation is up. **Create** in the
Generate (Use template) dialog's footer (`[data-generate-create]`) opens the
"Create this Tata Ibadah?" summary layer (`reading/R36`); its handler in
`static/web/generate.js` only unhides the layer, so the footer button likewise
reads live underneath its own confirmation. Clarify (2026-12-14) extended the
lock to each confirmation's accept button: a failed request currently
re-enables it at once while its dialog stays open; after this slice it stays
disabled until the dialog closes.

Gate 2 asked for the same behaviour on similar buttons. A survey of
`static/web/*.js` and the templates found no control that already implements
the opener lock; every existing lock is an accept-button in-flight lock that
is released on failure. The owner scoped the expansion to **design-system
confirmations only**, leaving the five legacy Fomantic delete modals for a
later slice. Of the six design-system candidates reported, four have an
applicable button pair; two are excluded with reasons in the Edge Cases below.
The count in the scope question ("seven") was the survey summary's error: six
candidates, four applicable.

All buttons involved already carry their disabled paint from spec 266 and the
earlier family passes — `.editor__copy-btn:disabled` (opacity .45,
`generate.css`), `.row-edit:disabled` (opacity .45, `components.css`),
`.media-library__remove:disabled` (`generate.css`), and `.editor__save:
disabled` / `.editor__danger:disabled` (`components.css`). No CSS numbers
change: this slice changes state timing only.

## User Scenarios & Testing

### US1 — The copy header button reads disabled while its confirmation is open (P1)

**Why this priority**: The header button is the visible record of "a copy is
being asked for"; reading as live underneath the confirmation invites a second
press and misstates the state of the edit dialog behind the scrim.
**Independent Test**: open a Tata Ibadah's Edit modal, press **Copy as
template**, observe the header button disabled with the confirmation open, and
observe it enabled again after dismissal.

**Acceptance scenarios**

1. **Given** the Edit modal for a Tata Ibadah **When** **Copy as template** is
   pressed **Then** the confirmation opens and the header button is disabled.
2. **Given** the confirmation open with a typed (dirty) Name **When** Escape
   raises the Leave guard **Then** the guard sits over the still-open
   confirmation and the header button stays disabled; dismissing the guard
   with Stay likewise leaves it disabled.
3. **Given** the confirmation open **When** it closes by Cancel, Escape, scrim
   click, or the Leave guard's Leave **Then** the header button is enabled
   again and pressing it reopens the confirmation as the first press did.
4. **Given** the confirmation's accept fails **When** the dialog stays open
   **Then** the header button stays disabled and the accept button stays
   disabled too — editing the Name does not unlock it — until the dialog
   closes; reopening it reapplies the name gating (enabled unless the name is
   blank).

### US2 — The Generate footer Create reads disabled while its confirmation is open (P1)

**Why this priority**: Footer **Create** is the button that asks "Create this
Tata Ibadah?"; while that question is up it should read as already-pressed,
and it must hand its enabled state back on every route that puts the question
away.
**Independent Test**: open step 2 of Use template, press **Create**, observe
the footer button disabled with the confirmation up, and observe it enabled
again after Cancel.

**Acceptance scenarios**

1. **Given** Generate step 2 with a name and a date **When** **Create** is
   pressed **Then** the confirmation opens and the footer button is disabled.
2. **Given** the confirmation open **When** it is put away by Cancel, Escape,
   or a click on the layer outside the card **Then** the footer button is
   enabled again.
3. **Given** the confirmation open **When** the whole Generate dialog is
   closed or the create is refused with the confirmation closing **Then** the
   footer button is enabled again and a fresh open of the dialog starts with
   it enabled and the confirmation hidden.
4. **Given** Generate step 2 **When** **Create** is pressed with no name or no
   date **Then** the confirmation never opens and the footer button stays
   enabled, exactly as today.
5. **Given** the confirmation open and its accept request fails in a way that
   leaves the confirmation up **When** the failure lands **Then** the accept
   button stays disabled until the confirmation closes; reopening the
   confirmation enables it again.

### US3 — A sidebar record's delete button reads disabled while its confirmation is open (P2)

**Why this priority**: The pencil/delete opener on a sidebar row stays in the
DOM behind the native Edit dialog; like Copy and Create, it reads as live
under the scrim while the delete confirmation is up (`reading/R41`).
**Independent Test**: press a sidebar row's delete button, inspect the row
button and the confirmation's Delete, dismiss, then press the row button again.

**Acceptance scenarios**

1. **Given** a song, songbook, Tata Ibadah or template row **When** its delete
   button opens the confirmation **Then** that row button is disabled while
   the confirmation is open.
2. **Given** the confirmation open **When** it closes by Cancel, backdrop or
   Escape **Then** the row button is enabled again and can reopen it.
3. **Given** a failed delete request **When** the confirmation stays open
   **Then** the confirmation's Delete button stays disabled until the dialog
   closes; a fresh confirmation starts with it enabled unless the referenced
   record already forces it disabled (`reading/R70`).

### US4 — A preview mode switch reads disabled while its confirmation is open (P2)

**Why this priority**: The mode buttons in a preview's footer remain behind
the screen-mode confirmation popover and currently read as live while the
question is up.
**Independent Test**: open a preview whose text can switch mode, press the
other mode, inspect both the mode button and the confirmation's accept.

**Acceptance scenarios**

1. **Given** a preview with an editable split **When** a mode button opens
   the screen-mode confirmation **Then** that mode button is disabled while
   the confirmation popover is open.
2. **Given** the confirmation open **When** it closes by Cancel, scrim click,
   Escape, or the preview dialog's `cancel` **Then** the mode button is
   enabled again.
3. **Given** a failed screen-break save **When** the request ends **Then** the
   confirmation's accept stays disabled until the confirmation next opens,
   which restores it; the mode button is already unlocked because the
   confirmation closed when accept was pressed.

### US5 — A Media Library file's Remove button reads disabled while its confirmation is open (P2)

**Why this priority**: The file row is re-rendered before the native
`mediaRemoveDialog` opens, so a fresh, enabled Remove button sits behind the
scrim (`media-library/R9`).
**Independent Test**: press a file row's Remove, inspect a Remove button on
the row behind the dialog, dismiss, and press it again.

**Acceptance scenarios**

1. **Given** a Media Library file row **When** Remove opens the confirmation
   **Then** a Remove button for that file is disabled while the dialog is open.
2. **Given** the confirmation open **When** it closes by Cancel, scrim click
   or Escape **Then** the file's Remove button is enabled again.
3. **Given** a failed remove request **When** the dialog stays open **Then**
   the dialog's `#mediaConfirmRemove` is disabled until the dialog closes; a
   fresh confirmation starts enabled.

### US6 — An entry delete's accept stays disabled after a failed request (P2)

**Why this priority**: This confirmation replaces its opener with the
confirmation card rather than leaving it behind, so there is no opener to
lock — but the accept button is re-enabled on failure (`entries.js`), which is
the other half of the owner's rule.
**Independent Test**: open a service entry's delete confirmation, stub a
failed delete, and inspect the accept button before and after reopening.

**Acceptance scenarios**

1. **Given** a text, scripture, song, media or legacy-row delete confirmation
   **When** its delete request fails **Then** the confirmation's Delete button
   stays disabled while the confirmation is open.
2. **Given** the same confirmation **When** it closes and is reopened **Then**
   the Delete button is enabled again.

### Edge Cases

- **When** the copy Name is dirty and the Leave guard is gone by Stay
  **Then** the confirmation is still open and the header button stays disabled.
- **When** the Generate create request fails without closing the confirmation
  (network catch) **Then** the footer button and accept button stay disabled;
  a refusal that closes the confirmation unlocks the footer button.
- **When** the copy Name is edited after a failed accept **Then** the accept
  button stays disabled until the confirmation closes — the lock outranks the
  name gating for that opening.
- **When** an Edit modal's fragment is re-rendered (a save error swap) **Then**
  no confirmation is open and no opener is left disabled.
- **When** Enter is pressed with a confirmation open **Then** the existing
  primary-action routing is unchanged (spec 266 as folded).
- **Verse delete is excluded**: its opener is destroyed by `content.innerHTML`
  replacement and both success and failure paths reload the page (`songs_verse.js`),
  so there is no opener to disable and no in-place failed-accept state.
- **The OBS media switch prompt is excluded**: it has no button opener — it is
  raised by display nav actions and keys (`obs-dock.js`) — and its accept makes
  no request, so neither half of the rule applies.
- **The five legacy Fomantic delete modals are parked** for a later slice by
  the owner's scope choice; their `showLoader`/`hideLoader` pairs keep today's
  failure behaviour.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Each applicable opener SHALL be disabled from the press that opens its confirmation until that confirmation closes: the copy header, the Generate footer Create, a sidebar record's delete button, a preview mode button, and a Media Library file's Remove. Reopening after any dismissal route SHALL present an enabled opener. | `new: reading/R86` |
| FR-002 | A press that does not open a confirmation SHALL NOT disable its opener (Generate Create with no name or date; a protected Media Library file; a sidebar delete blocked by `canOpen()`). | `new: reading/R86` |
| FR-003 | Each applicable accept button SHALL stay disabled after its request fails until its confirmation closes or is reopened: copy, Generate, sidebar delete, preview screen-mode switch, Media Library remove, and entry delete. Reopening restores today's gating (copy: enabled unless Name blank; others: enabled, except a referenced record that is already forced disabled). In-flight disabling and successful paths are unchanged, and editing the copy Name after failure SHALL NOT unlock its accept for that opening. | `new: reading/R86` |
| FR-004 | No endpoint, payload or template changes. No other dialog's button (the chooser, leave guards, verse delete, OBS media prompt, Fomantic modals) changes. Focus behaviour on close is today's in every dialog. | `new: reading/R86` |
| FR-005 | The survey's excluded controls SHALL remain unchanged and are named above with their reasons; no fix SHALL silently rewrite the verse-delete reload path or the OBS prompt's keyboard ownership. | `new: reading/R86` |

### Key Entities

- No entity changes. The new invariants are presentation state: **opener
  disabled ⇔ its applicable confirmation is open**, and **accept disabled ⇔
  request in flight, name/reference gate holds, or this opening already
  failed once**, resetting on the next open.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Copy and Generate opener states track their confirmations across the named dismissal routes | Playwright E2E: `disabled` true while open, false after close, on the browser path from the sidebar |
| SC-002 | An invalid Generate Create and other blocked openings never lock their opener | Playwright E2E on the same assertions |
| SC-003 | Neighbouring confirmation behaviour is unchanged | Existing template, delete and preview E2E neighbours green |
| SC-004 | A failed accept leaves its accept disabled until its dialog closes/reopens, on all six surfaces | Playwright E2E with the six request paths stubbed to fail at the network boundary |
| SC-005 | Sidebar delete, preview mode switch and Media Library remove openers lock and unlock across their dismissal routes | Playwright E2E per surface |
| SC-006 | Excluded controls are unchanged | Inspection of the changed-file list and targeted neighbour suites (verse delete, OBS media prompt, Fomantic modals) |

## UI/UX

Static preview at `specs/291-confirmation-opener-disabled/preview/index.html`
(real markup specimens in the copied product stylesheets):

- **Layout / position**: unchanged — copy header, Generate footer, sidebar
  row action, preview mode button and Media Library row action keep their
  present geometry. No confirmation moves.
- **Size / spacing**: unchanged — copy 34px/0 13px/8px radius; Generate
  Create and accept buttons 38px/0 18px/9px radius; sidebar row action
  `.row-edit` 26px (7px radius); Media Library Remove 36px. No new numbers.
- **Colour / typography**: unchanged. Disabled paints already exist: copy
  opacity .45 (`generate.css`), sidebar `.row-edit` opacity .45 and danger
  accept opacity .5 (`components.css`), Media Library Remove (`generate.css`),
  primary accept on `var(--divider)` with `var(--head-ink)`.
- **States**: enabled and disabled specimens for all five openers and for the
  failed accept on all six surfaces; hover/focus/active reachable only on the
  enabled specimens, keyed on `:disabled`.
- **Motion**: none added.
- **Responsive**: unchanged — no geometry moves at any width.

## Assumptions

- The dirty-name Leave guard counts as the copy confirmation still being
  open; Stay does not unlock.
- A Generate refusal that closes the confirmation unlocks **Create**; a
  network failure that leaves it open does not.
- Focus on close keeps today's shape (Clarify, 2026-12-14).
- `bump: patch` is expected (a user-visible fix, no new capability
  *behaviour* for the product, though the capability tree gains one row to
  describe it); declared at Plan, shown at gate 2.
- The card is already `Ready` from Gate 1; the Gate 2 scope change returns
  the spec to Specify, so it must be accepted again before Plan. The owner
  does not need to re-promote it (it is already past `Ready`).

## Clarifications

### Session 2026-12-14

- Q: Which button should stay disabled until the confirmation dialog closes?
  → A (owner): "both" — pinned by follow-up as **both dialogs' openers plus
  each confirmation's accept button**: a failed accept stays disabled until
  the dialog closes; reopening restores today's gating. This supersedes the
  Specify draft's assumption that accept-button re-enabling was unchanged.
- Q: When a confirmation closes and its opener is enabled again, should focus
  return to the opener button?
  → A (owner): keep today's focus behaviour — unlock only, no focus change.
- Q (Gate 2 change request): how to handle the similar buttons found by the
  survey?
  → A (owner): widen 291 to **design-system confirmations only**; leave the
  five legacy Fomantic delete modals for a later slice.
- No question was skipped. Zero `[NEEDS CLARIFICATION]` markers remain.
