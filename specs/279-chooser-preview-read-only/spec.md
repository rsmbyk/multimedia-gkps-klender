# Feature Specification: A text option previewed from the Generate chooser is read-only

**Slice**: `specs/279-chooser-preview-read-only`
**Branch**: `feat/279-chooser-preview-read-only`
**Card**: ITEM-303
**Created**: 2026-12-12
**Status**: Accepted
**Input**: "the text preview in chooser modal should be view-only and the text screen split cannot be changed"

The Generate chooser lists a choice's options and offers each a **Preview**. That preview shows
a candidate option, not an entry being edited, so its screen breaks and screen mode must not be
changeable from it: no Add/Remove break rows can act, no screen-mode control can switch the
option's mode, and no save request can be sent. The option's text and its saved/default split
still show, and the Generate modal and chooser stay open behind the preview. An ordinary
multi-line text entry's own preview on the template page keeps its editing affordances: its gaps
are enabled, its screen-mode control is present, and a click can save a new break. An ordinary
single-screen text entry's preview is read-only: its gaps are not editable, its screen-mode
control is hidden, and its footer reads `Single-screen` as a label. This is the boundary the
tatib spec already draws: the chooser is a picking surface (spec 167 FR-015), while the order
view is read-only (FR-013) and ordinary entries on the template page are muted and inert.

This changes `reading/R36` (spec 167) and the preview behaviour documented in spec 069/079. It
does not add a route, view, model field, or colour literal. The read-only state is carried by
the preview source's `data-can-edit="false"`, which the preview dialog already honours by
disabling gaps and hiding the mode control; this slice supplies that flag for the chooser's
option previews, suppresses gap rows for a read-only single-screen option (there is no split
to show), and adds a guard in `saveBreaks` so a read-only split cannot be saved even if a
future caller reaches it.

## User Scenarios & Testing

### US1 — A chooser text option preview is view-only (P1)

**Why this priority**: the owner's request is the whole of it. The operator must be able to see
what an option says and how it splits, without being able to reshape it from the chooser.

**Independent Test**: open a template's Generate chooser, open a text choice, preview each of
its options, and read the preview split: `data-can-edit="false"`, every gap disabled, the
screen-mode control hidden, a read-only mode label visible, the option's text present, and the
Generate modal still open. Repeat for a default multi-line option, a single-screen option and
an option with a saved custom break. Close the preview with Escape and confirm the chooser and
generate modal are still there.

**Acceptance scenarios**

1. **Given** a text choice with a default multi-line option, **when** its Preview opens, **then**
   the text and its default split show, no gap is editable, the mode control is hidden, the
   footer reads `Multi-line`, and the generate modal remains open.
2. **Given** a text choice with a single-screen option, **when** its Preview opens, **then** the
   text shows as one screen, there are no gap rows, no mode control, the footer reads
   `Single-screen`, and the generate modal remains open.
3. **Given** a text choice with an option carrying a saved custom break, **when** its Preview
   opens, **then** the saved break is marked (`Remove break`), the other eligible gaps read
   `Add break`, all are disabled, the footer reads `Custom breaks`, and the generate modal
   remains open.
4. **Given** any of the above previews, **when** Escape is pressed, **then** only the preview
   closes; the chooser layer and the generate modal stay open.

### US2 — An ordinary multi-line text entry preview stays editable (P1)

**Why this priority**: the fix must not leak read-only state to ordinary multi-line entries;
they remain editable for editors in the template and in a service. An ordinary single-screen
entry is read-only (US5).

**Independent Test**: on the same template page, open the preview of an ordinary multi-line text
entry. Read `data-can-edit="true"`, editable gaps greater than zero, gap rows present, and the
screen-mode control present. Click a gap and confirm the ordinary break changes (or, if the e2e
does not drive the save, read the editable state and the existing save/reset app test).

**Acceptance scenarios**

1. **Given** an ordinary multi-line text entry, **when** its Preview opens, **then** its gaps are
   enabled, its footer control is present, and its mode reads `Multi-line` as selected.
2. **Given** an ordinary multi-line text entry viewed by a non-editor, **when** its Preview
   opens, **then** it is read-only (`data-can-edit="false"`), no gap is editable, the mode
   control is hidden, the footer reads `Multi-line`, and no save is sent.

### US3 — A read-only single-screen option has no gap rows (P2)

**Why this priority**: a single-screen option has one screen; showing disabled Add/Remove rows
would imply a split that is not there.

**Independent Test**: preview a single-screen option in the chooser and read the split: no
`[data-break-after]` rows, `data-can-edit="false"`, the footer reads `Single-screen`.

**Acceptance scenarios**

1. **Given** a single-screen option preview, **when** it opens, **then** the split has zero gap
   rows and the footer reads `Single-screen`.

### US4 — Closing the preview leaves the chooser and generate modal intact (P2)

**Why this priority**: the preview is a reading layer over the chooser; Escape must not close
the generate modal or drop the choice.

**Independent Test**: from each read-only preview, press Escape, then confirm the chooser layer
is visible and the generate modal is open. Close the chooser with its own Cancel, close the
generate modal with its own close, and confirm the template page is visible.

**Acceptance scenarios**

1. **Given** a read-only preview, **when** Escape is pressed, **then** the preview closes and
   the chooser and generate modal remain open.
2. **Given** the chooser is open, **when** its Cancel is pressed and then the generate modal's
   close is pressed, **then** both close and the template page is visible.

### US5 — An ordinary single-screen text entry preview is read-only (P1)

**Why this priority**: the owner answered that an ordinary single-screen entry should not be
reshapable from its preview either; the read-only boundary is by entry kind, not by chooser
origin.

**Independent Test**: open the preview of an ordinary single-screen Text entry on the template
page as an editor. Read `data-can-edit="false"`, no editable gap, the mode control hidden, the
footer `Single-screen` label, and no save.

**Acceptance scenarios**

1. **Given** an ordinary single-screen text entry, **when** its Preview opens, **then** any gap
   rows are disabled or absent, the mode control is hidden, the footer reads `Single-screen`,
   and no save is sent.
2. **Given** the same entry viewed by a non-editor, **when** its Preview opens, **then** it is
   read-only with the same single-screen label and no editable gaps.

## Edge Cases

- **When** a viewer (not an editor) opens a text option preview from the chooser, **then** the
  preview is read-only with no editable gaps and a mode label, and no save is sent.
- **When** a text option carries two saved breaks, **then** both are marked `Remove break`, the
  eligible gaps read `Add break`, all are disabled, and the footer reads `Custom breaks`.
- **When** Escape is pressed while the generate modal holds unsaved changes, **then** only the
  preview closes, the modal stays open with its changes, and no write is sent.
- **When** a choice option is not a Text entry (song, passage or media), **then** the chooser
  offers no text preview for it and the existing option behaviour is unchanged.
- **When** an option's text is long or its split has many gaps, **then** the read-only footer
  stays 44.5px and the split scrolls inside the dialog without moving the modal or chooser.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A text option previewed from the Generate chooser SHALL render with `data-can-edit="false"`, every gap disabled, the screen-mode control hidden, and a read-only mode label (`Multi-line`, `Single-screen`, or `Custom breaks`) visible. | `modified: generate` (chooser preview), `modified: reading` (preview source) |
| FR-002 | The read-only preview SHALL show the option's text and its saved/default split: eligible gaps with the saved ones marked, and a single-screen option with no gap rows. | `modified: reading` (preview source), `modified: generate` |
| FR-003 | An ordinary Text entry preview on the template page SHALL remain editable for editors when its mode is multi-line (`data-can-edit="true"`, editable gaps, mode control present), SHALL be read-only for a single-screen entry (`data-can-edit="false"`, no editable gaps, mode control hidden, `Single-screen` label), and SHALL be read-only for viewers (`editor_enabled` false), without regression. | `modified: reading` (preview source), `modified: reading/tatib` (page-level option source flag) |
| FR-004 | The preview SHALL NOT close the generate modal; Escape closes only the preview and returns to the chooser; the chooser's Cancel and the generate modal's close work from there. | `modified: generate`, `modified: reading` |
| FR-005 | `saveBreaks` SHALL refuse to run unless the split is editable, so a read-only split cannot be saved even if a future caller reaches it. No route, server view, model field, colour literal, or layout shift is added. | `modified: reading` (preview JS guard), `modified: generate` |

### Key Entities

- **Chooser option preview source** — the `_preview_src.html` include emitted for a choice
  option in `_generate_modal.html`, with `preview_readonly=1`.
- **Page-level option preview source** — the `_preview_src.html` include in `tatib.html` for a
  page item with `option_of`, with `preview_readonly=item.option_of`.
- **Preview split** — `.preview__split` with `data-screen-breaks`, `data-default-screen-mode`,
  `data-can-edit`, and `[data-break-after]` gap rows.
- **Read-only footer** — `[data-mode-readonly]` label (13px) in the preview footer; the
  `[data-preview-screen-mode]` control is hidden.
- **Save guard** — `saveBreaks` returns early unless `split.dataset.canEdit === 'true'`.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | All three read-only option states pass: default multi-line (2 gap rows, 1 set, `Multi-line`), single-screen (0 gap rows, `Single-screen`), custom `[1]` (3 gap rows, 1 set, `Custom breaks`); each has `data-can-edit="false"`, 0 editable gaps, mode control hidden, read-only label visible, text present, generate modal open. | Playwright in `test_a_chooser_text_preview_is_view_only`; footer heights 44.5px read-only vs 67px editable. |
| SC-002 | Escape from each read-only preview leaves the chooser layer and generate modal open; closing the chooser and generate modal returns to the template page. | Same e2e, per-option Escape and final close assertions. |
| SC-003 | Ordinary multi-line stays editable for editors (`data-can-edit="true"`, editable gaps > 0, gap rows 2, mode control present, footer 67px) and read-only for viewers; ordinary single-screen is read-only (`data-can-edit="false"`, no editable gaps, mode control hidden, footer 44.5px, gap rows disabled or absent). | Same e2e's ordinary-preview blocks, plus the viewer and ordinary single-screen assertions. |
| SC-004 | Existing preview/chooser e2e (`test_escape_closes_the_preview_not_the_dialog_under_it`, `test_the_chooser_shows_a_text_options_words`) and the app preview-permission/ordinary-save tests stay green. | Targeted test run on a throwaway DB; base comparison for the new test. |
| SC-005 | The change touches only the two preview templates, `tatib.html`, one JS guard, the e2e, the spec pack, and the Fold's capability/changelog/version records; no route, server view, model field, payload key or colour literal. | inspection — list the changed files and look for a route, view, model, payload key or colour literal |
| SC-006 | Edge cases pass: viewer chooser read-only/no save; two saved breaks both marked; Escape with unsaved modal changes keeps the modal and sends no write; non-text option has no text preview; long text/many gaps keeps the 44.5px footer and no modal shift. | e2e where the state is reachable; inspection for the non-text/long-text paths |

## UI/UX

Preview: `specs/279-chooser-preview-read-only/preview/index.html` (five panels: read-only
default, read-only custom, read-only single-screen option, editable multi-line, read-only
ordinary single-screen) and the live Tatib template page in the e2e fixture. The live
`/tatib/<pk>/` route serves the template; the static page is the visual baseline.

- **Layout / position**: the preview dialog is unchanged (`min(44rem, calc(100vw - 32px))`,
  max-height `calc(100vh - 48px)`). The footer is centered with `gap: 12px`, `padding:
  12px 22px`, `border-top: 1px solid var(--divider)`. Read-only footer **44.5px** at
  1440×900; editable footer **67px**. The body grows by that difference; the text and split
  geometry are unchanged.
- **Size / spacing**: gap rows are 18px tall (read-only and editable alike). A single-screen
  read-only option has zero gap rows. The read-only label is 13px/1.2; the editable control is
  42px with a 3px inset thumb. No new spacing token.
- **Colour / typography**: the read-only label uses `var(--head-ink)` at 13px; the editable
  control uses `var(--head-ink)`/`var(--active-ink)` and `var(--active-bg)` for the thumb.
  No new colour literal. The gap label is 11px, revealed on hover/focus in the real app.
- **States**: read-only rest (label, disabled gaps, saved gap marked), read-only hover (gap
  label hides, no cursor pointer), editable rest (enabled gaps, control), editable hover/press
  (existing gap/control behaviour), read-only custom (marked saved gap, `Custom breaks` label),
  single-screen read-only option (no gaps, `Single-screen` label), ordinary single-screen entry
  read-only (gaps disabled or absent, control hidden, `Single-screen` label).
- **Motion**: no new motion. The footer swaps its content; the existing 200ms `--ease` applies
  to the control thumb/background only. Reduced motion shows the final state with no additional
  transition.
- **Responsive**: the footer is full width within the dialog; the read-only label fits at
  420px with the 12px padding. The single-screen read-only has no gap rows, so no overflow.
  The editable control is unchanged.

## Assumptions

- The chooser previews a candidate option, not an entry being edited; the option's breaks are
  template data and must not be changed by the generate flow.
- The read-only footer label is acceptable; hiding it entirely would leave the mode implicit
  and differ from viewer previews. If the owner prefers no footer, the slice reopens at Specify.
- The page-level option source is also read-only, so the first source the preview dialog finds
  cannot bypass the chooser's read-only source. An ordinary multi-line entry stays editable;
  an ordinary single-screen entry is read-only, per the owner's Clarify answer.
- Bump `patch` 1.41.2 → 1.41.3: user-visible behavior fix on an existing preview surface, no
  new capability.

## Clarifications

### Session 2026-12-12

- Q: Should the read-only chooser preview footer show a mode label
  (`Multi-line` / `Single-screen` / `Custom breaks`) or no footer at all?
  → A: Keep the read-only mode label (owner, 2026-12-12).
- Q: Should an ordinary single-screen Text entry's gaps remain editable in its preview, or be
  read-only like a single-screen chooser option?
  → A: Make the ordinary single-screen preview read-only too (owner, 2026-12-12).
- Q: Is a static preview assembled from the real modal/split markup and the project's tokens
  acceptable for the Preview stage, or do you want the live Tatib template page?
  → SKIPPED, assumed: static page plus the e2e as real-page evidence (question timed out); reopenable.