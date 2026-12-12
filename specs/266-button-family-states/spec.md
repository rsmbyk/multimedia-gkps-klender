# Feature Specification: UI consistency revamp — sequential previews

**Slice**: `specs/266-button-family-states`
**Branch**: `feat/266-button-family-states`
**Created**: 2026-11-30
**Status**: Draft
**Input**: "make the UI and UX feels and looks consistent across the site"; scope confirmed as one
umbrella spec covering buttons, modals, list borders and centering; then narrowed at the owner's
request to one preview at a time, starting with primary filled actions.

**Gate protocol**: This is one spec with four task phases and a sequential preview queue. Each
preview is approved separately. Approval of a preview records acceptance of that phase's numbers;
it is not gate-1 acceptance of the whole spec and does not authorize implementation. Gate 1 occurs
after all queued previews are accepted.

## Preview queue

| # | Preview | Covers | Status |
| --- | --- | --- | --- |
| P1 | Primary filled actions | All 26 non-legacy filled-primary occurrences, grouped by selector/role; same face with rest, hover, pressed and disabled states | Approved and implemented |
| P2 | Danger buttons | 14 controls in three categories: delete confirmation dialog, icon-only row, regular text delete | Approved and implemented |
| P3 | Secondary / outline buttons + Generate revision | 13 outlined roles in two faces — owed (Set, Choose) as primary outlines, settled (Edit, Change) as neutral outlines with a pencil — with the entry row's Preview/Edit as outline members and its Delete as a danger member, plus the revised Generate fill-in/chooser interaction | Approved and implemented: all thirteen roles, the four Generate row actions and the entry row controls in `generate.css`/`components.css` |
| P4 | Modal grammar | radii, hairline/shadow, header/footer rules, action order, overlay and nesting, form empty/dirty and leave confirm, motion | Approved and implemented (owner, 2026-12-10) |
| P5 | List borders | between-row separator only; first/last visible rows have 0px | Review — preview `list-borders.html`; the five trailing-rule fixes and D2 (media-file rule now `--divider`) are implemented; D1 (sidebar keeps whitespace separation) decided |
| P6 | Centring | book number/shortcut and dock date at 1920×1080 and 1920×1200 | Draft — number −1px and "other" +1px measured; abbr hidden (0 height); dock not reached; no nudges applied |

## User Scenarios & Testing

### US1 — Buttons of the same family look the same (P1)

**Why this priority**: the first preview now covers every non-legacy filled-primary occurrence, not only four representatives.

**Independent Test**: measure every card in the preview on its real page and compare face, radius, type and the four states against the P1 contract.

**Acceptance scenarios**

1. **Given** any P1 card **When** measured **Then** it keeps its contextual box, radius and type, and
   uses a 9px-equivalent active-bg face, `--active-bg`/`--active-ink` rest pair and the shared
   rest/hover/pressed/disabled contract.
2. **Given** Search or Project **When** measured **Then** its contextual type and glyph stay: Search
   a 20px glyph, Project 13px/600 with a 15px glyph. Save/Next use 13.5px/600 sans.
3. **Given** any member is pressed **When** `:active` applies **Then** a tokenized highlight wash is
   painted with no scale, movement or glyph resize. No pressed-up or released state is part of this
   contract.

### US2 — Remaining button families follow the same state contract (P1)

**Why this priority**: same family/type must read the same across the site, but one family is
approved at a time to keep review manageable.

**Independent Test**: each queued family has its own preview and its own computed-style probe.

**Acceptance scenarios**

1. **Given** a family preview is approved **When** its phase is implemented **Then** that family's
   members share the approved box, radius, type and rest/hover/pressed/disabled states.
2. **Given** a pinned role (rail, row edit/delete, round play, projector HUD) **When** measured
   **Then** its accepted geometry and palette stay unchanged unless its own preview supersedes them.

### US3 — Modals share one grammar (P1)

**Why this priority**: editor, preview, media, generate, copy-confirm and nested dialogs differ in
radius, header/footer rules, action placement, overlay behavior, shadows and motion.

**Independent Test**: P3 preview and a computed-style probe across the named dialogs.

**Acceptance scenarios**

1. **Given** a top-level sheet **When** measured **Then** it uses the approved radius, hairline and
   shadow; nested cards use the approved card tier.
2. **Given** header/footer and dismiss controls **When** exercised **Then** the approved rule,
   action order, one-layer dismissal and motion recipe hold.

### US4 — List separators sit only between rows (P1)

**Why this priority**: several lists paint a trailing border on the last row and some a rule before
the first visible row.

**Independent Test**: P5 preview and a border probe on first/middle/last visible rows.

**Acceptance scenarios**

1. **Given** a named list **When** borders are read **Then** first and last visible rows have 0px
   separator and middle boundaries have the approved 1px rule.

### US5 — Centring does not depend on viewport height (P2)

**Why this priority**: owner sees different centring at 1920×1200 and 1920×1080.

**Independent Test**: P5 preview and a centre-offset probe at both heights.

**Acceptance scenarios**

1. **Given** a book row and dock service row at either height **When** measured **Then** the number,
   shortcut and date offsets match the approved values.

### US6 — Form modals: disabled primary and dirty-leave confirmation (P4)

**Why this priority**: a form modal must not offer Save/Next for an empty or untouched form, and must
not lose edits on an ordinary close.

**Independent Test**: the P4 demo's parent/child form states, the Leave/Stay flow, and the computed
`disabled`/opacity of the primary.

**Acceptance scenarios**

1. **Given** a form modal opens empty, or with no edits since it opened, **when** the primary action
   is inspected, **then** it is disabled (opacity .42, no activation) — Save/Next.
2. **Given** the user makes any edit, **when** the primary is inspected, **then** it enables; an edit
   that returns the field to its original text still counts as an edit.
3. **Given** the form is dirty and the user closes via Close, Escape or the scrim, **when** the leave
   confirmation opens, **then** Leave discards and closes that form (the parent closes the page; a
   nested form closes and returns to the parent), Stay returns to the form; Escape/scrim on the leave
   stays.
4. **Given** the leave confirmation is open, **when** Enter is pressed, **then** it activates the
   primary (Leave) per the confirmation rule; Stay is the safe secondary.

### Edge Cases

- **When** a search field holds its 44px icon button **Then** the 56px field geometry stays unchanged.
- **When** Project carries the saved-draft dot **Then** the dot keeps its 7px/3px position.
- **When** a modal layer is busy **Then** dismissal stays blocked as today.
- **When** a hidden list row is last in the DOM **Then** the separator follows the last visible row.
- **When** reduced motion is requested **Then** no press movement is introduced and modal motion follows the user preference.

## Requirements

### Functional

| ID | Requirement | Capability | Phase |
| --- | --- | --- | --- |
| FR-001 | Search, Project, Save and Next SHALL keep their contextual sizes — Search 44×44, Project 34px/13px/15px glyph, Save and Next 38px — and share a 9px radius, 1px `--active-bg` border, `--active-bg` face and `--active-ink` ink. | `new: button-family` | P1 |
| FR-002 | Every approved button family SHALL define rest, hover, pressed-down highlight wash (no scale/move) and disabled opacity. No pressed-up or released state SHALL be added. | `new: button-family` | P1–P2 |
| FR-003 | Pinned roles SHALL keep their accepted geometry unless their own preview supersedes it. | `modified: reading`, `modified: dock`, `modified: projector` | P1–P2 |
| FR-004 | Modals SHALL follow the P3-approved frame tiers, header/footer rules, action order, overlay behavior and motion. | `new: ui-consistency` | P3 |
| FR-005 | List separators SHALL follow the P4-approved between-visible-rows rule; group dividers stay group-owned. | `new: ui-consistency` | P4 |
| FR-006 | Centring SHALL follow the P5-approved offsets at 1920×1080 and 1920×1200. | `new: ui-consistency` | P5 |
| FR-007 | The umbrella SHALL add no colour literal, route or server view; template changes are limited to approved action order/list wrappers. | `new: ui-consistency` | all |
| FR-008 | No phase SHALL be implemented until its preview is approved; gate 1 waits for all queued previews. | `new: ui-consistency` | process |
| FR-009 | The Generate footer Next button SHALL carry `.editor__save` as its face class while retaining `.generate__next` as its JS hook; its size, radius and label stay unchanged. | `modified: generate` | P1 |
| FR-010 | Every P1 control SHALL use text `font-weight: 600` in every state and SVG `stroke-width: 1.8px` at rest/press. Hover SHALL add paint-only `-webkit-text-stroke: .2px currentColor` and raise SVG strokes to `2px`; press SHALL reset both to base. The three dialog buttons SHALL use `.3px`, `-.59px` and `-.25px` tracking respectively to preserve their original widths. No font metrics or box size SHALL change. | `new: button-family` | P1 |
| FR-011 | The unsupported-file OK, Media Library Save setting and Tata Ibadah media Close buttons SHALL carry `.editor__save` as their face class while retaining `#mediaErrorClose`, `#mediaSaveSettings` and `[data-transfer-close]` as JS hooks; their labels, dialog placement, 38px height and 9px radius stay unchanged. They SHALL be grouped with the editor-save actions in the P1 preview. | `modified: media` | P1 |
| FR-012 | The preview-mode Switch &amp; remove button SHALL carry `.editor__save` as its face class while retaining `data-confirm-accept` as its JS hook. It SHALL use the editor face — 38px height, 0 18px padding, 9px radius and 600 13.5px/1 sans — and be grouped with the editor-save actions in the P1 preview. | `modified: preview` | P1 |
| FR-013 | The stale-page Reload SHALL become an icon-only filled-primary button in Utility actions: 30×30px, 8px radius, 16px refresh SVG (`1.8px` stroke at rest/press, `2px` on hover), `data-freshness-reload`, `aria-label="Reload"` and `title="Reload"`. It SHALL keep the shared P1 fill and states and stay counted as a filled-primary occurrence. | `modified: reading` | P1 |
| FR-014 | Superseded by FR-019 for the Generate Choose, Set and chooser buttons. | `modified: generate` | P1 |
| FR-015 | A filled-primary face SHALL appear only in these five placements: modal/dialog main action; page's main action; sidebar add; file upload; icon-only utility. Any other use SHALL move to a different family unless a strong rationale is recorded in this spec and on the P1 card. The three Generate actions are admitted as modal row commits under the first placement with that rationale. | `new: button-family` | P1 |
| FR-019 | Both Generate row actions still owed — **Choose** on a choice row and **Set** on a fill-in row — SHALL keep the outlined shape but carry the primary colour on their 1px border and label (`--active-bg`, transparent fill), so the work still owed reads as an action; hover and press use 12% and 22% `--active-bg` washes with no size change, and disabled is the same outline at opacity `.45`. A settled row SHALL read on the neutral outlined face (`--divider` border, `--ink` label) and carry a 12px pencil glyph in its own `currentColor` before the label: a settled **fill-in** reads `Edit` (it opens the field) and a settled **choice** reads `Change` (it reopens the chooser). The label text stays exactly its word. Each chooser option row SHALL be selectable with no per-row Choose button; the chooser footer gains one Confirm button after Cancel. A fixed row — an entry that is not a fill-in or a choice — SHALL be dimmed as reference rather than work: the entry list SHALL begin flush under the header's bottom rule, with no padding or gap between them, and every separator in the list SHALL be the same `1px --divider` rule — between two fixed rows, between two slots, between a fixed row and a slot, and at the footer — with no rule above the first row and none below the last; nothing in the list may be faded at the row level, because that would dim the rule a row shares with its neighbour. Its `opacity: .52` mute SHALL sit on the row's content, never on the row itself — opacity on the row would dim the `--divider` separator it shares with its neighbour and the rows would run together — and it SHALL sit on a slight recessed band mixed from `--ink` at 4%, so a page of them separates from the live slot rows in both themes while staying clearly quieter than the 8% hover wash. Unsettled fill-in rows SHALL carry the `--danger-wash` tint, and every Generate entry row SHALL answer the pointer: an unsettled row deepens its own danger wash (12% to 20%), a settled row takes the neutral `--icon-hover-bg` wash, and neither changes the neighbouring rows. The chooser SHALL NOT use a danger tint: the already-chosen option carries the accent bar and its name in the accent ink (FR-021), and the pending selected option carries the active tint; the two states stay visually distinct. Existing `data-choose-pick` values, Preview buttons and slot keys SHALL be retained in the implementation mapping. | `modified: generate` | P3 revision |
| FR-016 | The P2 danger preview SHALL cover 14 non-legacy destructive controls in three categories: delete confirmation dialog (seven final buttons), icon-only row button (six rows using the Media Library remove-file icon, including service entry and legacy row deletes) and regular text delete button (the one trigger that opens a confirmation). Fomantic `.ui.red.button` legacy modals and danger-coloured text/status icons are excluded. | `new: button-family` | P2 |
| FR-017 | Every P2 control SHALL keep its contextual box and use one shared danger state contract: the seven final confirmations use one danger-filled face; the six icon-only row buttons and the one regular text trigger use one outlined danger face. The icon-only row category uses the Media Library 24-viewBox remove-file icon; each glyph matches its surrounding controls: 13px in the 26px sidebar and the 27×25px narrow-pane entry boxes, 20px in the 36px file-row box; entry controls keep their labels and sibling padding at >=700px of stage pane (spec 140). The sidebar row actions SHALL share one 66×34px backing (`--canvas`, 1px `--divider`, 9px radius, 3px inset) revealed with the buttons; the buttons themselves stay transparent. Hover SHALL lift the filled face and use a 20–24% wash on outline faces; press SHALL drop the filled face and use a 30% wash. Text weight stays `600`, SVG strokes `1.8px → 2px → 1.8px`, with paint-only `.2px` text stroke on hover; no scale or movement. Disabled SHALL be opacity `.45`, except the pinned `.editor__delete:disabled` neutral face. |
| FR-018 | A delete/remove confirmation button SHALL name the entity it deletes or removes in its visible label; a bare `Delete` or `Remove` SHALL not be used. The generated verse confirmation is previewed as `Delete verse`; the Media Library confirmation remains `Remove file`. | `new: button-family` | P2 |
| FR-023 | Every control that makes a fill-in or a choice SHALL wear one shared "still to be filled" face, so the work still owed stands out from the plain kinds beside it: a dashed border of `color-mix(in srgb, var(--focus) 42%, var(--divider))`, `--focus` ink and a `--focus` glyph, at weight `600`. The members are the insert row's `+ Fill-in` and `+ Choice`, `+ Add option` inside a choice row, `Add verse` on a song page (header and empty-song invitation), and the two slot tiles in the empty service/template invitation. Box, radius and size stay contextual — the invitation's tiles stay 52px squares. Hover SHALL keep the dashes and deepen toward `--focus` rather than turning solid, since solid redraws an insert control as a plain one at the moment the pointer finds it; the fill stays opaque over the insertion line (spec 142). Press SHALL keep the dashes and take a wash of the family's own ink — 14% for the owed face, 14% `--focus` for an owed invitation tile — so the button answers the pointer as well as the hover. The plain kinds (`+ Text`, `+ Song`, `+ Passage`, `+ Media`) SHALL keep the quiet `--divider` border, `--head-ink` and weight `500`, so the two groups stay distinguishable. | `modified: reading` | P3 revision |
| FR-024 | The Media Library toolbar SHALL read as one family: the icon-only action buttons and the Sort button SHALL share the outline face — transparent fill, 1px `--divider` border, `--ink`, weight `600` and the sans face — with an `--icon-hover-bg` hover and `--focus` border, a 12% ink press wash and opacity `.45` disabled. The icon buttons' former `--canvas` fill SHALL NOT return: it painted the canvas on a canvas host, so it showed nothing while making the toolbar look like two families. The file-type filter pills SHALL keep their 999px radius and their `aria-pressed` accent fill, because the pill announces a choice rather than an action, and SHALL gain only the shared weight, sans face and press and disabled states; their 30px height SHALL stay fixed so the heavier face cannot grow the filter row. A **chosen** pill SHALL still answer the pointer: hover SHALL lift its own accent with `--p-hover` and press SHALL drop it with `--p-press`, keeping `--active-ink` and the accent border throughout, so it never takes the unchosen pill's neutral wash and never loses the state that says it is already chosen. | `modified: media` | P3 revision |
| FR-025 | The sidebar row's Edit and Delete icons SHALL be one family: one 26px box, 7px radius, the same reveal on row hover, and weight `600` in the sans face, so only the colour separates them — Delete keeps `--danger`, Edit keeps `--head-ink`. Their glyphs are drawn on different viewBoxes (20 and 24), so each SHALL carry the stroke-width that renders at the same on-screen weight (~1px), rather than one declared value that lands lighter on one than the other. Each SHALL also draw at the same **size**: the pencil's path fills less of its viewBox than the bin's, so its box is sized until the mark it draws matches, not merely its stroke. Edit SHALL be an outlined button on the same terms as the bin — an `--icon-hover-bg` wash with a `--focus` border on hover, a 22% ink press wash, `.45` disabled — because a pencil that sits inert beside a bin that reacts is the same two-families fault one layer down. The press wash SHALL be deep enough to read as a step below the hover: at 12% the two states sat about ten RGB levels apart at 26px and were indistinguishable, so the step is the thing being specified, not the number. The transparent reset that keeps the shared backing visible SHALL be scoped to rest, so it cannot swallow those states. The verse pencil (`.v__edit`, a 20px control in the verse gutter) SHALL carry the same three states at its own scale — an `--icon-hover-bg` wash on hover, a 12% `--ink` wash on press, and `.45` disabled — keeping its bare shape, because a pencil whose press reads as its hover gives no confirmation that the click landed. | `modified: reading` | P3 revision |
| FR-022 | The entry row's Preview and Edit SHALL be members of the outline family: the same box, 8px radius, weight `600` and 1px `--divider` border, `--head-ink` ink, `--icon-hover-bg` hover with a `--focus` border, a 12% `--ink` press wash and opacity `.45` disabled. Its Delete SHALL be a member of the danger family and keep the danger face — `--danger` ink, `--danger-wash` hover, `--danger-press-wash` press, `.45` disabled. The three SHALL agree on box, radius and weight, and differ only in family colour. | `modified: reading` | P3 revision |
| FR-020 | The Generate title SHALL have no bottom separator and no bottom padding before the `From template` line, leaving an ~11px text gap; the step-to-title gap SHALL be 26px, matching the header side inset, and the `From template`-to-divider gap SHALL be 12px. The entry list SHALL span the modal width with no outer side or bottom margin, while its content SHALL take the **same 26px side inset as the header and footer**, narrowing to 16px at the <=520px breakpoint. The inset sits on each row, never on `.generate__body`, so a row's tint always runs edge to edge; the step-2 form, which has no rows, takes its 16px on the body, so a row's mark, text and action line up with the title and the footer buttons. Fixed and slot rows SHALL carry a 12px gap between the shared 32px mark/icon column and their text. Fill-in and choice rows SHALL carry the shared `.slot__mark` in a 32px column shared with fixed icons, vertically centred, with the plus mark for fill-in and the target mark for choice. | `modified: generate` | P3 revision |
| FR-021 | A Generate chooser's option rows SHALL show a pointer cursor over the whole row, because the row itself is the control rather than only the Preview button inside it. The already-chosen option SHALL be marked without a badge or a tick box: a 3px `--active-bg` bar runs the row's full inner height down its left edge, inside the 1px border and clipped by the row's own corner rounding, and the option's own name takes the `--active-bg` ink at weight 700. A hovered option row SHALL be highlighted with an `--icon-hover-bg` wash and a `--focus` border, so the operator can see which row a click will land on and the affordance is not only the cursor. A selected row SHALL keep its own stronger `--active-flash` tint and `--active-bg` border while hovered; a chosen row SHALL take the wash without losing its accent bar. The pending selection SHALL keep its distinct tinted row, and Confirm SHALL enable only once a row is selected. Press ownership: a press on the row itself gives the row the pressed wash; a press on the Preview button inside it gives only the Preview button the wash, never the row. | `modified: generate` | P3 revision |
| FR-026 | Every media play control — the audio player's 48px circle, the video overlay's 58px circle and the video control's 34px circle in the reading Preview, and the projector's 48px audio and 58px video circles — SHALL share one state contract: a filled rest face, a lighter hover, a pressed-down tint deeper than hover, no scale or movement on press, and a box that is identical in every state. The reading audio play keeps the filled-primary face because the page is a light canvas; the video plays and the projector plays keep the neutral grey because their stages are dark. Hover SHALL be a background change only; press SHALL be a deeper background, never a scale. On the reading buttons, disabled SHALL be opacity `.45`. The projector's two plays previously scaled to `.94` on press and used a slightly different hover grey from the reading video's; all five grey controls SHALL converge on `#68635b` hover and `#45433d` press with no transform, and the reading audio play's press SHALL be a darker tint than its hover. | `modified: reading`, `modified: projector` | P3 revision |

### Key Entities

- **Preview queue** — five sequential approvals inside one spec and one branch.
- **Primary filled control** — Search, Project, Save or Next, with the P1 contract.
- **Pinned role** — rail, row edit/delete, round play and projector HUD controls.
- **Modal layer** — native dialog, fixed window confirm, in-dialog card, popout or display sheet.
- **List separator** — the rule between two consecutive visible rows in a group.
- **Centred child** — an icon/number/shortcut/date compared with its host box.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Each approved preview has a dated acceptance marker before its phase is implemented. | Spec Clarifications / preview log. |
| SC-002 | P1 controls keep their contextual boxes (44×44 / 34px / 38px / 38px), 9px radius, 1px face and their own type/glyph sizes on real pages. | Playwright probe. |
| SC-003 | Press changes face only; box, font and glyph size stay identical. | CDP-forced `:active` probe. |
| SC-004 | Later phases meet the numbers in their own approved previews. | Per-phase browser probes. |
| SC-005 | No new colour literal, route or server view. | `git diff` inspection. |

## UI/UX

P1 preview at `specs/266-button-family-states/preview/index.html` is Ready for approval. It uses
real markup and base CSS frozen at `5c8163af`.

- **P1 layout / position**: Search stays in the 56px field; Project keeps header slot and draft dot;
  Save its editor action row; Next its Generate footer. No movement on press.
- **P1 size / spacing**: sizes follow the slot: Search stays **44×44** in the 56px field, Project
  stays **34px / 13px / 15px glyph** in the header, Save and Next stay **38px** in their action
  rows. Radius **9px** and a **1px active-bg border** are shared; no control is resized to a
  family-wide number.
- **P1 colour / typography**: no new colours; rest active-bg/active-ink; hover is theme-derived —
  dark `color-mix(in srgb, active-bg 70%, ink)` (`#7C9CF0` → `#A0B6EF`, 8.66:1 white-text
  contrast), light `color-mix(in srgb, active-bg 85%, canvas)` (`#1C5C3C` → `#3D7357`, 5.54:1
  white-text contrast); press drops toward the canvas — dark `color-mix(in srgb, active-bg 85%,
  canvas)` (`#6C87CE`, 4.98:1 with `--active-ink`), light `color-mix(in srgb, active-bg 55%, ink)`
  (`#1D412E`, 11.36:1); disabled opacity 0.45. Hover thickens Project/Save/Next text with a
  paint-only `0.2px -webkit-text-stroke` on labelled controls and SVG stroke `1.8px → 2px` on
  icon-bearing controls; press resets both to base. Text weight is consistently `600` on every P1
  control; the three dialog buttons use `.3px`, `-.59px` / `-.25px` tracking to restore their
  original widths after the face change. The unsupported-file OK, Media Library Save setting
  and Tata Ibadah media Close buttons carry `.editor__save` as their face class and keep their ID /
  data hooks. Switch &amp; remove carries `.editor__save` and keeps `data-confirm-accept`. Reload is an
  icon-only filled primary: 30×30/r8, 16px refresh glyph, shared P1 fill and states. The three
  Generate actions use the normal 38px/r9 filled button. Each P1 card declares one of five allowed
  placements; a filled-primary outside them needs a recorded strong argument. Type is contextual:
  Search glyph 20px, Project 600 13px/1, Save/Next 600 13.5px/1.35 sans.
- **P1 states**: rest · hover (face lift plus subtle heavier label/icon) · pressed-down tint with
  normal label/icon weight and no movement · disabled. No pressed-up state.
  P1 preview groups the occurrences by CSS class/type, with one real button per non-legacy occurrence;
  its four review labels force those states on that single button for static inspection. The preview
  has a CSS-only dark/light toggle.
- **P2 states**: the seven final confirmations share one danger-filled face (`--danger`/`--danger-ink`);
  the six icon-only row buttons and one regular text trigger share one outlined face (transparent,
  danger ink, divider border): dark hover `#FFC1BF`, press `#C77B78`; light hover `#BB463E`, press
  `#8E1D18`; outline wash 14%/24% dark and 12%/20% light. All 14 controls stay box-stable across the
  four states; disabled opacity is `.45` except the pinned neutral `.editor__delete:disabled`.
- **P2 categories**: delete confirmation dialog button, icon-only row button, regular text delete
  button. The icon-only row category includes service entry and legacy row deletes and uses the Media
  Library remove-file icon, drawn at the surrounding glyph size: 13px in the 26px sidebar and 27×25px narrow-pane entry row buttons, 20px in the 36px file-row button; entry labels return and buttons take their siblings' labelled padding at >=700px of stage pane. The shared face and path do not change.
  Every final confirmation names its entity; the generated verse confirmation reads `Delete verse`.
- **P3 Generate row actions**: the row actions are distinguished by face, not only by label.
  **Choose** and **Set** (work still owed) keep the outline shape with a transparent fill and
  carry the primary colour on their 1px border and label; hover uses a 12% `--active-bg` wash,
  press 22%, disabled the same outline at opacity `.45`, all box-stable. A settled row reads on the
  neutral outline — `--divider` border, `--ink` label — with a 12px pencil glyph in its own
  `currentColor` before the label: a settled **fill-in** reads **Edit**, a settled **choice** reads
  `Change`. Labels stay exactly their word; the pencil is decorative and `aria-hidden` by
  construction (a CSS `::before` mask).
- **Later phases**: numbers appear in their own previews before approval; this spec does not freeze them early.
- **Motion**: no press movement; colour transitions use existing `var(--ease)`; modal motion set in P3.

## Assumptions

- One spec travels with four task phases and five sequential previews, as the owner requested.
- Gate 1 is after all queued previews are accepted; a single preview approval is not implementation permission.
- **Known failing tests in the worktree (pre-existing, unrelated to the button faces):**
  `test_the_muted_rows_carry_their_kind_mark` asserts the Generate row mark sits at the row's
  gutter edge (`x == 0`) while the current Generate-revision CSS insets it by 12px; it fails the
  same way with the P3 button hunk reverted.
  `test_a_fill_in_and_a_choice_settle_then_create` and `test_copy_as_template_asks_and_copies` time
  out waiting for a `mode=template` navigation after a create/copy submit; both fail identically
  with the button hunk reverted. None of the three touch the row-action faces.
  `test_a_media_pick_reads_type_first_then_its_name` used a bare `[data-choose-confirm]` locator,
  which became ambiguous once each choice row got its own chooser layer; it is now scoped to the
  open layer.
- The owner removed pressed-up from the plan; focus-visible styling already in the product stays
  as inherited accessibility behavior and is not a proposed state or preview specimen.
- Next's P1 preview shows its real captured disabled Now button and one Proposed button with
  radio-forced states.
- Spec 004's 44px Search and spec 193's 34px/13px/15px Project measurements are preserved; the
  shared contract is the face and states, not a family-wide box.

## Clarifications

### Session 2026-11-30

- Q: After reverting, which item first? → A: Button families and states.
- Q: Which single family first? → A: Primary filled — Search, Project, Save, Next.
- Q: Should press feedback move or resize? → A: No; tokenized highlight wash only.
- Q: Scope after narrowing? → A: Keep one umbrella spec for all of this; approve previews one by one.
- Q: Should all four controls become 38px? → A: No; keep each size relevant to its place and
  surrounding, and share only the face and states.
- Q: Which occurrences are in P1? → A: Every non-legacy filled-primary action found in the audit —
  26 cards. Fomantic `.ui.primary.button` and active-state accent fills stay out of P1.
- Q: Where do Switch &amp; remove and Reload belong? → A: Switch &amp; remove is a dialog
  confirmation, so it carries `.editor__save`; Reload is an icon-only filled primary in Utility actions.
- Q: What about the Generate actions? → A: The three row/chooser actions use the normal filled button
  face without changing their classes or JS hooks.
- Q: Which danger buttons are in P2? → A: The 14 non-legacy destructive controls in three categories:
  seven final confirmations, six icon-only row deletes and one regular text delete trigger. Fomantic
  legacy red buttons and danger-coloured non-buttons are excluded.
- Q: Where may a filled-primary appear? → A: Only in modal/dialog main actions, a page's main action,
  sidebar add buttons, file upload buttons or icon-only utility actions. Outside these five it needs
  a recorded strong argument. The Generate row actions are modal row commits under the first rule.
- Q: Is hover noticeable enough? → A: 94/6 was not; dark uses 70/30 active-bg/ink, light uses
  85/15 active-bg/canvas because mixing dark green with dark ink barely moved.
- Q: Is pressed noticeable enough? → A: An 8% icon-hover wash was not, and a 62/38 ink mix sat too
  close to dark hover. Press drops below rest: 85/15 active-bg/canvas in dark, 55/45 active-bg/ink
  in light.

### Session 2026-12-04

- Q: The settled Change and the unsettled Choose render with the same outlined face; how should they
  be told apart? → A: Choose becomes a primary-coloured outline (border and label in `--active-bg`,
  transparent fill) and the settled action keeps the neutral outline. Both stay outlined; colour
  marks the work still owed. Chosen over filling Choose by row state, a quiet text-link Change, and
  icon-only variants, after previewing all five in `preview/choice-variants.html`.
- Q: Should Set share Choose's face, and what should a settled fill-in be called? → A: Yes — Set
  takes the same primary outline, so both owed actions look like actions. The settled fill-in is
  renamed **Edit** (it opens the field to revise a stored value) and carries a pencil; a settled
  choice keeps **Change**.
- Q: Should the settled choice's Change carry the pencil too? → A: Yes — every settled row carries
  the pencil as the one revision cue; the label is what differs, `Edit` for a fill-in and `Change`
  for a choice.
- Q: The media-library toolbar mixes a 42px filled square with a 36px outline Sort button, and
  both it and the filter pills still wear the browser Arial at 400. → A: The squares join the
  outline family and drop their fill, because `--canvas` on a `--canvas` host showed nothing
  anyway; the pills keep their 999px shape and accent chosen state (a toggle announces a choice,
  not an action) and gain only weight, face and the missing states. Chosen over keeping the filled
  squares, which would need a fill distinct from the canvas to mean anything.
- Q: How should the insert-here add family be unified? → A: One shared "still to be filled"
  face for every control that creates a fill-in or a choice — dashed, `--focus`-tinted, weight
  600: `+ Fill-in`, `+ Choice`, `+ Add option`, `Add verse` (both placements) and the two slot
  tiles in the empty invitation. The plain kinds (`+ Text`, `+ Song`, `+ Passage`, `+ Media`)
  stay quiet at 500 on `--divider`, so what is still owed stands out rather than blending in.
  Chosen over removing the tint entirely (it would flatten the distinction) and over unifying
  only the box and weight (it would leave `+ Add option` and the tiles visibly separate).
- Q: Are the outline roles applied to the worktree, or only previewed? → A: Only the four Generate
  row actions and the entry row controls were implemented; the six remaining roles (editor Cancel,
  Copy as template, Media files, chooser Cancel, preview Keep custom, media Cancel) were still
  proposals. They are now implemented: each takes the shared face — transparent fill, 1px
  `--divider` border, weight 600, the sans face, `--icon-hover-bg` hover with a `--focus` border,
  a 12% ink press wash and `.45` disabled — with their boxes, radii and the filled last-child
  action of each dialog left alone. Media Sort's `--canvas` fill was replaced by the outline face.
- Q: The entry row's Preview, Edit and Delete share a box but disagree on weight (500 vs 600); which
  family does each belong to? → A: Delete follows the danger family and Preview/Edit follow the
  outline family. Delete keeps `--danger` ink, `--danger-wash` hover and `--danger-press-wash` press;
  Preview/Edit take the outline face — `--head-ink`, the ink wash on press, `.45` disabled. All three
  agree at weight 600 and an 8px radius; they differ only in family colour, never in geometry.
- Q: The rail buttons answered the pointer with a hover wash only; how should press and disabled
  read? → A: The rail joins the same hover+press baseline as the row icons: hover keeps
  `--icon-hover-bg`, press drops to a 22% `--ink` wash (12% sat ~10 RGB levels below the 8% hover
  at 26px and was indistinguishable), disabled is opacity `.45`. The two accent variants (the
  selected nav and the open Alkitab) keep their `--active-bg` fill at rest, then lift with
  `--p-hover` on hover and drop with `--p-press` on press, staying on the chosen `--active-ink`.
- Q: The read__lang translation toggles — do the chosen one answer the pointer? → A: No.
  The chosen option keeps the thumb-driven transparent face in the enhanced mode (the comment
  on `.read__lang` records that the selected option never takes the fill), so only the
  unselected options gain a 12% ink press wash and both gain a `.45` disabled treatment.

### Session 2026-12-05

- Q: The audio and video play controls — do they share one state family, and should the projector's copy of them match? → A: Yes, one family. Rest, hover, pressed-down tint and disabled on all six; no scale or movement on press, and the box must not change between states. The reading audio play keeps the filled-primary face because its page is a light canvas; the video plays and the projector plays keep the neutral grey because their stages are dark. All five grey controls converge on `#68635b` hover and `#45433d` press. The projector's plays previously scaled to `.94` on press and used a different hover grey; both are gone. The reading buttons take opacity `.45` when disabled; the projector controls are `<span>` cues rather than buttons, so they have no disabled state.

- Extra, 2026-12-10 on `/bible/1/` at 1920×1080: `.book__n` still −1, `.book__s`
  ("other") is +1, and `.book__a` (the abbr shortcut) renders 0 height so it has no
  measurable offset on that route — it is not the shortcut being off, it is not shown.
- The dock row (`.servicerow*`) still does not render on `/projector`, with or without a
  service in the query, so the date is unmeasured. It needs the projector with an active
  service selected.

### Session 2026-12-09 — P6 centring

- Scope: the sidebar book number (`.book__n`) and shortcut (`.book__a`), and the dock service
  row name (`.servicerow__n`) and date (`.servicerow__d`), at 1920×1080 and 1920×1200.
- Measured: `.book__n` sits 1px above its parent's centre at both heights (`/tatib/331/`,
  top 171, height 22, dy −1.0 at 1080 and 1200). The number is the only one of the four that
  exists on that route.
- Not measured: `.book__a`/`.book__s` are absent from `/tatib/331/` (the panel shows one book,
  no shortcut slot), and `.servicerow*` is absent from `/projector` (no active service, so the
  dock renders nothing). Both need the page/state that actually shows them before a number.
- No CSS nudges are applied for P6. The 0.15em blanket rule and the 2px `.editor-add__label`
  were experiments and are reverted; they were never this measurement.
- Decision needed: whether the −1px number gets a 1px nudge, and what the shortcut and the dock
  date measure once their page/state is open.

### Session 2026-12-07

- Q: When a confirmation (or a delete confirmation) is open, or the focus is in a field of a form
  inside a modal, should Enter click the modal's primary action? → A: Yes. Enter activates the
  confirmation's primary (Leave / Copy as template / Create), wherever focus sits — the focused
  button may be the secondary (Stay, Cancel), so Enter must not just press the focused control. In
  a form field inside a modal, Enter submits the modal's primary (the entry form's Save, the
  Generate modal's Next/Create). Picker menus and textareas keep their own Enter (pick the option /
  newline). The delete confirmation keeps enter-delete.js (spec 256) — the same result, its own
  handler. Implemented in `static/web/enter-primary.js`, loaded in the reading base; verified in
  Playwright (Firefox): leave dialog → Enter → Leave; entry title → Enter → Save; Generate confirm
  layer → Enter → Create (submit attempted); Generate leave layer → Enter → Leave (modal closed).
  SC-004 / the US6 confirmation rule.
