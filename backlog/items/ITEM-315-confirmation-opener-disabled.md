---
id: ITEM-315
status: done
title: 'Confirmation buttons stay enabled while their dialog is open'
type: fix
priority: P2
effort: S
created: 2026-12-14
updated: 2026-12-14
spec: specs/291-confirmation-opener-disabled
branch: fix/291-confirmation-opener-disabled
pr: 745
issue: 741
closed_at: 2026-12-14
closed_reason: merged into develop via #745
bump: patch
release_version: 1.52.0
---

# ITEM-315: Confirmation buttons stay enabled while their dialog is open

## Summary

Pressing **Copy as template** in the Edit modal opens its confirmation, but the
header button behind it stays enabled-looking under the scrim. The Generate
dialog's footer **Create** does the same under its confirmation card: it opens
the summary confirmation and still reads as a live button underneath it. Each
opener should read disabled for exactly as long as its confirmation is open,
and hand back its enabled state when the confirmation closes.

## Notes

- Owner request 2026-12-14, verbatim: "in copy as template and create generate
  confirmation dialog, can you keep the button disabled until the dialog is
  closed?"
- Root cause read in code: the copy opener (`[data-copy-open]`,
  `static/web/editors.js`) is never disabled — the click handler only calls
  `showModal()`. The Generate footer **Create** (`[data-generate-create]`,
  `static/web/generate.js`) is likewise never disabled when the confirmation
  layer is shown. Clarify (2026-12-14) extended the lock to each dialog's
  accept button: after a failed request it stays disabled until the dialog
  closes, instead of re-enabling at once. Both openers already carry disabled
  styling (spec 266's family rules:
  `.editor__copy-btn:disabled` at opacity .45 in `generate.css`;
  `.editor__save:disabled` in `components.css`), so no CSS numbers change.
- Gate 2 requested the same behaviour on similar buttons. Survey found no
  opener already locks correctly; owner scoped the widening to design-system
  confirmations only. Applicable additions: sidebar record delete, preview
  mode switch, Media Library Remove (opener + accept lock) and entry delete
  (accept only). Excluded with reasons: verse delete (opener destroyed, both
  paths reload), OBS media prompt (no button opener, no request); the five
  legacy Fomantic delete modals are parked for a later slice.
- Spec number 291: 290 is claimed by `feat/290-escape-closes-focused-sidebar`
  in another worktree. This slice's branch was momentarily cut as
  `fix/290-confirmation-opener-disabled` and renamed before any commit existed
  when the collision was found in `git worktree list`.

## Acceptance sketch

- Given the confirmation is open, when its opener is inspected, then the opener
  is disabled — the copy header button for as long as the copy confirmation (or
  its Leave guard) is up, the Generate footer **Create** for as long as the
  create confirmation is up.
- Given the confirmation closes by Cancel, Escape, scrim/layer click or Leave,
  when it has closed, then the opener is enabled again and a second open works
  as the first did.
- Given a button press that never opens a confirmation (blank copy name is
  impossible to reach here; a Generate **Create** with no name or date), then
  no button is left disabled.
- Given an accept request fails while its dialog stays open, then the accept
  button stays disabled until the dialog closes; reopening restores today's
  gating. Focus behaviour on close is unchanged.
- Given neighbouring flows (copy accept success, generate accept success,
  dirty-name guard, progress drafts), then their behaviour is unchanged.

## Links

- Spec: [291](../../specs/291-confirmation-opener-disabled/spec.md)
- Related items: ITEM-229 (the copy confirmation is a dialog of its own, spec
  215), ITEM-286/ITEM-288 (copy/generate confirmation accept fixes)
