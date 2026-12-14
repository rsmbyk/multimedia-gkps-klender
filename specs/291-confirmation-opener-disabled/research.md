# Research: Confirmation buttons stay enabled while their dialog is open

**Spec**: `specs/291-confirmation-opener-disabled/spec.md`
**Unknowns remaining**: 0

## D001 — Copy opener: use the native dialog's `close` event as the one unlock signal

- **Decision**: Disable `[data-copy-open]` in the delegated click path that
  calls `showModal()` in `static/web/editors.js`; re-enable it in a `close`
  listener attached to the copy `<dialog>` alongside the existing `cancel`
  guard. Every dismissal path (Cancel, Escape, scrim, Leave guard's Leave)
  calls `layer.close()` today, so one listener covers all of them; the Leave
  guard's Stay closes only the guard and leaves confirmation — and therefore
  the lock — intact, which is the specified behaviour.
- **Rationale**: Read in `editors.js`: `closeCopyOrGuard()` and the keydown
  path both funnel into `layer.close()`; the copy-leave click handler calls
  `layer.close()` before `copyLeave.close()`; `showCopyLeaveGuard()` never
  closes the confirmation. The layer is re-rendered with the editor fragment,
  so the listener is attached by the existing `attachCopyDialog...` function
  under its `data-copy-guard` marker and re-attached by the existing
  `MutationObserver`.
- **Alternatives considered**: Toggling disabled at each dismissal handler —
  rejected: six call sites, and a future dismissal route silently leaves the
  lock stuck. Tracking the Leave guard's `close` as well — rejected: Stay
  would unlock while the confirmation is still up, breaking FR-001.
- **Provenance**: research (code read of `editors.js` lines 690–862).

## D002 — Generate opener: funnel every layer toggle through show/hide helpers

- **Decision**: In `static/web/generate.js`, add `showConfirm()` /
  `hideConfirm()` helpers that set `confirmLayer.hidden` and disable/enable
  `[data-generate-create]` together. Replace every direct toggle (Create
  press, Cancel, layer backdrop, Escape, `close()`, `attemptClose()`,
  `reset()`, refusal branch). The "no name or no date" early return precedes
  `showConfirm()` and must not disable the button.
- **Rationale**: Read in `generate.js`: the confirmation is a plain layer with
  eight direct `hidden` writes and no single event, so a helper is the only
  way to keep the lock honest across all routes; `reset()` runs on every open
  of a possibly-replaced modal (the in-page swap the file documents), which
  also gives a clean unlocked start.
- **Alternatives considered**: Wiring the lock only into the footer Create
  handler — rejected: Cancel/Escape/backdrop and a fresh open need the unlock;
  a `MutationObserver` on `hidden` — rejected: it would fire for every layer
  in the modal and is a heavier mechanism for the same guarantee.
- **Provenance**: research (code read of `generate.js` lines 24–99, 452–515,
  685–722).

## D003 — Accept buttons: the lock belongs to the *opening*, not the request

- **Decision**: On a failed accept request, do not re-enable the accept button.
  Re-enable it when its confirmation is next opened (copy: reapply today's
  blank-name gate, which the open path already does; generate: `showConfirm()`
  enables it). A successful copy/generate accept navigates away, so no
  unlock is needed there.
- **Rationale**: Owner Clarify 2026-12-14 ("openers + accept buttons"): a
  failed accept must stay disabled until the dialog closes rather than
  re-enabling at once. Tying it to the opening makes one rule cover reopen,
  and keeps the existing in-flight `disabled = true` before `fetch` unchanged.
- **Alternatives considered**: Re-enable on `input` in the Name field —
  rejected: the spec says the lock outranks name gating for that opening, and
  it would let a failed copy be retried without closing. Re-enable on the
  dialog's `close` without touching the open path — workable for copy, but
  inconsistent with the Generate layer, which has no close event; the open
  path is shared by both.
- **Provenance**: owner decision 2026-12-14; code read of the failure branches.

## D004 — No new CSS; browser acceptance covers state and failure routes

- **Decision**: No stylesheet changes — `.editor__copy-btn:disabled` (spec 266
  in `generate.css`) and `.editor__save:disabled` (`components.css`) already
  paint both states. Verification is Playwright (Python) E2E through Django's
  `StaticLiveServerTestCase`: assert `disabled` across the dismissal routes and
  a failed accept, with the request stubbed at the network boundary using
  Playwright route interception (TDD-03/04: substitute only at the process
  boundary; the product code is untouched). Neighbouring copy/generate tests
  stay green.
- **Rationale**: The defect is pure state timing on already-painted buttons.
  The repo declares user-visible acceptance as Playwright E2E, and the exact
  assertions need a real browser to observe disabled state and focus. The
  static preview shows the paint; the E2E shows the timing.
- **Alternatives considered**: Unit tests on the JS strings — rejected: they
  would test implementation text rather than behaviour. Skipping the failure
  case — rejected: the owner's Clarify answer made it a requirement (FR-003,
  SC-004).
- **Provenance**: repo `docs/PROCESS.md` TDD repo block; spec 291 SC-001–004.

## D005 — Sidebar record delete: lock the row opener, keep the accept locked after failure

- **Decision**: In `editors.js`, disable `[data-editor-delete]` (the `trigger`
  the module already tracks) when `openDeleteConfirm()` is called and enable it
  when the confirmation closes; in `submitDelete()`'s catch, drop the implicit
  re-enable that `feedback.setDialogBusy()`'s `release()` performs and keep the
  accept disabled until the next confirmation opens.
- **Rationale**: The row button stays in the DOM behind the native Edit dialog
  (`openDeleteConfirm` replaces only `#editorContent`), so it reads live under
  the scrim. The survey found no existing opener lock; `trigger` is already the
  single reference to the clicked row button. A referenced record that is
  already forced disabled (`reading/R70`) keeps its own gate.
- **Alternatives considered**: Locking every row button — rejected: only the
  clicked opener is behind this confirmation. Deriving the opener from the
  confirmation's form — rejected: the fetched fragment has no back-reference,
  while `trigger` already exists.
- **Provenance**: Gate 2 scope note; code read of `editors.js:436–444,514–566,
  570–579`.

## D006 — Preview mode switch: pair the mode button with its confirmation accept

- **Decision**: In `preview.js`, disable the `[data-preview-mode]` button held
  as `pendingButton` when the popover opens and enable it in
  `cancelConfirmation()` (the single cancel route used by Cancel, scrim,
  Escape and the dialog `cancel`). In `saveBreaks()`, keep the accept disabled
  after a failed save; re-enable `[data-confirm-accept]` when the confirmation
  next opens.
- **Rationale**: The mode buttons remain behind the popover. `cancelConfirmation()`
  is already called before `saveBreaks(null, nextMode)`, so by the time a
  failure lands the confirmation is hidden and the opener is unlocked — the
  persistently disabled accept only matters when the same confirmation is
  reopened.
- **Alternatives considered**: Keeping the accept disabled until the preview
  modal closes — rejected: it would block a legitimate retry in a new
  confirmation; the rule is per opening. Re-enabling in `finally` — rejected:
  that is today's behaviour the owner asked to change.
- **Provenance**: Gate 2 scope note; code read of `preview.js:450–502,602–644,
  687–705`.

## D007 — Media Library Remove: lock the fresh row button and the dialog accept

- **Decision**: In `media-library.js`, capture the clicked Remove button after
  the `refresh()` re-render (the new node for the same sha256), disable it while
  `mediaRemoveDialog` is open, and re-enable it on every `closeDialog` route.
  Disable `#mediaConfirmRemove` for the duration of the delete request and keep
  it disabled after a failed request until the dialog is next opened.
- **Rationale**: `refresh()` at line 143 replaces the clicked button before
  `openDialog()` runs, so a naive `event.target.disabled = true` would lock a
  detached node. The row's fresh button is the one visible behind the scrim.
  The accept currently has no busy state at all; an explicit disabled write is
  needed for both in-flight and post-failure lock.
- **Alternatives considered**: Disabling every row's Remove — rejected: only
  the pending file's row is relevant. Leaving the accept enabled while the
  request runs — rejected: it permits a second delete of the same file.
- **Provenance**: Gate 2 scope note; code read of `media-library.js:139–144,
  237–247,360`.

## D008 — Entry delete and the two exclusions

- **Decision**: In `entries.js`, remove the `deleteButton.disabled = false`
  line from the failed-delete catch; `confirmDelete()` builds a fresh accept
  button on each open, so the lock resets naturally. Do not add an opener lock
  there: `content.innerHTML` replaces the opener with the confirmation card.
  Leave verse delete (`songs_verse.js`) and the OBS media switch prompt
  (`obs-dock.js`) untouched, with the reasons recorded in the spec's Edge Cases.
- **Rationale**: The owner scoped the change to buttons with the same visible
  state defect; where the opener is destroyed or absent there is nothing to
  lock, and the verse-delete failure path reloads the page. The five Fomantic
  modals are parked by the owner's explicit choice.
- **Alternatives considered**: Rebuilding a disabled opener behind the
  confirmation — rejected: it invents a control the product does not render
  today and would move focus geometry. Broadening to all delete flows —
  rejected by the owner's scope answer.
- **Provenance**: Gate 2 scope answer 2026-12-14; code read of
  `entries.js:1751–1821`, `songs_verse.js:285–302`, `obs-dock.js:2863–2908`.

## Open

(empty — Phase 0 exits at zero unknowns)
