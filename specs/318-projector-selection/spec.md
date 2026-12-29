# Feature Specification: the projector page and the reading page select only the texts the owner named

**Slice**: `specs/318-projector-selection`
**Branch**: `feat/318-projector-selection`
**Created**: 2026-12-28
**Status**: Accepted (gate 1, 2026-12-29)
**Revised**: 2026-12-29 — the owner's full selection map folded in: reading header, search, reading content, preview modal
**Input**: three owner messages naming the selectable and unselectable surfaces. First (2026-12-28): "the easiest one: projector page. nothing is selectable or copiable here, except the fields inside the entry list and go to panels". Then, after gate 1 asked for the whole set (2026-12-28): "everything on the main rail, sidebars, and chapter rail are not selectable, except for the texts inside search fields". Then, after gate 1 asked again (2026-12-29 01:22): "reading header: eyebrow, title. everything else is not selectable / search everything is selectable except the filter sheet / reading content: - bible: all the texts - songs: all the texts - service: all the texts, except the add row button's labels and the service entry action button's labels / preview modal: the add break and remove break label are not selectable, the break mode switch labels are not selectable"
**Demand**: `ITEM-349` (card in Backlog)
**Capability**: new in `reading` and `projector` — `reading/R99` and `projector/R23` allocated at Fold; no existing requirement changed. Guards: `reading/R50`, `reading/R79`, `reading/R80`, `reading/R97`; `projector/R13`, `projector/R19`
**Preview**: static previews at `specs/318-projector-selection/preview/index.html` (the projector page) and `specs/318-projector-selection/preview/reading.html` (the reading page: header, main rail, lists, chapter rail, search, service entries, preview modal, action sheet) — each the page's real structure and stylesheets, with the proposal as one marked CSS block that toggles "before" and "after" on the same page

The projector page is operated by keys and mouse zones and read from across the stage. Today a
drag, a double-click, a triple-click or `Ctrl+A` selects the page's own words — the screen head and
its lines, the corner cue (buttons' labels, entry label, baits, progress, next-entry name), the
Service entries panel's heading and rows, the Go To label, result and footer hints, the shortcuts
sheet, the empty notice, loading labels — and `Ctrl+C` puts that text on the clipboard. Only two
fields on the page are typed into: the search field in the Service entries panel and the search
field in the Go To panel. There the change makes the projector page select nothing (`user-select:
none` on the page root) and restores selection only where typing happens (`user-select: text` on
its text fields).

The reading page is a shell around a stage. The main rail (`aside.rail`) names the sections; the
sidebar list (`aside.panel`) lists books, songbooks or services and carries the search field
`#bookFilter`; the chapter rail (`aside.chapters`) lists chapters, songs or Tata Ibadah sections and
carries the filter field `#songFilter`; on search results the search controls aside
(`aside.search-aside`) carries the filter panel's heading and chips, and at ≤720px the same filter
collapses to the Filter sheet dialog (`dialog.search-sheet`, `#searchFilterSheet`). Today `Ctrl+A`
with focus outside a field selects all of that chrome with the stage — the sidebar's headings and
rows, the chapter rail's numbers and titles, the filter panel's title and chips — and `Ctrl+C`
copies it. The main rail is already unselectable: a rule written for a long press on the rail
controls (`.rail, .topbar, .drawer-backdrop`, `components.css`) computes `none` there today. The
owner's second message makes the shell unselectable except the search fields inside it
(`#bookFilter`, `#songFilter`); the third message, walking the rest of the reading page, names
region by region what selects and what does not:

- **Reading header** (`header.read__head`): the eyebrow and the title select; everything else in
  the header — the action buttons (Project, Add verse, Media files, Use template and any row
  action), the Bible edition switch (TB/SIM) and the edit history (Undo/Redo) — does not.
- **Search**: everything is selectable — the landing field `#searchQuery`, the results, and the
  desktop filter panel (`aside.search-aside`: its title and chips) — except the Filter sheet dialog
  (`dialog.search-sheet#searchFilterSheet`: its title, close button and chips), which selects
  nothing.
- **Reading content**: the Bible and song text selects as today ("all the texts"); the service
  (Tata Ibadah) text selects as today except the add-row button labels (`+ Text`, `+ Song`, …,
  `+ Add option`) and the service entry action button labels (Preview, Edit, Delete — and their
  ≤720px form, the shared action sheet's `.sheet__actions`).
- **Entry preview modal** (`dialog.preview`): everything selects as today — the lines and the
  reference — except the break labels (Add break / Remove break, `.preview__gap`) and the
  break-mode switch labels (Multi-line / Single-screen, `.preview__screen-mode`; where the switch
  is replaced in a read-only preview, the "Custom breaks" footer text, `.preview__mode-readonly`,
  is the same mode label and is included).

So the shell chrome, the header's controls, the service's button labels and the modal's break and
mode labels become `user-select: none`; every other word on the reading page keeps the selection it
has today. No new `none` is placed on the reading content itself — only on the named service
labels — so the "all the texts" of the owner's list stay selectable. The change is CSS plus one
keydown listener: no copy handler, no change to any pointer or other keyboard behaviour; the one
`Ctrl+A` refinement is that pressing it while a sidebar filter field holds focus leaves the field
and selects the reading stage's text instead of the field's own value (owner, 2026-12-29, after
trying the branch; the sidebar filter text stays selectable by hand, dragging in it).

## User Scenarios & Testing

### US1 — Nothing on the projector page is selectable (P1)

**Why this priority**: this is the request; the stage is a display surface, not a text page.
**Independent Test**: with focus outside a field, drag across the stage words, the corner cue and
a panel's label and rows, double-click a word, and press `Ctrl+A`: the selection is empty after
each.

**Acceptance scenarios**

1. **Given** the projector showing a service screen **When** the operator drags across the screen
   head and its lines **Then** nothing is highlighted and the selection is empty (93 characters
   before).
2. **Given** the same page, focus outside any field **When** the operator presses `Ctrl+A`
   **Then** the selection is empty and `Ctrl+C` leaves the clipboard unchanged (157 characters
   selected and copied before in the service state).
3. **Given** the corner cue **When** the operator drags from the entry label to the next-entry
   name, or double-clicks a word there **Then** the selection is empty (38 and 9 characters
   before).
4. **Given** the Service entries panel open **When** the operator drags across its heading and
   rows **Then** the selection is empty (61 characters before; `Ctrl+A` selected 245).
5. **Given** the Go To panel open **When** the operator drags across its label, result and footer
   hint **Then** the selection is empty (41 characters before; `Ctrl+A` selected 237).
6. **Given** the shortcuts sheet open, or the empty-service notice showing **When** the operator
   drags across its text **Then** the selection is empty (23 and 50 characters before; `Ctrl+A`
   selected 355 and 93).

### US2 — The two projector search fields keep selection and copy (P1)

**Why this priority**: these are the only text fields on the page and the owner's named exception.
**Independent Test**: with the Service entries panel open, type into its search field, drag across
part of the value and copy; press `Ctrl+A` there and copy; repeat in the Go To panel.

**Acceptance scenarios**

1. **Given** the Service entries panel's search field holding `pujian jemaat` **When** the
   operator drags across its first ten letters **Then** `pujian jem` is highlighted and `Ctrl+C`
   copies `pujian jem`.
2. **Given** the same field focused **When** the operator presses `Ctrl+A` **Then** the field's
   whole value `pujian jemaat` is selected and copying gives that value alone — no page text.
3. **Given** the Go To field holding `Matius 2` **When** the operator drags across it or presses
   `Ctrl+A` **Then** the field's value is selected and copied exactly as selected.
4. **Given** a field with its value selected **When** the operator types a character **Then** it
   replaces the selection as in any text field.
5. **Given** focus in a field **When** the operator clicks or drags on the stage or a panel label
   **Then** the field's selection clears and the page still selects nothing.

### US3 — The reading main rail, sidebar list and chapter rail select nothing (P1)

**Why this priority**: the owner's second surface; the rail, the sidebar lists and the chapter
rail are navigation chrome, not text to read.
**Independent Test**: at desktop width on the Bible chapter state with focus outside a field, press
`Ctrl+A` and copy; drag from the sidebar's group heading across the book names; repeat in the song
list, a Tata Ibadah page and the search results.

**Acceptance scenarios**

1. **Given** the Bible chapter state, focus outside a field **When** the operator presses `Ctrl+A`
   **Then** the selection is the stage's own text alone — 506 characters (eyebrow, title, section
   headings and verses) where 684 were selected before and included the sidebar's words
   ("Kejadian"), the edition switch ("TB", "SIM"), the edit history ("Undo", "Redo") and the header
   action ("Project"); `Ctrl+C` copies 517 characters where it copied 737.
2. **Given** the sidebar list **When** the operator drags from the group heading "Perjanjian Lama"
   to the last book name, or double-clicks the heading **Then** nothing is selected after (82
   characters before: `PERJANJIAN LAMA Kejadian Mazmur Yesaya PERJANJIAN BARU Matius Markus Lukas
   Yohanes`; double-click `PERJANJIAN `, 11 characters, before); a drag or double-click starting
   on a book row itself is a link drag and selects nothing before or after. The main rail computes
   `none` before and after (the existing `.rail` rule).
3. **Given** the song list, and a Tata Ibadah page **When** the operator presses `Ctrl+A` outside a
   field **Then** none of the chrome's words are selected: songbook codes and song titles ("PKJ",
   "Bersyukurlah"), "Add verse" and "Project" were in 400 characters before and none remain (198
   remain, 205 copied where 450 were); the service names ("Ibadah Syukur", "NKB 12") and the
   add-row and entry-action labels ("+ Text", "+ Song", "Preview", "Edit", "Delete", "+ Add
   option") were in 640 characters before and none remain (207 remain, 216 copied where 727 were).
4. **Given** the sidebar list, the chapter rail and the song/service rows **When** the computed
   `user-select` is read **Then** `.group__head`, `.book__n`, `.ch-num` and `.songrow__t` are
   `none` after (`auto` before), and the main rail's `.rail__name` is `none` before and after (the
   existing `.rail` rule). Chapter tiles and book rows are links, so a drag or double-click
   starting on one starts a link drag and selects nothing even before the change.

### US4 — The reading header selects only its eyebrow and its title (P1)

**Why this priority**: the owner's third message, first line: "reading header: eyebrow, title.
everything else is not selectable".
**Independent Test**: on a Bible chapter, double-click a word of the eyebrow and of the title; drag
from the eyebrow across the title; press `Ctrl+A` with focus outside a field.

**Acceptance scenarios**

1. **Given** a Bible chapter **When** the operator double-clicks a word of the eyebrow or the
   title **Then** the word selects as before: `ALKITAB ` (8), `Matius ` (7); on the song list
   `NKB ` (4).
2. **Given** the same header **When** the operator drags from the eyebrow across the title **Then**
   only the eyebrow and the title are selected — `ALKITAB · MATIUS`, then `Matius` (24 characters
   after) where the same drag also took the edit history's "Undo" and "Redo" between them (36
   characters before: `ALKITAB · MATIUS\n\n\nUndo\n\nRedo\nMatius`).
3. **Given** the header's controls — the action button (Project), the Bible edition switch (TB/SIM)
   and the edit history (Undo/Redo) **When** the operator presses `Ctrl+A` with focus outside a
   field **Then** none of their words is selected (all were in the 684 characters before and are
   absent from the 506 after); computed `user-select` on `.read__head` is `none`, on
   `.read__eyebrow` and `.read__title` `text`, and on `.read__lang a`, `.reading-history button`
   and `.read__project-btn` `none` (`auto` before). A double-click or drag starting on these
   controls measured nothing before the change either: the buttons do not start a text selection
   in this harness and the edition switch's two choices are links.

### US5 — Search results select as today, except the Filter sheet (P1)

**Why this priority**: the owner's third message, second line: "search everything is selectable
except the filter sheet".
**Independent Test**: on the search results, press `Ctrl+A` and double-click the desktop filter
panel's title; then open the Filter sheet and press `Ctrl+A` in it, drag from its title across its
last chip, and double-click its title and a chip's label.

**Acceptance scenarios**

1. **Given** the search results, focus outside a field **When** the operator presses `Ctrl+A`
   **Then** the selection is 427 characters before and after — the stage with the desktop filter
   panel (its chips, "Semua", among them; the title is painted `FILTER BY SECTION`); the copy is
   464 characters both times. The desktop filter panel is not unselectable (FR-009).
2. **Given** the desktop filter panel **When** the operator double-clicks its title **Then**
   `FILTER ` (7) selects, and a drag from its title across its last chip selects the title, counts
   and chips — the same before and after ("everything is selectable").
3. **Given** the Filter sheet dialog open (the phone form of the filter panel,
   `dialog.search-sheet#searchFilterSheet`) **When** the operator presses `Ctrl+A` with focus in
   the sheet, drags from its title across its last chip, or double-clicks its title or a chip's
   label **Then** nothing is selected after: 64 characters selected and 77 copied before, 0 after
   with the clipboard unchanged (the 8-character sentinel); drag 62 → 0; double-clicks `Filter `
   (7) → 0 and `Semua` (5) → 0; computed `user-select` on `.search-sheet__title`,
   `.search-sheet__opt` and `.search-sheet__close` is `none` after (`auto` before).
4. **Given** the search landing field `#searchQuery` and the results text **When** the operator
   selects in them **Then** unchanged: a drag in the field `sih` (3), `Ctrl+A` in it `kasih` (5),
   typing replaces; a double-click in the results intro `Results ` (8) — all identical before and
   after.

### US6 — Bible, song and service text selects as today, except the service's button labels (P1)

**Why this priority**: the owner's third message, third line: "reading content: - bible: all the
texts - songs: all the texts - service: all the texts, except the add row button's labels and the
service entry action button's labels".
**Independent Test**: drag and double-click in a Bible verse, a song verse and a Tata Ibadah
entry; press `Ctrl+A` on a Tata Ibadah page; open the phone action sheet and press `Ctrl+A` in it.

**Acceptance scenarios**

1. **Given** a Bible chapter or a song **When** the operator drags within a verse or double-clicks
   a word **Then** the text selects exactly as before — Bible double-click `Ketika ` (7) and the
   same drag span (`Ketika Yesus melihat orang banyak itu, naiklah Ia ke atas bukit dan setelah
   Ia duduk, datang`); song double-click and drag `Haleluya` (8) / `Haleluya, pujilah Tuhan, hai
   segala ban`; computed `user-select` on `.v__text` stays `auto`. The existing rule on the verse
   number (`.v__n`, `none` before and after) is unchanged.
2. **Given** a Tata Ibadah page **When** the operator double-clicks a word of an entry's text,
   its section heading or a slot's kind label **Then** it selects as before: `Haleluya` (8),
   `Nyanyian ` (9) and `DOA` (3); a drag within the entry's text selects
   `Haleluya, pujilah Tuhan, hai se`; computed `user-select` on `.tatib__tx` stays `auto`.
3. **Given** a Tata Ibadah page's add-row buttons and entry action buttons **When** the operator
   presses `Ctrl+A` with focus outside a field **Then** none of their labels is selected after:
   "+ Text", "+ Song", "+ Add option", "Preview", "Edit", "Delete" were in 640 characters before
   and none remain in 207 after; computed `user-select` on `.entry__add-label`,
   `.entry__ctrl-label`, `.slot__add-row`, `.entry__acts` is `auto` before and `none` after. A
   double-click or drag starting on these buttons measured nothing before the change either (the
   buttons' own click takes the press in this harness), so they are proven by `Ctrl+A` and the
   computed value.
4. **Given** the phone action sheet (`dialog.sheet#actionSheet`, the ≤720px home of the same entry
   actions and add options) open **When** the operator presses `Ctrl+A` with focus in it, drags
   across its actions, or double-clicks the first and last action **Then** its action labels
   ("Open song", "Preview", "Edit", "Delete") are not selected after — they were 51 characters
   before and none remain in the 17 after; the entry's title "Nyanyian Pembuka" still selects
   (17 characters, 18 copied where 60 were); double-clicks `Open ` (5) and `Delete` (6) and the
   drag across the four actions measured 0 after where they selected before; computed
   `user-select` on `.sheet__action span` is `none` after.

### US7 — The entry preview modal selects as today, except its break and screen-mode labels (P1)

**Why this priority**: the owner's third message, last line: "preview modal: the add break and
remove break label are not selectable, the break mode switch labels are not selectable".
**Independent Test**: open the entry preview modal; press `Ctrl+A` in it; double-click a break
label, the mode switch labels and a line; drag across the gaps and the switch; repeat on the
read-only footer.

**Acceptance scenarios**

1. **Given** the entry preview modal open with its editable footer **When** the operator presses
   `Ctrl+A` with focus in the modal **Then** none of the break and mode labels is selected: 194
   characters before ("Remove break", "Add break", "Multi-line", "Single-screen" among them) and
   145 after — the entry text (`Haleluya…`) and the reference (`Nyanyian Pembuka`) alone; the copy
   205 → 151.
2. **Given** the same modal **When** the operator double-clicks a break label or a mode switch
   label, or drags across the gaps or the switch **Then** nothing is selected after: `Remove `
   (7), `Add ` (4), `Multi` (5), `Single` (7) before → 0; drags
   `Remove break\nsebab kasih-Nya kekal selama-lamanya.\n\nAdd break` and
   `Multi-line\nSingle-screen` before → 0; computed `user-select` on `.preview__gap`,
   `.preview__gap [data-break-label]`, `.preview__screen-mode`, `.preview__screen-mode button`
   `auto` before, `none` after.
3. **Given** the modal's own text **When** the operator double-clicks or drags in a line **Then**
   it selects as before: `Haleluya` (8) and `Haleluya, pujilah Tuhan, hai segala ban`; computed
   `user-select` on `.preview__row` and `.preview__ref` stays `auto` before and after.
4. **Given** a preview opened with the read-only footer (the switch is hidden and the footer reads
   "Custom breaks") **When** the operator presses `Ctrl+A` in the modal or double-clicks that
   footer **Then** the footer text does not select after: 183 characters before ("Custom breaks",
   "Remove break", "Add break" among them) → 145 after (entry text and reference alone); `Custom `
   (7) → 0; computed `user-select` on `.preview__mode-readonly` `auto` before, `none` after.

### US8 — The reading search fields keep selection and copy (P1)

**Why this priority**: the search fields are the owner's named exception in the shell, and the
sidebar and chapter rail carry the only two inside the named regions.
**Independent Test**: type into the sidebar's search field, drag over part of its value and copy;
press `Ctrl+A` in it (the reading stage is selected, not the field's value); repeat in the chapter
rail's filter field in the song list and on a Tata Ibadah page; press `Ctrl+A` in `#searchQuery` on
the search landing.

**Acceptance scenarios**

1. **Given** the sidebar search field (`#bookFilter`) holding `Matius` **When** the operator drags
   across `Mati` **Then** `Mati` (4 characters) is highlighted and `Ctrl+C` copies it; **When** the
   field is focused and `Ctrl+A` is pressed **Then** the field is left and the reading stage's text
   is selected (the same selection as `Ctrl+A` from the stage) — `Matius` is not selected, the
   field's value and selection are unchanged — and the copy carries the stage's text; the filter
   shows no painted highlight (neither value nor placeholder) while unfocused; computed
   `user-select` `auto` before, `text` after (the field sits inside the sidebar list's `none`).
2. **Given** the chapter rail's filter field (`#songFilter`, labelled "Filter songs" on the song
   list and "Filter sections" on Tata Ibadah) holding `Haleluya` **When** the operator drags across
   `Haleluy` **Then** `Haleluy` (7 characters) is selected and copied — in both states and both
   modes, identical before and after; **When** `Ctrl+A` is pressed in the field **Then** the reading
   stage's text is selected instead of `Haleluya`, as in scenario 1.
3. **Given** the search landing's own field (`#searchQuery`, on the stage) **When** the operator
   drags `sih` or presses `Ctrl+A` **Then** `sih` (3) and `kasih` (5) are selected and copied —
   identical before and after; the field is not inside any unselectable region.
4. **Given** a sidebar filter field holding a value **When** the operator drags across part of it and
   types a character **Then** the dragged selection is replaced as in any text field (measured `X`
   replacing the dragged span, before and after); in `#searchQuery` `Ctrl+A` then typing replaces
the whole value as before.
5. **Given** focus in a field **When** the operator clicks or drags on the sidebar list, a chapter
   tile, the header or the filter panel's title **Then** the field's selection clears and the
   chrome still behaves as specified.

### US9 — The reading stage keeps selecting and copying as today (P2)

**Why this priority**: the control for the request — the owner named the shell, the header, the
service's button labels and the preview modal's labels only; the reading text is text meant to be
read and copied.
**Independent Test**: drag within a verse and double-click a word; drag in the search results; use
the search landing's own field.

**Acceptance scenarios**

1. **Given** a Bible chapter, a song and a Tata Ibadah page **When** the operator drags within a
   verse **Then** the verse text is selected exactly as before (identical spans before and after).
2. **Given** any of those pages, or the search results **When** the operator double-clicks a word
   in the stage **Then** the word is selected as before (`Ketika `, 7 characters, in a Bible verse;
   `Haleluya`, 8, in a song or Tata Ibadah text; `Results `, 8, in the results intro).
3. **Given** the search landing **When** the operator drags in its field `#searchQuery` or presses
   `Ctrl+A` there **Then** the field's own value is selected (`sih`, 3 characters; `kasih`, 5) and
   typing enters text — the field is on the stage, not in the filter panel, and is unchanged.

### Edge Cases

- **When** the Go To fetch lock is active (every key, click and context menu suppressed) **Then**
  the page selects nothing, as at rest.
- **When** focus is in a field and the operator drags past the field's edge (either page) **Then**
  the selection stays inside the field; no page or chrome text joins it.
- **When** a word is double-clicked or triple-clicked in a panel label or a screen line (projector),
  in a sidebar heading, the header's controls, a service add-row or entry-action label, a break
  label or a screen-mode label (reading) **Then** no selection is created.
- **When** the operator uses the context menu on the projector page **Then** Select all and Copy
  leave the selection empty and the clipboard unchanged. On the reading page **Then** Select all
  takes the stage alone on a Bible chapter, song list or Tata Ibadah page, the stage with the
  desktop filter panel on search results, nothing in the Filter sheet, and the entry text and
  reference alone in the entry preview modal; Copy copies only that.
- **When** a media screen is active (projector) **Then** its own labels (time labels, status,
  missing glyph) are not selectable either.
- **When** the projector page is opened in the projector window or as an OBS source **Then** the
  same rule applies — one page, one stylesheet.
- **When** a reading sidebar list is filtered, refreshed in place or swapped to another section
  **Then** its rows still select nothing — the rule sits on the region, not on its rows.
- **When** the reading page is at phone width (measured at 390×844), where the rail, sidebar and
  chapter rail sit behind the toolbar's drawer control **Then** the rule holds on those same
  elements; the search controls aside is hidden at that width and the corpus filter is the Filter
  sheet dialog (`#searchFilterSheet`), whose title, close button and chips select nothing before it
  closes. The verse text's own phone rule (unselectable at ≤720px) is unchanged; the phone action
  sheet's action labels select nothing and its entry title still selects; `Ctrl+A` reads 73
  characters on a Bible chapter (143 before, "TB", "SIM", "Undo", "Project" among them) and 207 on
  Tata Ibadah (378 before).
- **When** focus is in a reading search field and `Ctrl+A` is pressed **Then** the field's value is
  selected, not the page: no chrome word and no stage text joins it.
- **When** a drag or double-click starts on a link (a book row, a chapter tile, the edition
  switch's choices) **Then** it starts a link drag and selects nothing — before and after.
- **When** the entry preview modal is opened for a service where editing is not allowed **Then**
  the switch is hidden and the footer's "Custom breaks" label is unselectable with the switch
  labels; the modal's text still selects.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Outside an editable text field, no text on the projector page SHALL be selectable: a drag, a double-click, a triple-click, `Ctrl+A`/`Cmd+A` with focus not in a field, and the context menu's Select all SHALL each leave the selection empty. | `new: projector/R23` |
| FR-002 | With the selection empty, no copy action on the projector page (`Ctrl+C`/`Cmd+C`, Edit → Copy, context-menu Copy) SHALL change the clipboard. | `new: projector/R23` |
| FR-003 | The search field in the Service entries panel SHALL remain selectable and copyable: a drag within it selects and copies the dragged span, `Ctrl+A`/`Cmd+A` in it selects and copies its whole value, and typing replaces the selection as today. | `new: projector/R23` |
| FR-004 | The search field in the Go To panel SHALL keep the same selection and copy behaviour as FR-003. | `new: projector/R23` |
| FR-005 | The rule SHALL hold in every projector state — a service screen, Go To open, Service entries open, the shortcuts sheet, Go To loading, the empty-service notice, a media screen — and both fields SHALL keep selection in the states they appear in. | `new: projector/R23` |
| FR-006 | No existing projector behaviour SHALL change: the shortcuts (`→ ← ↑ ↓ PgDn PgUp Home End`, Space, C, K, G, J, T, `?` as the Ctrl modifier), the mouse zones, the corner cue's pointer open, and the fields' focus and typing stay as today. | `projector/R13`, `projector/R19` (guards) |
| FR-007 | Text painted in the reading shell's chrome — the main rail (`aside.rail`), the sidebar list (`aside.panel`) and the chapter rail (`aside.chapters`) — SHALL never enter a selection: a drag over or starting in the region, a double-click or triple-click on its words, `Ctrl+A`/`Cmd+A` with focus outside a text field, and the context menu's Select all SHALL leave none of their words selected. The main rail's rule already exists (`.rail`); the sidebar list and the chapter rail join it. | `new: reading/R99` |
| FR-008 | The reading header (`header.read__head`) SHALL be unselectable except for its eyebrow (`.read__eyebrow`) and its title (`.read__title`), whose text SHALL keep selecting; everything else in the header — the action buttons (Project, Add verse, Media files, Use template, any row action), the Bible edition switch (TB/SIM) and the edit history (Undo/Redo) — SHALL never enter a selection, on the same terms as FR-007. | `new: reading/R99` |
| FR-009 | The search results page SHALL keep selecting as today — the results text, the results intro, the desktop filter panel (`aside.search-aside`: its title, counts and chips) and the search field — except the Filter sheet dialog (`dialog.search-sheet#searchFilterSheet`: its title, close button and chips), which SHALL never enter a selection, on the same terms as FR-007, while keeping its pointer and keyboard behaviour (R97). | `new: reading/R99` |
| FR-010 | The Bible and song reading text SHALL keep its present selection and copy behaviour: every reading text selects and copies as today, by drag, double-click and `Ctrl+A` outside a field; the existing unselectable verse number (`.v__n`) and the ≤720px verse rule are not changed. | `new: reading/R99` |
| FR-011 | The Tata Ibadah (service) reading text SHALL keep selecting as today, except the add-row button labels (the start bar, the seam add rows and the "+ Add option" slot rows: "+ Text", "+ Song", "+ Passage", "+ Media", "+ Note", "+ Add option") and the service entry action button labels (Preview, Edit, Delete — and their ≤720px form, the shared action sheet's actions), which SHALL never enter a selection, on the same terms as FR-007. | `new: reading/R99` |
| FR-012 | In the entry preview modal (`dialog.preview`), the entry text and its reference SHALL keep selecting as today, except the break labels (`.preview__gap`: "Add break" / "Remove break") and the break-mode labels (the `.preview__screen-mode` switch: "Multi-line" / "Single-screen", and the "Custom breaks" footer text, `.preview__mode-readonly`, shown where the switch is replaced), which SHALL never enter a selection, on the same terms as FR-007. | `new: reading/R99` |
| FR-013 | The search filters inside the reading shell — `#bookFilter` in the sidebar list and `#songFilter` in the chapter rail — SHALL be selectable only by hand inside the field: a drag within a field selects and copies the dragged span, typing replaces the dragged selection as today, and `Ctrl+A`/`Cmd+A` pressed while one of them holds focus SHALL NOT select the field's value — it SHALL leave the field and select the reading stage's text instead (the same selection as `Ctrl+A` from the stage, FR-014/FR-015). While a filter is unfocused its value and placeholder SHALL NOT paint a selection highlight (`::selection` transparent), whatever gesture ran; a drag inside the focused field paints its selection as today. The stage's own search field (`#searchQuery`) keeps its normal field behaviour: `Ctrl+A` in it selects and copies its whole value. | `new: reading/R99` |
| FR-014 | Copy on the reading page SHALL carry only what was selected: after `Ctrl+A` with focus outside a text field and `Ctrl+C`/`Cmd+C`, the clipboard SHALL hold the stage's selected text alone on a Bible chapter, song list or Tata Ibadah page, and the stage's text with the desktop filter panel on search results; it SHALL never carry the shell's, the header controls', the service labels' or the modal labels' words. | `new: reading/R99` |
| FR-015 | The reading stage SHALL keep its present selection and copy behaviour: article, song, Tata Ibadah, search-results and results-intro text SHALL select and copy by drag, double-click and (outside a field) `Ctrl+A` as today, and the search landing's own field (`#searchQuery`, on the stage) keeps its selection and typing. | `new: reading/R99`; `reading/R50` (guard) |
| FR-016 | No existing reading-shell behaviour SHALL change: the rail's single Tab stop and arrow walk (R79), each sidebar list's single Tab stop and row action ring (R80), the sidebar and chapter filters' filtering, the corpus filter's selection, URL state and ≤720px sheet (R97), the search landing's typing readiness (R50), the existing unselectable verse number (`.v__n`) and the ≤720px verse rule stay as today; no list row, filter chip, header control or field changes its pointer or keyboard behaviour. | `reading/R50`, `reading/R79`, `reading/R80`, `reading/R97` (guards) |

### Key Entities

- **`body.projector`** — the projector page root; carries the unselectable rule for the whole page.
- **`.screen`, `.screen__head`, `.screen__line`** — the projector stage's own text, the surface a drag crosses.
- **`.cue`** (`#corner-cue`) — the corner cue's text: entry label, baits, progress, next-entry name and its buttons' labels.
- **`.entry-list`** (`#entry-list`) — Service entries panel: heading `.entry-list__heading`, rows `.entry-list__item`, and its field `#entry-list-search` (`input[type="search"]`, class `entry-list__search`).
- **`.projector-find`** (`#projectorFind`) — Go To panel: label, result row, count, footer hints, and its field `#projectorFindInput` (`input[type="search"]`).
- **`.sheet`** (`#key-list` — the shortcuts sheet's text; `#key-list` is the component class name in the preview) — the shortcuts sheet's text.
- **`.projector__empty`** — the empty-service notice.
- **`aside.rail`** — the reading page's main rail: logo, section tiles, `.rail__name` labels, theme control. Already `user-select: none` today (`.rail, .topbar, .drawer-backdrop` in `components.css`); unchanged.
- **`aside.panel`** (`#panel`) — the reading sidebar list: heading `#panelTitle`, search field `#bookFilter`, list `.panel__body` (`#panelBody`) with `.group__head` headings (Bible testaments) and rows `.book` (book name `.book__n`, songbook/service dates `.book__s`).
- **`aside.chapters`** (`#chapters`) — the chapter rail: filter field `#songFilter`, list `#chList` with chapter tiles `.ch-num` and song/Tata Ibadah rows `.songrow__t`.
- **`header.read__head`** — the reading header: eyebrow `.read__eyebrow`, title `.read__title` (with `.read__no`), and the unselectable rest: actions (`.read__acts`, e.g. `.read__project-btn`, `.verse-add__btn`), the edition switch `.read__lang` (TB/SIM choices as `a`), the edit history `.reading-history` (Undo/Redo buttons).
- **`aside.search-aside`** (`#searchAside`) — on search results, the desktop filter panel (the corpus filter surface of R97): title `.search-aside__title`, chips `.search-aside__opt`. **Not** made unselectable: it is part of "search everything is selectable" (FR-009).
- **`dialog.search-sheet`** (`#searchFilterSheet`) — the ≤720px form of the same corpus filter (R97), the "filter sheet": title `.search-sheet__title`, close `.search-sheet__close`, options `.search-sheet__opt`; unselectable (FR-009).
- **`.tatib__item`, `.tatib__tx`, `.read__sec`, `.slot__kind`** — Tata Ibadah entry text, section headings and slot kind labels: reading text, selectable as today (FR-011).
- **`.entry__start`, `.entry__add`, `.slot__add-row`** — the service add rows ("+ Text", "+ Song", "+ Passage", "+ Media", "+ Note", "+ Add option" in `.entry__add-label` buttons); labels unselectable (FR-011).
- **`.entry__acts`** — the service entry action buttons (Preview, Edit, Delete; labels `.entry__ctrl-label`); unselectable (FR-011).
- **`dialog.sheet#actionSheet`, `.sheet__actions`** — the ≤720px action sheet carrying the same entry actions and add options (`.sheet__action` spans); its action labels unselectable, its entry title (`.sheet__title`) still selectable (FR-011).
- **`dialog.preview`** (`#previewModal`), `.preview__gap` (`[data-break-label]`: Add break / Remove break), `.preview__screen-mode` (Multi-line / Single-screen buttons), `.preview__mode-readonly` ("Custom breaks" footer) — the entry preview modal's unselectable labels; `.preview__row` (`.preview__line`) and `.preview__ref` — its selectable text (FR-012).
- **`#readBody` / `.v__text`, `.v__n`, `.read__title`, `#searchQuery`** — the stage's own text and field: `#searchQuery`, `.v__text` and the article text untouched; `.v__n` stays `none` (existing) — the control for FR-010 and FR-015.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A drag across any projector page text selects nothing | `window.getSelection().toString()` length 0 after a drag over the stage lines, corner cue, entries panel rows, Go To row, shortcut sheet, empty notice (93 / 38 / 61 / 41 / 23 / 50 characters before) |
| SC-002 | `Ctrl+A` outside a field on the projector selects nothing, and a copy after it leaves the clipboard unchanged | selection length 0 in all five states (157 / 245 / 237 / 355 / 93 before); the clipboard still holds the 8-character sentinel written before the copy |
| SC-003 | A double-click on a word on the projector selects nothing | selection length 0 (9 characters before) |
| SC-004 | Both projector search fields still select and copy | entries field: drag selects 10 of 13 characters and copies exactly them, `Ctrl+A` selects all 13 and copies them; Go To field: 8 of 8 both ways; typing after a selection replaces it — identical before and after |
| SC-005 | No projector keyboard or pointer behaviour regresses | the projector E2E suites pass (`tests/e2e/test_projector*.py`) |
| SC-006 | `Ctrl+A` on a reading page selects the stage alone on Bible, song and Tata Ibadah pages, and the copy carries none of the chrome | 684 → 506, 400 → 198, 640 → 207 characters; chrome words "Kejadian", "TB", "SIM", "Project", "Undo", "Redo" (Bible), "PKJ", "Bersyukurlah", "Add verse", "Project" (song), "Ibadah Syukur", "NKB 12", "+ Text", "+ Song", "Preview", "Edit", "Delete", "+ Add option" (Tata Ibadah) present before and absent after; copied 737 / 450 / 727 → 517 / 205 / 216 characters |
| SC-007 | The reading shell's regions select nothing | computed `user-select` `none` after on `.group__head`, `.book__n`, `.ch-num`, `.songrow__t` (`auto` before) and `none` before and after on `.rail__name` (existing `.rail` rule); drag from the sidebar heading across the last book name: 0 after (82 before); double-click the heading: 0 after (`PERJANJIAN `, 11, before); chapter tiles and book rows are links (a drag or double-click starting on one selects nothing before or after) |
| SC-008 | The reading header selects only its eyebrow and title | eyebrow `ALKITAB ` and title `Matius ` double-click as before; a drag from the eyebrow across the title takes 24 characters after (36 before: "Undo" and "Redo" were between them); `Ctrl+A` 684 → 506 and none of "TB", "SIM", "Project", "Undo", "Redo" remains; computed `read__head` `none`, `.read__eyebrow` / `.read__title` `text`, `.read__lang a` / `.reading-history button` / `.read__project-btn` `none` |
| SC-009 | Search results select as today; only the Filter sheet selects nothing | `Ctrl+A` 427 (464 copied) before and after, "Semua" (the desktop filter panel's chip) in both; filter panel title double-click `FILTER ` (7) and title→last-chip drag the same before and after; Filter sheet open: `Ctrl+A` 64 → 0 with the clipboard unchanged (77 copied → sentinel), drag 62 → 0, double-clicks `Filter ` (7) / `Semua` (5) → 0 / 0; computed `.search-sheet__*` `none` after |
| SC-010 | Bible, song and service text select as today except the service's button labels | verse and Tata Ibadah text double-clicks and drags identical before and after (`Ketika `, `Haleluya`, `Nyanyian `, `DOA`; the same drag spans); `Ctrl+A` on Tata Ibadah excludes "+ Text", "+ Song", "+ Add option", "Preview", "Edit", "Delete" after (640 → 207); action sheet `Ctrl+A` 51 → 17 ("Nyanyian Pembuka" kept; "Open song", "Preview", "Edit", "Delete" gone), double-clicks `Open ` / `Delete` and the drag → 0; computed `.entry__add-label`, `.entry__ctrl-label`, `.slot__add-row`, `.entry__acts`, `.sheet__action span` `none` after |
| SC-011 | The entry preview modal's break and mode labels select nothing; its text still selects | editable modal `Ctrl+A` 194 → 145 (Remove break, Add break, Multi-line, Single-screen gone; 205 → 151 copied); read-only footer 183 → 145 ("Custom breaks" gone); double-clicks `Remove ` (7), `Add ` (4), `Multi` (5), `Single` (7), `Custom ` (7) → 0; drags across the gaps and the switch → 0; `Haleluya` (8) double-click and its drag span unchanged; computed `.preview__gap*`, `.preview__screen-mode*`, `.preview__mode-readonly` `none` after, `.preview__row` / `.preview__ref` `auto` both |
| SC-012 | The reading sidebar filters select by hand only; `Ctrl+A` in them takes the reading stage; unfocused filters paint no highlight; `#searchQuery` unchanged | `#bookFilter`: drag selects 4 of 6 characters (`Mati`) and copies them; `Ctrl+A` while focused in it leaves the field and selects the stage text alone (the same selection as `Ctrl+A` from the stage; the filter's own value — `Matius`, `Kej` — absent), the field's value and selection range unchanged, the clipboard carrying the stage text; `#songFilter` (song list and Tata Ibadah): drag `Haleluy` (7 of 8); `Ctrl+A` in it selects the stage; `#searchQuery`: `Ctrl+A` selects and copies its whole value `kasih`; typing after a drag replaces the dragged span — manual selection identical before and after. Paint: the filter's value/placeholder region is pixel-identical before and after a document Ctrl+A (`Ctrl+A` from the stage and from the field: 0 pixels changed beyond anti-alias noise; before the rule 437 pixels painted), while a drag inside the focused field paints more than 20 pixels |
| SC-013 | The reading stage still selects and copies, and the phone width follows the same map | stage drags and double-clicks unchanged (Bible verse drag `Ketika Yesus melihat orang banyak itu, naiklah Ia ke atas bukit dan setelah Ia duduk, datang`, song drag `Haleluya, pujilah Tuhan, hai segala ban`, Tata Ibadah drag `Haleluya, pujilah Tuhan, hai se`; results intro `Results `); at 390×844 Bible `Ctrl+A` 143 → 73 ("TB", "SIM", "Undo" gone) and Tata Ibadah 378 → 207; `.v__text` at ≤720px `none` both, `.v__n` `none` both |
| SC-014 | No reading keyboard or pointer behaviour regresses | the reading E2E suites pass (`tests/e2e/test_reading.py`, `tests/e2e/test_reading_history.py`, `tests/e2e/test_reading_project.py`, `tests/e2e/test_live_reading_freshness.py`, `tests/e2e/test_targeted_reading_updates.py`) |

## UI/UX

Measured in headless Chromium 159 (CDP, local Chrome, `HeadlessChrome/159.0.0.0`) against the real
stylesheets and the real page structure at 1440×900, `device_scale_factor: 1` (and 390×844 for the
phone rows). "Before" is production CSS; "after" is the same page with the proposed block applied —
each preview toggles the block to show "before". Selection is read as
`window.getSelection().toString()`, or the field's `selectionStart`–`selectionEnd` slice when the
field has focus. The preview's own switcher bar is hidden for the `Ctrl+A` rows so the numbers are
the product page alone. Two probes on the rewritten reading preview: probe 10 (computed values,
`Ctrl+A`, clipboard, double-clicks, drags, fields, modal, action sheet, phone) and probe 11 (drag
pairs across the shell and the content); both live outside the repo.

### Projector page (`preview/index.html`)

| Measure | Before | After |
| --- | --- | --- |
| computed `user-select`, body / `.screen__line` / cue | auto / auto / auto | none / none / none |
| computed `user-select`, `.entry-list__heading` / `.projector-find label` / `.sheet` | auto / auto / auto | none / none / none |
| computed `user-select`, `#entry-list-search` / `#projectorFindInput` | auto / auto | text / text |
| drag over stage lines (service state) | 93 characters | 0 |
| drag across corner cue / double-click a cue word | 38 / 9 characters | 0 / 0 |
| drag across entries panel heading and rows | 61 characters | 0 |
| drag across Go To label and result | 41 characters | 0 |
| drag across shortcut sheet / empty notice | 23 / 50 characters | 0 / 0 |
| `Ctrl+A` outside a field (service / entries / Go To / shortcuts / empty) | 157 / 245 / 237 / 355 / 93 characters | 0 in all five states |
| clipboard after that `Ctrl+A` then `Ctrl+C` | the selected text (173–404 characters) | unchanged (8-character sentinel) |
| entries field: drag within `pujian jemaat` → copied | `pujian jem` (10 chars) | `pujian jem` (10 chars) |
| entries field: `Ctrl+A` → copied | `pujian jemaat` (13 chars) | `pujian jemaat` (13 chars) |
| Go To field: drag / `Ctrl+A` → copied | `Matius 2` (8) / `Matius 2` (8) | `Matius 2` (8) / `Matius 2` (8) |
| typing after a field selection | replaces it | replaces it |

### Reading page (`preview/reading.html`)

**Computed `user-select` (before → after)**

| Element | Before | After |
| --- | --- | --- |
| `.rail__name` | none | none (existing `.rail` rule) |
| `.group__head` / `.book__n` / `.ch-num` / `.songrow__t` | auto | none |
| `.search-aside__title` / `.search-aside__opt` | auto | auto — the desktop filter panel keeps selecting |
| `.search-sheet__title` / `.search-sheet__opt` / `.search-sheet__close` | auto | none |
| `.read__head` | auto | none |
| `.read__eyebrow` / `.read__title` | auto | text |
| `.read__lang a` / `.reading-history button` / `.read__project-btn` | auto | none |
| `.entry__add-label` / `.entry__ctrl-label` / `.slot__add-row` / `.entry__acts` / `.sheet__action span` | auto | none |
| `.preview__gap` / `.preview__gap [data-break-label]` / `.preview__screen-mode` / `.preview__screen-mode button` / `.preview__mode-readonly` | auto | none |
| `.preview__row` / `.preview__ref` | auto | auto |
| `.v__n` | none | none (existing rule) |
| `.v__text` (desktop) / `.tatib__tx` | auto / auto | auto / auto |
| `.v__text` at 390×844 | none | none (existing ≤720px rule) |
| `#bookFilter` / `#songFilter` | auto | text |
| `#searchQuery` | auto | auto (outside every unselectable region) |

**`Ctrl+A` with focus outside a field, and the copy after it (1440×900; the phone rows at 390×844, selection only)**

| State | Before | After |
| --- | --- | --- |
| Bible chapter | 684 characters, chrome words included ("Kejadian", "TB", "SIM", "Project", "Undo", "Redo"); copied 737 | 506 characters — eyebrow, title and the stage's text; none of the chrome words; copied 517 |
| Song list | 400 characters ("PKJ", "Bersyukurlah", "Add verse", "Project"); copied 450 | 198 — the stage alone; copied 205 |
| Tata Ibadah | 640 characters ("Ibadah Syukur", "NKB 12", "+ Text", "+ Song", "Preview", "Edit", "Delete", "+ Add option"); copied 727 | 207 — the stage's and entries' texts; none of the labels; copied 216 |
| Search results | 427 characters, desktop filter panel included ("Semua"); copied 464 | 427 — unchanged; the filter panel still selects; copied 464 |
| Search results + Filter sheet open (focus in the sheet) | 64 characters, 77 copied ("Filter results", "Done", "Semua", "Alkitab", "Kidung") | 0; clipboard unchanged (8-character sentinel) |
| Entry preview modal (editable footer) | 194 characters ("Remove break", "Add break", "Multi-line", "Single-screen"); copied 205 | 145 — the entry text and reference alone; copied 151 |
| Entry preview modal (read-only footer) | 183 characters ("Custom breaks", "Remove break", "Add break"); copied 193 | 145 — the entry text and reference alone; copied 151 |
| Action sheet (phone entry actions) | 51 characters ("Open song", "Preview", "Edit", "Delete", "Nyanyian Pembuka"); copied 60 | 17 — "Nyanyian Pembuka" alone; copied 18 |
| Phone 390×844, Bible chapter | 143 characters ("TB", "SIM", "Undo", "Matius") | 73 — eyebrow, title and the stage's headings; "Matius" kept |
| Phone 390×844, Tata Ibadah | 378 characters ("Nyanyian Pembuka" and the chapter rail's list) | 207 — the stage's and entries' texts; "Nyanyian Pembuka" kept |

**Double-clicks and drags (before → after)**

| Gesture | Before | After |
| --- | --- | --- |
| double-click the eyebrow / the title (Bible) | `ALKITAB ` (8) / `Matius ` (7) | same |
| double-click the eyebrow (song) | `NKB ` (4) | same |
| drag from the eyebrow across the title (Bible header) | 36 characters: `ALKITAB · MATIUS\n\n\nUndo\n\nRedo\nMatius` | 24 characters: `ALKITAB · MATIUS\n\nMatius` |
| double-click the history's Undo/Redo, the Project button; drag across the edition switch | nothing (buttons/links do not start a text selection in this harness) | nothing |
| double-click a Bible verse / drag within it | `Ketika ` (7) / `Ketika Yesus melihat orang banyak itu, naiklah Ia ke atas bukit dan setelah Ia duduk, datang` | same |
| double-click a song verse / drag within it | `Haleluya` (8) / `Haleluya, pujilah Tuhan, hai segala ban` | same |
| double-click a Tata Ibadah text / drag within it | `Haleluya` (8) / `Haleluya, pujilah Tuhan, hai se` | same |
| double-click a section heading / a slot kind label | `Nyanyian ` (9) / `DOA` (3) | same |
| double-click or drag on the add-row and entry-action buttons | nothing (measured empty) | nothing |
| drag from the sidebar group heading to the last book name / double-click the heading | 82 characters (`PERJANJIAN LAMA Kejadian Mazmur Yesaya PERJANJIAN BARU Matius Markus Lukas Yohanes`) / `PERJANJIAN ` (11) | 0 / 0 |
| drag starting on a chapter tile or a book row; double-click a chapter tile | nothing (a link drag) | nothing |
| double-click the desktop filter panel's title / drag title→last chip | `FILTER ` (7) / `FILTER BY SECTION … Tata Ibadah` | same (still selectable) |
| double-click a desktop filter chip's label | nothing (a button's inner span does not start a selection here) | nothing |
| double-click the results intro | `Results ` (8) | same |
| Filter sheet: drag title→last chip / double-click the title / a chip's label | 62 characters / `Filter ` (7) / `Semua` (5) | 0 / 0 / 0 |
| Entry preview modal: double-click Remove break / Add break | `Remove ` (7) / `Add ` (4) | 0 / 0 |
| Entry preview modal: drag across the gaps | `Remove break\nsebab kasih-Nya kekal selama-lamanya.\n\nAdd break` | 0 |
| Entry preview modal: double-click Multi-line / Single-screen; drag across the switch | `Multi` (5) / `Single` (7); `Multi-line\nSingle-screen` | 0 / 0; 0 |
| Entry preview modal: double-click a line | `Haleluya` (8) | same |
| Entry preview modal read-only: double-click the "Custom breaks" footer | `Custom ` (7) | 0 |
| Action sheet: double-click the first / last action; drag across the actions | `Open ` (5) / `Delete` (6); `Open song\nPreview\nEdit\nDelete` | 0 / 0; 0 |

**Fields**

| Measure | Result |
| --- | --- |
| `#bookFilter`: drag across `Mati` → copied | `Mati` (4) |
| `#bookFilter`: `Ctrl+A` while focused in it | the reading stage's text alone — the same selection as `Ctrl+A` from the stage (`Matius 5\nUcapan bahagia\nKetika …`, 6,421 characters on the live Matius 5 page; `Kej`/`Mat` absent), field value and range unchanged; before the refinement it selected the field's value (`Matius`, 6) |
| `#songFilter` (song list and Tata Ibadah): drag → copied | `Haleluy` (7) |
| `#songFilter`: `Ctrl+A` while focused in it | the reading stage's text alone (836 characters on the live song page, 450 on the Tata Ibadah page); before it selected `Haleluya` (8) |
| `#searchQuery` (search landing field, on the stage): drag / `Ctrl+A` | `sih` (3) / `kasih` (5) — unchanged |
| typing after a manual drag in a sidebar filter | replaces the dragged span (`X`) |
| painted highlight on `#bookFilter` / `#songFilter` after `Ctrl+A` from the stage or from the field | none — the filter region is pixel-identical to its unfocused resting state (0 pixels changed > anti-alias threshold; before the `::selection` rule a native Ctrl+A painted 437 pixels over the typed value and placeholder); a drag inside the focused field paints its span (> 20 pixels) |

Accuracy notes:

- A double-click or drag that starts on a link — a book row, a chapter tile, the edition switch's
  TB/SIM choices — starts a link drag rather than a word selection, before and after.
- A double-click or drag starting on the add-row and entry-action buttons measured nothing before
  the change either (the buttons' own click takes the press in this harness); those labels are
  proven by `Ctrl+A` (in the selection before, absent after) and by the computed `user-select` on
  the labels and their containers. The action sheet's action buttons and the preview modal's break
  and mode buttons do select on double-click and drag before the change, and read 0 after.

The reading proposal lives in the marked `<style id="proposed318">` block in `reading.html`:

```css
/* the reading shell: sidebar list, chapter rail and phone Filter sheet (the main rail already carries the rule) */
.rail, .panel, .chapters, .search-sheet { -webkit-user-select: none; user-select: none; }
.rail input, .rail textarea,
.panel input, .panel textarea,
.chapters input, .chapters textarea,
.search-sheet input, .search-sheet textarea { -webkit-user-select: text; user-select: text; }
/* the reading header: only the eyebrow and the title select */
.read__head { -webkit-user-select: none; user-select: none; }
.read__eyebrow, .read__title { -webkit-user-select: text; user-select: text; }
/* service add-row labels and entry action button labels, and their phone form, the action sheet */
.entry__start, .entry__add, .slot__add-row, .entry__acts, .sheet__actions { -webkit-user-select: none; user-select: none; }
/* the entry preview modal: break labels and screen-mode labels */
.preview__gap, .preview__screen-mode, .preview__mode-readonly { -webkit-user-select: none; user-select: none; }
```

The `.rail` part already exists in `components.css` (`.rail, .topbar, .drawer-backdrop`, spec 138);
the new declarations are the `.panel`, `.chapters`, `.search-sheet`, `.read__head` (with the
eyebrow/title re-allow), `.entry__start` / `.entry__add` / `.slot__add-row` / `.entry__acts` /
`.sheet__actions`, and `.preview__gap` / `.preview__screen-mode` / `.preview__mode-readonly` ones
and the input re-allow. `.search-aside` is deliberately not in the block: the desktop filter panel
keeps selecting (FR-009). Implementation (Plan) moves these into `components.css`.

- **Layout / position**: unchanged; no element moves, shows or hides, on either page.
- **Size / spacing**: unchanged; no box measurement changes.
- **Colour / typography**: unchanged; the selection highlight is simply never painted over the
  projector page, the reading shell, the header's controls, the service's button labels or the
  modal's break and mode labels.
- **States**: projector — service screen · entries panel · Go To panel · shortcuts sheet · empty
  service, all reachable from the preview's state buttons; each state's drags, `Ctrl+A` and copies
  measured 0 after the change, or, for the fields, unchanged. Reading — Bible chapter · song list
  · Tata Ibadah · search results, all reachable from the preview's state buttons, plus the Filter
  sheet dialog, the entry preview modal (editable and read-only footer) and the phone action sheet,
  each opened from the preview's buttons; each measured as above. The projector's Go To loading
  lock and media screens carry no preview state (they need JS/server state); the rule is on the
  page root, so they follow from the same measurement.
- **Motion**: none added.
- **Responsive**: no change. The projector rule sits on the page root and is constant at any
  viewport. The reading rules sit on the named regions and hold wherever they are painted,
  including inside the phone drawers; the verse text's own phone rule (unselectable at ≤720px, a
  long-press rule in `components.css`) is not changed, the Filter sheet is the ≤720px form of the
  corpus filter, and the action sheet is the ≤720px home of the entry actions. Touch long-press
  behaviour (iOS `-webkit-touch-callout`) is not measured here — no WebKit harness on this
  machine.
- **Focus**: unchanged: clicking the projector page blurs its field as today, and its fields still
  take focus when their panel opens (Go To opens with its field focused). On the reading page the
  rail's single Tab stop (R79), each list's single Tab stop (R80) and the fields' focus are
  unchanged.

## Assumptions

- "Nothing is selectable or copiable" (projector) covers every word the projector page paints
  outside the two fields: screen head and lines, the corner cue's text, both panels' own text
  (heading, rows, label, count, hints), the shortcuts sheet, the empty notice, loading labels, and
  media time labels.
- The projector's two search fields are the only text fields on that page today
  (`#entry-list-search`, `#projectorFindInput`, both `input[type="search"]`); the rule is written
  for `input` and `textarea`, so any field a later slice adds keeps selection.
- "Sidebars" (reading, 2026-12-28) is read as the first sidebar list (`aside.panel`: the books,
  songbooks and services list); the chapter rail (`aside.chapters`) is named separately and the
  main rail (`aside.rail`) is already `none` today.
- "Search everything is selectable except the filter sheet" (2026-12-29) is read as the Filter
  sheet dialog (`dialog.search-sheet#searchFilterSheet`, the ≤720px form of the corpus filter,
  R97) being the one unselectable part of search: the landing field `#searchQuery`, the results,
  the results intro and the desktop filter panel (`aside.search-aside`: title, counts, chips) all
  keep (or gain) selection. This reverses the earlier Draft assumption that the search controls
  aside was unselectable. If the owner meant the whole filter surface (calling the desktop panel
  too "the filter sheet"), adding `.search-aside` to the FR-009 rule is one selector and changes
  nothing else.
- "Reading header: eyebrow, title. everything else is not selectable" is read as
  `header.read__head` unselectable with `.read__eyebrow` and `.read__title` restored to text;
  "everything else" covers the header's action buttons (Project, Add verse, Media files, Use
  template, row actions), the Bible edition switch (TB/SIM) and the edit history (Undo/Redo).
- "Reading content: bible: all the texts; songs: all the texts" is read as "the reading text keeps
  selecting as today" — no new `none` is placed on reading content. Existing rules stay: the verse
  number `.v__n` is `none` today and is not changed; at ≤720px the verse text is `none`
  (`#readBody .v, .v__text`, a long-press rule in `components.css`) and is not changed. If the
  owner wants verse numbers selectable, that is a separate change.
- "service: all the texts, except the add row button's labels and the service entry action
  button's labels": the Tata Ibadah entries' text (`.tatib__tx`, `.read__sec`, `.slot__kind`)
  selects as today; the add-row labels (`.entry__start`, `.entry__add`, `.slot__add-row`: "+ Text",
  "+ Song", "+ Passage", "+ Media", "+ Note", "+ Add option") and the entry action buttons
  (`.entry__acts`: Preview, Edit, Delete) do not. Their ≤720px form, the shared action sheet's
  `.sheet__actions` (Open song, Preview, Edit, Delete), carries the same labels and is included;
  the sheet's entry title (`.sheet__title`) is reading text and still selects.
- "preview modal: the add break and remove break label are not selectable, the break mode switch
  labels are not selectable": `.preview__gap` ("Add break" / "Remove break") and
  `.preview__screen-mode` ("Multi-line" / "Single-screen") are `none`; the rest of the modal — the
  entry lines (`.preview__row`), the reference (`.preview__ref`) — selects as today. Where editing
  is not allowed the switch is hidden and the footer reads "Custom breaks"
  (`.preview__mode-readonly`); that is read as the same break-mode label and is unselectable too
  (it selected before). If the owner wants that footer selectable, drop the one selector.
- A double-click or drag that starts on a link or on a control whose click takes the press
  measured nothing before the change either; those parts are proven through `Ctrl+A`, the computed
  `user-select`, and (for the action sheet and the modal's buttons) double-clicks and drags that
  do select before.
- The main rail's `user-select: none` already exists (`components.css`, `.rail, .topbar,
  .drawer-backdrop`, written for a long press on the rail controls); this slice adds the search
  field re-allow inside its region and does not change the existing rule's coverage of the rail
  and topbar.
- No copy-event handler and no `Ctrl+A` interception on the projector page; on the reading pages one
  small `keydown` listener in `static/web/reading.js` handles exactly the owner's refinement: a
  `Ctrl+A`/`Cmd+A` (no Alt, no Shift) pressed while `#bookFilter` or `#songFilter` — the sidebar
  filters, inside `#panel`/`#chapters` — holds focus calls `preventDefault()`, blurs the field and
  runs the browser's own Select All, so the selection is the reading stage's text alone (the same
  selection `Ctrl+A` gives from the stage). With that exception, with the named regions
  unselectable, a copy leaves the clipboard holding only what was selected and `Ctrl+A` outside a
  field selects only what the map allows — measured. This leaves every existing key shorthand and
  pointer zone untouched.
- The rules use `user-select: none` with the `-webkit-user-select: none` prefix and restore
  `user-select: text` on `input` and `textarea` inside the regions and on `.read__eyebrow` /
  `.read__title` (the projector rule on the page root; the reading rules on the named regions —
  `.panel`, `.chapters`, `.search-sheet`, `.read__head` (eyebrow/title restored), `.entry__start`,
  `.entry__add`, `.slot__add-row`, `.entry__acts`, `.sheet__actions`, `.preview__gap`,
  `.preview__screen-mode`, `.preview__mode-readonly`); measured in Chromium only — the standards
  behaviour is the same in Firefox and Safari.
- The OBS dock, the overlay and any other surface the owner has not yet named are outside this
  revision — the owner asked to wait until they name the whole set of selectable and copiable
  texts; a further surface joins this Draft (still pre-gate-1) or becomes its own slice.
- The sidebar-filter `Ctrl+A` refinement (owner, 2026-12-29) is read as covering the two sidebar
  filter fields only (`#bookFilter`, `#songFilter`): the stage's own search field (`#searchQuery`)
  and the desktop search filter panel (`aside.search-aside`) keep their accepted behaviour, and a
  context-menu Select all opened inside a sidebar filter keeps the browser's field behaviour.
- After the owner reported the filters' placeholder and text still looking selected on Ctrl+A
  (2026-12-29, screenshot probe): the DOM selection and clipboard excluded them, but Chromium's
  native document Select All still paints the highlight over the input's value and placeholder.
  Read as part of "only selectable if you select it manually": the two sidebar filter inputs get
  `::selection { background: transparent; color: inherit }` while unfocused (the focused field
  paints a manual drag as today), and the `Ctrl+A` listener keeps its stage selection.
- `bump: patch` is expected (a user-visible behaviour change); the level is declared at Plan and
  reviewed at gate 2.
- No `[NEEDS CLARIFICATION]` markers: every default above is recorded here for the owner to strike
  at gate 1.

## Clarifications

### Session 2026-12-28

- No questions were needed for the projector surface: the owner named the surface and its one
  exception; the measured preview decides the rest; defaults are in Assumptions for gate-1 review.
- Q: gate 1 on the projector-only draft → A (owner, 2026-12-28): "Changes needed — I'll say what"
  and asked to wait until they name the whole set of selectable and copiable texts. The slice
  stayed at Specify; nothing proceeded past gate 1.
- Q: which other surface? → A (owner, 2026-12-28): "everything on the main rail, sidebars, and
  chapter rail are not selectable, except for the texts inside search fields" — the reading page's
  shell.

### Session 2026-12-29

- Q: gate 1 on the reading-shell revision → A (owner, 2026-12-29 01:22): "Changes needed — I'll
  say what", followed by the full selection map, region by region: reading header (eyebrow, title
  select; everything else not); search (everything selectable except the filter sheet); reading
  content (Bible: all the texts; songs: all the texts; service: all the texts, except the add row
  button's labels and the service entry action button's labels); preview modal (the add break and
  remove break label not selectable, the break mode switch labels not selectable).
- Revision (2026-12-29): the full map was folded into this Draft at Specify while pre-gate-1
  (SDD-25), measured on `preview/reading.html`; the spec stays Draft, the card stays in Backlog,
  and nothing proceeds until the owner accepts gate 1 — or names further surfaces, which join this
  Draft or become their own slice (SDD-26).
- Defaults recorded for gate 1 (not blocking questions; the measured preview decides): "the
  filter sheet" is the phone Filter sheet dialog and the desktop filter panel is selectable (the
  earlier Draft assumption reversed); the read-only footer "Custom breaks" is included with the
  break-mode labels; the phone action sheet's actions are included with the entry-action labels;
  the header's "everything else" includes the TB/SIM edition switch, the Undo/Redo history and the
  action buttons; `.v__n` and the ≤720px verse rule stay unchanged.
- Q: gate 1 on the full-map revision → A (owner, 2026-12-29): "Accept — go on to plan it". The spec
  is accepted as written; the defaults above stand uncorrected. Plan begins (SDD-09: Accept is
  permission to plan, not permission to implement); whether the card leaves Backlog is the owner's
  board move (BRD-04).

### Session 2026-12-29 — refinement after Fold (owner testing the local branch server)

- Q: sidebar filters and `Ctrl+A` → owner: "can you make the search filters on the sidebars only
  selectable if you select it manually in it? i mean, when i press ctrl+A, it only select
  everything outside the sidebars (or, in other ways, only texts on the reading stage)".
- A (implemented, same slice): the two sidebar filter fields (`#bookFilter`, `#songFilter`) are
  selectable only by hand inside the field (drag; typing replaces the dragged span), and a
  `Ctrl+A`/`Cmd+A` pressed while one of them holds focus leaves the field and selects the reading
  stage's text instead of the field's value — the same selection `Ctrl+A` gives from the stage.
  FR-013, US8 and SC-012 were updated; the rules stay CSS, with one `keydown` listener in
  `static/web/reading.js` for the Ctrl+A path (measured: field-focused Ctrl+A selected the field's
  value before — `Matius`, `Kej` — and the stage text after: 6,421 characters on the live Matius 5
  page). The stage's own search field (`#searchQuery`) and the desktop search filter panel
  (`aside.search-aside`) are unchanged.
- Follow-up (owner, 2026-12-29): "both the placeholder and the texts in the search filters still
  get selected when i ctrl+A" — the selection string excluded them, but Chromium painted the
  highlight over the input; fixed with `.panel input:not(:focus)::selection, .chapters
  input:not(:focus)::selection { background: transparent; color: inherit }` in the spec 318 CSS
  block. The test `test_ctrl_a_paints_no_highlight_on_the_sidebar_filters` compares screenshots:
  437 painted pixels before the rule, 0 after (a manual drag in the focused field still paints).
