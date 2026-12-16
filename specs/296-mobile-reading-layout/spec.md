# Feature Specification: mobile reading layout revamp

**Slice**: `specs/296-mobile-reading-layout`
**Branch**: `feat/296-mobile-reading-layout`
**Created**: 2026-12-14
**Status**: Draft
**Input**: ITEM-318 — a screen-by-screen owner walk of every reading surface at phone width, plus picker research (Material 3; Apple HIG).
**Demand**: ITEM-318 (card opened 2026-12-14, in Speccing)
**Capability**: `reading/R14` (modified), `reading/R15` (guardrail), `reading/R17` (modified), `reading/R19` (modified), `reading/R40` (modified), `reading/R41` (modified), `reading/R13` (guardrail); `new: reading` — the shared backdrop sheet, phone pickers, two-tap gap reveal, and modal-fit rules (numbers assigned at Fold).

**Research (owner-requested, 2026-12-14)**: Material 3 component docs — Menus (dropdown vs exposed dropdown), Bottom Sheets (modal bottom sheet as "an alternative to inline menus and simple dialogs on mobile devices"), Dialogs (basic quick-selection; full-screen as the only dialogs other dialogs may appear over), Date Pickers (docked / modal / modal-input) — and AndroidX Compose date-picker docs; Apple HIG Pickers (picker for medium-to-long lists, pull-down for short, list/table for very large; present in context, never switch views) and compact date-picker style. Owner approved the resulting direction from an inline preview; binding review is this pack's Preview at gate 1.

## Scope

### In scope

- The phone-width (≤720px) reading shell and surfaces walked with the owner: toolbar identity, Alkitab books/chapters, Kidung songbooks/songs/verses, Tata Ibadah services and stage, Media Library rows, entry editors and their Preview control, the Preview dialog's screen-break gaps, Generate (by inheritance), and the entry-form pickers plus date picker.
- One shared backdrop sheet surface (app tokens only: canvas fill, `--backdrop` scrim, dialog radius/shadow) for row actions and add options at phone width.
- Modal fit at phone sizes for every dialog the audit finds clipping: large frame, nested stacks, compact editors, Preview, chooser, confirmations, transfers, service-media, date calendar.

### Out of scope

- Any layout change above 720px; desktop hover/focus reveals, mini panel, idle collapse, and docked date calendar stay.
- Search landing/results design (unchanged; R15/R50 regression-guarded against toolbar-height change).
- Compact editor *layout* (fields, order, chrome unchanged; container fit only if audit proves clipping).
- Generate dialog layout (inherits large/nested fixes; re-judged after they land).
- The Tata Ibadah contents drawer on phone: it stays unreachable (R14), now also guarded by test.
- Endpoints, schemas, permissions, saved values, and every content behaviour (reorder write, break save, delete confirmations, editor save flows) — gestures change, outcomes do not.
- OBS dock/projector surfaces, maintenance and error pages.

## User Scenarios & Testing

### US1 — The phone toolbar carries the reading identity (P1)

**Why this priority**: on a phone the book/chapter or service name is the one thing an operator checks constantly, and today it scrolls away under a 58px toolbar that carries only navigation; the stage scrollbar also paints through that toolbar.

**Independent Test**: open a Bible chapter and a dated service at 390×844; the toolbar shows the identity and (Bible) the TB/SIM toggle; scroll the stage and confirm the scrollbar track starts below the toolbar.

**Acceptance scenarios**

1. **Given** a Bible chapter page at ≤720px **When** it renders **Then** the toolbar shows `<Book> <chapter>` as its header and the TB/SIM toggle at its right end, and the stage head no longer repeats them.
2. **Given** a dated Tata Ibadah page at ≤720px **When** it renders **Then** the toolbar shows the service name as header and its long date as sub-header; a template shows "Tata Ibadah" as the sub-header (today's eyebrow value).
3. **Given** a song page at ≤720px **When** it renders **Then** the toolbar shows the song title as header and its songbook citation as sub-header (today's eyebrow, R1 values).
4. **Given** any reading page at ≤720px **When** the stage scrolls **Then** the scrollbar track/thumb never paints over the toolbar's box.
5. **Given** the search landing at ≤720px after any toolbar-height change **When** it renders **Then** its field centre stays within 1px of the window middle (R15) and auto-focus is unchanged (R50).
6. **Given** a window above 720px **When** any reading page renders **Then** the stage header and toggle are exactly where they are today.
7. **Given** a template page at ≤720px **When** it renders **Then** the Use template button is drawn in the toolbar; **given** a dated service with media at ≤720px **When** it renders **Then** the Media files button is not drawn (its dialog is unreachable on phone).

### US2 — Alkitab books and chapters are made for thumbs (P1)

**Why this priority**: the chapter picker is the most-used phone surface in the Bible flow, and today it wastes a full-width drawer on a centred single column of 44px tiles under an unexplained icon button.

**Independent Test**: at 390×844 open Alkitab → a book → its chapters; rename-nothing, tap through.

**Acceptance scenarios**

1. **Given** the Alkitab books drawer at ≤720px **When** it renders **Then** no collapse/mini button is drawn in its filter row; close happens via toolbar control, backdrop, or Escape as today.
2. **Given** the chapter drawer open at ≤720px **When** it renders **Then** its back/close control spans the drawer's full width with the visible label "Back to books"
3. **Given** a book's chapters at ≤720px **When** the drawer renders **Then** numbers lay out in a grid across the drawer width, tiles ≥44px, current chapter selected, no-data chapters dimmed/inert, and the up/down scroll chevrons are not drawn.
4. **Given** a chapter tile tapped **When** the chapter opens **Then** the page and drawers behave exactly as today (page opens, stacks close).

### US3 — Sidebar rows: hold opens the shared sheet (P1)

**Why this priority**: every list row today reserves trailing space for 26px pencil/trash buttons that are forced visible on touch; the sheet gives those rows their full width back and puts actions behind one consistent gesture.

**Independent Test**: at 390×844, hold a non-hymn songbook row, a song row, and a service row in turn; each opens the sheet with that record's Edit/Delete; tap each row normally and confirm navigation is unchanged.

**Acceptance scenarios**

1. **Given** a non-hymn songbook, an ordinary songbook's song, or a Tata Ibadah service/template row **When** rendered at ≤720px **Then** no row action buttons are drawn and no trailing reserve is kept for them.
2. **Given** such a row **When** it is held (long-press without lifting) **Then** the backdrop sheet opens naming that record, with labelled Edit and Delete actions running today's editor and confirmation flows.
3. **Given** a hymn songbook/song row, or any row while editing is disabled or its fetch is pending **When** held **Then** nothing opens.
4. **Given** a row tap (short press) at ≤720px **When** tapped **Then** navigation is exactly today's (open songbook/song/service, drawers close per R14).
5. **Given** a window above 720px **When** a row is hovered/focused **Then** today's reveal behaviour is unchanged (R41).

### US4 — Song verses: tap edits, hold reorders (P1)

**Why this priority**: a verse's grip and pencil are 20px hover targets in a phone gutter; the verse itself is the biggest tap target on the page.

**Independent Test**: on an ordinary song at 390×844, tap a verse (edit modal opens on that verse), then hold a verse and drag it (order writes once on release, numbers renumber as today).

**Acceptance scenarios**

1. **Given** a verse on an editable ordinary song at ≤720px **When** rendered **Then** no grip/edit gutter buttons are drawn and the verse number stays painted.
2. **Given** a verse row **When** tapped **Then** that verse's edit modal opens (same editor, delete included, as today's pencil).
3. **Given** a verse row **When** held and dragged **Then** today's reorder gesture runs from the row (compact collapse, ghost, slide, write once on drop, cancel restores).
4. **Given** a hymn song, a read-only song, a single verse, or a release after a hold without movement **Then** tap/hold do nothing beyond today's inert behaviour, and no edit modal opens on lift.
5. **Given** a window above 720px **Then** grip/pencil hover and keyboard behaviour (R40, spec 273) are unchanged.

### US5 — Tata Ibadah stage: tap-to-sheet entries and an explicit ＋ row (P1)

**Why this priority**: the stage's floating Preview/Edit/Delete cluster is forced visible on touch and covers entry words, and its hover-revealed seam bars squeeze five-to-seven add buttons across a phone width.

**Independent Test**: at 390×844 on a dated service, tap an entry (sheet with its actions), tap a title (still jumps), press a ＋ row between entries (add sheet for that seam), add an entry of a chosen kind at that seam.

**Acceptance scenarios**

1. **Given** a service entry at ≤720px **When** rendered **Then** no floating action cluster is drawn and no controls column is reserved.
2. **Given** an entry (or a choice's option row) **When** tapped outside its title link **Then** the backdrop sheet opens with that entry's own actions (Preview where previewable, Edit, Delete), each running today's flow; Delete alone on a section break.
3. **Given** an entry's title link **When** tapped **Then** it still jumps to its song/passage page as today.
4. **Given** each seam where an add bar exists today (after each item, and the start bar) **When** rendered at ≤720px **Then** an explicit full-width row in the add buttons' own style (dashed border, canvas fill) shows only a centred ＋ icon; the empty-service invitation tiles are unchanged
5. **Given** a ＋ row pressed **Then** the backdrop sheet lists every add option available at that seam for that record — Text, Song, Passage, Media, Note, plus Fill-in/Choice on a template — and choosing one opens its existing editor with the insertion point preserved.
6. **Given** a window above 720px **Then** seam bars, floating clusters, and R17/R19 behaviour are unchanged.

### US6 — Media Library rows open the sheet on tap (P3)

**Why this priority**: the page was never designed for phone; this slice buys consistency only — one row grammar everywhere — not a phone redesign of the library.

**Independent Test**: at 390×844 tap a file row; the sheet offers Preview and Remove (the cloud control stays on the row in today's three states); Preview opens today's preview dialog from inside the sheet.

**Acceptance scenarios**

1. **Given** a file row at ≤720px **When** rendered **Then** the remove button is not drawn on the row; the cloud control stays on the row in all three of today's states (Share online / available-with-days-remaining / cancel-upload with progress).
2. **Given** a file row **When** tapped (outside its service-use links, which still jump, and its cloud control, which still runs/share-cancels) **Then** the backdrop sheet opens naming the file, and Preview no longer opens directly from the row.
3. **Given** the sheet **When** it renders **Then** it offers Preview (today's dialog) and Remove (today's confirmation, absent/disabled exactly where the row's button is today); the share states stay on the row, not in the sheet.
4. **Given** a window above 720px **Then** row click-to-preview (spec 282) and hover/full button reveals are unchanged.

### US7 — Every modal fits the phone screen (P1)

**Why this priority**: backdrop sheets and tap-to-edit open editors and preview dialogs from phone rows; if those dialogs clip, the whole grammar fails at the last step. The owner reports the large modal already broken and nested modals kinda broken on mobile.

**Independent Test**: at 320×568 and 390×844 (portrait and landscape, keyboard open and closed), open each dialog in the matrix and confirm header, fields, and actions are reachable with internal scroll where needed.

**Acceptance scenarios**

1. **Given** the large editor frame (Text create/edit, Media create) at phone sizes **When** opened **Then** the whole dialog sits inside the visual viewport, its actions stay reachable with the software keyboard open, and content that exceeds the height scrolls inside the dialog instead of clipping.
2. **Given** each nested stack — Preview over entry editor, Preview over Generate chooser, entry editor over Generate, confirmations over their parents, picker menus over editors, date calendar inside Generate/step-2 **When** the child opens at phone width **Then** the child is fully usable, the parent's form state and scroll offset are untouched, Escape/backdrop dismiss only the innermost layer, and closing the child returns focus to its opener.
3. **Given** every other dialog (compact editors, Preview, chooser, confirmations, transfers, service-media, media dialogs, date calendar) at phone sizes **When** measured **Then** width = viewport minus margins, height within the visual viewport, actions reachable; corrections are container-fit only.
4. **Given** the entry modal's action row at ≤720px **When** rendered **Then** its Preview button is icon-only (word visually hidden, accessible name unchanged, disabled state unchanged); Save/Cancel keep today's order and placement.

### US8 — Preview screen-break gaps: reveal, then confirm (P2)

**Why this priority**: gap controls are hover-only today (dotted "Add break" / danger "Remove break"), so on a phone the only feedback is a sticky fake hover on an invisible 18px strip.

**Independent Test**: in a text entry's Preview at 390×844, tap a gap (reveal only, nothing saved), tap it again (break toggles and saves through today's flow).

**Acceptance scenarios**

1. **Given** an editable gap at phone width **When** tapped first time **Then** only the reveal paints (dotted accent + "Add break" where unset; danger line + "Remove break" where set), identical to today's hover/focus paint, and no save request is made.
2. **Given** a revealed gap **When** tapped again **Then** the break toggles through the existing save flow; **when** tapped elsewhere, scrolled, or a different gap is tapped **Then** the reveal dismisses/moves with nothing saved.
3. **Given** the Preview at pointer-fine widths **Then** hover/focus reveal + single-click save is unchanged; read-only previews (gaps disabled) reveal nothing.

### US9 — Pickers present for thumbs (P1)

**Why this priority**: the anchored fixed menus cap at the room below their field inside a modal — near the screen bottom, with the keyboard up, they shrink toward useless, and their option rows are ~34px tall.

**Independent Test**: at 390×844 open each picker in the passage and song entry editors and the date field; confirm the presentation each uses below, with the keyboard open.

**Acceptance scenarios**

1. **Given** the Book or Song picker at ≤720px **When** opened **Then** a bottom sheet presents: search field pinned at its top (≥16px text), grouped options scrolling beneath, current selection checked, rows ≥44px; tapping an option closes the sheet, keeps the picked value in the field, and continues today's cascade/focus flow.
2. **Given** the Chapter or verse (From/To) pickers at ≤720px **When** opened **Then** numbers present as a grid in the sheet (tiles ≥44px, current/range states painted) instead of a vertical list with an in-menu filter.
3. **Given** the date field at ≤720px **When** opened **Then** a modal date dialog presents (selected date as headline, month paging, today marked, Sundays favoured as today, explicit Cancel/OK committing only on OK); the docked calendar stays above 720px.
4. **Given** any picker at >720px **When** opened **Then** today's anchored popover menu, filters, keyboard model (specs 210/238/273), and menu geometry are unchanged.
5. **Given** the sheet presented over an editor **When** it is open **Then** committing a pick never resizes or re-scrolls the editor behind it beyond today's picker behaviour, and dismissing without a pick changes no value.

### Edge Cases

- **When** a hold begins and the pointer moves into a scroll **Then** the sheet never opens and the list scrolls; **when** a tap lands on a service-use link, a title link, or a locked (pending-fetch) row **Then** today's target wins and no sheet opens.
- **When** the viewport crosses 720px while a sheet, drawer, or dialog is open **Then** it settles into the new width's pattern without stranding state (mini/preview/sheet state audited in preview).
- **When** the software keyboard opens inside a sheet's search field or a modal textarea **Then** the field and the sheet's/actions' reachable controls stay in the visual viewport.
- **When** a book has 150 chapters or a passage 176 verses **Then** the grid sheet scrolls internally with its header/search pinned.
- **When** a media file is mid-upload or already shared **Then** its cloud control on the row shows today's state; **when** removal-protected **Then** the sheet's Remove is absent/disabled as today's button is (US6).
- **When** editing is disabled (restricted reader) **Then** no row on any surface gains a sheet, tap-edit, or reveal that today's read-only surface does not offer.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | At ≤720px the Bible chapter page's toolbar SHALL carry the book+chapter header and the TB/SIM toggle; a Tata Ibadah page's toolbar SHALL carry the service name as header and its date/"Tata Ibadah" eyebrow as sub-header; a song page's toolbar SHALL carry the song title as header and its songbook citation eyebrow as sub-header. On pages showing a reading identity the logo SHALL NOT be drawn (it remains on pages without one); at ≤720px a template's Use template button SHALL be drawn in the toolbar and a dated service's Media files button SHALL NOT be drawn; above 720px stage headers and actions are unchanged. | `reading/R14` (modified), `reading/R1` (guardrail, eyebrow values) |
| FR-002 | The stage's scrollbar SHALL NOT paint over the phone toolbar; the scroller that owns the track at ≤720px SHALL start below the toolbar while scroll position, anchoring, and landing centring (R15) are preserved. | `reading/R14` (modified), `reading/R15` (guardrail) |
| FR-003 | At ≤720px the first sidebar SHALL draw no collapse/mini control in any section; `data-nav` mini SHALL be unreachable by pointer at that width (desktop mini and idle collapse unchanged). | `reading/R14` (modified), `reading/R44` (guardrail, >720px only today) |
| FR-004 | At ≤720px the chapter drawer's back/close control SHALL span the drawer width with a visible label, and its function (close chapters, parent behind) SHALL be unchanged. | `reading/R14` (modified) |
| FR-005 | At ≤720px Bible chapter numbers SHALL lay out in a grid across the drawer width (tiles ≥44px); selected/no-data/aria behaviour SHALL be unchanged; the chapter scroll chevrons SHALL NOT be drawn at ≤720px. | `reading/R14` (modified) |
| FR-006 | At ≤720px sidebar list rows (songbooks, songs, services/templates) SHALL draw no edit/delete buttons and keep no trailing reserve for them; holding an actionable row SHALL open the shared backdrop sheet with that record's Edit/Delete running today's flows; tap navigation, hymn/disabled/pending inertness, and >720px reveals SHALL be unchanged. | `reading/R41` (modified), `new: reading` (backdrop sheet) |
| FR-007 | The shared backdrop sheet SHALL be one surface reused by US3/US5/US6: app tokens only, labelled actions, scrim/Escape dismissal, focus returned to the opener, single open sheet at a time, and no navigation or save from the gesture that opened it. Long-press SHALL cancel into scroll on movement and SHALL NOT fire the row's tap on release. | `new: reading` |
| FR-008 | At ≤720px an editable song verse SHALL draw no grip/edit gutter buttons; tapping the verse SHALL open its edit modal; holding and dragging SHALL run today's reorder gesture and write; hymn/read-only/single-verse verses SHALL stay inert to both. | `reading/R40` (modified) |
| FR-009 | At ≤720px Tata Ibadah entries SHALL draw no floating action cluster and reserve no controls column; tapping an entry outside its title link SHALL open the sheet with that entry's Preview/Edit/Delete (choice options included, section breaks Delete-only); title-link jumps SHALL be unchanged. | `reading/R17` (modified), `reading/R18` (guardrail), `new: reading` |
| FR-010 | At ≤720px each Tata Ibadah seam with an add bar today SHALL draw an explicit full-width ＋-only row in the add buttons' style; pressing it SHALL open the sheet listing that seam's available kinds (template slots included on templates), opening the chosen kind's existing editor at that insertion point. | `reading/R19` (modified), `new: reading` |
| FR-011 | At ≤720px Media Library rows SHALL draw no remove button; the cloud control SHALL stay on the row with today's three states unchanged; tapping a row (outside service-use links and the cloud control) SHALL open the sheet with Preview and Remove through today's dialogs; row-click-preview SHALL NOT happen at ≤720px. | `new: reading` (spec 282 media-row surface modified) |
| FR-012 | The entry modal's Preview button SHALL be icon-only at ≤720px (accessible name and disabled state unchanged); action order (Preview · Cancel · Save) SHALL be unchanged. | `new: reading` (spec 281 surface) |
| FR-013 | The large editor frame SHALL fit the visual viewport at phone sizes with keyboard open or closed; all fields and actions SHALL be reachable, scrolling inside the dialog when content exceeds the height. Audit findings SHALL name the exact clipping before repair. | `reading/R10` (modified) |
| FR-014 | Each nested dialog stack SHALL at phone widths keep the child fully usable, the parent's state/scroll untouched, innermost-only Escape/backdrop dismissal, and focus return to the opener. | `reading/R66` (extended), `new: reading` |
| FR-015 | Every dialog SHALL fit the phone viewport at 320×568 and 390×844 (portrait; landscape where the surface is offered): inside the visual viewport with margin, actions reachable, internal scroll where needed. Compact editor layout SHALL NOT change. | `new: reading` |
| FR-016 | At phone (coarse-pointer) widths an editable Preview gap SHALL require two taps: first reveals today's hover paint without saving, second on the same gap confirms through today's save flow. Pointer-fine behaviour SHALL be unchanged. | `new: reading` (screen-break gaps, specs 069/139 surface) |
| FR-017 | At ≤720px Book and Song pickers SHALL present as bottom sheets with pinned search (≥16px text), grouped ≥44px options, checked selection, and today's commit/cascade outcomes; at ≤720px Chapter and From/To verse pickers SHALL present as number grids in the sheet; the date field SHALL present a modal date dialog with explicit Cancel/OK. Above 720px all pickers SHALL be unchanged. | `new: reading` (pickers, specs 210/238 surface), `reading/R59` for passage pickers above 720px (guardrail) |
| FR-018 | No endpoint, schema, permission, saved value, navigation destination (except the phone gestures above), or content behaviour SHALL change; Search (R15/R50), text wrapping (R13), contents-drawer-unreachable-on-phone (R14), and Generate layout SHALL NOT change. | `reading/R13`, `reading/R14`, `reading/R15`, `reading/R36` (guardrails) |

### Key Entities

- **Backdrop sheet** — the one shared phone surface: scrim, canvas container, drag handle area, optional title/subject line, labelled action rows; parameterized by subject record/entry/file and its available actions.
- **Reading identity (toolbar)** — Bible: book name + chapter number + edition toggle; Tata Ibadah: service name (header) + long date or "Tata Ibadah" (sub-header).
- **Add seam** — an insertion point on the Tata Ibadah stage (start bar or after an item) with its available-kind set and insertion marker.
- **Gap reveal state** — per-gap armed/not-armed state in the Preview dialog at coarse pointers; armed paints today's hover affordance.
- **Picker presentation** — per field kind: sheet list (Book/Song), sheet grid (Chapter/Verses), modal dialog (Date) at ≤720px; anchored menu above.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | No hover-only affordance remains on walked phone surfaces: every action above is reachable by tap/hold at ≤720px with targets ≥44px. | Playwright phone-viewport E2E per US; measure target boxes ≥44×44 (sheet rows ≥44 high). |
| SC-002 | Toolbar identity and scrollbar containment hold at 320/390/720 widths; scrollbar track top ≥ toolbar bottom. | Playwright box/geometry probes + manual hardware check tails. |
| SC-003 | Search landing centre within 1px of window middle at 320–720px after toolbar changes. | Probe replicating R15's measurement at phone sizes. |
| SC-004 | Chapter grid fits the drawer width with ≥44px tiles at 320px; zero chevron buttons visible; back control spans ≥95% of drawer content width with visible text. | Playwright at ≤720px. |
| SC-005 | Hold/tap sheet grammar: correct gesture per surface opens the sheet, wrong gesture navigates/edits as today, release-after-hold/cancel paths save nothing. | Playwright touch sequences per US3–US6, US8. |
| SC-006 | Every dialog in the fit matrix is inside the visual viewport (≤4px tolerance) at 320×568/390×844 with actions reachable, keyboard open and closed; nested stacks preserve parent scroll/focus. | Playwright geometry probes + real-device manual pass (keyboard/dvh cannot be proven in emulation). |
| SC-007 | Picker presentations match FR-017 at ≤720px and are byte-identical in behaviour above 720px; option rows ≥44px, search text ≥16px. | Playwright phone + desktop viewports. |
| SC-008 | No behaviour regression: saves, reorder writes, break saves, delete confirmations, cascades, and R13/R15/R36 guardrails pass existing suites. | Full Django test run (fast lane) + targeted E2E; hardware pass recorded manual. |

## UI/UX

Preview: `specs/296-mobile-reading-layout/preview/index.html` (static, built from the real shell markup/classes and tokens; frames are 390px-wide phone surfaces). Numbers below are the preview's; app measurements are taken again at Plan.

- **Layout / position**: phone toolbar 58px for the single-line Bible identity; 66px two-line stack (preview measurement) for Tata Ibadah and song identities; sheets anchored to the viewport bottom over the `--backdrop` scrim; ＋ rows in-flow at each seam; date dialog centred, `100vw − 48px` wide.
- **Size / spacing**: back bar and ＋ row full content width, ≥44px tall; chapter grid tiles ≥44px square, 8px gaps at 390px; sheet option rows ≥48px; search fields 44px tall, 16px text; drag handle 36×4px centred in a ≥48px top zone.
- **Colour / typography**: no new tokens — canvas, rail-bg, divider, active-green selected fills (`--sidebar-selected-bg` rows, `--active-bg` tiles/checks), danger only for Delete/Remove and the revealed set-gap.
- **States**: rest · pressed (existing press wash) · sheet open · gap revealed (dotted accent / danger solid) · selected · disabled/no-data · keyboard-open (sheet and dialogs above visual viewport) · reduced motion (existing 190ms curves, no sheet slide beyond them).
- **Motion**: existing `--ease`/190ms modal curves; sheets scale/slide from their anchor edge; nothing animates layout of the surface behind.
- **Responsive**: all changes ≤720px unless a rule says coarse-pointer (FR-016); 721–1272px drawer behaviour and >1272px pushed columns unchanged; landscape/short viewports covered by the fit matrix (FR-015).

## Assumptions

- The ≤720px breakpoint remains the phone boundary; 721–1272px retains spec 138 drawers with today's touch-visible controls, and desktop retains hover/focus reveals and anchored picker menus.
- "Hold" means a long-press that cancels into scroll on meaningful movement and suppresses the row's tap on release; exact duration is a Plan research decision (Material convention ~500ms), not a spec number.
- The back/close label reads "Back to books" (Clarify 2026-12-14).
- The ＋ row appears at every seam that has an add bar today, including the start bar; the empty-service invitation tiles (R6) are unchanged (Clarify 2026-12-15).
- Media Library cloud control stays on the row in all three states (share / available-days / cancel-upload); only Remove moves to the sheet, with today's protected-remove suppression (Clarify 2026-12-15).
- Song-page *actions* (Add verse, Project) keep today's placement (Project already hidden ≤720px, R42); only the song title/songbook identity moved, per Clarify 2026-12-14.
- Desktop/tablet keyboard paths (spec 273 stops) change at ≤720px only where buttons are removed there; hardware-keyboard behaviour at phone width follows the same removals.
- The preview is static because these surfaces are presentation/gesture markup over existing flows; fetch, save, and cascade behaviour is verified by E2E after gate 1 (live preview would require implementing the slice first).

## Clarifications

### Session 2026-12-14

- Q: Phone toolbar composition at 320–390px — does the logo stay and the title ellipsise, or does the reading title replace it? → A: title replaces logo on reading pages wherever a reading identity is shown; the song page joins the same pattern — song title as toolbar header, songbook citation as sub-header.
- Q: Chapter back button's visible label? → A: "Back to books".
- Q: How is a revealed Preview gap cancelled without confirming? → A: tap elsewhere dismisses (also scroll or tapping a different gap); second tap on the same gap is the only confirm.
- Q: Does the ＋ row appear at the start seam too, and does the empty-service invitation stay tile-based? → A: every seam including the start; empty-service tiles unchanged.
- Q: Media Library sheet — mirror the cloud control's three states, or always offer Share? → A: those three states stay on the row instead; the sheet carries Preview and Remove only.
- Q: What happens to the Tata Ibadah stage-head action row (Media files / Use template) when name+date move to the toolbar? → A: hide Media files on phone; move Use template into the toolbar.

## Traceability

- **Preview**: `specs/296-mobile-reading-layout/preview/index.html`
- **Research**: Material 3 component docs (Menus, Bottom Sheets, Dialogs, Date Pickers) + Apple HIG Pickers — recorded in-session 2026-12-14; full citations land in `research.md` at Plan (SDD-11).
- **App tests**: none authorized by gate 1; rows are declared in Plan's traceability table.
- **Capability**: `reading/R14`, `reading/R17`, `reading/R19`, `reading/R40`, `reading/R41`, `reading/R66`, `reading/R10` (modified); `reading/R13`, `reading/R15`, `reading/R36` (guardrails); new reading requirements for the backdrop sheet, phone pickers, gap reveal, and dialog fit (numbered at Fold).
