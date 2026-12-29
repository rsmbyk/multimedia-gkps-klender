# Preview: the projector page and the reading page select only the texts the owner named

**Spec**: `specs/318-projector-selection/spec.md`
**Shape**: `static`
**Revised**: 2026-12-29 (full selection map: reading header, search, reading content, preview modal)
**Open**: `specs/318-projector-selection/preview/index.html` (projector page) and
`specs/318-projector-selection/preview/reading.html` (reading page), opened directly

## Run

none: open either file directly. `index.html` assembles the real `projector.html` and
`projector_controls.html` structure — the mouse zones, screens, corner cue, entries
panel, shortcuts sheet, Go To panel and empty notice — and links the project's real
`fonts.css`, `tokens.css` and `projector.css` by relative path. `reading.html`
assembles the real `reading/base.html` structure — topbar, main rail, sidebar list,
chapter rail, reading header (eyebrow, title, actions, edition switch, edit history),
stage, search controls aside, the phone Filter sheet dialog, the Tata Ibadah entries
with their add rows and entry action buttons, the phone action sheet and the entry
preview modal (editable and read-only footer) — and links the project's real
`tokens.css`, `components.css` and `generate.css` by relative path. No server, no
copied styles.

Each page carries the proposal twice over: as a marked, toggleable `<style
id="proposed318">` block (the "See production (before)" button disables it), and its
own live readout (`Selection: n characters` plus the computed `user-select` values).

## The projector preview (`index.html`)

| State | How to reach it | What to look for |
| --- | --- | --- |
| after (proposal applied, default) | open the page | drag over any page text, double-click a word, `Ctrl+A`: nothing highlights and the readout stays `0` characters |
| before (production) | the "See production (before)" button, top right | the same gestures select the page's words: stage, cue, panels, sheet, notice; `Ctrl+C` copies them |
| service screen | the "Service" state button | drag across the head and the two lines → 0 characters (93 before) |
| entries panel | the "Entries panel" state button | drag across the heading and rows → 0 (61 before); the panel's search field still selects by drag and `Ctrl+A` and copies exactly the selected span |
| Go To panel | the "Go To panel" state button | drag across the label, result and footer hint → 0 (41 before); the field still selects and copies |
| shortcuts sheet | the "Shortcuts" state button | drag across a group heading and a key row → 0 (23 before) |
| empty service | the "Empty service" state button | drag across the notice → 0 (50 before) |
| known gap | — | the Go To loading lock and media screens have no preview state (they need JS/server state); the rule is on the page root, so they follow the same measurement |

The projector numbers (Chromium 159, 1440×900):

| Measure | Before | After |
| --- | --- | --- |
| computed `user-select`, body / `.screen__line` / cue | auto / auto / auto | none / none / none |
| computed `user-select`, `.entry-list__heading` / `.projector-find label` / `.sheet` | auto / auto / auto | none / none / none |
| computed `user-select`, `#entry-list-search` / `#projectorFindInput` | auto / auto | text / text |
| drag over stage lines | 93 characters | 0 |
| drag across cue / double-click a cue word | 38 / 9 characters | 0 / 0 |
| drag across entries panel heading and rows | 61 characters | 0 |
| drag across Go To label and result | 41 characters | 0 |
| drag across shortcut sheet / empty notice | 23 / 50 characters | 0 / 0 |
| `Ctrl+A` outside a field (service / entries / Go To / shortcuts / empty) | 157 / 245 / 237 / 355 / 93 characters | 0 in all five states |
| clipboard after `Ctrl+A` then `Ctrl+C` | the selected text (173–404 characters) | unchanged (8-character sentinel) |
| entries field: drag / `Ctrl+A` → copied | `pujian jem` (10) / `pujian jemaat` (13) | same |
| Go To field: drag / `Ctrl+A` → copied | `Matius 2` (8) / `Matius 2` (8) | same |

The projector proposal lives in the marked `<style id="proposed318">` block in
`index.html`:

```css
body.projector { -webkit-user-select: none; user-select: none; }
body.projector input, body.projector textarea { -webkit-user-select: text; user-select: text; }
```

## The reading preview (`reading.html`)

| State | How to reach it | What to look for |
| --- | --- | --- |
| after (proposal applied, default) | open the page | `Ctrl+A` outside a field selects the stage's text alone on Bible, song and Tata Ibadah pages; the header's eyebrow and title still select; the search results (with their desktop filter panel) still select; the Filter sheet, the service's add-row and entry-action labels and the preview modal's break and mode labels do not; the search fields still select and copy |
| before (production) | the "See production (before)" button, bottom right | `Ctrl+A` also picks up the sidebar's headings and book names, the chapter numbers and titles, the header's edition switch, history and action buttons, the service names and the add-row and entry-action labels, and the preview modal's break and screen-mode labels |
| Bible chapter | the "Bible chapter" state button (default) | `Ctrl+A`: 684 before, 506 after (the stage's eyebrow, title and text); no "Kejadian", "TB", "SIM", "Project", "Undo", "Redo"; the eyebrow `ALKITAB `, title `Matius ` and verses still select; a drag from the eyebrow across the title takes 24 characters after (36 before, the Undo/Redo history in between); the sidebar list, chapter rail and main rail compute `none`; `#bookFilter` still selects `Mati` by drag and `Matius` by `Ctrl+A` |
| song list | the "Song list" state button | `Ctrl+A`: 400 before ("PKJ", "Bersyukurlah", "Add verse", "Project"), 198 after; the song text still selects (`Haleluya`); `#songFilter` still selects `Haleluy` / `Haleluya` |
| Tata Ibadah | the "Tata Ibadah" state button | `Ctrl+A`: 640 before ("Ibadah Syukur", "NKB 12", "+ Text", "+ Song", "Preview", "Edit", "Delete", "+ Add option"), 207 after; `Haleluya`, `Nyanyian ` and `DOA` still select; the add-row and entry-action labels compute `none`; `#songFilter` (labelled "Filter sections") still selects |
| search results | the "Search results" state button | `Ctrl+A`: 427 before and after — the desktop filter panel stays selectable (`FILTER ` by double-click, its title and chips by drag, "Semua" in `Ctrl+A`); the results intro `Results ` and `#searchQuery` (`sih` / `kasih`) still select |
| Filter sheet (≤720px form) | the "Filter sheet (≤720px form)" button, in the search results state | `Ctrl+A` in the sheet: 64 characters (77 copied) before, 0 after with the clipboard unchanged; drag from its title across its last chip: 62 before, 0 after; double-click its title / a chip's label: `Filter ` (7) / `Semua` (5) before, 0 after |
| Entry preview modal | the "Entry preview modal" button | `Ctrl+A` in the modal: 194 before ("Remove break", "Add break", "Multi-line", "Single-screen"), 145 after (the entry text and reference alone); double-clicks `Remove ` / `Add ` / `Multi` / `Single` and drifts across the gaps and the switch → 0 after; the entry line `Haleluya` and the reference still select |
| Entry preview · read-only footer | the "Entry preview · read-only footer" button | `Ctrl+A`: 183 before ("Custom breaks", "Remove break", "Add break"), 145 after; double-click the "Custom breaks" footer `Custom ` (7) → 0 |
| Action sheet (phone entry actions) | the "Action sheet (phone entry actions)" button | `Ctrl+A`: 51 before ("Open song", "Preview", "Edit", "Delete", "Nyanyian Pembuka"), 17 after (the entry title alone); double-clicks `Open ` / `Delete` and the drag across the actions → 0 |
| phone width | a 390×844 viewport | Bible `Ctrl+A` 143 → 73 ("TB", "SIM", "Undo" gone, "Matius" kept); Tata Ibadah 378 → 207; the ≤720px verse rule and `.v__n` are unchanged |
| known gap | — | the ≤720px drawers themselves have no separate state; the rules sit on the named regions and the phone Filter sheet and action sheet are separate states above |

The reading numbers (Chromium 159, 1440×900; phone rows at 390×844).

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
| `#searchQuery` | auto | auto |

**`Ctrl+A` with focus outside a field, and the copy after it**

| State | Before | After |
| --- | --- | --- |
| Bible chapter | 684 characters ("Kejadian", "TB", "SIM", "Project", "Undo", "Redo" among them); copied 737 | 506 — eyebrow, title and stage text; copied 517 |
| Song list | 400 ("PKJ", "Bersyukurlah", "Add verse", "Project"); copied 450 | 198 — stage alone; copied 205 |
| Tata Ibadah | 640 ("Ibadah Syukur", "NKB 12", "+ Text", "+ Song", "Preview", "Edit", "Delete", "+ Add option"); copied 727 | 207 — stage and entry texts; copied 216 |
| Search results | 427 (desktop filter panel "Semua" included); copied 464 | 427 — unchanged; copied 464 |
| Search results + Filter sheet open (focus in the sheet) | 64 characters, 77 copied ("Filter results", "Done", "Semua", "Alkitab", "Kidung") | 0; clipboard unchanged (8-character sentinel) |
| Entry preview modal (editable footer) | 194 ("Remove break", "Add break", "Multi-line", "Single-screen"); copied 205 | 145 — entry text and reference alone; copied 151 |
| Entry preview modal (read-only footer) | 183 ("Custom breaks", "Remove break", "Add break"); copied 193 | 145 — entry text and reference alone; copied 151 |
| Action sheet (phone entry actions) | 51 ("Open song", "Preview", "Edit", "Delete", "Nyanyian Pembuka"); copied 60 | 17 — "Nyanyian Pembuka" alone; copied 18 |
| Phone 390×844, Bible chapter | 143 ("TB", "SIM", "Undo", "Matius") | 73 — eyebrow, title, stage headings; "Matius" kept |
| Phone 390×844, Tata Ibadah | 378 ("Nyanyian Pembuka", chapter rail list) | 207 — stage and entry texts; "Nyanyian Pembuka" kept |

**Double-clicks and drags (before → after)**

| Gesture | Before | After |
| --- | --- | --- |
| double-click the eyebrow / the title (Bible) | `ALKITAB ` (8) / `Matius ` (7) | same |
| double-click the eyebrow (song) | `NKB ` (4) | same |
| drag from the eyebrow across the title (Bible header) | 36 characters: `ALKITAB · MATIUS\n\n\nUndo\n\nRedo\nMatius` | 24 characters: `ALKITAB · MATIUS\n\nMatius` |
| double-click the history's Undo/Redo, the Project button; drag across the edition switch | nothing (buttons/links do not start a text selection here) | nothing |
| double-click a Bible verse / drag within it | `Ketika ` (7) / `Ketika Yesus melihat orang banyak itu, naiklah Ia ke atas bukit dan setelah Ia duduk, datang` | same |
| double-click a song verse / drag within it | `Haleluya` (8) / `Haleluya, pujilah Tuhan, hai segala ban` | same |
| double-click a Tata Ibadah text / drag within it | `Haleluya` (8) / `Haleluya, pujilah Tuhan, hai se` | same |
| double-click a section heading / a slot kind label | `Nyanyian ` (9) / `DOA` (3) | same |
| double-click or drag on the add-row and entry-action buttons | nothing (measured empty) | nothing |
| drag from the sidebar group heading to the last book name / double-click the heading | 82 characters (`PERJANJIAN LAMA Kejadian Mazmur Yesaya PERJANJIAN BARU Matius Markus Lukas Yohanes`) / `PERJANJIAN ` (11) | 0 / 0 |
| drag starting on a chapter tile or a book row; double-click a chapter tile | nothing (a link drag) | nothing |
| double-click the desktop filter panel's title / drag title→last chip | `FILTER ` (7) / `FILTER BY SECTION … Tata Ibadah` | same (still selectable) |
| double-click a desktop filter chip's label | nothing | nothing |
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
| `#bookFilter`: `Ctrl+A` while focused in it | the reading stage's text alone — the same selection as `Ctrl+A` from the stage (6,421 characters on the live Matius 5 page; the filter's value absent), field value and range unchanged; before the refinement it selected the field's value (`Matius`, 6) |
| `#songFilter` (song list and Tata Ibadah): drag → copied | `Haleluy` (7) |
| `#songFilter`: `Ctrl+A` while focused in it | the reading stage's text alone (836 characters on the live song page, 450 on the Tata Ibadah page); before it selected `Haleluya` (8) |
| `#searchQuery` (search landing field, on the stage): drag / `Ctrl+A` | `sih` (3) / `kasih` (5) — unchanged |
| typing after a manual drag in a sidebar filter | replaces the dragged span (`X`) |

The preview's own script carries the same `keydown` listener as `static/web/reading.js`
(it is off while "See production (before)" is showing): with the cursor in `#bookFilter` or
`#songFilter`, `Ctrl+A` blurs the field and runs the browser's Select All, so the readout
shows the stage selection; dragging in the field still selects its text. In the product
the listener lives in `static/web/reading.js`. The `proposed318` block also carries
`.panel input:not(:focus)::selection, .chapters input:not(:focus)::selection { background:
transparent; color: inherit; }`: an unfocused sidebar filter paints no highlight over its
value or placeholder after a Ctrl+A (Chromium paints the input even when the selection and
clipboard exclude it — owner report 2026-12-29); a drag inside the focused field still paints.

Accuracy notes:

- A double-click or drag starting on a link — a book row, a chapter tile, the edition switch's
  TB/SIM choices — starts a link drag rather than a word selection, before and after.
- A double-click or drag on the add-row and entry-action buttons measured nothing before the change
  either (the buttons' own click takes the press in this harness); those labels are proven by
  `Ctrl+A` (in the selection before, absent after) and by the computed `user-select`. The action
  sheet's action buttons and the preview modal's break and mode buttons do select before the
  change, and read 0 after.

The reading proposal lives in the marked `<style id="proposed318">` block in
`reading.html`:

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

The `.rail` part is already in `components.css` (`.rail, .topbar, .drawer-backdrop`,
spec 138); the new declarations are the `.panel`, `.chapters`, `.search-sheet`, `.read__head`
(with the eyebrow/title re-allow), `.entry__start` / `.entry__add` / `.slot__add-row` /
`.entry__acts` / `.sheet__actions`, and `.preview__gap` / `.preview__screen-mode` /
`.preview__mode-readonly` ones and the input re-allow. `.search-aside` is deliberately not in
the block: the desktop filter panel keeps selecting. Implementation (Plan) moves these into
`components.css`.

The `Ctrl+A` rows were read with each preview's own switcher bar hidden, so they are
the product page alone. Each measurement is a before/after pair on the same page
with the same harness; the probes live outside the repo (`probe10`, `probe11`).

## Live or static

Static: the change is pure CSS on server-rendered markup; nothing fetches. The
previews show what markup and CSS do; the E2E tests (Plan) measure the same readouts
on the real pages.
