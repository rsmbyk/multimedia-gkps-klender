# Feature Specification: Picker menus inside the entry modal get the modal's backdrop

**Slice**: `specs/277-picker-menu-backdrop`
**Branch**: `feat/277-picker-menu-backdrop`
**Card**: ITEM-301
**Created**: 2026-12-11
**Status**: Accepted — gate 2, rev. 3 with exit
**Input**: "can you add similar backdrop as the modal's when a dropdown or filter dropdown opens inside it?"

The entry modal's pickers are popovers in the top layer with a transparent `::backdrop`, so the
book filter and the chapter / verse menus read as panels floating inside the modal rather than
as a layer above the sheet they opened from. This slice paints half the modal's scrim behind every
`.editor__picker-menu`: the same `--backdrop` token at 50% and the same
`modal-backdrop-in` animation as `dialog.editor::backdrop`. The menu's geometry, options and
behaviour are unchanged; only the layer behind it gains the modal's scrim, at half strength.

This slice modifies `reading/R59` (spec 238, modified 2026-11-26 by `244-picker-menu-scrollbar-edge`,
modified 2026-12-10 by `272-open-book-filter-on-new-passage`). R59 covers Book as a search field
and the chapter / verse popovers; the song picker shares the same `.editor__picker-menu` component.

## User Scenarios & Testing

### US1 — A picker menu carries half the modal's scrim (P1)

**Why this priority**: the owner's request is the whole of it; today the menu sits on the modal's
existing scrim with nothing of its own, so the modal reads as a sheet with a transparent panel
inside it. The menu should read as a layer above the modal, but half as strong.

**Independent Test**: open the passage entry modal, open Book and Chapter, and compare the
computed `::backdrop` of the menu with the dialog's `::backdrop`; the menu must be half the
dialog's — same RGB, half alpha — in both themes, and the menu must still close only itself on
Escape or an outside click.

**Acceptance scenarios**
1. **Given** the passage entry modal is open and the Book picker is open, **When** the menu is
   observed, **Then** its `::backdrop` is `rgba(20, 20, 18, .26)` in light and `rgba(0, 0, 0, .34)`
   in dark — the dialog's `.52`/`.68` at half alpha, same RGB (8-bit quantized) — and it uses the
   190ms `modal-backdrop-in` animation.
2. **Given** the Chapter picker is open, **When** the menu is observed, **Then** it carries the
   same half scrim and animation as Book.
3. **Given** the Song picker is open, **When** the menu is observed, **Then** it carries the same
   half scrim and animation, because it uses the same `.editor__picker-menu` rule.
4. **Given** the menu is closed, **When** it is observed, **Then** no backdrop is painted; the
   modal's own scrim is unchanged.

### US2 — Closing a picker leaves the modal open (P2)

**Why this priority**: the new backdrop must not change the picker's existing dismissal; the
modal is a separate layer and must not close when a menu closes.

**Independent Test**: the existing `test_outside_click_closes_only_the_book_menu` and
`test_new_passage_opens_with_the_book_filter_open` stay green; Escape and an outside click close
the menu and leave exactly one open dialog.

**Acceptance scenarios**
1. **Given** a picker is open, **When** Escape is pressed, **Then** the menu closes and the modal
   stays open with its draft unchanged.
2. **Given** a picker is open, **When** the operator clicks outside the menu but inside the modal,
   **Then** the menu closes and the modal stays open.
3. **Given** a picker is open, **When** an option is chosen, **Then** the menu closes and the
   field updates as before.

### US3 — Reduced motion (P3)

**Why this priority**: the backdrop is an entrance animation, and the app already honours
`prefers-reduced-motion` for the modal's own backdrop; the picker must not reintroduce motion.

**Independent Test**: a Playwright context with `reduced_motion="reduce"` opens Book and reports
`animation: none` on the menu's `::backdrop` while the scrim colour is still the dialog's.

**Acceptance scenarios**
1. **Given** `prefers-reduced-motion: reduce`, **When** a picker opens, **Then** the scrim appears
   without the 190ms fade and with the dialog's colour.
2. **Given** no preference, **When** a picker opens, **Then** the scrim fades in with the same
   190ms `modal-backdrop-in` as the modal.

### Edge Cases

- **When** the viewport is narrow, **Then** the menu is capped to the viewport by the existing
  rule; the scrim still covers the whole viewport and the menu box does not change.
- **When** the menu flips above the trigger, **Then** the scrim still covers the viewport and the
  menu box does not change.
- **When** the modal is closed, **Then** there is no picker and no picker backdrop.
- **When** the date calendar opens, **Then** it is out of this slice's scope (it is a calendar,
  not a dropdown or filter) and keeps its current transparent backdrop unless the owner asks for
  the same treatment.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Every `.editor__picker-menu` opened inside the passage entry modal SHALL paint the modal's scrim at half strength behind it. | `modified: reading/R59` |
| FR-002 | The menu's `::backdrop` SHALL be the dialog's scrim at half strength — same RGB, half alpha (`color-mix(in srgb, var(--backdrop) 50%, transparent)`) — in light and dark. | `modified: reading/R59` |
| FR-003 | The menu's `::backdrop` SHALL use `modal-backdrop-in` at 190ms `cubic-bezier(.2,.8,.2,1)` both; the menu panel SHALL share the curve with `modal-in`, and its exit SHALL run `modal-out` on the panel and `modal-backdrop-out` on the scrim while the popover is still open. Under `prefers-reduced-motion: reduce` the menu SHALL NOT animate in either direction. | `modified: reading/R59` |
| FR-004 | The change SHALL be visual only: menu geometry, options, keyboard behaviour, Escape and outside-click dismissal SHALL be unchanged, and the modal SHALL stay open when a menu closes. The exit SHALL keep the popover open until its 190ms animation ends (then `closeMenu` hides it); the trigger switch SHALL close the old menu immediately and open the new one. | `modified: reading/R59` |
| FR-005 | The date calendar and other popovers outside `.editor__picker-menu` SHALL be unchanged. | `modified: reading/R59` |
| FR-006 | The backdrop SHALL NOT add pointer handling; the browser's existing popover dismissal SHALL still close the menu on an outside click. | `modified: reading/R59` |

### Key Entities

- **Picker menu** — the `.editor__picker-menu` popover for Book, Chapter, From verse, To verse or
  Song inside the passage entry modal. It is already `popover="manual"` and positioned by
  `entries.js`; its box and options do not change.
- **Modal scrim** — the dialog's `::backdrop`, painted with `--backdrop` and
  `modal-backdrop-in`; the menu reuses the same two declarations.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | The menu's scrim is half the dialog's in light and dark — same RGB, half alpha — for Book and Chapter (and the Song picker through the same rule). | E2E `tests/e2e/test_entry_pickers.py::EntryPickerE2ETests::test_picker_menu_backdrop_is_half_the_modal_scrim`: asserts alpha is half and RGB same for Book and Chapter in light and dark; red with the full-strength rule (`rgba(20, 20, 18, 0.52)` / `rgba(0, 0, 0, 0.68)`) and green with the half rule (`rgba(20, 20, 18, 0.26)` / `rgba(0, 0, 0, 0.34)`, 8-bit quantized). |
| SC-002 | The picker's dismissal and the modal's stay-open are unchanged. | Existing E2E `test_outside_click_closes_only_the_book_menu` and `test_new_passage_opens_with_the_book_filter_open` stay green; the new test opens/closes menus and leaves exactly one dialog. |
| SC-003 | Reduced motion removes the fade but keeps the half scrim. | Playwright `reduced_motion="reduce"` probe: `::backdrop` reports `animation: none`, `duration: 0s`, and the half scrim colour. |
| SC-004 | The visual region behind the menu is dimmed by half the modal's scrim while the menu panel is unchanged. | Inspection: screenshots before/after in light and dark; measured modal-region luminance dark `7812.6` (no backdrop) → `2638.93` (full, d1d07caa) → `3443.08` (half, rev. 2); light `59765.6` → `33115.9` → `39667.3`. The scrim covers the modal panel, so the drop is not linear in alpha. |
| SC-005 | The exit is the morph the entrance promised: the panel and scrim animate out together, while the popover stays open, then hide. | E2E `tests/e2e/test_entry_pickers.py::EntryPickerE2ETests::test_picker_menu_exit_fades_with_the_modal_curve` samples `::backdrop`/panel opacity and `scale` from before the Escape keypress: an open sample with opacity 0.02–0.7, an open sample with backdrop opacity < 0.7, and an open sample with `scale` < 0.99, then closed. Red with the old instant hide (no open sample); green with `modal-out`/`modal-backdrop-out`. Live 8766 probe: Escape, outside click and chapter switch all pass; reduced motion closes immediately with `animation: none`. |

## UI/UX

Live preview at `http://127.0.0.1:8766/tatib/332/` — open **Add Passage**, then **Book** or
**Chapter**; toggle the rail theme to compare light/dark, and set the OS to reduce motion for
US3. The preview is the worktree's real code path with the patch applied (see
`specs/277-picker-menu-backdrop/preview/README.md`).

Measured at 1440×900, light and dark:

- **Layout / position**: no change to the menu or dialog. Book menu `431 × 462.125` at
  `(502, 429.875)`; dialog `480 × 388.75` at `(480, 255.625)`; the scrim covers the full
  `1440 × 900` viewport. The scrim has no box.
- **Size / spacing**: no change; the menu's rows, padding, radius and scrollport are untouched.
- **Colour / typography**: menu scrim light `rgba(20, 20, 18, .26)`; dark `rgba(0, 0, 0, .34)` —
  half the dialog's `.52`/`.68`, same RGB via `color-mix(in srgb, var(--backdrop) 50%,
  transparent)`. The dialog's own scrim stays full. The menu panel, text and border are unchanged.
- **States**: open — scrim + menu; closed — neither; light / dark; reduced motion — scrim, no
  fade. The menu's own hover / active / focus / selected states are unchanged. An outside click
  or Escape removes the scrim with the menu and leaves the modal open.
- **Motion**: `modal-in`/`modal-out` 190ms `cubic-bezier(.2,.8,.2,1)` on the panel, `modal-backdrop-in`/`modal-backdrop-out` 190ms on the scrim; the exit runs while the popover is open, then `closeMenu` hides it. Reduced motion `animation: none`. The menu and scrim appear together on open; the trigger switch closes the old menu immediately and opens the new one; no added delay.
- **Responsive**: the scrim is the viewport at every width; the menu's existing viewport cap is
  unchanged. No new breakpoint.

## Assumptions

- "Backdrop" means the modal's scrim (`::backdrop` with `--backdrop`), not a solid panel behind
  the menu.
- The change applies to every `.editor__picker-menu` in the entry modal, including the Song
  picker; the date calendar is a calendar, not a dropdown or filter, and is excluded unless the
  owner asks for it.
- The menus are already popovers in the top layer; the browser handles outside-click and Escape,
  so the scrim is visual-only and adds no pointer handling.
- Light and dark follow `--backdrop`; no new token, no new component.
- Bump is `patch` (visual-only, no behaviour change), declared at Plan.
- The slice number is 277: 275 is the dock item-click slice and 276 is the reading keyboard-nav
  branch, both claimed when this opened.

## Clarifications

### Session 2026-12-11

- No question was needed: the request names dropdowns and filter dropdowns; the date calendar is
  a calendar and is recorded as out of scope. No `[NEEDS CLARIFICATION]` marker remains.

## Revision 2026-12-11 — half strength

The owner asked for the picker scrim to be half as strong as the modal's. The rule is now
`color-mix(in srgb, var(--backdrop) 50%, transparent)`, which keeps the RGB and halves the alpha:
computed dark `rgba(0, 0, 0, 0.339216)` against the dialog's `0.68`, light `rgba(20, 20, 18, 0.260784)`
against `0.52` (8-bit quantized). The full-strength version committed at `d1d07caa` is superseded;
its red/green evidence stays in the plan/history as the "before", and the current target is half.
The E2E is renamed `test_picker_menu_backdrop_is_half_the_modal_scrim` and is red with the full
rule, green with the half rule. The live 8766 server serves the half rule; the menu box and the
dismissal behaviour are unchanged.

## Open questions

- None.

### Revision 2026-12-11 — exit morph

The entrance was `modal-in`/half scrim, but the picker closed instantly: `closeMenu` called `hidePopover()` on the Escape/outside click, so the exit had no state. Added the matching exit: `modal-out` (opacity 1→0, scale 1→.97) on the panel and `modal-backdrop-out` (opacity 1→0) on the scrim, both 190ms `cubic-bezier(.2,.8,.2,1)`, while the popover is still open; `closeMenu(menu, false)` adds `.closing`, hides after the animation, and the trigger switch uses `closeMenus(scope, true)` to swap immediately. The panel's `transform-origin` is the trigger (`--picker-origin-x/y` from `placeMenu`), so the scale reads as a morph from the picker. The E2E samples the exit from before the keypress (the old code hid on the keydown); red with the instant hide, green with `modal-out`. Live 8766 probe: Escape, outside click and chapter switch pass; reduced motion closes immediately with `animation: none`. The full-strength `d1d07caa` remains superseded by the half `f6e70a3b`.