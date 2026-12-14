# Data Model: Confirmation buttons stay enabled while their dialog is open

**Spec**: `specs/291-confirmation-opener-disabled/spec.md`

No entity, field, schema, endpoint or payload changes. The state is in-browser,
on controls that already exist; the table is the invariant behind FR-001–FR-003.

| Control | Open state | Locked while | Unlocked by | Notes |
| --- | --- | --- | --- | --- |
| `[data-copy-open]` (Edit header) | enabled | copy confirmation open, including under its Leave guard | copy dialog's `close` | Fresh button arrives with each fragment; no lock survives it |
| `[data-copy-accept]` | enabled unless Name blank | request in flight, or this opening failed | next open (name gate reapplied) | Editing Name after failure does not unlock it |
| `[data-generate-create]` | enabled | create confirmation layer shown | `hideConfirm()` on every hide route | `reset()` on fresh open hides layer and unlocks |
| `[data-generate-accept]` | enabled | request in flight, or this opening failed | next open via `showConfirm()` | A refusal that hides the layer also resets on reopen |
| `[data-editor-delete]` (sidebar row) | enabled | delete confirmation open | confirmation close | `trigger` is the single tracked reference; `R70` can force disabled independently |
| Sidebar delete accept `.editor__danger--confirm` | enabled unless reference gate holds | request in flight, or this opening failed | next open | `feedback.setDialogBusy()`'s release must not undo the failure lock |
| `[data-preview-mode]` | enabled | screen-mode popover open | `cancelConfirmation()` | Accept pressed closes the popover first, so opener is already unlocked then |
| `[data-confirm-accept]` (preview) | enabled | request in flight, or this opening failed | next open | `saveBreaks()`'s `finally` must not undo the failure lock |
| `.media-library__remove` (pending file's fresh row button) | enabled | `mediaRemoveDialog` open | every `closeDialog` route | `refresh()` replaces the clicked node, so capture the new one |
| `#mediaConfirmRemove` | enabled | request in flight, or this opening failed | next open | Currently has no busy state; add one |
| Entry delete `[data-confirm-delete]` | enabled | request in flight, or this opening failed | next open (fresh button built by `confirmDelete`) | Its opener is replaced by the confirmation card, so no opener lock applies |

## Excluded controls (unchanged)

| Control | Why excluded |
| --- | --- |
| `[data-verse-delete]` (`songs_verse.js`) | Opener destroyed by `content.innerHTML`; both success and failure reload the page |
| OBS media switch prompt (`obs-dock.js`) | No button opener (raised by display nav/keys) and no request behind its accept |
| Five Fomantic delete modals | Parked by the owner's design-system-only scope choice |

## Invariants

- **Opener disabled ⇔ its applicable confirmation is open.** A copy Leave
  guard over an open confirmation counts as still open; Stay does not unlock.
- **Accept disabled ⇔ in flight, gate holds (copy Name / record reference), or
  this opening already failed once**, resetting on the next open.
- Focus behaviour is unchanged on close: this slice changes `disabled`, not
  focus management (Clarify 2026-12-14, FR-004).
- No server state is touched; all accept endpoints and version guards keep
  their present contracts.

## Not modelled

- Nothing new: every control is already rendered by
  `_editor_form.html`/`_copy_confirm.html`/`_generate_modal.html`, the row
  templates, the preview modal or the Media Library page.
