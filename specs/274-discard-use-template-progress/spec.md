# Feature Specification: Discard Use template progress from the leave confirmation

**Slice**: `specs/274-discard-use-template-progress`
**Branch**: `feat/274-discard-use-template-progress`
**Created**: 2026-12-11
**Status**: Accepted at gate 1, 2026-12-11
**Input**: "can you add an option on the generate modal's leave confirmation dialog to discard the
changes instead? make it a danger button and put it to the left of cancel button"

This slice modifies `reading/R67` (spec 255, building on `reading/R65`, spec 253). Today the Use
template modal's leave confirmation — shown when a dirty modal is closed by Cancel, backdrop or
Escape — offers **Stay** (keep editing) and **Leave** (close; the progress stays saved on this
browser for seven days). There is no way to abandon a draft: it survives until a successful
Create clears it or the seven-day record expires. This slice adds **Discard** to that one
confirmation: a danger button immediately left of the cancel button (**Stay**), which throws the
saved progress away and closes.

The slice does not change how progress is saved, restored or expired (R65/R67), what **Stay** or
**Leave** do, the draft mark on the Use template button beyond Discard clearing it as Create
does, or anything server-side: the record lives only in this browser's storage.

## User Scenarios & Testing

### US1 — Discard the saved progress instead of leaving (P1)

**Why this priority**: the owner's request is the whole of it; a draft the operator wants gone
currently cannot be removed short of finishing the Create flow or waiting out the seven days.

**Independent Test**: settle a slot in the Use template modal, attempt to close, choose
**Discard**, and observe the modal closed, the browser record gone, the Use template button
unmarked, and a reopen starting empty — while the template itself is unchanged.

**Acceptance scenarios**

1. **Given** a template with settled slots (a live saved record), **When** the operator attempts
   to close by Cancel, backdrop or Escape, **Then** the leave confirmation shows **Discard**, a
   danger button immediately left of **Stay**, followed by **Leave**.
2. **Given** the leave confirmation is open, **When** the operator chooses **Discard**, **Then**
   the saved record for that template is cleared, the modal closes, the Use template button
   loses its draft mark, and reopening that template starts empty (no settled slots, name and
   date at their defaults).
3. **Given** a template with saved progress, **When** the operator chooses **Discard**, **Then**
   another template's saved record is untouched.
4. **Given** the leave confirmation is open, **When** the operator chooses **Discard**, **Then**
   the template (its entries and order) is byte-identical to before, as R67 requires for
   abandoning.

### US2 — Stay and Leave are unchanged (P2)

**Why this priority**: the new option sits beside two established answers; changing either would
silently break the resume flow specs 253/255 settled.

**Independent Test**: settle a slot, attempt to close, choose **Stay** (modal stays, rows stay
settled) and, separately, **Leave** (modal closes, record survives, reopen restores).

**Acceptance scenarios**

1. **Given** the leave confirmation is open, **When** the operator chooses **Stay**, **Then** the
   confirmation closes and the modal stays open with its settled rows intact.
2. **Given** the leave confirmation is open, **When** the operator chooses **Leave**, **Then**
   the modal closes and the saved record survives, so reopening restores the work.
3. **Given** a clean modal (nothing settled, nothing saved), **When** the operator cancels,
   **Then** the modal closes silently and no leave confirmation — Discard included — appears.

### Edge Cases

- **When** the saved record was restored from an earlier session and nothing new was settled in
  this open, **Then** the leave confirmation still appears (the modal is dirty by R65's rule) and
  **Discard** still clears the whole restored record — settled slots, step, name and date alike
  (Clarify, 2026-12-11).
- **When** browser storage refuses writes (private mode, quota), **Then** Discard still closes
  the modal; clearing is best-effort, as saving already is (spec 255).
- **When** Enter is pressed while the leave confirmation is open, **Then** it activates the
  confirmation's primary (**Leave**) wherever focus sits, per the existing Enter contract — even
  when focus is on **Discard** (Clarify, 2026-12-11).
- **When** Escape is pressed with the leave confirmation open, **Then** the confirmation is
  dismissed and the modal stays open, exactly as today; Escape never discards.
- **When** the date/name step (step 2) holds the only changes, **Then** Discard clears them too —
  the record is one record per template, settled slots or not.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The Use template leave confirmation SHALL offer **Discard** in addition to **Stay** and **Leave**, whenever it appears. | `modified: reading/R67` |
| FR-002 | **Discard** SHALL be a danger button (the filled danger face of the button family, spec 266 P2) placed immediately to the left of the cancel button (**Stay**); **Leave** stays in the final, rightmost slot. | `modified: reading/R67` |
| FR-003 | Choosing **Discard** SHALL clear this template's entire saved progress record (settled slots, step, name and date) and close the modal; reopening the template SHALL start empty and the Use template button SHALL lose its draft mark. | `modified: reading/R67` |
| FR-004 | **Stay** and **Leave** SHALL keep their current behaviour; the card's paragraph SHALL keep its seven-day wording and gain one sentence stating that Discard clears the saved progress. | `modified: reading/R67` |
| FR-005 | Discarding SHALL affect only the template being generated and SHALL leave the template itself unchanged. | `modified: reading/R67` |
| FR-006 | A clean modal SHALL still close without any confirmation. | `modified: reading/R65` |

### Key Entities

- **Saved progress record** — the per-template browser record of spec 255 (`gkps:generate:<id>`,
  version 2: settled slots, step, name, date, `savedAt`). Discard removes this template's record;
  its shape, seven-day expiry and restore rules do not change.
- **Leave confirmation** — the Generate modal's `[data-generate-leave]` card, shown by Cancel,
  backdrop and Escape on a dirty modal. Its answers become **Discard · Stay · Leave**.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Discard clears the draft: record gone, modal closed, reopen empty, draft mark gone. | E2E in `tests/e2e/test_use_template_progress.py`: settle a slot, cancel, click Discard, assert the record is `None`, the modal hidden, and a reopen shows 0 settled rows. |
| SC-002 | Discard is a danger button left of the cancel button. | The same E2E asserts the Discard button carries the danger-confirm face (filled `--danger`), and its box starts left of Stay's box. |
| SC-003 | Stay and Leave are unchanged; a clean modal still closes silently. | The existing spec 255/253 E2E modules (`test_use_template_progress`, `test_use_template_progress_persist`) stay green, apart from any failure also present on unmodified `develop`, which must be named, not fixed silently. |
| SC-004 | The template is untouched by discarding. | E2E asserts the template's entries are identical before and after a discard (the existing byte-identical checks extended to this path). |

## UI/UX

The preview at `specs/274-discard-use-template-progress/preview/index.html` is an existing-screen
static preview: the real leave card (`_generate_modal.html` `[data-generate-leave]`) with the
real classes, tokens and geometry, plus the one new button. The card behind it (the Generate
modal) is shown dimmed as the product shows it; nothing fetches, so a static preview can show
what this slice changes.

Measured from the project's own CSS (`components.css` confirm card, `generate.css` P2 danger):

- **Layout / position**: card width `min(448px, 100%)`, padding `22px 22px 20px`, radius `14px`,
  centred over the dimmed Generate modal. The action row is right-aligned (`justify-content:
  flex-end`, `gap: 8px`) and reads **Discard · Stay · Leave** left to right; Discard is
  immediately left of Stay (the cancel button), 8px gap, no spacer.
- **Size / spacing**: all three buttons share the confirmations' box — height `38px`, padding
  `0 18px`, radius `9px`, font `600 13.5px/1`. Title `650 18px/1.25` with `14px` bottom margin;
  the seven-day copy stays `13.5px` head-ink.
- **Colour / typography**: Discard uses the filled danger face (`.editor__danger--confirm`):
  background `--danger` (`#B3261E` light / `#FF9E9A` dark), ink `--danger-ink` (`#FFFFFF` /
  `#0D1838`), hover `--danger-hover`, press `--danger-press`. Stay keeps the cancel face
  (1px `--divider`, transparent, `--ink`); Leave keeps the filled primary (`--active-bg`).
- **States**: rest · hover (danger lifts to `--danger-hover`) · active/press (`--danger-press`)
  · focus-visible (2px `--focus` outline, 2px offset) · disabled does not occur (the button is
  never disabled while the card is open). The card's own states (open, dismissed by Escape or
  scrim click) are unchanged from today.
- **Motion**: none new; the modal's existing 150ms close runs as it does for Leave.
- **Copy**: the paragraph reads "Your progress is saved on this browser for seven days. Discard
  clears the saved progress. Reopen **<template>** to pick up where you left off." (Clarify,
  2026-12-11: the owner chose the added sentence over the label alone.)
- **Responsive**: the card is `min(448px, 100%)` inside the layer's 24px padding, so at narrow
  widths the three 38px buttons keep their 8px gaps and shrink only by their content; no wrap
  rule is added by this slice.

## Assumptions

- "Discard the changes" means the saved progress goes away, not merely that the modal closes —
  closing without discarding is exactly what **Leave** already does, so a Discard that kept the
  record would be a duplicate button. Clarify confirmed the whole record goes.
- The cancel button the owner means is **Stay**: it is the leave card's `editor__cancel` button
  and the only cancel-role answer in that card.
- Discard appears exactly when the leave confirmation appears (dirty modal closed by Cancel,
  backdrop or Escape); there is no separate discard affordance on the Generate modal itself.
- Storage failure stays best-effort: if the browser refuses storage, Discard still closes.
- Bump is declared at Plan (VER-03); the card is `ITEM-293`, the slice `274` — 272 and 273 were
  already claimed by in-flight branches when this slice opened, so 274 is the next free number.

## Clarifications

### Session 2026-12-11

- Q: Does Discard clear the entire saved record (settled slots, step, name and date) or only
  this session's changes? → A: Clear the whole record.
- Q: Does Enter still activate Leave (the confirmation's primary) even when Discard is focused?
  → A: Enter stays Leave.
- Q: Is the seven-day paragraph kept word-for-word, or does it gain a Discard sentence?
  → A: Add a Discard sentence ("Discard clears the saved progress.").
- Close-out: every Specify marker is resolved above; zero clarification markers remain, no
  question was skipped, and no statement contradicts another.

## Open questions

- None.
