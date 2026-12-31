# reading

**capability**: `reading`
**last folded**: 2026-12-31
**slices**: `324-freshness-in-place`, `320-consistent-target-cue`, `319-escape-minimizes-bible-sidebar`, `318-projector-selection`, `317-mini-bible-tile-alignment`, `312-undo-legacy-row-delete`, `311-in-place-changed-row-flash`, `310-reading-stage-undo-redo`, `308-drag-cancel-escape-right-button`, `316-hymn-verse-lyric-editing`, `303-search-results-placeholder`, `296-mobile-reading-layout`, `291-confirmation-opener-disabled`, `293-in-place-list-updates`, `289-note-heading-icon-overlap`, `287-operator-note-entry`, `286-song-verse-picker-reset-and-save-gate`, `282-media-row-hover-preview`, `281-entry-modal-preview`, `280-edit-fill-in-prefill`, `279-chooser-preview-read-only`, `278-chooser-accent-curve`, `277-picker-menu-backdrop`, `273-reading-keyboard-navigation`, `274-discard-use-template-progress`, `272-open-book-filter-on-new-passage`, `270-softer-scrollbars`, `271-replace-media-entry-file`, `268-rail-tooltip-delay`, `267-daynight-theme`, `264-copy-as-template`, `262-pending-row-date-overlap`, `260-slot-entry-titles`, `258-live-reading-freshness`, `254-entity-versioning`, `256-enter-confirms-delete`, `255-use-template-progress-persist`, `257-modal-scroll-containment`, `253-use-template-progress`, `252-empty-date-group`, `246-media-library-bible-rail`, `245-rail-fetch-feedback`, `244-picker-menu-scrollbar-edge`, `243-navigation-loading-feedback`, `241-tatib-reorder-kept`, `240-entry-modal-title`, `238-passage-search-pickers`, `237-sidebar-mark-centering`, `235-empty-song-verse-summary`, `236-song-modal-scrollbar`, `234-open-created-template`, `233-song-sort-retained`, `232-verse-reference-notice`, `231-add-verse-in-header`, `230-song-verse-script-boot`, `226-verse-modal-header-rule`, `225-open-created-songbook-song`, `224-empty-song-add-verse-row`, `223-songrow-focus-ring-clip`, `221-empty-reading-stage`, `222-add-song-parent-closed`, `220-initial-search-focus`, `214-sidebar-entry-kind-marks`, `215-copy-template-dialog`, `213-slot-kind-badge`, `212-copy-confirm-layer`, `210-song-verse-picker`, `209-open-created-service`, `201-sidebar-date-focus`, `199-sidebar-activity`, `197-dock-bucket-head-pin`, `195-hotfix-batch`, `193-reading-project-button`, `190-sidebar-delete`, `189-song-verse-editing`, `188-legacy-bookmarks-to-services`, `164-dock-fluid-width`, `163-media-dialog-file-picker-cancel`, `159-preview-body-ring`, `162-song-verse-empty-state`, `151-rail-icons`, `154-audio-times-inline`, `153-preview-tabs-row`, `150-references-token-order`, `144-passage-song-icons`, `148-media-library-refresh-flicker`, `146-media-and-transfer-age-buckets`, `147-transfer-icon-column`, `145-media-size-precision`, `143-add-bar`, `142-entry-surface`, `140-stage-link-affordance`, `141-projector-window-reopen`, `139-home-search-center`, `138-sidebar-overlay-stack`, `137-reading-text-wrap`, `136-remove-offline-library`, `134-sidebar-save-freshness`, `126-songbook-short-header`, `127-site-name-tab`, `128-songbook-hymn-separator`, `129-sidebar-empty-states`, `130-empty-service-tiles`, `131-retire-break-entry`, `132-tatib-sidebar-date-buckets`, `133-text-modal-large-frame`, `135-tatib-sidebar-row-clamp`
The public reading surfaces: the search-first shell, Alkitab, Kidung, and Tata Ibadah — what each page
shows in its header, title, stage and sidebars. Every page is painted from its own server response; the
saved-copy requirements this file carried until 2026-10-26 are retired.

**This file starts at spec 126.** No capability tree existed while specs 001–125 landed, so the requirements
they shipped are not folded here; they live in their dated slice records under `specs/` and are folded as a
slice touches them. `R<n>` is stable within this file and is never reused or renumbered.

### R1 — A song page's header cites its songbook by its short name

The song route's header (`.read__eyebrow`, above the title) SHALL name a hymn-book song by its songbook's
short name and the song's number — `PKJ 4` — never by the songbook's full name. A song of an ordinary
(non-hymn) songbook SHALL show that songbook's full name, because its songs carry no numbers and the name is
the whole citation.

#### Scenario: hymn song with a short name
- WHEN `/songs/<id>/` opens for a song of a hymn songbook with a short name
- THEN the header reads `PKJ 4` (short name, a space, the number, the sub-number uppercased)

#### Scenario: sub-number
- WHEN the song carries a sub-number (`number=24`, `sub_number='a'`)
- THEN the header reads `KJ 24A`

#### Scenario: songbook without a short name
- WHEN the hymn songbook's short name is empty
- THEN the header reads the full songbook name followed by the number, never a bare number

#### Scenario: unnumbered hymn song
- WHEN a hymn book holds a song with no number
- THEN the header reads the songbook's short name alone, with no trailing space

#### Scenario: ordinary songbook
- WHEN the song belongs to a songbook that is not a hymn book, with or without a short name set
- THEN the header reads that songbook's full name

#### Scenario: the tab follows the header
- WHEN a song page opens
- THEN the document title reads `<header> — Multimedia GKPS Klender`

### R2 — A saved reading page shows its server route's header and title

**Removed 2026-10-26 by `136-remove-offline-library`.** There is no saved copy: the browser library,
`static/web/offline-render.js` and the service worker are gone, and every page is painted from its own
server response (ADR 0007). The requirement and its scenarios described a page that no longer exists.

### R3 — The tab names the site, and the index's tab stops at the name

Every reading page's document title SHALL name the site `Multimedia GKPS Klender` — the product name the
rest of the application already uses. The index SHALL read that name alone: the site root, the temporary
home, and the search route opened with no query, which all render the search-first landing. Every other
reading page SHALL keep the leading text it carries today and append ` — Multimedia GKPS Klender`.

The page's visible and assistive text is outside this requirement: headings, the search field's accessible
name, the logo's `alt` and the rail's labels keep the congregation name `GKPS Klender`.

#### Scenario: the index
- WHEN `/`, `/home/`, or `/search` with no query opens
- THEN the document title is exactly `Multimedia GKPS Klender`, with nothing after it

#### Scenario: a reading page
- WHEN a Bible chapter, song, Tata Ibadah service, section landing, results page or the Media Library opens
- THEN the document title is its leading text followed by ` — Multimedia GKPS Klender`

#### Scenario: an in-place edition switch
- WHEN the Bible edition changes without a navigation
- THEN the title becomes `<book name> <chapter> — Multimedia GKPS Klender`, so the tab does not rename
  itself while the edition does

### R4 — The Kidung panel puts hymn books first, then the ordinary songbooks A–Z, behind one separator

The Kidung panel SHALL list hymn songbooks before ordinary songbooks. Hymn songbooks SHALL keep the accepted
panel order — descending count of their non-deleted songs, the name breaking a tie. Ordinary songbooks SHALL
be ordered by their case- and diacritic-folded name, compared ordinally, with the original name breaking an
exact tie, so the order does not depend on the database's collation or the browser's locale data.

One separator SHALL be drawn between the two groups, and it SHALL be the panel's own group rule
(`2px solid var(--divider)`, `10px` margin and `10px` padding), not a new element. Neither group carries a
heading, label or caption. A group with no rows — because no songbook of that kind exists, or because the
panel filter emptied it — SHALL draw no separator.

An empty panel SHALL say so: when no group has rows — no songbook exists, or the filter matches neither —
the panel shows its empty view, on first load as well as after filtering. While one group still has rows,
only that group shows: no separator, no empty view.

The grouping and order SHALL be the same on the Kidung index, a songbook page and a song page, and the
current row and the per-row edit button SHALL stay on the rows they marked before.

#### Scenario: the panel
- WHEN `/songs/` opens
- THEN every hymn songbook precedes every ordinary songbook, with one separator between them and no heading

#### Scenario: the ordinary side
- WHEN the ordinary songbooks are listed
- THEN they read A–Z by their folded names, `Buku Ende HKBP` among the `b`s, a case-only pair broken by the
  original name

#### Scenario: an emptied group
- WHEN the panel filter leaves one group with no rows
- THEN no separator is drawn above the surviving group

#### Scenario: an empty panel
- WHEN `/songs/` opens with no active songbook, or the filter matches no row in either group
- THEN the panel body holds no group and the empty view reads “No matching songbooks.”

### R5 — A saved Kidung panel draws the same two groups

**Removed 2026-10-26 by `136-remove-offline-library`.** The saved Kidung page it constrained is gone with
the library; the server route's own grouping is R4.

### R6 — An empty Tata Ibadah quarter-centres its four add tiles

A service that holds no items and can be edited SHALL show its invitation — the heading, the hint and the
four add actions — with its centre a quarter of the way down the reading area the header leaves, not at its
middle, and never overlapping the header. The four actions SHALL be one horizontal row of square, icon-only
tiles: 52px at a full-width column, 10px apart, the glyph alone on the face, and the sentence `Add Passage`,
`Add Song`, `Add Text`, `Add Media` carried as the accessible name and the tooltip. A reading column narrower
than 300px SHALL take them three and one at full size rather than shrinking them below 44px.

The server template, the saved renderer and the rebuild that follows deleting a service's last entry SHALL
paint the same tiles. A service that holds items is outside this requirement: it keeps the header-to-body gap
and the top-aligned flow it has always had.

#### Scenario: an empty service
- WHEN a service with no items opens at any width
- THEN the block's centre sits a quarter of the way down the reading area under the header, never above it
- AND its four actions stand in one row of 52px squares, or three and one when the column is under 300px

#### Scenario: naming a tile
- WHEN a tile is hovered, focused or read by a screen reader
- THEN it is named `Add Passage`, `Add Song`, `Add Text` or `Add Media`, in that order
- AND no visible label text appears in the row

#### Scenario: the last entry deleted in place
- WHEN the only entry is deleted without a reload
- THEN the rebuilt block is the same row of tiles, in the same place

#### Scenario: the saved copy
- WHEN an empty service is rendered from the saved library
- THEN its tiles carry the same labels, one glyph each and the same square size as the server route

**Modified by spec 296 (2026-12-15)**: at ≤720px the invitation block centres vertically in the stage instead of at the quarter mark (owner review); the quarter-band above still governs wider windows. The nothing-open stage likewise centres in the stage box at phone width.

### R7 — A sidebar list's empty state says which nothing it is

Each of the shell's two sidebar lists SHALL show one empty-state block at a time, centred on that list's
pane — a glyph above a title above a hint — rather than a line in the pane's corner. With no rows in the
list the block SHALL carry that section's own "nothing yet" copy; with rows present but none matching the
filter it SHALL carry that list's "no matching" copy; with at least one matching row it SHALL not be shown.
The first column SHALL name its own list (books, songbooks, Tata Ibadah); the second SHALL name its
contents (songs, sections). The block is not a control: it SHALL NOT take the pointer, the wheel or focus.

The block SHALL be hidden in the collapsed mini panel and in the Bible's chapter list, where chapters are
never filtered and a book without text is a property of the edition. A page built from the saved library
SHALL carry the same copy and the same glyphs as the server route it mirrors.

#### Scenario: a list with no rows
- WHEN a Tata Ibadah has no sections, or a songbook has no songs
- THEN the block shows `No sections yet.` / `No songs yet.` with that list's invitation beneath it,
  centred on the pane

#### Scenario: a filter that matched nothing
- WHEN the list holds rows and the filter matches none of them
- THEN the block shows `No matching sections.` / `No matching songs.` under a magnifier with a cross,
  with `Try a different search.` beneath it

#### Scenario: a match, or a cleared filter
- WHEN at least one row matches, or the filter is cleared
- THEN the block is not shown

#### Scenario: a list that is both empty and filtered
- WHEN a list with no rows is filtered anyway
- THEN it keeps the "nothing yet" copy: the filter did not empty it

#### Scenario: the first column's own words
- WHEN the books, songbooks or Tata Ibadah column is filtered to nothing
- THEN its title names that column's list, never another column's

#### Scenario: the saved copy
- WHEN a route is rendered from the saved library before the online update arrives
- THEN both blocks carry the server route's copy and glyphs

#### Scenario: the collapsed panel
- WHEN the first column is collapsed to its mini rail
- THEN no block is shown

### R8 — A retired entry kind stops being offered, and what it wrote keeps working

An entry kind MAY be retired without deleting what it already wrote. A retired kind SHALL offer no creation
control on any surface — the server template, the rebuild after a deletion and the saved renderer — and the
writing endpoints SHALL refuse it with the same answer an unknown kind gets, so a stale page or a direct
request cannot create or edit one by any route. The Break kind is the first retired kind: its add row, its
empty-state tile and its edit form are gone, and `+ Break` no longer exists anywhere.

What the kind already produced SHALL keep working unchanged: an existing Break SHALL still draw its one
full-width divider on the stage and its row in the sidebar, still contribute its blank projector screen, and
still reorder by drag or keyboard and delete from its divider. Its stored kind value and its display name
SHALL be kept, because every reader — the stage, the sidebar, the projector, search and the saved page — keys
off them, and the legacy `END_OF_SECTION` row of the older table is a different shape and SHALL be untouched.

#### Scenario: no surface offers one
- WHEN a service's add rows, the start bar or an empty service's tiles are read
- THEN the offered kinds are Passage, Song, Text and Media
- AND no `+ Break` control or `Add Break` tile exists

#### Scenario: a direct request
- WHEN a save request names the retired kind, or the edit form of an existing break is asked for
- THEN the answer is `404` and nothing is created or changed

#### Scenario: an existing break
- WHEN a service holding a Break opens, projects, or is read from the saved library
- THEN the divider, its place in the order, its sidebar row and its projector screen are exactly as before
- AND its Delete still removes it and closes the order up

### R9 — The Tata Ibadah list groups by age, and today is marked

The dated Tata Ibadah list SHALL group its rows into four age buckets, in this order and under these
labels: `Upcoming` (today or later), `Last 30 days` (one to thirty days before today), `Earlier this
year` (older than thirty days and in the present calendar year) and `Older` (anything older). The present
day SHALL be the congregation's calendar day in `Asia/Jakarta`, never the server's UTC date. A bucket
holding no rows SHALL draw neither a heading nor a separator, and the buckets kept SHALL stay in the order
above.

Inside `Upcoming`, rows dated today SHALL come first and the remaining future rows SHALL follow farthest
date first; every other bucket SHALL list its newest date first. Within one date, rows SHALL break ties on
creation time, newest first.

A row dated today SHALL carry a `Today` badge between its name and its date, and no other row SHALL carry
one; the badge SHALL be drawn on the action accent (`--active-bg` fill with `--active-ink` ink), and the
row's accessible name SHALL end `— today`. While the row's actions are revealed (hover or an action
button's `:focus-visible`), the badge SHALL be hidden the way the row's date is — the controls take the
trailing edge where the badge sits — and SHALL return when the reveal ends; focusing the row's link
alone SHALL NOT hide it. (spec 132; reveal hide added by spec 195, clarified by spec 201)

#### Scenario: the badge steps aside for the row's actions
- WHEN a today row is hovered or one of its action buttons takes focus
- THEN the badge is not painted while the edit and delete controls are up, and paints again at rest
- WHEN the row's link is clicked and the pointer leaves
- THEN the badge paints again
- AND the row's accessible name still ends `— today`

The operator dock's picker SHALL group by the same four buckets, in the same order and under the same
labels, and SHALL mark today with the same badge. It SHALL NOT tint a row for being today or for being
upcoming: the bucket heading carries the age, and the badge carries the day.

The saved copy of the page SHALL draw the same four buckets, the same row order and the same badge,
computing its present day in `Asia/Jakarta`, so a page opened a day after it was saved buckets by that day
and not by the day it was written.

The month heading and the month group key SHALL be gone from both renderers and from the in-page
reconciler; a group SHALL carry `data-bucket` with its bucket key (`upcoming`, `last-30-days`,
`earlier-this-year`, `older`). The panel filter SHALL keep working across the buckets, hiding a bucket it
empties together with that bucket's separator. Template mode (`?mode=template`) SHALL be unchanged: one
`Templates` heading over the undated services, sorted by their folded names.

#### Scenario: the four buckets
- WHEN `/tatib/` opens with a service in each age bucket
- THEN the headings run `Upcoming`, `Last 30 days`, `Earlier this year`, `Older`, in that order

#### Scenario: the boundary
- WHEN a service is dated exactly thirty days before today
- THEN it sits under `Last 30 days`
- AND a service dated one day earlier sits under `Earlier this year` when it is in the same calendar year

#### Scenario: early January
- WHEN today is early in January and a service is dated in the last days of December
- THEN it sits under `Last 30 days`, because the window is days, not months

#### Scenario: today
- WHEN a service is dated today and another is dated two months from now
- THEN the today row is the first row of `Upcoming`, above the two-month-out row
- AND only the today row carries the `Today` badge

#### Scenario: an emptied bucket
- WHEN the panel filter leaves a bucket with no visible row
- THEN that bucket's heading is hidden and the separator above the next bucket goes with it

#### Scenario: the dock
- WHEN `/obs/dock` opens against the same services
- THEN its picker shows the same four headings and the same badge
- AND no row is tinted for today or for being upcoming

#### Scenario: the saved copy
- WHEN a saved `/tatib/` page is opened
- THEN its headings, bucket keys, rows and badges equal the server route's for the day it is opened

#### Scenario: template mode
- WHEN `?mode=template` is on
- THEN the undated list still shows one `Templates` heading and no bucket

### R10 — A text entry's form is the media modal's large frame

A service entry's text form SHALL be drawn in the same dialog frame as the media create form: `840px`
wide and `760px` tall, each clamped to the window (`100vw − 32px` and `100dvh − 32px`). The frame SHALL
carry that dialog's chrome — no content padding, a title band padded `20px 26px` over a 1px divider at
21px type, top-level fields and the mode switch inset `26px` from the sides and `14px` apart, and an
action row inset `26px`, `14px` above and `20px` below, drawing no divider of its own.

The entry form renders its title directly in the dialog content, with no
`.editor__head`; the inset and the one rule SHALL therefore sit on its title itself.
The head-bearing editors keep spec 226's rule: their head carries the inset and the
title carries neither padding nor a border. This distinction SHALL survive both
markup shapes (spec 240).

Inside that frame the Text field SHALL take the height the switch, the title field and the action row
leave: the field SHALL grow and its textarea SHALL grow with it, so the box ends `14px` above the action
row and never pushes that row out of the dialog.

The frame SHALL be chosen by what the form is, not by a kind's script. A text form — Create and Edit — and
a media Create form SHALL carry `data-editor-size="large"`; the passage, song and media Edit forms and the
old-item forms SHALL NOT carry it, and SHALL keep the compact dialog: 480px wide, content padded 22px,
the action row divided by a 1px rule.

Below a 650px window the large frame's gutters SHALL fall to 18px and its title band to `16px 18px`, as
the media create form already drew them.

The editor dialog SHALL be placed against the window and not the document, so that its position does not
change with the page's scroll offset; an absolutely positioned child inside it (the date popover) SHALL
keep resolving against the dialog.

The text form's behaviour SHALL be unchanged: the Multi-line/Single-screen switch and its help line, the
Save guard that disables while the text is blank, the hidden `default_screen_mode` field, and the
re-render that follows a rejected save.

#### Scenario: the two create dialogs
- WHEN `+ Text` and `+ Media` are opened on a service at 1440×900
- THEN both dialogs measure 840×760 at (300, 70), with a 72.5px title band, fields 788px wide at x=326 and an action row at y=772 that is 38px tall

#### Scenario: the Text box inside the frame
- WHEN the New text form is open and empty
- THEN its textarea is 419px tall, ending 14px above the action row
- AND the Edit form's textarea is 507px tall on the same dialog

#### Scenario: a scrolled page
- WHEN an entry's Edit is opened on a service scrolled to the bottom of the window
- THEN the dialog is centred on the window and neither edge is clipped

#### Scenario: the other forms
- WHEN the passage, song or media-edit form is opened
- THEN it keeps the compact 480px dialog with its divided action row

#### Scenario: a narrow window
- WHEN the window is 390×844
- THEN the frame is 352×760, its title band padded `16px 18px`, its fields inset 18px, and the page behind gains no scrollbar

#### Scenario: the headerless form after spec 226
- WHEN New text, Edit text or New media is opened after the head-based title change
- THEN the title text still starts 26px/21px from the dialog with one 1px divider under a 72.5px band, while a verse editor's head keeps its single rule

**Modified by spec 296 (2026-12-15)**: at ≤720px the large frame's content scrolls internally when the viewport is short instead of clipping (the frame height rule above is unchanged at desktop heights), and editor text renders at 16px so phone keyboards do not zoom the form (R94).

### R11 — A sidebar edit keeps every visible reading view current

After a successful edit of a Tata Ibadah, songbook or song from a reading-shell sidebar editor, every
currently visible representation of that record SHALL show the saved values without a page reload, a
sidebar reopen or any further navigation: its sidebar row, the stage heading and content when the stage
shows that record, and, when search results are open, the current result set and each affected group
count for the query already in the field.

The refresh SHALL stay on the current route and preserve the current query, the selected record, the
sidebar's open, mini and closed states, both filters, both scroll positions and keyboard focus — except
that a row which no longer matches an active filter or query may leave the list. An unrelated stage
SHALL keep its content and its route: editing a Kidung row while a Bible chapter is open changes the
Kidung lists only.

The document title SHALL be the title the refreshed route renders, following `R1` and `R3`; a save never
composes a tab title of its own. A save the server rejects SHALL leave every visible reading value
unchanged, and an entry edited inside an open Tata Ibadah SHALL keep its existing in-place stage and
contents refresh.

#### Scenario: a Tata Ibadah renamed from the first sidebar
- WHEN an open service is renamed in the first sidebar and saved
- THEN its first-sidebar row and stage heading show the saved name, the tab shows `<saved name> — Multimedia GKPS Klender`, and the page did not reload

#### Scenario: a song renamed from the second sidebar
- WHEN an open song's title is edited in the second sidebar and saved
- THEN its second-sidebar row and stage heading show the saved title, and the tab keeps its header-derived title (`R1`), not the song title

#### Scenario: a songbook renamed from the first sidebar
- WHEN the open song's songbook is renamed and saved
- THEN the songbook row, the song list heading and the song page's tab show the saved name, and the song itself is still on screen

#### Scenario: a Kidung edit while a Bible chapter is open
- WHEN a songbook row is renamed while the stage shows a Bible chapter
- THEN the songbook row shows the saved name and the chapter, its route, the pane states, the filter, the scroll and the focus stay as they were

#### Scenario: a search result that still matches
- WHEN a song in an open search result is renamed so that it still matches the query
- THEN the result shows the saved title, the group count is current, and the query and results page are unchanged

#### Scenario: a search result that stops matching
- WHEN the renamed song no longer matches the query
- THEN it leaves the results and the group counts are current, with the query and results page still in place

#### Scenario: a rejected save
- WHEN the server returns the form with a validation error
- THEN no reading row, heading or tab shows the unsaved values

#### Scenario: an entry inside an open service
- WHEN an entry is edited from the open Tata Ibadah
- THEN the stage and the contents list update in place, as they did before this requirement
### R12 — A Tata Ibadah contents row is three lines, ellipsized

A service-order row in the reading sidebar SHALL be capped at three visual lines of its own text, and a row that
does not show all of its text SHALL end in `…`. No row's label SHALL be cut at 60 characters: the cap is the row's
height, not a character count.

An untitled Text entry or legacy `TataIbadahItem` row SHALL carry the first three lines of its body, the third
ending `…` when the body holds more; a titled one SHALL carry its title alone. A song row SHALL carry its heading
and its `Bait …` line, the heading occupying at most two lines and the `Bait …` line always drawn — when the
heading cannot fit two lines it ends `…` and the `Bait …` line is still the third. A passage, media or section
break row SHALL obey the same three-line cap over its label as rendered.

A row of any kind SHALL wrap a run wider than the pane at the pane's edge instead of overflowing it, so no line —
and no `…` — sits past the row's right edge. The panel filter SHALL keep matching the entry's whole text, however
much of it the row shows. A page rendered from the saved library SHALL draw the same rows: the same lines, the same
wrapping and the same trailing `…` as the server route it mirrors.

#### Scenario: a row that hides text
- WHEN a text body holds more than three lines
- THEN the row shows the first three, the third ending `…`, and is three lines tall

#### Scenario: a row that fits
- WHEN a row's text fits in one, two or three lines
- THEN it ends without `…` and is exactly as tall as its own lines

#### Scenario: a 64-character title
- WHEN a title of 61 to 64 characters fits in three lines
- THEN all of it is shown, with no silent cut at 60

#### Scenario: an unbroken run
- WHEN a body or title is one unbroken string wider than the pane, such as a pasted link
- THEN it wraps inside the row at the pane's edge, and no part of it sits past the right edge

#### Scenario: a song row
- WHEN a song entry has a `Bait …` line and a heading that needs more than two lines
- THEN the heading is capped at two lines ending `…`, and `Bait …` is the third line
- AND when the heading fits, it takes one or two lines above that same `Bait …` line

#### Scenario: a song with no verse line
- WHEN a song entry's target is deleted or no verses are stored
- THEN its heading may use all three lines

#### Scenario: the saved copy
- WHEN a service page is opened from the saved library
- THEN its rows carry the same lines, breaks and trailing `…` as the server page's

### R13 — A reading page's text wraps at its pane

A run of text wider than the box that owns it SHALL wrap at the box's edge on every reading surface —
the page title, section and item headings, verse and lyric lines, body paragraphs, search result rows
and the Preview modal's lines — and SHALL NOT be painted past it. No reading route SHALL scroll
horizontally because of text.

The rule SHALL reach a surface by inheritance from that surface's own root, so a text run inside it
is covered without naming each element. Wrapping SHALL NOT change the layout's own measuring: a title
keeps the box width it has today, and the language toggle keeps the line it takes today. A run that
already fits SHALL render as it does now — the same line count, box height and width.

A surface that declares its own cut SHALL keep truncating: the sidebar's service and songbook rows and
the media library's filenames stay one line ending `…`, and a contents row keeps its three-line clamp
(R12).

#### Scenario: a title at the column's limit
- WHEN a service's or a song's 64-character unbroken title is opened at 1440×900, 1280×800 or 390×844
- THEN it wraps inside the reading pane, no part of it sits past the pane, and the document does not scroll sideways

#### Scenario: a body paragraph holding a link
- WHEN a Text entry's body is a pasted URL wider than the pane
- THEN it wraps inside the pane instead of running past it

#### Scenario: a heading and a verse
- WHEN a Bible pericope heading or a verse line holds a run wider than the pane
- THEN it wraps at the pane's edge, at every width

#### Scenario: a search result and the Preview modal
- WHEN a search result's title, or a rendered line in the Preview modal, is wider than its box
- THEN it wraps inside it

#### Scenario: text that fits
- WHEN a title or a body already fits its box
- THEN it takes the same line count, height and width as before this requirement

#### Scenario: a surface that truncates
- WHEN a sidebar service row or a media filename is longer than its row
- THEN it stays one line ending `…`, and a contents row keeps its three-line clamp


### R14 — Below 1272px the sidebars are drawers over the page; below 720px a toolbar carries them

Below 1272px the sidebars SHALL NOT take width from the stage: opening one SHALL leave the stage's
width unchanged, and the drawer SHALL be painted over the page with the rail above it, so it reads as
sliding out from under the rail. Only one section's stack SHALL be open at a time; the second level
SHALL cover its parent exactly — same left edge, same width — rather than offset beside it. A click on
the dimmed page behind the stack, and the Escape key, SHALL close the whole stack; the rail SHALL
reopen the level that was last open for its section. While a level travels, no level below it SHALL
be drawn, and a stack opening or closing SHALL move all its levels at once rather than one after
another. Above 1272px the columns SHALL push as they do
today.

Below 720px the rail's strip SHALL be replaced by a top toolbar — the drawer control at its left end
beside the logo, the light/dark control at its right — and the rail SHALL become a full-width menu
drawer under that toolbar, its destinations shown with their names. The control SHALL carry two
glyphs only: a menu glyph when nothing is open, a close glyph when anything is; it SHALL NEVER step
back one level. Choosing a section SHALL open its list over the menu, which stays underneath. A
Tata Ibadah service SHALL offer no contents drawer at this width: its rows open the service's page and
close the stack. Neither the Project control nor the projector-window control SHALL be drawn.

A row's reorder handle SHALL show on the same terms, and dragging it SHALL own the gesture rather
than becoming the list's scroll.

A row's edit control SHALL show without a pointer hover wherever the pointer cannot hover, and at the
phone width; and at that width a row SHALL stack its name over its date rather than clip the date
beside the always-visible control. Every icon in the toolbar SHALL be drawn at one size.

#### Scenario: a drawer over a 768px window
- WHEN a sidebar is opened at 1024px or 768px
- THEN the stage keeps the width it had, the drawer floats over it, and the second level covers the first exactly

#### Scenario: a level travels alone
- WHEN the second level opens over its parent, or the stack closes
- THEN no level below the travelling one is drawn, and every open level moves in the same frame

#### Scenario: the stack closes
- WHEN the dimmed page or Escape is used with a two-level stack open
- THEN every level closes and the page is whole again

#### Scenario: the rail restores
- WHEN the rail is used after a two-level stack closed
- THEN that section's first and second levels both reopen

#### Scenario: a phone's menu
- WHEN a 425px window opens the control
- THEN the rail is a full-width drawer of named destinations, and choosing one slides its list over the still-open menu

#### Scenario: a service on a phone
- WHEN a Tata Ibadah row is tapped at 425px
- THEN the service's page opens, the drawers close, and no contents drawer is offered

#### Scenario: a row on a phone
- WHEN a sidebar row is shown at the phone width, or under a touch pointer
- THEN its edit control is visible without hover, its date sits under its name, and neither runs under the control

#### Scenario: the desktop
- WHEN the window is 1440px wide
- THEN the columns push the stage exactly as they did before this requirement

**Modified by spec 296 (2026-12-15)**: at ≤720px the books drawer's collapse control is not drawn (mini is a desktop state; the drawer closes via toolbar/backdrop/Escape); the chapter back control is a labelled full-width bar with a chapter number grid and no scroll chevrons (R89); a phone row's edit/delete controls are not drawn — holding the row opens the backdrop sheet (R87 supersedes the "edit control is visible without hover" clause above); and the toolbar carries the reading identity on Bible/Song/Tata Ibadah pages (R88), with the stage scrolling below it. The Tata Ibadah contents drawer remains unoffered at this width.

### R20 — Above 1272px Escape closes the sidebar that holds keyboard focus

Above 1272px the two sidebars are two levels, and Escape closes only the one that holds keyboard
focus: the contents list when focus is inside it, the first list when focus is inside it, and
neither when focus is on the stage, the body or the rail. The other sidebar stays open, and focus
moves to the section's rail tile. A filter with text clears and closes nothing; an empty filter
closes the list that holds it and leaves the other open. An open `<dialog>` owns Escape. Below
1272px R14's whole-stack rule is unchanged.

#### Scenario: the focused sidebar closes
- WHEN focus is in the contents list and Escape is pressed above 1272px
- THEN the contents list closes, the first list stays open, and focus moves to the section rail tile

#### Scenario: the other sidebar stays open
- WHEN focus is in the first list and Escape is pressed above 1272px
- THEN the first list closes, the contents list stays open, and focus moves to the rail tile

#### Scenario: no sidebar has focus
- WHEN focus is on the stage, the body or a rail tile and Escape is pressed above 1272px
- THEN no sidebar closes

#### Scenario: a filter
- WHEN a filter holds text and Escape is pressed
- THEN the filter clears and no sidebar closes; when it is empty, the list that holds it closes and the other stays open

#### Scenario: the drawer stack
- WHEN the window is 1024px with a two-level stack open and Escape is pressed
- THEN the whole stack closes, as R14 says

### R15 — The landing page's search field sits on the window's middle

On the landing page the search field SHALL be vertically centred on the window's middle, within 1px,
at every width from 320px to 1920px — the field's own border box, not the logo-and-field block it is
part of. The logo SHALL keep its 96px box 26px above the field, whole, and the landing page SHALL stay
exactly one window tall, adding neither a vertical nor a horizontal scrollbar.

The section SHALL be as tall as the box the stage leaves it, so the phone layout — where the stage pads
for its toolbar — centres on the same terms as the desktop rather than 36px low. The stage's two
vertical paddings SHALL be stated once, so a layout that moves one moves the measurement with it.

The views that are not the landing SHALL NOT move: a results page's compact bar keeps its place at the
top of the stage and never recentres on a resize, and a reading page keeps its column where it was.

#### Scenario: a desktop window
- WHEN the landing page is opened at 1920×1000, 1440×900, 1280×800 or 1024×768
- THEN the field's box centre equals the window's middle within 1px, the logo sits 26px above it, and the page is one window tall

#### Scenario: a phone
- WHEN the landing page is opened at 720×900, 600×800, 390×844 or 320×568
- THEN the field is on the middle on the same terms, with the logo wholly inside the window above it

#### Scenario: the results page
- WHEN a query is submitted and the window is then resized
- THEN the compact bar stays at the top of the stage, its field 46px (or 82px at the phone width) from the stage's top, and never recentres

#### Scenario: a reading page
- WHEN a saved reading page is opened
- THEN no search section is painted, and the reading column occupies the stage exactly as before

**Modified by spec 303-search-results (2026-12-25)**: a search-results page's two-region layout keeps the compact bar at the top of the stage with the results list and the right-side corpus filter panel drawn beside it, and the filter panel is part of the results page, not the landing — so the results list offsets are measured against the compact bar, and the landing (R15) is untouched by the filter.

### R16 — A service on air offers the way back to its projector window

While this page's Tata Ibadah is the browser's live service and the display is on, the reading page's
project group SHALL draw a second control immediately before Stop projecting: an icon-only button
**34 × 34 px** whose accessible name and tooltip read `Open projector window`, drawn on the desktop
widths the Project control is drawn on and never at the phone width (R14). It SHALL NOT be drawn in
any other state — off air, hidden, released, or another service live.

Pressing it SHALL open `/projector` in the browser's `gkps-projector` window at the screen that is on
air and SHALL NOT write the display state; when that window is already open it SHALL be brought
forward without loading the projector page again. Stop projecting SHALL keep releasing, and closing
the projector window SHALL keep leaving the state untouched. When the pane is narrower than the
group, the group SHALL wrap inside the pane rather than cross its right edge — the live group with
Media files measures 280.4 px in the 240 px pane of a 1280 window, and 181.7 px without it.

#### Scenario: reopening a closed window
- WHEN a service is on air at screen 4 and its projector window has been closed
- THEN the control reopens the window on `/projector` showing screen 4, and the state is unchanged

#### Scenario: an open window
- WHEN the projector window is already open
- THEN the control brings it forward without loading the page again

#### Scenario: nothing on air
- WHEN the display is released, hidden, or naming another service
- THEN the control is not drawn and Project is the only projection control

#### Scenario: a narrow desktop
- WHEN the window is 1280px wide and the service has media
- THEN the group wraps inside the 240px pane, no part of it crosses the pane's edge, and the header is 111px tall

### R17 — A stage entry link reads as text until it is pointed at

A Tata Ibadah stage's entry titles SHALL be painted in the same ink as the text around them, with no
resting underline, in both themes. Pointing at one SHALL underline it 3px below the text without
changing its colour, and keyboard focus SHALL draw the same underline. The entry's floating controls
SHALL hold a column of their own at the item's right edge, so no title or media name is drawn under
them; while the reading pane is narrower than 700px their labels SHALL collapse to icons, and the
label SHALL remain available to assistive technology.

#### Scenario: at rest
- WHEN a stage's entries are shown in either theme
- THEN every entry title is the heading's ink with no underline

#### Scenario: pointed at
- WHEN the pointer rests on an entry title, or the title is reached with the keyboard
- THEN the title gains a 3px underline and keeps its colour

#### Scenario: the controls
- WHEN an entry is hovered, at any width
- THEN its Preview / Edit / Delete controls sit in their own column and no title or media name is drawn under them

#### Scenario: a narrow pane
- WHEN the reading pane is narrower than 700px, as on a phone or a 1440px window with both sidebars open
- THEN the controls show as three icons and each still carries its name for assistive technology

**Modified by spec 296 (2026-12-15)**: at ≤720px window width the floating controls are not drawn at all — tapping the entry opens the backdrop sheet (R91); the icon-collapse rule above still governs panes narrower than 700px at wider windows.

### R18 — A service entry draws no box until it is pointed at

A Tata Ibadah stage's entries SHALL draw no surface at rest, in both themes: no fill and no outline
on an entry or on a section break. Pointing at an entry, reaching it with the keyboard deliberately,
or holding its editor open SHALL fill it with `--icon-hover-bg` inside the box it already owned —
`min-height: 56px`, `padding: 8px 8px 8px 12px`, a 9px radius and the reserved controls column —
and quiet focus restoration SHALL NOT fill it. A media entry SHALL keep its own geometry
(`min-height: 80px`, `padding: 16px 16px 16px 64px`, a 42px tile at `left: 13px`) and a section
break SHALL keep its 56px box, its 2px rule and its diamond.

#### Scenario: at rest
- WHEN a stage is shown with nothing hovered or focused
- THEN every entry and section break paints no background and no inset ring, in either theme

#### Scenario: pointed at
- WHEN an entry is hovered, deliberately focused, or owns the open editor
- THEN it fills with the same tint its rail's icons use, and keeps its box and its words in place

#### Scenario: every kind
- WHEN a service holds text, scripture, song, media and section-break entries
- THEN each draws no resting surface, and the media tile and the break's rule still identify them

### R19 — A service's add rows open over the seam, and nothing moves

A Tata Ibadah stage's add rows SHALL keep a fixed slot in the flow and draw their bar over that slot,
so that opening or closing a row SHALL NOT move any block: no entry's top, no section break's
position and no scroll height SHALL change on hover, on focus or while a modal is open. The bar
SHALL be centred horizontally on the column and vertically on the seam, and its hit area SHALL be no
wider than its buttons, so an entry's own preview, edit and delete controls stay reachable while the
row is open. Each seam SHALL paint a 1px line, faint at rest and stronger while its row is open.
Every row SHALL remain reachable by pointer, by a hover band of its own, and by keyboard focus.

#### Scenario: opened
- WHEN the pointer enters an entry, or deliberate focus lands inside it
- THEN both rows around it open, and every block keeps its position and the page its height

#### Scenario: the bar
- WHEN a row is open
- THEN its bar is centred on the column and on the seam, and the entry's own controls remain clickable

#### Scenario: at rest
- WHEN nothing is hovered
- THEN each seam paints a faint line and no bar is drawn

#### Scenario: keyboard
- WHEN a row's first button takes focus by Tab
- THEN the row opens and its buttons are reachable

**Modified by spec 296 (2026-12-15)**: at ≤720px each seam instead draws an explicit in-flow full-width ＋ row (the add buttons' dashed style) that opens the add-options sheet for that seam (R91); above 720px this requirement's seam-bar behaviour is unchanged, including the start bar.

### R20 — A transfer row keeps its icon column, and a long name ellipsizes

A row of the Transfers dialog SHALL keep a 32px column for its direction glyph, and that column SHALL
NOT be narrowed by the row's content. A name wider than the text column SHALL end in an ellipsis
inside the column the row reserves — the list's width less its padding, the 32px mark and the 12px gap
— and SHALL NOT change the row's width, its height, or the mark's width. Every row's name and status
label SHALL share one left edge, in every list the dialog draws and at every window width it is drawn
at.

#### Scenario: a list that mixes lengths
- WHEN the dialog draws rows whose names both fit and overrun the text column
- THEN every glyph shares one left edge, and every name and status label shares one left edge

#### Scenario: a long name
- WHEN a name is wider than the text column
- THEN it ends in an ellipsis, the row keeps its 72px height on a 1440px window, and the mark stays 32px

#### Scenario: a narrow window
- WHEN the window narrows until the dialog shrinks (580px → 382px at a 420px window)
- THEN the text column absorbs the loss (482px → 284px) and neither the mark nor the two left edges move

#### Scenario: the rail's own list
- WHEN the same rows are drawn from the rail rather than the library button
- THEN the geometry is the same, because one renderer draws both

### R21 — A media size reads in the unit that still shows its number

Every size the product prints SHALL be drawn in the largest decimal unit in which its value is at least
one — `B`, `KB` (1,000 B), `MB` (1,000 KB), `GB` (1,000 MB) — so that a non-empty file never reads as
zero, and SHALL carry one decimal only when that decimal is not zero. A value that would round to `1000`
SHALL be drawn in the next unit. The New media card, a Media Library row and the Media Library Total
SHALL draw every size through one function.

#### Scenario: a small file
- WHEN a 12,345-byte file is chosen on the card
- THEN its line reads `Image · 12.3 KB`, and a 512-byte file reads `Image · 512 B`

#### Scenario: a whole value
- WHEN a size is a whole unit
- THEN it reads `2 KB`, `1 MB` or `200 MB`, with no trailing `.0`

#### Scenario: every surface
- WHEN the same file is drawn on the card, in its library row and in the library Total
- THEN all three print the same string

### R22 — The Media Library list groups by age, not by upload day

The Media Library's list SHALL group its rows into three age buckets, in this order and under these
labels: `Last 30 days` (uploaded today or up to thirty days ago), `Earlier this year` (older than
thirty days and in the present calendar year) and `Older` (anything older). These SHALL be the Tata
Ibadah list's own windows and words (`R9`), and the present day SHALL be the congregation's, in
`Asia/Jakarta`. A bucket holding no visible row SHALL draw neither a heading nor its spacing.

A row SHALL keep its own full date — `Image · 28 Oktober 2026 · 7 KB` — so the heading only says how
old the group is. The heading SHALL be the list's existing `h2.media-library__group`, unchanged in
type, size, weight, colour, tracking and margins, carrying its bucket key as `data-bucket`
(`last-30-days`, `earlier-this-year`, `older`); the per-upload-day heading SHALL be gone.

Headings SHALL be drawn only while the list is sorted by upload date: a size sort SHALL draw none, and
an ascending date sort SHALL reverse the bucket order so the list still reads oldest first. The type
chips and the `Unused` chip SHALL still filter the list, and a bucket they empty SHALL hide its
heading. The list SHALL have no `Upcoming` and no today bucket: an upload's timestamp is never in the
future, and a file uploaded today is the newest row of `Last 30 days`.

#### Scenario: the three buckets
- WHEN the list opens over files uploaded today, twelve days ago, forty days ago and last year
- THEN the headings run `Last 30 days`, `Earlier this year`, `Older`, in that order, each over its own rows

#### Scenario: the edges
- WHEN a file was uploaded exactly thirty days ago
- THEN it sits under `Last 30 days`
- AND a file uploaded one day earlier, in the same calendar year, sits under `Earlier this year`

#### Scenario: early January
- WHEN today is early in January and a file was uploaded in the last days of December
- THEN it sits under `Last 30 days`, because the window is days, not months

#### Scenario: the sort
- WHEN the list is sorted by upload date ascending, or by file size
- THEN an ascending list draws its buckets oldest first, and a size sort draws no heading at all

#### Scenario: a filtered bucket
- WHEN a type chip or `Unused` leaves a bucket with no visible row
- THEN that bucket's heading and its spacing are not drawn, and clearing the chip restores them

#### Scenario: the row
- WHEN a row is read
- THEN it shows the same icon, filename, full date, size, service links or unused line, cloud control and remove button as before

### R23 — The transfer history groups by age, with today and the last week split out

The Transfers dialog SHALL group its rows into five age buckets, in this order and under these labels:
`Last 24 hours`, `Last 7 days`, `Last 30 days`, `Earlier this year` and `Older`. A transfer's bucket
SHALL be decided by the instant it started, and the first three rungs SHALL be rolling windows measured
from the moment the dialog draws: under twenty-four hours, under seven days, under thirty days. Beyond
thirty days the congregation's calendar year in `Asia/Jakarta` SHALL separate `Earlier this year` from
`Older`. A bucket holding no row SHALL draw no heading.

Active transfers SHALL still draw above finished ones, inside the bucket their start time gives them; a
finished row SHALL be ordered by its end time, newest first, ties by id newest first. A heading SHALL be
an `h3.media-transfers__group` under the dialog's own `h2`, carrying its bucket key as `data-bucket`
(`last-24-hours`, `last-7-days`, `last-30-days`, `earlier-this-year`, `older`), and drawn on the list's
heading numbers. A row SHALL keep its direction glyph, its name and its state — `Completed`, `Cancelled`,
`Failed`, or the percentage while active — and SHALL NOT print its own date: the heading carries the age.
The transfer rail's progress flyout SHALL keep its own shape, its active rows and its seen divider, and
SHALL draw no bucket headings.

#### Scenario: the five rungs
- WHEN the dialog opens over transfers started two hours, three days, twelve days, forty-five days and a year ago
- THEN the headings run `Last 24 hours`, `Last 7 days`, `Last 30 days`, `Earlier this year`, `Older`, in that order

#### Scenario: the edges
- WHEN a transfer started exactly twenty-four hours ago
- THEN it sits under `Last 7 days`, not `Last 24 hours`
- AND one started exactly thirty days ago sits under `Earlier this year`

#### Scenario: a running transfer
- WHEN a transfer is still active
- THEN it draws above the finished rows of the bucket its start time gives it

#### Scenario: the rail
- WHEN the dialog is opened from the transfer rail
- THEN its rows and its seen divider are drawn, and no age heading is

#### Scenario: an undatable row
- WHEN a transfer's start time cannot be read
- THEN it is drawn under `Older` rather than dropped from the history

#### Scenario: the empty history
- WHEN the companion is unavailable or holds no transfer
- THEN the dialog draws its existing empty state and no heading

### R24 — The Media Library's file list is drawn once per refresh, and holds still

The Media Library page SHALL draw its file list once per refresh — on the first load, on **Share
online**, on **Remove**, on a saved setting, and on every later re-read — and SHALL NOT draw an
intermediate state in which a file's known service references are replaced by the one-line `Service
uses unavailable` placeholder. No row SHALL change position during a refresh: every frame from the
triggering action to the settled list shows each row where it finally sits. The page SHALL NOT draw
the list before its references are known; when that read fails it SHALL draw once, with `Service uses
unavailable`, and keep it. The 2s status poll SHALL keep re-reading the companion and SHALL stay
visually inert while the data has not changed. Nothing else about the page changes: the files and
their order, the rows' markup and heights, the filters, the sort, the Unused toggle, the cloud
control's states and the page's title.

#### Scenario: a refresh from an action
- WHEN the owner clicks Share online, opens Remove and cancels, or saves a Media Library setting
- THEN the list is drawn once, and every row's top has a single value from the click to the settled list

#### Scenario: the first load
- WHEN the page opens
- THEN the list appears once, already carrying its service references, and never grows after it appears

#### Scenario: references unavailable
- WHEN the references read fails
- THEN the list is drawn once with `Service uses unavailable` and stays where it is

#### Scenario: a running transfer
- WHEN a transfer is running and the 2s poll re-reads the companion
- THEN the list is redrawn from the same data and no row moves

### R25 — A passage and a song carry a kind mark of their own

A Tata Ibadah stage SHALL mark a passage row and a song row with a small decorative glyph — the rail's
Bible mark for a passage, the rail's beamed note for a song — and SHALL NOT mark a text row, a section
break or a media row. The glyph SHALL sit on the media chip's centre line and the row's title SHALL
take the media title's column, so a media file, a passage and a song share one left rail: the mark
centred, the words from 64px. The glyph SHALL be smaller than the 42px chip and SHALL carry no tint of
its own, so a media file is never mistaken for a passage or a song. The mark SHALL be hidden from
assistive technology, take no pointer, and add no height of its own; a song's title MAY take one more
line where the narrower column wraps it.

#### Scenario: a passage
- WHEN a service holds a passage entry
- THEN its row draws a 20px open book with a Latin cross above it — the same path the rail's Alkitab
  button draws — centred on the media chip's centre line, with the reference starting on the media
  title's column

#### Scenario: a song
- WHEN a service holds a song entry
- THEN its row draws the rail's beamed pair, and its `Bait` line keeps the same left edge as the title

#### Scenario: every other kind
- WHEN the service also holds a text entry, a section break and a media file
- THEN none of them draws a mark, and a text row keeps its own 12px edge

#### Scenario: a deleted target
- WHEN a song's songbook or an included verse was deleted
- THEN the row still draws its song mark, because the mark states the kind, not the availability

#### Scenario: pointed at, and in the dark
- WHEN the row is hovered, or a modal opened from it is up, in either theme
- THEN the mark keeps the stage's meta ink and stays legible on the hover fill

### R26 — The Media Library's references write carries its own refresh's token

The Media Library page SHALL send its service-references write with the write token supplied by the same
refresh's `/status` response, so that the first refresh after the page opens is authenticated and its list
is drawn once, already carrying its references. The token SHALL be in place before the write is sent, and
the head controls SHALL still be applied once, from that same response. No endpoint, payload, header name
or copy changes.

#### Scenario: the first refresh
- WHEN the page opens and its first refresh runs
- THEN the references write carries that refresh's token, and the list is drawn once with its references

#### Scenario: a later refresh
- WHEN any later refresh runs
- THEN it still writes with its own token and still draws once

#### Scenario: the token cannot be had
- WHEN the `/status` read fails
- THEN the page degrades as before — no write, one draw, the disconnected copy

### R27 — An audio file's Preview reads its times as `current / total`

An audio file's Preview SHALL read its two times as one pair — the played time, a `/`, the total — on one
line under the seek bar, right-aligned so the pair's right edge is the bar's right edge. The played time
SHALL NOT sit at the bar's left end. Both numbers SHALL keep updating in place as the audio plays and as
it is seeked, without the line moving or the pair's right edge shifting. The separator SHALL be text, so
assistive technology reads one value rather than two adjacent numbers. Nothing else about the preview
changes: the dialog's width, the 48px play button, the filename line, the 6px bar, the 7px gap above the
line, the 12px type, `var(--head-ink)`, the unavailable state — and the projector's own audio bar
(`.screen__audio-times`), which already read `current / total`.

#### Scenario: the pair
- WHEN an audio entry's Preview opens and the file's duration is known
- THEN the line under the bar reads `0:00 / 5:02` — both numbers together, 5px either side of the slash,
  the total's right edge on the seek bar's

#### Scenario: playing and seeking
- WHEN the audio plays, or the bar is seeked
- THEN both numbers update in place and the pair's right edge does not move

#### Scenario: read aloud
- WHEN the line is read by assistive technology
- THEN it is one value — played, then total — not two numbers run together

#### Scenario: a long file
- WHEN the duration runs past an hour
- THEN the pair reads as the clock does elsewhere (`62:03`), still on one line and right-aligned

#### Scenario: the file cannot be served
- WHEN the local companion cannot serve the file
- THEN the player stays hidden and the line is not drawn, as before

### R28 — The preview's header gives a song's verse tabs a row of their own

The entry preview's pinned header SHALL draw the entry's identity on a title band and, when the entry is a
song with more than one shown verse, the verse tabs on a band of their own beneath it — a sibling of the
title band, never a child. The title SHALL take the header's whole content width before it ellipsizes on
one line. The header SHALL draw exactly one rule: beneath the tab band when one is shown, otherwise beneath
the title band as it always has. The dialog SHALL open with keyboard focus on its scrolling body, never on
a verse tab; while a visible tab band is shown and no screen-mode footer is, `Tab` on the body SHALL move
focus to the selected tab and `Shift+Tab` on that tab SHALL move it back to the body. A preview without
verse tabs SHALL keep its 52px title band, its own rule and its body exactly where they are.

#### Scenario: a long title
- WHEN a song whose title is wider than the dialog opens
- THEN the title fills the header's content width and ellipsizes once, and the tabs stand on the row below it

#### Scenario: one rule
- WHEN a song preview is drawn
- THEN the title band draws no rule, the tab band draws one 14px under the tabs, and the lyrics start 22px below it

#### Scenario: the first focus
- WHEN any preview opens, by pointer or by keyboard
- THEN focus is on the scrolling body and no verse tab carries a focus ring; a keyboard open paints the body's own ring

#### Scenario: the tabs stay reachable
- WHEN the body of a song preview has focus
- THEN `Tab` moves to the selected verse tab and `Shift+Tab` on that tab returns to the body

#### Scenario: no verse tabs
- WHEN a passage, text, image, audio, video or PDF preview opens
- THEN the title band keeps its rule and the body sits directly under it, unchanged

### R29 — The rail names its sections with the marks the stage draws

The main rail SHALL draw one mark per section, and a section's mark SHALL be the same drawing wherever
the product repeats it: the Bible — an open book with a Latin cross above it — on the rail, in the
Alkitab panel's empty state, on a passage row and on the empty stage's Add Passage tile; the beamed
note on the rail, in the Kidung panel's empty state, on a song row and on the Add Song tile; a
clipboard — a board, a clip above it and three rule lines — on the Tata Ibadah rail button and in that
panel's empty state.

No rail mark SHALL reuse a media family's mark. An audio file SHALL draw a five-bar waveform in every
place that mark is drawn (the stage's chip, the Media Library list, the service-media dialog and the
upload preview), and the image, video, PDF and PowerPoint marks and the `missing` fallback SHALL keep
their own shapes.

Every mark SHALL be inline SVG painted with `currentColor`, carry no tint or fill of its own, be hidden
from assistive technology, take no pointer, and sit in the box its surface already authors: 24px in
the 44px rail button, 24px on an empty stage's tile, 20px on a stage row, 23px inside the 42px media
chip. The rail SHALL keep its five destinations in their order, and the Search and Media Library marks
SHALL NOT change.

#### Scenario: the Bible, at every size
- WHEN the rail, the Alkitab panel's empty state, a passage row and the Add Passage tile are drawn
- THEN all four draw the same open book with a Latin cross, at 24px, 48px, 20px and 24px respectively

#### Scenario: a song, at every size
- WHEN the rail, the Kidung panel's empty state, a song row and the Add Song tile are drawn
- THEN all four draw the same beamed pair

#### Scenario: the service order
- WHEN the Tata Ibadah rail button and that panel's empty state are drawn
- THEN both draw a clipboard, and neither draws a page, a folder or a document

#### Scenario: an audio file beside a song
- WHEN a stage holds a song entry and an audio media file
- THEN the song draws the beamed pair and the file draws the five-bar waveform

#### Scenario: the other families
- WHEN the Media Library lists an image, a video, a PDF, a PowerPoint or a file of unknown family
- THEN each draws the mark it drew before this requirement

#### Scenario: the theme
- WHEN the theme changes
- THEN every mark repaints with its own element's ink and needs no repaint of its own

### R30 — A song entry names a song that has no live verses

The song entry's Verses section SHALL be hidden when no song is picked: its label SHALL be hidden
with it, the section SHALL measure 0 px and SHALL offer no checkbox or menu. When the picked song
carries no live verses, the label and the bordered section SHALL instead be visible in both Add and
Edit forms, collapsed to their summary line: the summary SHALL read exactly `This song has no verses`,
the helper/All–Clear row, the tile grid and the readout SHALL NOT be visible, and the summary SHALL
NOT draw a bottom separator (`data-empty="true"`). That state SHALL be in the server-rendered
fragment before any script runs — including an Add form returned by a refused save — and
`verseSummary()` SHALL re-derive it on every later pick without a second animation phase. A song
whose live verses exist SHALL keep the section visible, starting at verse 1 on a fresh pick and at
the saved verse IDs on an edit. Its other lines SHALL read `Bait` plus a collapsed range list
(`Bait 1–2`), whatever the size of the selection, and `No verses: keep at least one` when a song's
boxes were all cleared. A refusal caused by a verse-less song SHALL name the song —
`This song has no verses: pick another song.` — while clearing every box of a song with verses SHALL keep
`Keep at least one verse in the service.` (specs 210 and 235; modified 2026-12-13).
Re-picking the song already selected in the song picker SHALL keep the ticked verse IDs, dropping any
ID the returned verse list does not carry; an empty kept set SHALL stay empty rather than falling back
to verse 1. A pick of a different song, including the first pick of a New entry, SHALL start at verse 1
only. After any programmatic render of the checklist — a fresh pick, a same-song re-pick or a filtered
re-pick — the form's required-field gate SHALL re-evaluate, so Save is enabled exactly when at least one
verse is ticked and the song has verses, and disabled otherwise.

#### Scenario: an empty song names itself
- WHEN a song with no live verses is picked in Add or Edit
- THEN the Verses label and panel remain, holding only the line `This song has no verses`, with no rule under it

**Superseded (spec 210):** the summary drew `All verses` when every box was ticked; the whole set is now
stated as a range list, so that line is gone.

**Superseded (spec 210):** the earlier requirement kept the section visible with a disabled trigger reading
`This song has no verses` and no checkbox drawn. That surface was replaced by a hidden section.

**Superseded (spec 235):** spec 210's answer to "what should a song with no verses show?" was to hide the
whole Verses section, including its label. The section is now shown, collapsed to its summary row. The two
refusal messages and the stale-verse survival rule are unchanged.

#### Scenario: a song with no verses is picked
- WHEN a song whose live verses are empty is picked in the song entry
- THEN the Verses section stays visible with only `This song has no verses`, no checkbox is drawn, and the refusal still names the song

#### Scenario: nothing is picked
- WHEN the song entry opens with no song chosen
- THEN the Verses section is hidden and its summary reads `Pick a song first`

#### Scenario: the first paint of an edit
- WHEN the server renders the form of a stored song entry whose song has no live verses
- THEN the section is hidden in the fragment before any script runs

#### Scenario: the stored verses survive
- WHEN an entry stores verse numbers the song no longer carries
- THEN those numbers remain choices, the section is visible, and the entry stays saveable

#### Scenario: saving a verse-less song
- WHEN Save is pressed with a song that carries no verses chosen
- THEN the field's error reads `This song has no verses: pick another song.` and nothing is written

#### Scenario: clearing a song's boxes
- WHEN every box of a song that has verses is cleared and Save is pressed
- THEN the error reads `Keep at least one verse in the service.`

#### Scenario: re-picking the same song keeps the ticks
- WHEN a New song entry has a multi-verse song picked and verses 1, 2 and 4 ticked, and the operator picks that same song again
- THEN verses 1, 2 and 4 remain ticked and the summary reads `Bait 1–2, 4`

#### Scenario: an Edit entry's saved verses survive a re-pick
- WHEN an Edit entry stores verses 1, 3 and 5 and the operator picks that same song again
- THEN 1, 3 and 5 remain ticked and the summary reads `Bait 1, 3, 5`

#### Scenario: a missing kept ID is dropped and an empty kept set stays empty
- WHEN a same-song re-pick returns a verse list that no longer carries one of the ticked IDs
- THEN the missing ID is dropped and the remaining ticks stay; if none remain, the section reads `No verses: keep at least one` and Save is disabled. Clearing every verse and re-picking the same song likewise leaves the set empty.

#### Scenario: a different song starts at verse 1
- WHEN the operator has verses 1, 2 and 4 ticked on one song and picks a different song
- THEN only verse 1 is ticked and the summary reads `Bait 1`

#### Scenario: Save follows the ticked set after a programmatic render
- WHEN a New entry receives a song and the picker ticks verse 1
- THEN Save is enabled without a second action; clearing every verse disables Save and ticking one enables it again

#### Scenario: the verses cannot be loaded
- WHEN the verses request fails for a picked song
- THEN the failure notice is shown and the section keeps the state it had


### R31 — A preview's play shortcut leaves no focus ring on the dialog

The Preview dialog's body SHALL draw its keyboard focus indicator — a 2px `--focus` ring inset 2px —
whenever the reader reaches it with Tab, and SHALL paint nothing on it after a key that operates the
player, which in an audio or video preview is the space bar. The body SHALL keep DOM focus while the
ring is suppressed, so arrow-key scrolling and the guard at its edges are unchanged, and the ring SHALL
return on the reader's next Tab. A preview opened from the keyboard SHALL show the ring until the first
space press takes it away.

#### Scenario: the play shortcut
- WHEN a pointer opens an audio or a video preview and space is pressed
- THEN the player toggles and no ring is painted on the body or on the dialog's edge

#### Scenario: a keyboard open, then the shortcut
- WHEN the preview was opened from the keyboard, so the ring is showing, and space is pressed
- THEN the ring is gone, the body still holds focus, and playback toggled

#### Scenario: a reader who navigates
- WHEN the reader presses Tab inside the dialog, whatever was painted before
- THEN the body's 2px `--focus` ring is drawn again once the body holds focus

### R32 — A dialog's `cancel` answers only the dialog's own dismissal

An editor dialog SHALL close on a `cancel` event only when that event's target is the dialog itself. A
`cancel` whose target is a descendant SHALL NOT close it — the New media form's file input fires one when
the person closes the file picker without choosing, or re-picks the file already chosen — and the form
SHALL keep its tab, its chosen file, its typed title, its note and its Save state. Dismissing the dialog
itself SHALL keep closing it with its existing motion, and the other editor forms SHALL be unaffected.
Nothing about the dialog's frame, its markup or its copy changes.

#### Scenario: the picker is dismissed with nothing chosen
- WHEN the New media dialog is open on Upload and the person closes the file picker without a file
- THEN the dialog stays open, the upload prompt is still shown and Save is still disabled

#### Scenario: the picker is dismissed with a file chosen
- WHEN a file has been chosen and the person closes the picker again
- THEN the dialog stays open and still shows that file, its name, its size and its note, with Save enabled

#### Scenario: the dialog is dismissed
- WHEN Escape is pressed while the New media dialog has focus
- THEN it closes with its 150ms closing motion, as before

#### Scenario: the dialog is on the Media Library tab
- WHEN a row is selected there and a `cancel` arrives from the file input
- THEN the dialog stays open on that tab with that row still selected

### R33 — The dock fills whatever size it is given

The operator dock's panel SHALL take the dock viewport's full width and height at every width of 320px
and up: no maximum width and no horizontal auto margin, so no strip of background is left beside it, and
the page SHALL NOT scroll horizontally at any width.

The picker SHALL stay a single column at every width: its body keeps block layout, no rule lays its age
buckets out side by side, and every row SHALL span the picker body's content width — the panel's width
less the body's 8px side padding — with its name at the row's left padding and its date right-aligned on
its right padding.

A bucket head SHALL own the strip above its label (specs 197): its box SHALL start at the picker scroller's
own top edge, so no row is painted between the dock's head and the bucket's label, whether the head is at rest
or pinned. Its 14px top padding SHALL be that strip, and the picker's scroll body SHALL carry no top padding
of its own; the label SHALL sit 14px below the divider in both states, so nothing moves when the scroll
begins. The head's foot SHALL stay at the first row it precedes, and the scroller's reserve
(`scroll-padding-top: 37px`) SHALL cover the pinned head so a row scrolled into view is never hidden under it.

Consecutive buckets SHALL be separated by 12px of air carried by the bucket's own section, so it scrolls away
with that bucket and never enters a pinned head; the first bucket's label SHALL stay 14px below the divider.
That puts a bucket's label 26px below the previous group's last row (specs 197).

No other metric SHALL change: the row's 40px minimum height and 10px padding, the `Today` and `On screen`
badges, the transport's 40px arrows and the 5px scrollbar keep their values, and every box at a width of
560px or less SHALL be identical to the dock spec 119 delivered except where specs 197 names it. The runner is
not re-flowed by this requirement: it already filled the panel, and its entries are a sequence.

#### Scenario: a wide dock
- WHEN `/obs/dock` opens in a 1440px dock
- THEN the panel is 1440 wide with its left edge at 0
- AND each picker row is 1424 wide, its name at the row's left padding and its date at its right

#### Scenario: four buckets in a wide dock
- WHEN the picker holds four age buckets in a 1920px dock
- THEN the buckets are stacked in one column, not laid out side by side

#### Scenario: a narrow dock
- WHEN the same page opens in a 420px dock
- THEN the panel is 420 wide and every box is where it was before this requirement

#### Scenario: the scroller
- WHEN the picker is scrolled past a bucket's rows
- THEN that bucket's head's box starts at the top of the scroller, its label 14px below the divider
- AND no row paints above it

#### Scenario: two buckets meet
- WHEN a bucket's rows end and the next bucket's label comes into view
- THEN the label sits 26px below the last row of the bucket above it

### R34 — A Tata Ibadah is a service or a template

Every Tata Ibadah SHALL carry a type — Normal or Template — chosen when it is created and never changed
afterwards. A Normal one SHALL carry a date and a Template SHALL carry none; the pairing SHALL hold in the
model, in every writing endpoint and in the database, and no edit SHALL change a record's type. The New Tata
Ibadah modal SHALL carry the switcher (Normal selected), ask for the date only on a Normal, and offer no
control that empties it; the Edit modal SHALL name the type instead of offering the choice. The panel SHALL
choose its list from the type: dated services by date, templates under Templates. Rows that existed before
this requirement SHALL keep the type they behaved as — a date meant Normal — and no entry is converted.

#### Scenario: creating both types
- WHEN the New Tata Ibadah modal opens
- THEN it offers Normal and Template, and Normal is selected
- AND choosing Template hides the date field and saves a template with no date

#### Scenario: an edit cannot move the type
- WHEN a Normal Tata Ibadah's date is cleared in the Edit modal and Save is pressed
- THEN the save is refused and the date it had is kept

### R35 — A template carries fill-ins and choices

A template's add rows SHALL offer `+ Fill-in` and `+ Choice` after the four kind buttons — `+ Text`, `+ Song`,
`+ Passage`, `+ Media`, in that order — past a hairline; a Normal Tata Ibadah SHALL NOT offer either, and every
writing endpoint SHALL refuse both on one. A fill-in
SHALL be a title/note and one kind — passage, song, text or media — with no content of its own. A choice
SHALL be a title, one kind, and an ordered list of options, each a complete entry of that kind added from the
choice's own row as an indented child row, its mark in the gutter and its title in the slot's own type, and
the row SHALL state how many options it holds — `No options yet` when it holds none, the row then carrying
`+ Add option` itself so the first one can be created. A choice may hold no
options: the template is allowed to be unfinished, and such a choice cannot be settled at generation.

A fill-in's and a choice's mark in the gutter SHALL also state the kind the slot resolves to, as a badge at
the mark's bottom-right corner: a 13px disc overhanging the mark by 4px right and 3px bottom, carrying a
10px glyph drawn on a 12-unit grid at 1.6 stroke — a beamed note (song), an open book (passage), a framed
play mark (media) and three rules (text). The badge SHALL NOT replace the mark's own frame or its `+` / `◎`,
SHALL be `aria-hidden` so the row's accessible name is unchanged, SHALL add no height and move no title, and
SHALL paint the row's own `--icon-hover-bg` over its canvas in every fill state so it never reads as a hole
punched in the row. A slot whose stored kind is unreadable SHALL draw the mark alone, never an empty disc.
(spec 213)

#### Scenario: a slot states its kind
- WHEN a template's page is drawn
- THEN each fill-in and choice row carries a badge naming its kind, the four kinds are told apart without
  reading the row's `Fill-in · Song` line, and no row's height or title moves

#### Scenario: an unfinished choice is still badged
- WHEN a choice holds no options
- THEN its row carries its kind badge and still reads `No options yet`

#### Scenario: adding an option
- WHEN a choice row's `+ Add option` is pressed
- THEN that kind's New modal opens, and the saved entry appears under the choice in its own order

#### Scenario: an option of the wrong kind
- WHEN a text entry is attached to a song choice
- THEN the save is refused

### R36 — A template creates a dated service in two steps

A template's page SHALL replace the projector controls with **Use template**, and that button SHALL open a
modal showing the order view-only: ordinary entries muted and inert, every fill-in and choice live. A fill-in
SHALL be settled by **Set**, which opens that kind's New modal and only validates — nothing is written to the
template — and a choice by **Choose**, which lists its options with their Preview. **Next** SHALL stay
disabled until every slot is settled, with the count on screen; step 2 SHALL be the normal Tata Ibadah form,
the name prefilled and the date at the nearest Sunday; **Create** SHALL ask for confirmation and SHALL create
the service in one transaction, copying the template's order with each slot replaced in place and each
legacy row copied as a legacy row. Generating or abandoning SHALL leave the template byte-identical. The
date picker SHALL initialise whichever way the dialog arrived — a full page load or the sidebar's in-place
stage swap alike. A text or media entry created from a fill-in SHALL carry that fill-in's title, and a
text or media entry created from a choice SHALL carry that choice's title rather than the chosen option's
title; the content copied into the entry is unchanged. For a text or media fill-in, **Set** SHALL open
the kind's New modal with its Title field prefilled from the fill-in's title and disabled — not merely
read-only, so it cannot be focused and cannot be mistaken for a broken field — with a hidden input
carrying that title through the save, including after a validation-error re-render, while every
ordinary Add/Edit and a choice's `+ Add option` SHALL keep that field blank or their own and editable.
(spec 167; swap-path binding added by spec 195; slot-title rules added by spec 260; the field disabled
rather than read-only in spec 266). A text option's Preview from **Choose** SHALL be read-only —
every gap disabled, the mode control replaced by a read-only label, and no save sent; an ordinary
multi-line entry preview stays editable, and an ordinary single-screen entry preview is read-only
with no gap rows and the footer reading `Single-screen`. The preview source SHALL refuse a save of
a read-only split. **Edit** on a settled fill-in SHALL reopen that kind's form filled with the
slot's settled values — the validated data the dialog holds, a restored draft included — under an
`Edit <kind>` heading and in edit-mode picker behaviour: a text fill-in's words and screen mode, a
song's label and ticked verses, a passage's book, chapter and from/to verses in its settled
edition, and a media fill-in's settled file named as currently set and preselected in the Media
Library picker; saving the filled form unchanged SHALL settle the same values again, and a media
re-save SHALL send no upload or re-registration. The values SHALL be honoured only for that fill-in
on that template; a first **Set** stays blank, and a choice's **Change** is unchanged.
(spec 167; swap-path binding added by spec 195; slot-title rules added by
spec 260; the field disabled rather than read-only in spec 266; read-only option preview and
ordinary single-screen read-only added 2026-12-12 by `279-chooser-preview-read-only` (ITEM-303);
settled fill-in Edit prefill added by spec 280)

#### Scenario: the dialog arrives with a stage swap
- WHEN the template's page is reached by clicking through the sidebar and **Next** opens step 2
- THEN clicking the Date field opens the calendar, exactly as it does after a deep-link load

#### Scenario: a settled order
- WHEN every fill-in and choice is settled and **Next** is pressed
- THEN the form asks for a name and a date, and **Create** makes the service

#### Scenario: a choice with no options
- WHEN a choice has no options
- THEN its control is disabled and labelled `No options`, and **Next** stays disabled

#### Scenario: a settled slot names its generated entry
- WHEN a text or media fill-in titled `Doa Pembuka` is settled with a different form title and the service is created
- THEN the generated entry's title is `Doa Pembuka` and the template's own row is unchanged

#### Scenario: a choice names its generated entry
- WHEN a text or media choice titled `Penutup` has an option titled `Ops A` and the service is created
- THEN the generated entry's title is `Penutup` while the option still supplies the content

#### Scenario: the Set title is fixed
- WHEN **Set** opens a text or media fill-in's modal, or that form is re-rendered with a field error
- THEN the Title input holds the fill-in's title and is non-editable, while ordinary Add/Edit and a choice's `+ Add option` stay editable

#### Scenario: a settled fill-in reopens filled
- WHEN a settled text, song, passage or media fill-in is reopened with **Edit**
- THEN its form is headed `Edit <kind>` and filled with its settled values — the words and screen
  mode, the song's label and ticked verses, the passage's book/chapter/from/to, the media file
  preselected and named as currently set — and saving it unchanged settles the same values again

#### Scenario: a text option preview is view-only
- WHEN **Choose** opens a text option's Preview
- THEN the option's text and saved/default split show, every gap is disabled, the mode control is
  replaced by a read-only label, no save is sent, and the chooser and generate modal stay open

#### Scenario: an ordinary single-screen entry preview is read-only
- WHEN an ordinary single-screen text entry's Preview opens on its template page
- THEN it has no gap rows, the mode control is hidden, the footer reads `Single-screen`, and no
  save is sent

### R37 — Any Tata Ibadah copies as a template

The Edit modal SHALL offer **Copy as template** for a Normal service and a template alike, after a
confirmation that names the consequence. The button SHALL stand in the modal's header, right of the
title — one row under a hairline rule, the button 34px tall. The confirmation SHALL carry a Name field
for the record it creates, holding the source's name followed by ` (Copy)`, with the source's name
trimmed to 57 characters first so the default never exceeds the 64 the field allows; a click on the
field SHALL select its whole value and a later click SHALL place a caret, and **Copy as template**
SHALL be disabled while the name is empty or spaces-only. The copy SHALL be created under the name the
field holds when it is accepted — the endpoint SHALL read a `name` from the request, refuse an empty
or over-64-character one, and name a nameless request `<source> (Copy)` — and the source SHALL keep its
own name. The copy SHALL keep every entry in order as ordinary editable entries — nothing is converted
to a fill-in or a choice — and a template source SHALL also bring its fill-ins, choices and options.
The copy SHALL have no date and SHALL be a template, and the app SHALL land on it with the panel on
Templates. (spec 167; header placement folded by spec 195; the name folded by spec 215, which
supersedes 167's rule that a copy keeps the name)

#### Scenario: copying a service
- WHEN a dated service is copied as a template
- THEN the copy is undated, its entries keep their kinds and order, and it opens under Templates

#### Scenario: the button's place
- WHEN the Edit modal renders for a Tata Ibadah
- THEN the title and the button share the header row, the button right-aligned and 34px tall

#### Scenario: naming the copy
- WHEN the confirmation opens for a service named `9 Agustus 2026`
- THEN its Name field reads `9 Agustus 2026 (Copy)`, a click selects all of it, and typing replaces it

#### Scenario: a name that cannot be used
- WHEN the Name field is emptied, or a request posts a blank or 65-character name
- THEN the accept button is disabled, and the endpoint refuses the request without creating a record

### R38 — A template never reaches a screen, and its media is kept but not fetched

A Template SHALL never be projectable: its page carries no projector control, the projector route SHALL
answer the empty display for its id, and the operator dock's list SHALL omit it. A file referenced by a
template SHALL count as used, so it is never auto-deleted however old it is, and it SHALL NOT be
auto-downloaded: only files referenced by an active service dated today or later enter the download
manifest, so a template's file waits for the dated service that uses it.

#### Scenario: projecting a template
- WHEN `/projector?service=<template id>` is opened
- THEN it shows the empty display, never the template's order

#### Scenario: a template's media file
- WHEN a file is referenced only by templates
- THEN it is never auto-deleted and it does not enter the download manifest

### R39 — The old bookmarks stand as services

A migration SHALL create one dated service for every active bookmark that carries a date and at least
one song: the bookmark's own name and date, its items as song entries in the bookmark's order, each
with the same verse numbers. A bookmark that is deleted, undated or holds no songs SHALL NOT convert.
A service already standing under the same name and date SHALL NOT stop the conversion — the bookmark
still gets a service of its own beside it, and the standing service is left as it was, so a name and
date may carry two services. The name comparison is case-sensitive. The bookmark rows SHALL NOT be
written.

#### Scenario: a converted bookmark
- WHEN a bookmark dated 2026-10-11 with nine songs is converted
- THEN the service list holds a 2026-10-11 service carrying nine song entries in the same order with
  the same verses

#### Scenario: a service already on that day
- WHEN a service already stands under the bookmark's name and date
- THEN the bookmark becomes a second service of that name and date, and the first one keeps its own
  entries untouched

#### Scenario: a bookmark that stays behind
- WHEN a bookmark is deleted, undated, or holds no songs
- THEN no service is created for it and the bookmark itself is unchanged

### R40 — A song's verses are added, edited, removed and reordered on its page

The song page SHALL render verse controls only for ordinary (non-hymn) songbooks where editing is
allowed: one add control after the last verse, drawn only when at least one live verse exists, and a
grip and edit control per verse row painted only while the row is hovered or focused. A song with no
live verses SHALL draw no after-the-last-verse row; its single add control sits inside the empty
invitation that names the state. That invitation SHALL occupy the same quarter-band of the reading
area as an empty Tata Ibadah's, so the two invitation titles share a vertical band (within 1px at
1440×900 and 900×700). With a single verse the grip SHALL render disabled — one verse has nowhere to
move. A hymn song's page and a restricted reader's page SHALL render none, with one exception: while
a valid `/settings/` owner session (`app-settings/R2`) exists in the browser, a hymn song's page SHALL
render the per-verse edit control and only that control — no grip, no *Add verse*, no empty invitation
— opening the same *Edit verse n* modal for the lyric alone, with no delete control. That save SHALL
change `lyric` only (verse number and order never move), under the ordinary save's blank-refusal,
no-op and version/activity rules; every add, delete and reorder verb, the verse create form and the
modal's delete control SHALL refuse or exclude hymn songs for every caller, owner included, and
without a valid owner session a hymn page, modal and save SHALL behave exactly as they did before
spec 303 (anonymous, ordinary Django login, and expired owner sessions alike). The songs REST API
SHALL refuse (403, no row change, no activity row) every write that creates, updates or deletes a
hymn-book verse, updates or deletes a hymn song, creates a song in a hymn book, updates or deletes a
hymn book, or creates or changes `is_hymn_book` — for every caller, owner included; API reads and
ordinary-book writes SHALL be unchanged.
A verse that any service entry references SHALL NOT be deletable. Entries name verses by ID and display
the current numbers; reordering renumbers live rows 1…n and never moves a reference. Reordering is
pointer-only drag: grabbing a grip collapses verses to 44px one-line rows for the gesture, a ghost copy
rides the pointer one to one (service sidebar shape) while the real row stays as a tinted placeholder,
others slide one slot per crossing with no rebound, numbers renumber as rows cross, and the drop writes
at once with no Save and no confirmation. The slot is read from the current cursor height against the
grab-frozen midpoints of the other verses, not from the origin slot. Escape or a right-button press
while a verse is grabbed cancels the gesture: the ghost goes, the verses return to their grab-time
order with their full lines and the add row restored and numbers repainted 1…n, and nothing is posted.
A drag the browser abandons (`pointercancel`) restores the same way and posts nothing (spec 308).

#### Scenario: adding a verse
- WHEN the reader presses `Add verse` and saves a lyric on an ordinary song
- THEN the verse is appended numbered one past the last, the stage shows it without reload

#### Scenario: a song with no verses
- WHEN an ordinary song with no live verses opens
- THEN its stage draws exactly one `Add verse`, inside the empty invitation, and no after-the-last-verse row

#### Scenario: the empty invitation's height
- WHEN an empty song's page and an empty Tata Ibadah's page are opened at 1440×900 or 900×700
- THEN the two invitation titles land in the same band, within 1px at both viewports

#### Scenario: editing a lyric
- WHEN the reader saves an edit
- THEN the verse keeps its number and only that lyric changes

#### Scenario: reordering from the grip
- WHEN the reader drags a verse so the live cursor passes another verse's frozen midpoint
- THEN the dragged verse takes that slot, numbers read `from→now` while dragging, rows it passes move exactly one slot once, and the drop writes the order at once with no confirmation

#### Scenario: referenced verse cannot be deleted
- WHEN the edit modal opens for a verse a service names
- THEN delete is disabled with a neutral fill and the action row begins with a one-line note reading
  `Used in <count> Tata Ibadah — delete unavailable`, where `<count>` is the number of distinct active
  Tata Ibadah records, dated services and templates, whose song-kind entries name this verse; the note
  is the disabled button's `aria-describedby`
- WHEN the dialog is 650px wide or less
- THEN the note takes its own full-width line above the buttons, which keep one right-aligned row

#### Scenario: service survives reorder
- WHEN a song is reordered
- THEN a service entry naming its verses still projects the same lyrics, labelled by their current numbers

#### Scenario: a cancelled verse drag
- WHEN a verse is dragged past another and Escape is pressed, the right mouse button is pressed, or the drag is abandoned (`pointercancel`)
- THEN the verses show their pre-drag order and full lines, the numbers read 1…n, and no reorder is posted (spec 308)

#### Scenario: single verse has nowhere to go
- WHEN a song has one verse and the row is hovered
- THEN the edit control works and the grip renders disabled

#### Scenario: hymn and restricted pages
- WHEN the page is a hymn song's with no valid owner session, or editing is restricted
- THEN no verse control is drawn and every endpoint refuses the write

#### Scenario: the owner's hymn lyric edit
- WHEN a valid owner session exists and the owner saves changed, non-blank words from a hymn verse's *Edit verse n* modal
- THEN only that lyric changes — number, order and song identity are unchanged — the versions bump and one `song_verse` edit activity row is written; a blank save answers 400 and an unchanged save is a no-op, each with no log row
- WHEN the owner session has expired, or any caller attempts a hymn verse add, delete or reorder, or any hymn-corpus write through the songs API
- THEN the write is refused (web 403 / API 403) with no row change and no activity row

**Modified by spec 296 (2026-12-15)**: at ≤720px the grip and edit controls are not drawn — tapping the verse opens its editor and holding it runs the same reorder gesture (R90); the hover/focus painting and keyboard grip behaviour above still govern wider windows. The empty-song invitation likewise centres vertically in the stage at phone width instead of the quarter band.

**Modified by spec 303 (2026-12-16)**: the owner-session lyric exception and the songs-API hymn-write refusals above (previously: "no verse control is drawn and every endpoint refuses the write" for every hymn caller; the API accepted hymn writes unauthenticated).

### R41 — Sidebar records are deleted through a confirmed, guarded action

Where editing is allowed, a non-hymn songbook row, a song of a non-hymn songbook, and every Tata Ibadah
service and template row SHALL carry a delete control beside the edit control — the same 26px box,
hidden at rest, revealed while the row is hovered or while its own edit/delete control takes
`:focus-visible`, drawn outright on touch screens. While a sidebar row is locked by a pending fetch,
it SHALL hide those controls instead: no edit, delete, add or other locked control paints in any
sidebar list, while the row's date, Today badge, name, number and title stay painted. The row keeps
its pending dim, and the hover/focus reveal SHALL return when the fetch settles (spec 262). A dated
service row SHALL hide its displayed date while the row is hovered or one of those controls is
focus-visible for that reveal, so the controls never cover it; the row's accessible label keeps the date.
Focusing the row's own link — for example by clicking it — SHALL NOT hide the date or the Today badge (spec 201). Clicking delete SHALL open the
shared editor modal on a confirm state fetched from the server — naming the record and its kind's noun
(`song`, `songbook`, `Tata Ibadah`, `template`) — and only the confirmed submit SHALL POST to the
record's delete endpoint with the CSRF token. Hymn songbooks, their songs, a song of an already-deleted
songbook, and a record named through the wrong kind SHALL be refused by the endpoints. A deleted song
or songbook soft-deletes; a deleted service or template leaves the lists by its active flag. On success
the row leaves its sidebar and a neighbour takes focus. When the deleted record was the one on stage,
the shell SHALL keep reading mode and paint the parent list with a nothing-open stage: a generic
empty-screen icon above the heading "Nothing open." and the subtitle "Choose a song or service from the
list.", centred on both axes of the stage, with no verses, actions, search landing or search results.
The two side panels stay on the deleted record's parent list, including the template mode. The state
SHALL be carried by an explicit `stage=empty` flag on that list's URL so a reload paints the same
view, and the history entry SHALL be replaced, so Back never revisits the removal. A delete of a row
that was not on stage SHALL leave the stage and its URL untouched (spec 221).

#### Scenario: revealing the delete control
- WHEN an eligible row is hovered or one of its action buttons is keyboard-focused (on a touch screen, drawn outright)
- THEN the trash control is drawn beside the pencil, and a dated service row's date is hidden for that reveal
- WHEN the row's link is clicked and the pointer leaves
- THEN the date is painted again while the row keeps its highlight

#### Scenario: a locked sidebar row
- WHEN a row's fetch is pending in either sidebar, with the pointer on it or away from it
- THEN no edit, delete, add or other locked control paints, and the row's date, Today badge, name, number or title stays painted
- WHEN the fetch settles
- THEN hover and focus reveal the controls again as at rest

#### Scenario: confirming the delete
- WHEN the trash control is clicked
- THEN the shared modal shows the record's name and its kind's noun with Delete and Cancel, and no request is made until Delete is pressed

#### Scenario: a confirmed delete lands
- WHEN the confirm submits and the server answers ok
- THEN the row leaves its sidebar and a neighbour takes focus; if the record was on stage the shell keeps the reading view with the nothing-open stage and replaces the history entry

#### Scenario: the deleted record was on stage
- WHEN a song, songbook, service or template that is currently on stage is deleted
- THEN the parent list stays in the side panels, the stage centres the empty-screen icon, "Nothing open." and the subtitle, and no search field appears in it
- WHEN the resulting URL is reloaded
- THEN the same nothing-open stage is painted, and Back does not return to the deleted record's URL

#### Scenario: refused and restricted records
- WHEN the row is a hymn songbook or a hymn song, the songbook is already deleted, editing is restricted, or the kind does not match the record
- THEN no control is drawn where the row can be identified, and the endpoints answer 404 or 403

**Modified by spec 296 (2026-12-15)**: at ≤720px the edit/delete controls are not drawn on sidebar rows — holding an actionable row opens the backdrop sheet (R87) with the same Edit flow and this requirement's confirmation; the locked-row hiding above is unchanged.

### R42 — A reading page's Project control puts its song or chapter on air

The song page and the Bible chapter page SHALL each draw a Project control — the Tata Ibadah page's
project button, its anatomy and tokens, minus the Stop toggle: the control always reads "Project",
never "Stop projecting". The song page draws it in the stage header's actions group at the top row's
right end while the song has verses; the chapter page draws it in the title row at its right end,
immediately right of the TB/SIM edition switch, while a chapter is on stage. Neither page draws it
on a song with no verses, a book page with no chapter, any saved (offline) page, or below 720px,
and the control is a reader control — never editor-gated. (spec 193)

Clicking it SHALL put the page's song or chapter on air as a Go To (`dock/R12`) and SHALL open or
focus the browser's named `gkps-projector` window: a closed one loads `/projector` already showing
the detour, an open one is brought forward without a reload, and a popup the browser blocks leaves
the Go To on air. The song detours at its first screen; the chapter at verse 1 in the edition the
page shows. A detour the projector already shows — from here or from any surface — SHALL never be
reset or re-fetched by the control: the detour keeps its place, and the window act happens anyway.

#### Scenario: the song page projects
- WHEN the control on a song page is clicked
- THEN the projector detours to that song at its first screen and the named window is opened or focused

#### Scenario: the chapter page projects
- WHEN the control on a chapter page is clicked
- THEN the projector detours to that chapter at verse 1 in the shown edition, the control sitting right of the edition switch

#### Scenario: an open detour is never reset
- WHEN the control is clicked while the projector already shows that song or chapter
- THEN no fetch and no repaint happen, the detour keeps its place, and the window is still opened or focused

#### Scenario: back returns
- WHEN the projector's Back ends the detour
- THEN an adopted service returns to the place it kept

#### Scenario: where it is not drawn
- WHEN the song has no verses, the Bible page has no chapter, the page is a saved copy, or the window is narrower than 720px
- THEN no control is drawn




### R43 — A song entry's verse checklist speaks verse IDs and names numbers

The song entry's verse checklist SHALL submit verse IDs — the storage contract since the checklist was
rebuilt (spec 189) — and SHALL show each verse's number as its tile label, with that number carried on the
box (`data-number`) so the summary can read either render. The picker's fetch SHALL answer `{id, number}`
pairs, never bare numbers, and the summary SHALL state the chosen numbers as `Bait` plus collapsed ranges
(`Bait 1–3, 5–6, 8–10`) — numbers, never IDs — whichever render produced the boxes. A run of two consecutive
numbers SHALL collapse as well, so `1, 2, 4, 5` reads `1–2, 4–5`, and an en dash joins a run's ends. Every
other printed verse reference — the entry's `Bait ...` line on the stage and in the contents, a generate
row's meta, an option's preview — SHALL use that same form and the same `Bait` word. The stored list SHALL
stay a list of verse IDs. (spec 195; wording modified by spec 210.)

**Superseded (spec 210):** the summary read `Verses 1, 3` with a comma for every number, collapsed only runs
of three or more, joined them with a hyphen, and drew `All verses` when every box was ticked. The whole set is
now stated as ranges, so that line is gone. The storage and payload contracts are unchanged.

#### Scenario: a fresh pick saves
- WHEN a song is picked, its verses chosen and the entry saved
- THEN the entry is created with those verse IDs, and the stage names the picked verse numbers

#### Scenario: the re-rendered checklist reads like the fresh one
- WHEN the form is re-rendered by the server — after a refusal, or when editing a stored entry
- THEN each box carries its verse's ID as the value and its number beside it, and the summary collapses numbers into ranges

#### Scenario: the refusal stands
- WHEN every box is cleared and the entry is saved
- THEN the refusal is `Keep at least one verse in the service.`, as before


### R44 — The first sidebar rests for fifteen quiet minutes

The first sidebar's idle interval SHALL be 900 000 ms — fifteen minutes — measured from the last
activity it counts. It SHALL be armed only while the viewport is wider than 720 px, the first panel
is open and its section matches the reading stage; outside those conditions no interval is armed.
The activity surface SHALL be exactly the rail and the first panel: `pointerdown`, `pointermove`,
`keydown`, `focusin`, `wheel` and `scroll` on those two elements restart the whole interval, and
nothing else does — not the second sidebar, the reading stage, a dialog, a modal or global search.
`scroll` SHALL be observed in the capture phase so a scroll of any descendant scroller counts,
including a scrollbar-thumb drag, which emits `scroll` without `wheel`; a future second scroller
under the same panel needs no new rule. A `focusout` that leaves the panel restarts the interval;
focus moving within it does not. A hidden tab cancels the interval and becoming visible arms a fresh
one. When the interval expires the Alkitab panel collapses to mini and the Kidung and Tata Ibadah
panels close, without navigating; the narrow drawer arms no interval at all. No setting, query
parameter, data attribute or notification exposes the delay. (spec 199; restores spec 072's rule)

#### Scenario: the panel is left quiet
- WHEN an eligible open panel is left alone for 899 000 ms
- THEN it is still open, and it collapses 1 000 ms later to mini for Alkitab or closed otherwise

#### Scenario: the panel's list is scrolled
- WHEN the operator scrolls the first panel's list — by wheel, keyboard or scrollbar thumb
- THEN a full fifteen minutes starts at that scroll, however the list was scrolled

#### Scenario: activity outside the two surfaces
- WHEN the second sidebar or the reading stage is scrolled or pointed at for the whole interval
- THEN the first panel collapses on its original schedule

### R45 — A held interaction gives the interval back when it ends

An open first panel's collapse SHALL be deferred while a control inside the panel has focus, a modal
or dialog is open, or a drag gesture is underway; expiry during that time SHALL re-check every
1 s and SHALL NOT collapse. The end of the last held condition SHALL restart a full interval at the
moment it clears — focus leaving the panel, `.is-dragging` clearing, a modal's `.visible` or a
dialog's `[open]` being removed — rather than at the next re-check. That restart SHALL be read from
the condition's own state turning false, never from a seventh activity event and never by treating
the dialog, the modal or the second sidebar as an activity surface. An interaction that ends before
expiry SHALL NOT leave the old deadline standing. (spec 199; completes spec 072's second clause)

#### Scenario: a drag is released before expiry
- WHEN a reorder grip is held at fourteen minutes and released at fourteen minutes five seconds
- THEN the panel is still open fourteen minutes fifty-nine seconds after the release and collapses a second later

#### Scenario: a drag or dialog outlives the interval
- WHEN the interaction is still held when fifteen minutes pass and then ends
- THEN the panel stayed open throughout and a fresh fifteen minutes begins at the release or close

#### Scenario: the deferred expiry re-check
- WHEN a browser has no state observer
- THEN the 1 s re-check still defers while the condition holds and gives a full interval when it clears

### R46 — A newly created Tata Ibadah opens on the reading stage

A successful create of a Normal (dated) Tata Ibadah SHALL open the saved service on the reading stage
in place: the URL becomes `/tatib/<id>/`, the stage heading names the saved service, its sidebar row
carries `aria-current="true"`, its order view (including the empty-service invitation) is shown, and
the child pane opens on its contents. A successful create of a Template SHALL open the saved template
the same way at `/tatib/<id>/?mode=template`, with the template list and mode button in template mode.
Both opens SHALL use the shell's existing in-place navigation, so no document reload occurs and the
operator's `data-nav` choice and other list selections are unchanged. Quiet focus SHALL return to the
new record's row as it does after any other sidebar save. Creating from the dated list or the
template list SHALL land on the same template stage. Editing a service or a template, and saving any
other record kind SHALL keep their present list-refresh behaviour and SHALL NOT open a stage. A refused
create SHALL NOT open a stage. The template-generate and copy-as-template flows SHALL continue to land
on the record they create. (spec 209, 234; modified 2026-11-23)

**Superseded (kept visible):** the clause "Creating a Template, editing a service, and saving any other
record kind SHALL keep their present list-refresh behaviour and SHALL NOT open a stage" — only its
Template half was replaced on 2026-11-23; the edit and other-record halves stand. Its scenario read
"WHEN a Template is created or an existing service is edited THEN the stage and URL stay where they
were and the list refreshes as before."

#### Scenario: creating a service from the sidebar
- WHEN a Normal service is saved from the Tata Ibadah list
- THEN the stage shows that service, its row is current, its add actions are present, and no second click is needed

#### Scenario: creating a template from either list
- WHEN a Template is saved from the dated list or from `?mode=template`
- THEN the stage shows that template at `/tatib/<id>/?mode=template`, its row is current, its add actions are present, and the mode button stays pressed

#### Scenario: no reload and no panel change
- WHEN the create response arrives for either kind
- THEN the in-page marker and `performance.timeOrigin` are unchanged, `data-nav` keeps its value, and only the new record becomes current

#### Scenario: an edit or another record kind
- WHEN an existing service or template is edited, or any other record kind is saved
- THEN the stage and URL stay where they were and the list refreshes as before

#### Scenario: a refused create
- WHEN validation or the request refuses the create
- THEN no stage opens and the existing error handling stays in place

### R47 — The Copy as template confirmation is a dialog of its own

Pressing **Copy as template** in the edit modal SHALL put its confirmation in a layer that covers the
**window**, with its card centred on the window rather than on the dialog — so the modal's own height
does not change when it opens or closes, and the form beneath it is inert: a click at the form's Save
SHALL resolve to the confirmation, never to the button. The edit dialog SHALL stay open behind the
layer, visible as a dimmed silhouette under a scrim light enough to leave its shell and edges readable;
its own text SHALL NOT be expected to show, because the card is taller than the dialog it covers. The
card SHALL carry `min(448px, 100%)`, 22px padding, a 14px radius, the canvas fill, the dialog's
hairline and its shadow, an 18px/650 heading over a 13.5px lead, then the copy's description, the Name
field, the three facts and the answers, in that order, with the answers right-aligned 8px apart on the
card's right edge. The answers SHALL stay the editor's own buttons; Cancel and a click on the scrim
SHALL both dismiss the confirmation and leave the edit dialog exactly as it was, Escape SHALL dismiss
the confirmation without closing the edit dialog, and the layer SHALL still be hidden by its `hidden`
attribute when closed. The generate page's own confirmation SHALL keep its present card. (spec 212;
window-wide layer, the Name field, the scrim dismissal and the Escape rule folded by spec 215)

#### Scenario: the confirmation opens
- WHEN Copy as template is pressed in a Tata Ibadah's edit modal
- THEN one card appears centred on the window, the dialog's height is unchanged, and the form's Save is no longer reachable

#### Scenario: the card's proportions
- WHEN the confirmation's card is measured
- THEN it is 448 wide with 22px padding, a 14px radius, an 18px/650 heading and a 13.5px lead, and its answers end 22px inside its right edge, 8px apart

#### Scenario: closing it
- WHEN Cancel, the scrim or Escape is used with the confirmation open
- THEN the layer hides, the edit dialog stays open, and its own radius and height are intact

#### Scenario: the narrow window
- WHEN the window is narrower than the card plus the layer's padding
- THEN the card shrinks inside that padding and never overflows

### R48 — The song entry's two pickers work from the first frame

The song entry's Song field SHALL be a live search input focused on the first frame of the Add form;
typing SHALL narrow the existing grouped results without a preceding trigger click. Whenever the field gains
focus its whole text SHALL be selected, so typing replaces the stored song's label instead of appending to it. The Edit form SHALL NOT
take focus into that field — it opens on the entry, and the results list stays shut until asked for. Results SHALL
render in the product's fixed, viewport-capped menu anchored to the search field, MAY extend past the
dialog's bottom edge, and SHALL NOT resize the dialog. The existing query grammar, hymn-first order,
short-reference labels and 200-result cap are unchanged (specs 042/050/051). Arrow keys move the result
highlight, Enter picks it, Escape closes the list and keeps the text, and a tap picks on touch.

The Verses section SHALL be part of the form's flow inside a 1px-bordered, 10px-padded panel on the rail
surface: its summary line is display text, not a control, lives inside it with a 1px rule below, the
helper/All-Clear row under it carries its own 1px rule with 8px to the grid, and the tile grid uses five equal 40px-high
tiles per row with 7px gaps, and no dropdown chevron or floating verse menu SHALL be drawn. A plain click
ticks or unticks one tile and SHALL leave no ring behind — the tile's focus ring is drawn for keyboard focus
only. A held press and
drag SHALL preview the whole stretch — tinting the tiles and naming it in the summary line, with an sr-only live region — while the hidden
`name="verses"` inputs keep their pre-drag values, and SHALL commit the IDs only on release with no anchor
mark left behind. A server-rendered checklist — the Edit form, or an Add form returned by a refused save —
SHALL already be that same five-across grid: the widget renders `div > label.editor__verse-tile` directly,
with `<span>` numbers and no extra wrapper of its own. `All` SHALL be disabled at all-ticked and `Clear` at
none-ticked. A one-verse song SHALL
show one inert tile in a muted section. When the picked song has no live verses, the section stays
and collapses to its summary row under `data-empty="true"`, with the body rows changing in the
same frame as the pick and no second animation phase (spec 235). The section's reveal SHALL last 200 ms on the product's existing
ease curve, SHALL settle back to block layout so no tile is ever cut, and SHALL be instant under
`prefers-reduced-motion`. (spec 210; spec 235 modifies the empty-song state.)

#### Scenario: search from the first frame
- WHEN the Add song form opens and the operator types without clicking
- THEN the focused search input narrows the grouped results, and Enter or a tap fills the hidden song ID

#### Scenario: a result list past the dialog edge
- WHEN the result list grows from one match to many
- THEN it may run past the dialog's bottom edge, stays inside the window, and the dialog height does not change

#### Scenario: a drag is previewed before it is kept
- WHEN a tile is held and the pointer is dragged across a stretch
- THEN the stretch is tinted and previewed in the readout while every hidden verse value stays unchanged, and the IDs are written on release

#### Scenario: a section that reads as part of the form
- WHEN the Verses section renders
- THEN the summary is inside it, a 1px rule separates it from the controls, and the soft summary collapses only the tiles

#### Scenario: an empty song in the picker
- WHEN the picked song has no live verses
- THEN the panel holds only the summary row, and swapping to a song with verses brings the tiles back in the same frame

### R49 — A contents row states its entry's kind in a column after the number

The Tata Ibadah contents list SHALL paint one decorative kind mark per numbered row, in a dedicated
column immediately after the order number and before the label. The mark SHALL differ per kind: an open
book for a passage, a beamed note for a song, a framed play mark for media, three rules for text, and a
diamond only if a section break is marked — a break row SHALL keep its rule and carries no mark, because
it paints no visible order number. A legacy text row SHALL be marked as text; a deleted target SHALL keep
its kind mark. A fill-in or a choice SHALL carry the slot mark with spec 213's corner kind modifier, so
the dashed frame and its `+` / `◎` stay and the badge names the resolved kind; a slot whose stored kind
cannot be read SHALL draw the frame without a badge.

The number SHALL keep its left edge and vertical centring in a 24px box that grows past three digits;
the mark SHALL be 16px and SHALL share the number's vertical centring on every row, including the drag
copy of a row; the label SHALL keep its three-line clamp, its `…` and its wrap at the pane edge.
The mark SHALL be server-rendered, `aria-hidden`, take no pointer and add no focusable element, so the
row's accessible name is unchanged. It SHALL be legible in both themes and on the hover and selected
fills. The OBS dock's entry list SHALL carry no marks: the contents list is the only surface in scope.
(spec 214, 237)

#### Scenario: one rail of kinds
- WHEN a service holds a passage, a song, a media file, a text entry and a section break
- THEN each numbered row paints its own mark in the column after its number, and the break's divider stays unmarked

#### Scenario: a slot
- WHEN a fill-in resolving to song and a choice resolving to passage are listed
- THEN each carries the dashed slot mark with a corner badge naming that kind, and the two badges differ

#### Scenario: no second control
- WHEN a row is read by assistive technology, pointed at or tabbed through
- THEN its name is the label it had before, and focus never lands on the mark

#### Scenario: geometry
- WHEN the mark is drawn at a 404px pane, in either theme
- THEN the number starts 10px from the row edge in a 24px box, the mark at 42px and the label at 66px, with no row moving

#### Scenario: the mark shares the number's centre
- WHEN a contents row is one line, carries a `Bait` line under its title, or wraps at a 390px pane
- THEN its mark's box centre matches the row's and the number's within 1px, and a slot's corner badge stays on the mark (spec 237)

### R50 — The empty search landing is ready for typing

The public search landing SHALL take keyboard focus into its search field as soon as the landing is
painted, so a reader types without reaching for the pointer. The landing is a state, not a route: the
root `/`, `/search` when no valid query renders results, and the section indexes `/bible/`, `/songs/`
and `/tatib/` paint the same stage and SHALL behave alike whichever rail section is selected.

Taking focus SHALL NOT change the field's value, select its text, or scroll the page; the landing SHALL
stay exactly one window tall with its field centred as `R15` requires. The focus indicator SHALL be the
product's existing `:focus-visible` ring — no new ring, colour or token.

A page that is not the landing SHALL NOT take automatic focus into the search field: a results page, a
Bible chapter, a song and a service page each keep the focus the reader gave them. A submission from
the focused landing SHALL hand the focus back as the results open, leaving the query in the compact
bar. (spec 220)

#### Scenario: a full load of any landing route
- WHEN `/`, `/search`, `/bible/`, `/songs/` or `/tatib/` is opened
- THEN the search field holds focus and typing reaches it, with the page unscrolled and still one window tall

#### Scenario: arriving in place
- WHEN a reading page's Search destination or the site's logo opens the empty landing
- THEN the field takes focus once the landing is painted

#### Scenario: a submission
- WHEN a query is submitted from the focused landing
- THEN the results open with the query in the compact bar and the field no longer holding focus

#### Scenario: a page that is not the landing
- WHEN a results URL is opened directly, or a Bible chapter, a song or a service page is shown
- THEN no search field takes automatic focus

### R51 — The song list keeps its add control when its parent is closed

The add controls that live in the first sidebar SHALL follow that sidebar's mini and closed states.
The `Add song` control in the second-level song list SHALL NOT follow the first sidebar's state: when
the songbooks sidebar is collapsed or mini while the songs list stays open, it SHALL keep its
existing 38px box and open the same song editor for the selected songbook. When the songs list itself
closes, no add control SHALL remain visible. A hymn songbook renders no such control at all. (spec 222)

#### Scenario: only the songbooks sidebar is closed
- WHEN the first sidebar's collapse control is used while a non-hymn songbook's songs are open
- THEN the songs list stays visible with `Add song` at 38px and the first sidebar's add control hidden

#### Scenario: add from the collapsed state
- WHEN `Add song` is clicked with the songbooks sidebar closed
- THEN the New song editor opens for the songbook already selected

#### Scenario: the songs list closes
- WHEN the songs list is closed after its parent
- THEN no add control is visible

### R52 — A focused song row's ring fits inside its list

The second-level song list's scrollport SHALL reserve enough space above its first row for that
row's focus indicator to be drawn in full: a 1px outline at a 1px offset needs 2px, and the list
SHALL leave at least that much. The row's box, text, 1px pitch, hover fill and selected fill SHALL
NOT change, and neither SHALL the browser's outline rule or the first sidebar. At the bottom the
existing padding keeps the last row's ring inside. (spec 223)

#### Scenario: the first row is focused after a click
- WHEN the first row holds pointer focus and any key is pressed
- THEN the ring is painted in full inside the list, including its top edge

#### Scenario: the first row is reached by Tab
- WHEN Tab moves focus to the first row
- THEN the same complete ring is drawn and the list has not scrolled

#### Scenario: an unfocused or selected row
- WHEN no key has been pressed on a row, or the row is hovered or selected
- THEN no focus ring is newly painted and the row's existing fill and box are unchanged

### R53 — A newly created songbook or song opens as its row would

A successful sidebar create of a non-hymn songbook SHALL open that songbook the way its panel row
does: the new row carries `aria-current="true"` and the child pane is open on the songbook's song
list. A successful create of a song SHALL open that song the way its song row does: the URL becomes
`/songs/<id>/`, the stage heading names the saved title, the row is current and the reading stage is
on. Both opens SHALL use the shell's existing in-place navigation, without a document reload and
without changing the first panel's `data-nav`; a songbook create leaves the stage as it was and a
song create keeps the parent songbook selected. Edits, verse and Tata Ibadah saves, a created
Normal service (R46), Template creates and hymn books keep their present behaviour. A refused
create SHALL NOT open a record or change a selection. (spec 225)

#### Scenario: creating a songbook
- WHEN a new songbook is saved from the panel Add button
- THEN its row is current, its song list is open, and the reading stage is unchanged

#### Scenario: creating a song
- WHEN a new song is saved from an open songbook's Add button
- THEN `/songs/<id>/` opens on the stage with the saved title, in place

#### Scenario: other saves and the stage
- WHEN a record is edited, a verse or Tata Ibadah record is saved, or a Normal service is created
- THEN each follows its own existing path and no new songbook or song is opened

#### Scenario: a refused create
- WHEN the server rejects the create form
- THEN the dialog stays open with its error and no selection or stage changes

### R54 — A verse editor's header carries one rule

The large verse editor SHALL paint one rule in its header: the existing 1px `--divider` bottom
border of `.editor__head`. The title inside that header SHALL NOT paint a rule of its own. Its 21px
font at weight 640, 21px top inset and x=289 text inset stay; moving its 20px bottom padding to the
header's `20px 26px 14px` puts the title-to-rule gap at 16–17px, matching the other editors' 16px.
The header's 14px bottom margin and the large form's first-field margin (now 0) give the rule
14px above the `Lyric` label, same gap as the base editor. `New verse` and `Edit verse n` follow this rule; songbook, song and
Tata Ibadah editors and the loading skeleton are unchanged. (spec 226)

#### Scenario: opening the add dialog
- WHEN `Add verse` opens the dialog titled `New verse`
- THEN the header paints one full-width rule, with the title 16–17px above it and no short line

#### Scenario: opening an existing verse
- WHEN a verse's edit control opens the dialog titled `Edit verse n`
- THEN the same single-rule header appears

#### Scenario: narrow and dark surfaces
- WHEN the dialog is open at 390×844 or in the dark theme
- THEN the one rule follows the head's width and keeps the same gap and colour token

### R55 — A swapped-in page's script is booted by the shell

A script that owns controls on a page the reading shell swaps in SHALL be loaded once by
`reading/base.html`, through `{% static %}`, not by a `<script>` tag inside the swapped fragment.
A script inserted by `importNode` never executes, so the page paints its controls with no
handlers until a reload; booting from the shell binds them on `document` before the first swap.
The fragment SHALL contribute markup only, so a direct page load does not execute the same file
twice and bind two delegated handlers. This changes no markup, box, endpoint, permission rule or
other page's script loading. (spec 230)

#### Scenario: a song reached from the sidebar
- WHEN the shell swaps in a song page after sidebar clicks
- THEN `Add verse` and the verse edit control open their editors without a reload

#### Scenario: a song reached directly
- WHEN the song URL is loaded on its own
- THEN the same controls open with exactly one script include and one editor request per click

#### Scenario: other swapped pages
- WHEN any other reading page is swapped in
- THEN no page-owned script comes with the fragment

### R56 — A song's Add verse sits beside Project in the header

On a song page with at least one live verse and edit permission, `Add verse` SHALL be drawn in the
header action group immediately left of `Project`, both 34px tall with an 8px gap. The control
SHALL keep its dashed identity and the `[data-add-verse]` wiring; no dashed row SHALL remain
beneath the last verse. A song with no live verses SHALL draw no header actions and SHALL keep its
single centred `Add verse` in the empty-state invitation. `Project` keeps its own `verse_rows`
gate and is unchanged. (spec 231)

#### Scenario: a song with verses
- WHEN the song page is painted
- THEN `Add verse` sits left of `Project` in the header and opens `New verse` when clicked

#### Scenario: a song with no verses
- WHEN the song page is painted
- THEN the header holds no actions and the centred invitation carries the one `Add verse`

#### Scenario: read-only songs
- WHEN a hymn song or a reader without edit permission opens a song
- THEN no header `Add verse` is drawn while `Project` follows its existing rule

### R57 — The song list keeps its chosen order across in-place refreshes

A song list SHALL keep the order the operator chose with the sort control after every in-place
refresh of that list — a create, an edit, a delete, a row click or a section change. The sort
control's indicated order SHALL agree with the painted rows after the refresh, and the refresh
SHALL remain in the same document. The default on a freshly loaded page SHALL stay last modified
first, and a list with no song rows SHALL NOT be reordered by the song sorter. Only a row whose
song carries the sorter's data — its sort title, source order and modification stamp — is a song
row; a Tata Ibadah contents row, an Alkitab chapter row and a break divider are not, even when
they share the `.songrow` class or the same shared list. Where song rows do trade places, rows
that are not song rows SHALL keep their places in that list. Hymn songbooks keep their number
order and offer no sort control. The choice SHALL live for the life of the document; a full reload
starts again in the default order. (spec 233; scope stated explicitly by spec 241)

#### Scenario: a created song in alphabetical order
- WHEN the list is sorted alphabetically and a song is created
- THEN the new row appears in its alphabetical position and the control still reads alphabetical

#### Scenario: other refreshes
- WHEN an existing song is edited or deleted, a row is clicked, or the operator returns to Kidung
- THEN the remaining rows stay in the chosen order and the control still reads that order

#### Scenario: the default and other lists
- WHEN the page loads or the operator opens a section with no song rows
- THEN the list is in last modified order on load and no chapter or service row is reordered

#### Scenario: a contents list after a save
- WHEN an entry of an open Tata Ibadah is added, edited or deleted and the lists refresh
- THEN the contents rows stay in the order the server returned, with the break divider in its own place

### R58 — The song entry modal's own edge has no scrollbar

The shared editor dialog SHALL NOT be a scroll container in any song-entry state. Overflow at its
edge SHALL be clipped; the dialog's computed `overflow-y` SHALL be `clip` and its
`offsetWidth - clientWidth` SHALL be `0px`, so no scrollbar is painted on its rounded right edge.
Scrolling for a form taller than the cap SHALL remain on `.editor__content`. The dialog's 480px
default width, 14px corner radius, the collapsed verse panel's animated reveal and the fixed song
results menu SHALL be unchanged. A `scrollHeight` greater than `clientHeight` is permitted — clipped
overflow still counts — so the observable is the missing gutter, not a smaller `scrollHeight`.
(spec 236)

#### Scenario: New song
- WHEN the operator opens the song-entry add form with no song chosen
- THEN the dialog has a 0px scrollbar gutter, does not move under a wheel gesture and keeps its box

#### Scenario: Edit song with a collapsed verse section
- WHEN a song with no verses is edited
- THEN the dialog has the same 0px gutter and no wheel movement

#### Scenario: tall forms
- WHEN a form is taller than the dialog's `86vh` cap at a desktop or short viewport
- THEN `.editor__content` scrolls while the dialog's own edge stays fixed and clean

#### Scenario: results menu
- WHEN the Song field is typed into and its results list runs past the dialog
- THEN the menu is still fixed to the window and the dialog's height and width do not change

### R59 — Book is a search field; chapter and verse popovers filter inside the menu

The passage-entry modal SHALL present Book as an `INPUT[type=search]` with the same chrome,
type-to-filter, keyboard selection and viewport-capped menu as the song entry's Song field.
On a new scripture form (`data-entry-mode="new"`), its book menu opens with the Book search input focused and an empty query; on edit it stays hidden and the Book input is not focused, with the stored book in the field. Opening changes no value and runs no chapter/verse cascade.
Chapter, From verse and To verse SHALL keep their button triggers and popout menus, and each of
those three menus SHALL carry a `type="search"` filter above its options that hides options whose
number does not contain the query, with an empty hint when none match. Opening a popover SHALL
focus its filter. The hidden selects SHALL remain the posted values, so the book → chapter →
verse cascade, the translation toggle, stored edit values and the original button geometry and
hover note SHALL be unchanged. Only one picker menu SHALL be open in the modal at a time. Tab in any search dropdown SHALL commit the highlighted option, or the first visible match, then move focus to the next field. Arrow-led highlights SHALL scroll the option list itself to keep the highlighted row visible. Chapter and verse popovers SHALL open with the stored option highlighted. The options scrollport SHALL reach the menu's inner right and bottom borders, leaving only the 1px border between the scrollbar lane and the menu edge, and the menu SHALL clip that lane to its radius; option rows, group headings and the in-menu filter SHALL keep their boxes, and a list that does not overflow SHALL draw no bar. A picker menu's `::backdrop` SHALL be the
modal's scrim at half strength — the `--backdrop` token at 50% (`color-mix(in srgb, var(--backdrop) 50%, transparent)`) and the `modal-backdrop-in` 190ms animation — and SHALL
NOT animate under `prefers-reduced-motion: reduce`; the menu's geometry, options and dismissal are
unchanged. The exit SHALL run `modal-out` on the panel and `modal-backdrop-out` on the scrim at
190ms `cubic-bezier(.2,.8,.2,1)` while the popover is still open, and `closeMenu` SHALL hide the
popover only after that animation; the trigger switch SHALL close the old menu immediately and
open the new one. (spec 238; modified 2026-11-26 by `244-picker-menu-scrollbar-edge`;
modified 2026-12-10 by `272-open-book-filter-on-new-passage`; modified 2026-12-11 rev. 2 half by
`277-picker-menu-backdrop`; modified 2026-12-11 rev. 3 with the exit morph by
`277-picker-menu-backdrop`.

#### Scenario: Book is searched
- WHEN the operator focuses Book and types `mat`
- THEN only matching books remain, grouped by Testament, and choosing one shows its name in the
  active translation and enables Chapter

#### Scenario: Chapter and verse popovers filter
- WHEN a chapter or verse popover is opened and a number is typed into its filter
- THEN only numbers containing the query remain and choosing one updates the hidden select and
  reloads the next list

#### Scenario: The menu's scrollbar is its edge
- WHEN a Book, Chapter or verse menu's options overflow
- THEN the scrollport ends 1px inside the menu's right and bottom borders, the bar is clipped to
  the corner, and no option or filter box has moved

#### Scenario: Dismissal keeps the saved value
- WHEN Escape or an outside click closes an open menu
- THEN the field and hidden selects keep their values and the dialog stays open

#### Scenario: A picker carries the modal's scrim
- WHEN a Book, Chapter or Song menu opens
- THEN its `::backdrop` is half the dialog's `::backdrop` in light and dark (same RGB, half alpha), and under reduced motion it appears without the fade
- WHEN Escape or an outside click closes the menu
- THEN only the menu closes and the dialog stays open

#### Scenario: A new passage opens the book filter
- WHEN a new scripture entry form is loaded
- THEN the book menu is visible, the Book search input is focused with an empty query, and the
  hidden book/chapter/verse selects are empty

#### Scenario: Edit leaves the book filter closed
- WHEN an existing passage's Edit form is loaded
- THEN the book menu is hidden, the Book search input is not focused, and the stored book remains

### R60 — A reordered service keeps every entry, and both lists agree

The contents list and the stage of an open Tata Ibadah SHALL show the same entries in the same
order after any in-place save and after a reorder. A completed drop or settled keyboard move SHALL
write that order once, with no Save or Discard; a fresh read of the page SHALL show the same order.
Every live entry SHALL remain on both surfaces exactly once — a rewrite of the stage SHALL never
drop a section, duplicate one, or leave the stage holding an order the sidebar does not show.
Legacy rows, a break's divider and a choice's options SHALL keep their existing places and
relative order; only the entries named by the gesture move among their existing slots. A drag
that is cancelled or abandoned SHALL restore the pre-drag order on both surfaces and SHALL post
nothing, and the next gesture SHALL read the current pane rather than a stale cache. Escape or a
right-button press during the grab SHALL cancel it the same way, consuming the key and the press
(no context menu, no sidebar close behind the drag), and the later release of either button SHALL
NOT drop the order or follow the row's link (spec 308). If the server
refuses the write, both lists SHALL return to the last order it confirmed. (spec 241)

#### Scenario: a drop after an edit
- WHEN an entry is edited and saved, then another entry is dragged to the top
- THEN the dropped order is written once, both lists show it, and a reload keeps it

#### Scenario: an add then a drop
- WHEN a new entry is added at the start and the last row is then dragged to the top
- THEN the stage holds every entry once, in the order the sidebar shows

#### Scenario: a cancelled gesture
- WHEN a drag is released outside a drop, or Escape or the right mouse button cancels it
- THEN both lists show the pre-drag order and no write is posted

### R61 — Rail and sidebar fetches show where they are working

An activation of a rail tile or a sidebar row SHALL lock that item at once. The rail icon SHALL stay
in place at reduced opacity; a sidebar row SHALL dim, and its edit, delete and add controls SHALL be
disabled for the same period. Neither the item nor those controls SHALL act again until that request
settles — success, failure or cancellation. Other items SHALL remain available.

A 3px bar SHALL run at the very top edge of each section whose content the fetch will replace: the
first-level sidebar and, when open and to be refreshed, the second-level sidebar for a rail click;
the second-level sidebar for a chapter-number list or songbook click; the reading page for a song,
verse/passage or service write. A fetch that does not write into the reading page SHALL leave the
stage exactly as displayed — no `aria-busy`, bar or placeholder. A fetch that writes SHALL set
`aria-busy` on the stage, disable it and show a placeholder built with the real page anatomy
(`read__head`, `read__body`, numbered `v` rows or `tatib__item` rows) and seeded with the title,
number, songbook name or service name already known from the sidebar. The placeholder SHALL start at
the same offsets as the real reading page.

A same-page save refresh — the fetch after a sidebar record or service entry already on the page
is created, edited or deleted — SHALL NOT lock the item, run a bar, set `aria-busy`, show a
placeholder or announce an opening; the fresh page SHALL reconcile in place instead (R85). A
create that opens a destination on the stage keeps the pending state above.

Another activation SHALL cancel the in-flight fetch and fetch the new item, except that a fetch
writing to the reading page SHALL continue when the new activation is list-only. A cancelled item
SHALL unlock at once, and a cancelled stage write SHALL release the stage only if no other stage
write is pending. A polite, pre-rendered status region SHALL announce opening and settlement once
each; focus SHALL not be moved by the announcement. (spec 243; modified 2026-12-14 by
`293-in-place-list-updates`)

An in-place refresh of an open chapter, song or service page SHALL resolve that page's kind
and seed from the current `#read` content and URL, so the placeholder matches the click that
opened it. A search-result click SHALL pass the row's own kind and seed: a song row uses the
song anatomy with its title and eyebrow, a service row uses the Tata Ibadah anatomy with the
service name, and a passage row uses the chapter/passage anatomy with the reference parsed
into book and chapter. A refresh that writes the stage SHALL use the same anatomy and seed as
the click that opened the destination. (spec 295)

**Modified by spec 303-search-results (2026-12-25)**: a search-result row's placeholder uses the two-region anatomy seeded by that row, and applying the corpus filter to an open set re-renders the filter effect on the placeholder (and the bar) without a full page load; the placeholder for the filter panel itself is the panel's chips plus skeleton.

#### Scenario: an in-place refresh
- WHEN an open chapter, song or service page is refreshed in place
- THEN the placeholder is that page's own anatomy and seed, not a generic Bible skeleton

#### Scenario: a search-result click
- WHEN a song, service or passage result row is clicked
- THEN the placeholder uses that row's kind — song, Tata Ibadah or chapter — seeded with the
  row's title/meta or parsed reference

#### Scenario: a rail click with both lists open
- WHEN a rail section is fetched slowly while both sidebars are open
- THEN that rail icon dims, both list tops show a bar, and the reading page keeps its current content

#### Scenario: a songbook or chapter list
- WHEN a first-level row or a chapter-number list is fetched
- THEN the row dims with its controls disabled, the second-level bar runs, and the stage is untouched

#### Scenario: a song or verse write
- WHEN a song or verse/passage is opened slowly
- THEN the stage is disabled, its top bar runs, and the placeholder uses that page's own header and
  numbered verse rows with the sidebar's title and number filled in

#### Scenario: a song in a non-hymn book
- WHEN a song without a hymn number is opened
- THEN the placeholder eyebrow names the selected songbook and the title keeps the row's case

#### Scenario: a superseding click
- WHEN another item is clicked while a fetch is pending
- THEN the first is cancelled and unlocked unless it writes to the reading page and the new click does
  not, in which case both proceed with their own bars

#### Scenario: a same-page save
- WHEN a song, songbook, service or entry already on the page is created, edited or deleted and saved
- THEN the stage shows no placeholder, bar or `aria-busy` at any point, the item is not locked, and
  the fresh page reconciles in place

**Modified by spec 303-search-results (2026-12-25)**: a change to the corpus filter on an open search-results set retargets the stage bar and placeholder as any other destination change, and the filter state survives Back/Forward so a retarget never loses the corpus; the retarget path follows R61's supersede rule, not a full page load.

### R62 — Search and Media Library rail tiles fetch in place with visible pending state

Activating the Search or Media Library rail tile SHALL fetch its destination in place through the
reading shell's navigation choke point. The Search tile SHALL keep its saved last result set or the
home search; the Media Library tile SHALL open `/media-library/`. Neither destination changes.

At activation the clicked tile SHALL lock: its SVG at opacity `0.45`, `aria-disabled="true"`, no
spinner, label, edge fill or ring. While the request is pending the reading stage SHALL carry
`aria-busy="true"` and show a 3px bar flush with its top edge. The rail and both sidebars SHALL stay
interactive; only the tile and the stage are locked.

The stage SHALL show a placeholder built from the destination's own markup and classes. Search
results SHALL show the intro, result-group head with count, result rows with title/meta/excerpt and
Show more; Search home SHALL show the centred 96px logo and the input with its submit button, the
input's own text replaced by a grey bar; Media
Library SHALL show the intro, filter chips, result count, sort control and three identical file-row
skeletons with icon, name, meta, unused line and two action bars. No date-group headings, seeded file
names or file data SHALL appear while the library is loading. Bars SHALL stand in only for content not
yet known, and the placeholder SHALL start at the same content offsets as the real page.

On settlement the lock, `aria-busy`, bar and placeholder SHALL clear and the real page SHALL replace
the placeholder. A later page-writing click SHALL cancel the in-flight fetch and retarget the bar
and placeholder, following R61. On failure into a full page load the pending state SHALL remain
until unload. A polite status region SHALL announce opening and settlement once each without moving
focus, and reduced motion SHALL stop the bar's sweep while keeping the lock and placeholder text.
On a direct Media Library open that bypasses the rail placeholder, the list SHALL show the same
three identical `.media-library__file` skeleton rows (icon, name, meta, unused line and two action
bars) and the result count SHALL read “Loading files…” until the companion status/files and service
references resolve, then render once with the skeletons replaced and the count set to the real total;
no spinner or loading line in the empty slot is shown while the skeletons are up. While a destination placeholder is shown, the previous stage content — search home,
search results or reading article — SHALL be hidden rather than left visible below a shorter
skeleton. (spec 245)

**Modified by spec 303-search-results (2026-12-25)**: the search-results placeholder shows the two-region layout — compact bar, results list, and the right-side Bible/Songs/Services filter panel with its chips — and starts at the same content offsets as the real two-region page; the filter panel's own skeleton is shown while the corpus resolves, and the loading result count reads the filtered total.

#### Scenario: a slow Search click with a saved result set
- WHEN the Search rail tile is clicked while its last results are restored
- THEN the tile locks, the stage bar runs, and the placeholder shows real result groups and rows

#### Scenario: a slow Search click with no saved results
- WHEN the Search rail tile is clicked on the home search
- THEN the placeholder shows the centred logo and search input, not an empty result list

#### Scenario: a slow Media Library click
- WHEN the Media Library rail tile is clicked
- THEN the page swaps in place, the tile locks, the stage bar runs, and the placeholder shows the
  library's filters, sorter and three skeleton file rows with no group headings or file data

#### Scenario: arrival and supersede
- WHEN the page paints, or another tile is clicked while one is pending
- THEN all pending state clears or retargets, and the arriving tile becomes current

#### Scenario: a direct Media Library open
- WHEN `/media-library/` opens directly while the companion status/files and references are slow
- THEN the list shows three identical skeleton file rows and the count reads “Loading files…”
  with no spinner in the empty slot, and the real rows replace them once the data resolves

### R63 — Media Library is a destination, not a reading section

The Media Library page SHALL render with `data-section="media-library"` on its document root, both
on a direct load and when the shell swaps it in from the rail; it SHALL NOT inherit the shell's
default `alkitab` section. A section rail click from that page SHALL therefore be a section change
and SHALL fetch that section's root through the shell's existing navigation path. The first Alkitab
click SHALL paint real book rows in the sidebar and show no empty-list copy. Clicking a section's
own tile while that section is on stage SHALL keep the toggle behaviour unchanged, and the Media
Library rail tile's current-page marker and pending state SHALL be unchanged. No endpoint, schema,
CSS or JavaScript behaviour changes. (spec 246)

#### Scenario: a direct Media Library load
- WHEN `/media-library/` opens
- THEN the document section is `media-library` and the library rail tile is marked current

#### Scenario: the first Alkitab click from Media Library
- WHEN the Alkitab rail tile is clicked while the library is on stage
- THEN `/bible/` is fetched once, the sidebar shows real book rows, and `No books yet.` is not shown

#### Scenario: another section first
- WHEN Kidung or Tata Ibadah is clicked from Media Library and Alkitab is clicked afterwards
- THEN each section root is fetched and the final sidebar shows the books

#### Scenario: a section's own tile
- WHEN a reading section's rail tile is clicked while that section is on stage
- THEN the panel toggles without a fetch

### R64 — A group leaves when its last row is deleted

Every deletable grouped sidebar SHALL retire its own `<section class="group">` when the last `.book` row
is removed in place: the Tata Ibadah date buckets, the `Templates` group and the unheaded songbook groups
all follow this one rule. While a filter hides every surviving row of a group, the section SHALL be
hidden instead of removed, so clearing the filter restores it. A fresh render SHALL NOT emit an empty
date bucket or an empty `Templates` group; the other renderers already skip empty groups. (spec 252)

#### Scenario: the last service of a date bucket
- WHEN both services in `Last 30 days` are deleted through their row delete buttons
- THEN the `last-30-days` section and its heading are absent, and the other buckets remain

#### Scenario: the last template
- WHEN the last template is deleted in template mode and the page reloads
- THEN no `Templates` group is rendered on screen or after the reload

#### Scenario: the last ordinary songbook
- WHEN the last ordinary songbook is deleted
- THEN only the hymn section remains, with no leftover separator

#### Scenario: a filtered group
- WHEN the only visible row of a bucket is deleted while the sidebar filter is on
- THEN the bucket is hidden until the filter is cleared

### R65 — A template's Use template progress survives a close

The Use template modal SHALL keep work in the browser session, keyed by template id so two templates
never share it. Every settled slot, choice pick, step, name and date change SHALL be written
immediately; a reload or any close therefore keeps it. Reopening that template's Use template SHALL
restore the settled rows, step, name and date automatically, ignoring slot ids that no longer exist.
Closing a modal with saved work by Cancel, backdrop or Escape SHALL first show a confirmation saying
the progress is saved in this browser session and can be resumed later, with **Stay** keeping the
modal open and **Leave** closing it without discarding anything. A clean modal SHALL close silently.
A successful Create SHALL clear that template's saved progress; a failed one SHALL keep it. Saving,
restoring and abandoning SHALL leave the template byte-identical, as R36 requires. (spec 253)

#### Scenario: work kept per template
- WHEN a slot is settled in one template and another template's **Use template** is opened
- THEN the second template starts with no settled rows, and the first one resumes when reopened

#### Scenario: a dirty close says so
- WHEN Cancel, the backdrop or Escape is used with saved progress
- THEN a confirmation says the progress is saved in this browser session and can be resumed later

#### Scenario: resume after a reload
- WHEN the page is reloaded and the same template's **Use template** is opened
- THEN the settled rows, step, name and date are back as they were

#### Scenario: Create consumes the progress
- WHEN **Create** succeeds
- THEN that template's saved progress is cleared and its next open starts empty

### R66 — An open modal keeps the scroll to itself

While any native dialog is open, the document SHALL NOT scroll from wheel input over the dialog —
including when the dialog's own view has no range and when the wheel lands on its chrome. Each modal
scrollport — editor content and date popover, picker options, media library panel, Preview body,
Transfers and service-media lists, Generate body and chooser list — SHALL keep its own scrolling and
SHALL NOT chain to a parent scrollport at its end. This SHALL NOT change any inner range, layout,
focus behaviour or opening offset; closing the last dialog SHALL restore document scrolling at the
offset it had when the dialog opened, with no measured layout shift. (spec 257)

#### Scenario: the end of a view
- WHEN the wheel passes the end of the editor content or the Preview body
- THEN that view stays at its maximum and the document keeps its opening offset

#### Scenario: nothing to scroll
- WHEN the wheel lands over a modal with no scrollable range, or over its header
- THEN neither the document nor the modal behind the pointer scrolls

#### Scenario: nested picker
- WHEN the picker options reach their end inside an editor
- THEN the options stop there and the editor content behind them stays at zero

#### Scenario: the dialog closes
- WHEN the last open dialog is closed
- THEN the document scrolls normally again from the same offset, with no layout shift

### R67 — A template's Use template progress persists for seven days

The Use template modal SHALL keep a template's work in this browser's local storage, keyed by template
id, as a versioned record carrying a `savedAt` timestamp. Every settled slot, choice pick, step, name
and date change SHALL rewrite that timestamp, so the record lasts seven days (168 hours) from the last
change; an older record SHALL be treated as absent and removed. Reopening the template SHALL restore a
live record as R64 did, dropping slot ids that no longer exist, and a successful Create SHALL clear
it. A template page with a live record SHALL mark its **Use template** button with a 7 × 7 px corner
dot inset 4px from the button's top-right border box; the label and width SHALL not change, and the
button's accessible name SHALL state that a draft is saved, so the mark is never colour-only. The
leave confirmation SHALL say the progress is saved on this browser for seven days and that Discard
clears the saved progress, and SHALL offer **Discard** — a filled danger button immediately left of
the cancel (**Stay**) button — which clears the template's whole record and closes the modal, so
reopening starts empty and the button loses its mark; **Leave** keeps the record. Saving, restoring,
expiring, discarding and abandoning SHALL leave the template byte-identical, as R36 requires.
(specs 255, 274)

#### Scenario: a new browser session resumes the work
- WHEN the browser is closed and reopened within seven days and the template's **Use template** is opened
- THEN the settled rows, step, name and date return

#### Scenario: the seven-day boundary
- WHEN the record is older than 168 hours
- THEN it is ignored and removed, and the template starts empty

#### Scenario: the button marks a draft
- WHEN a template has a live saved record
- THEN its Use template button shows the corner dot and names “Use template, draft saved”

#### Scenario: Create consumes the draft
- WHEN **Create** succeeds
- THEN the record is cleared and the button loses its mark

#### Scenario: Discard throws the draft away
- WHEN the leave confirmation's **Discard** is chosen
- THEN the record is cleared, the modal closes, and reopening starts empty

### R68 — Enter accepts an open delete confirmation

When a destructive confirmation is open, pressing `Enter` SHALL activate that confirmation's
destructive control regardless of which element holds focus — the sidebar record, stage entry, stage
old row, verse and Media Library removal confirmations. A repeated keydown, a Shift/Ctrl/Alt/Meta
chord, an already-default-prevented event, a hidden layer, a closed dialog and a disabled control
SHALL NOT activate it. One press SHALL produce exactly one activation through the control's existing
handler; non-destructive confirmations and Escape/Cancel/scrim dismissal SHALL keep their current
behaviour. (spec 256)

#### Scenario: focus away from the control
- WHEN an open delete confirmation has focus on its body or Cancel button and Enter is pressed once
- THEN exactly one delete request or removal click is produced and the confirmation closes where it did before

#### Scenario: a guard refuses the key
- WHEN the key repeats, carries a modifier, or the visible destructive control is disabled
- THEN no activation occurs

#### Scenario: a non-destructive confirmation
- WHEN Enter is pressed in the copy, Use template, leave-with-changes or screen-mode confirmation
- THEN that confirmation's Enter behaviour is unchanged


### R69 — A service moves when anything it displays changes

The owning `TataIbadah` SHALL carry an integer version that advances by one on every accepted change to
the service or to anything it displays: its own fields, an entry or legacy item inside it created,
edited, deleted or reordered, and any change to a song or verse that an entry names. A service with no
change SHALL keep its version.

#### Scenario: a child write moves the service
- WHEN an entry in a service is edited, added, deleted or reordered
- THEN that service's version increases by exactly one

#### Scenario: no-op save
- WHEN a form is saved with identical values
- THEN neither the form's row nor the service version changes

### R70 — A referenced song or songbook cannot be deleted

A song SHALL NOT be soft-deleted when any of its live verses is named by a song-kind entry of an active
Tata Ibadah, and a songbook SHALL NOT be soft-deleted when any of its songs is in that state. The server
refusal is authoritative; the UI is presentation only.

#### Scenario: a song with a used verse
- WHEN song delete is requested
- THEN the row stays live and the refusal names the distinct-service count

#### Scenario: an unused song
- WHEN no service names a live verse of the song
- THEN the existing delete behaviour proceeds

### R71 — The delete refusal names distinct services

The song and songbook delete confirmation dialogs SHALL open at `min(560px, calc(100vw - 32px))` and,
when the count is non-zero, SHALL begin with the note `Used in <count> Tata Ibadah — delete unavailable`
with `<count>` from the distinct-service count, and SHALL disable Delete with the note as its
`aria-describedby`.

#### Scenario: two entries in one service and one template
- WHEN the song's delete confirmation opens
- THEN the note reads `Used in 2 Tata Ibadah — delete unavailable`

#### Scenario: unreferenced song
- WHEN the song's delete confirmation opens
- THEN no note renders and Delete is enabled


### R72 — An open page updates itself in place when its version moved ahead

Service, template (`kind=template`, `data-page-kind="template"` while keeping `data-kind="tatib"`), and song pages SHALL poll `/freshness/page/` every 10 s while visible against the live connected `#read` element across in-page navigations, with `Cache-Control: no-store` on `/freshness/*` endpoints and `cache: 'no-store'` on shell fetches (`PrivateHtmlCacheMiddleware` HTML caching remains unchanged). In-flight `/freshness/page/` polls SHALL be fenced by a monotonic generation token, write/refresh gates, and live `(kind, id, baseline)` checks, and SHALL ignore non-2xx, failed, or non-numeric responses. Single-operator entry/verse reorders and cross-section same-tab song edits (`kind=song` over an open service or template) SHALL synchronize `#read`'s version baseline in place, and bfcache restores (`pageshow` with `event.persisted`) SHALL silently refresh versioned pages in place.

When the server's verified finite positive version differs from the live baseline, the page SHALL start ONE in-place update at a time: the quiet in-place refresh of the page's own URL (`no-store`, no history entry, no pending bars, no browser reload; a failed fetch never falls back to a browser navigation). While the update is in flight the badge SHALL say the page was edited elsewhere and is being updated; the badge SHALL hide when the fresh content is in place. The update SHALL NOT mark the page stale, SHALL NOT disable any control on `#read` and SHALL NOT close an open dialog: an open dialog SHALL stay as it was with its typed text, and SHALL close at once only when the dialog's own entry was removed by the update. When the update cannot be fetched (offline, non-2xx, 404), today's invalidation SHALL apply meanwhile — `data-page-stale="true"`, open dialogs closed, enabled `#read` buttons disabled, the badge shown with its plain notice — and the next poll SHALL retry the update: a later successful update SHALL swap the content in place and clear the invalidation. A dialog opened before the change whose save is refused as a conflict (HTTP 409) SHALL keep the operator's typed text and re-open the entry with the fresh content (its new version), so one more Save applies it. A failed poll SHALL change nothing and a later poll SHALL recover.

#### Scenario: a second client writes
- WHEN the server version moves ahead while the page is open
- THEN within 10 s the page shows the new content in place, the badge announcing the update and then hiding
- AND no control was disabled, no open dialog was closed, and the document was not reloaded

#### Scenario: a save from an older dialog
- WHEN a dialog opened before the change saves and the server refuses it as a conflict
- THEN the dialog keeps the typed text and shows the entry with the fresh content, and one more Save applies it

#### Scenario: the update cannot be fetched
- WHEN the update fetch fails or answers 404
- THEN the page falls back to the stale state (badge, dialogs closed, controls disabled) and the next poll retries
- AND Reload re-fetches the page in place and clears it

#### Scenario: no change
- WHEN the polled version still matches
- THEN the page and its controls are untouched


### R73 — Sidebars follow external list changes

The songbook, song and service sidebars SHALL poll their scoped fingerprint endpoints every 10 s and,
on a change, fetch the fresh fragment and reconcile rows by id: update changed rows, remove deleted rows
and insert new rows at the position dictated by the current filter and sort with an animation. Filter
text, sort choice, scroll offset and panel state SHALL survive reconciliation. A template added while
dated services are shown SHALL NOT appear in that list.

#### Scenario: a row edited elsewhere
- WHEN the fingerprint changes because one row changed
- THEN only that row updates and neighbouring row nodes are preserved

#### Scenario: a new song in alphabetical order
- WHEN a song starting with G is added while the songs sidebar is sorted alphabetically
- THEN the new row is inserted at its alphabetical position, not at the top

### R74 — The freshness badge announces the update and reloads the page

The top-centre freshness badge SHALL say the page was edited elsewhere. While an in-place update is in flight its notice SHALL say the page is being updated, and it SHALL hide when the fresh content is in place. In the failed-update fallback it SHALL show its plain notice with a Reload button that re-fetches the current URL (`no-store`) and swaps the page content in place without a browser reload, updating `#read`'s live version baseline. The badge SHALL stay until that reload completes or until an in-page stage-swapping navigation opens another page (`list`-only sidebar switches keep the badge intact). A Reload pressed while an update is already in flight SHALL apply no second update.

#### Scenario: Reload
- WHEN the operator presses Reload on a stale page
- THEN the page content is current, the badge is gone and the document was not reloaded

#### Scenario: the update announces itself
- WHEN a version difference starts an in-place update
- THEN the badge reads that the page was edited elsewhere and is being updated, and hides when the fresh content lands


### R75 — The appearance control follows day/night and resets weekly

The reading rail's appearance control SHALL offer four modes — Day/night, System, Dark, Light — in
that cycle order. Day/night SHALL resolve to Light while the sun's centre is at or above −0.833° at
the reader's position, and to Dark below it; a polar day stays Light and a polar night stays Dark.
The reader's position SHALL be chosen in order: a fresh cached browser geolocation fix, the coarse
coordinates for the reader's public IP embedded in the page, then the device timezone's standard
meridian at latitude 0°. The mode and resolved palette SHALL be written before first paint; a later
granted browser fix MAY repaint once and only while Day/night is still selected.

A missing, invalid, or unreadable stored preference SHALL resolve to Day/night. While Day/night is
selected an open visible page SHALL re-resolve at sunrise/sunset within 60 s, re-resolve on
visibility return and on `pageshow`, and SHALL NOT follow `prefers-color-scheme`. Light and Dark
ignore operating-system changes; System follows them live.

At the first moment the page is open at or after local Monday 00:00 the saved preference SHALL
become Day/night once per local week (a separate week marker); a choice made after the reset SHALL
survive reloads until the next Monday. The browser's native location prompt SHALL be requested only
on a page load, only while Day/night is selected, only after first paint, and never while hidden; it
SHALL be asked at most once per page load and never on a mid-session mode change or reset. Denial,
timeout, unavailable, unsupported, or an insecure context SHALL fall back silently. A granted fix
SHALL be cached client-side rounded to one decimal degree for 30 days and never sent to the server.
The server SHALL pass only the hosting platform's coarse reader-IP coordinates into the page, never
store/log/forward them, and a coordinate-bearing HTML response SHALL NOT be shared-cacheable.

The dock and projector keep their dark default, three-mode cycle, and palettes; a stored `daynight`
is ignored there on load without overwriting the key.

#### Scenario: day/night resolves from position
- **GIVEN** no saved preference and a fresh position
- **WHEN** the sun is above −0.833° at that position
- **THEN** the mode is Day/night and the palette is Light at first paint

#### Scenario: open page crosses a boundary
- **GIVEN** Day/night is selected and the page is visible
- **WHEN** sunrise or sunset passes
- **THEN** the palette changes within 60 s without a reload and the mode stays Day/night

#### Scenario: Monday reset is once per week
- **GIVEN** a non-Day/night mode saved from last week
- **WHEN** the page is open at or after local Monday 00:00
- **THEN** the mode becomes Day/night and a later choice that week survives reloads

#### Scenario: prompt degrades silently
- **GIVEN** Day/night is selected and the browser denies or cannot provide a fix
- **WHEN** the page loads
- **THEN** the IP or baseline palette stays, no error is shown, and no second prompt is made

#### Scenario: dock ignores daynight
- **GIVEN** `gkps-theme` is `daynight`
- **WHEN** the dock loads
- **THEN** the dock uses its dark default and three-mode cycle and does not load `theme.js`

### R76 — A hover label opens after 150 ms

A main rail button's hover label SHALL open 150 ms after a non-touch pointer enters it, not 600 ms.
The mini book tiles' floating label SHALL use the same 150 ms delay. A pending label SHALL be
cancelled by pointer leave or blur before it fires, and an open one SHALL close on pointer leave,
blur or Escape. Keyboard `:focus-visible` SHALL open a label immediately, and a touch pointer SHALL
raise no hover label. The label's offset, box, colours and 130 ms fade SHALL NOT change with this
requirement.

#### Scenario: main rail label
- **GIVEN** a reading page and a non-touch pointer over a main rail button
- **WHEN** 150 ms pass from pointer entry
- **THEN** the button carries `data-tip-open="true"` and its `::after` shows the label

#### Scenario: still closed early
- **GIVEN** the same hover
- **WHEN** only 75 ms have passed
- **THEN** the button does not yet carry `data-tip-open="true"`

#### Scenario: mini book tile
- **GIVEN** the books panel is in mini mode
- **WHEN** a non-touch pointer enters a book tile and 150 ms pass
- **THEN** the floating `#ftip` carries `show` and names that book

#### Scenario: keyboard and touch
- **GIVEN** a rail button
- **WHEN** it receives keyboard focus or a touch pointer
- **THEN** keyboard focus opens the label immediately and touch raises no hover label

### R77 — A media entry's file can be replaced

A media entry's edit form SHALL offer the same Upload and Media Library picker as create,
preselecting the current file. Saving a chosen file SHALL point the entry at that file and keep
its title, position and kind; the entry remains kind MEDIA. The replaced file SHALL stay in this
computer's Media Library, unused by this entry. A current file missing on this computer SHALL be
shown missing and SHALL NOT block replacing it; a valid replacement clears the missing state.
When the library is unavailable or the chosen file cannot be inspected, the save SHALL be refused
with a clear error, the dialog SHALL stay open, and the entry SHALL be unchanged. The version
guard SHALL still reject a stale replacement.

#### Scenario: replace from the library
- **GIVEN** a media entry with a title
- **WHEN** the operator edits it, picks another library file and saves
- **THEN** the entry keeps its title and position and points at the new file, and the old file is
still in the library

#### Scenario: replace by upload
- **GIVEN** a media entry
- **WHEN** the operator uploads a new file in Edit and saves
- **THEN** the file is in this computer's Media Library and the entry points at it

#### Scenario: missing current file
- **GIVEN** a media entry whose file is missing on this computer
- **WHEN** the operator opens Edit
- **THEN** the current file shows as missing, Save is disabled until a replacement is chosen, and
saving that replacement makes the entry available again

#### Scenario: failed replacement
- **GIVEN** a media entry
- **WHEN** the library is unavailable or the chosen file cannot be inspected
- **THEN** an error is shown, the dialog stays open, and the entry still points at its old file

### R78 — Scrollbars are soft: flat 3px, dim at rest, morphing on scroll

The shared scrollbar SHALL paint a flat 3px thumb with no stepper buttons and a transparent
track. Its resting tone SHALL be dimmer than its active tone in both themes (light `#E0DBCF`,
1.27:1 against `--canvas`; dark `#2A2721`, 1.25:1); the active tone SHALL be the hover tone (light `#918B82`, dark `#69645A`). While its pane — or the document — scrolls, and for 100ms after the last
scroll event, the thumb SHALL morph to the active tone over 200ms and back; hovering the thumb
itself SHALL paint the active tone instantly, and hovering the pane elsewhere SHALL NOT
brighten it. While the thumb is being dragged (lane or grab strip) it SHALL snap to the active tone instead of morphing, and the document's own thumb SHALL snap instead of morphing (animating the inherited morph property at the root would restyle the whole page per frame). A press in the 10px strip beside the painted thumb, level with it and away from interactive content, SHALL drag the pane proportionally (grab assist; the painted thumb keeps its native drag). On a pane whose right padding can carry it, the 3px lane SHALL be reserved inside
that padding (right padding today's + 2px), so the pane's content boxes do not move when the
bar appears or disappears and keep the places they had under the old 5px bar; a pane without
such padding SHALL paint its lane only while overflowing, shifting by at most the 3px lane.
The deliberately hidden bars (mini sidebar, chapter rail, bait strip, preview tabs, edit
toasts) SHALL stay hidden and reserve no lane; in song mode the second sidebar (song lists and tatib service entries) SHALL paint the shared bar instead of its chevrons. Engines without the custom scrollbar path SHALL
paint the resting tone at their thin width. (spec 270)

#### Scenario: scrolling morphs the thumb
- WHEN the operator scrolls the sidebar list by wheel, keyboard or drag
- THEN the thumb travels from the dim resting tone to the active tone over 200ms, holds through 100ms of stillness, and travels back

#### Scenario: a padded pane does not jump
- WHEN the books list grows from fitting to overflowing, or shrinks back
- THEN no row moves; the 3px bar paints inside the padding reserved for it

#### Scenario: hover is the thumb's alone
- WHEN the pointer rests on the thumb itself / elsewhere in the pane
- THEN the thumb paints the active tone instantly / stays at its resting tone

### R79 — The rail is one stop, and the arrows move inside it

The rail (`aside.rail`) SHALL be exactly one stop in the document's Tab order. Its painted tiles — the
home tile, the five section tiles, the transfer tile while it shows, and the day/night tile — SHALL be
reachable only through the rail's arrows, never by Tab themselves. The stop SHALL sit on the tile the
page marks `aria-current="page"`; with no tile marked, on the rail's first tile. Arrow Down/Up SHALL
move the ring to the next/previous painted tile, holding at the ends rather than wrapping; Home/End
SHALL take its ends. The stop SHALL follow the ring: exactly one tile SHALL carry a non-negative
`tabindex` at any moment, and it SHALL be the tile that holds the stop. Arrow keys SHALL NOT activate,
select, focus a panel, or fetch anything; Enter and Space SHALL keep the native activation of the
tile's own element. Every tile that can hold the stop SHALL paint the same 2px `--focus` outline at
3px offset when focused by the keyboard, including the home tile and the day/night tile, which carried
none before. Pointer behaviour SHALL be unchanged; a tile with nothing to show SHALL take no place in
the ring, and the transfer tile SHALL take its place in DOM order only while it shows.

#### Scenario: one stop from the top
- GIVEN a reading page at 1440 × 900
- WHEN the operator presses Tab from the top of the document
- THEN exactly one press lands inside `.rail` and the next leaves it; on `/tatib/100/` the page's
  tabbable total falls from 1037 to 1031

#### Scenario: the ring carries the stop
- GIVEN the rail's stop is on a tile
- WHEN the operator presses Arrow Down three times
- THEN the ring moves home → Search → Alkitab → Kidung, the stop is on the focused tile at every
  step, and a Tab away and back returns to the tile they left

#### Scenario: the ends hold, nothing wraps
- GIVEN the ring is on the rail's first or last tile
- WHEN the operator presses the arrow that would leave the rail
- THEN the ring holds on that tile; Home/End take the first/last

#### Scenario: activation stays native
- GIVEN the ring is on a tile
- WHEN the operator presses Enter (link or button) or Space (button)
- THEN the tile opens exactly as a pointer click opens it — the rail's in-place fetch on a reading
  page, or the route itself elsewhere — and arrows never open, select or fetch

#### Scenario: the ring paints
- GIVEN any tile that can hold the stop is focused by the keyboard
- THEN it paints the 2px `--focus` outline at 3px offset, including the home and day/night tiles

#### Scenario: the transfer tile takes its place only while it shows
- GIVEN the transfer tile while no transfer runs (`hidden`)
- WHEN the operator arrows through the rail
- THEN it takes no place in the ring; when it shows, it sits between the section tiles and the
  day/night tile

### R80 — Sidebar lists are one stop, and the ring's row actions are the next

Each sidebar list (`#panelBody`, and `#chBody` outside the Tata Ibadah contents) SHALL be exactly one
stop in the Tab order, held by one row; no row is reachable by Tab directly, and the list container
SHALL NOT be a stop of its own. Arrow Down/Up SHALL walk the list's rows, holding at the ends; Home/End
SHALL take the first and last; the stop SHALL follow the ring. The actions of the row holding the stop
(its Edit/Delete pair, or the reorder grip where a row has one) SHALL form the next stop, held by the
first action; Arrow Right/Left SHALL move within it, and a further Tab SHALL leave it. Actions of
every other row SHALL NOT be Tab stops. The stop SHALL sit on the row the page marks `aria-current`,
else the first row; a pointer landing on a row SHALL lend that row the stop from then on. The lists
SHALL keep one stop each across in-place re-renders (filter, save, freshness poll, stage swap) without
re-wiring per row: the shell reconciles a swapped page into the live rows and drops every attribute the
fresh markup lacks (`reconcileNode`), so the holder SHALL be re-applied when `tabindex` itself changes.
The sidebar's scroll indicators (`#indUp`, `#indDown`, `#chUp`, `#chDown`) SHALL NOT be Tab stops. The
service order's entries list (`#chBody` on a service) SHALL be one stop of its own, arrow-walked like
the other lists, with a row's reorder grip as the next stop; on a grip Arrow Up/Down SHALL keep moving
the row (reorder) rather than the ring, and a row whose only control is its grip SHALL take the ring
on that grip.

#### Scenario: the service sidebar is six presses for 278 rows
- GIVEN the service sidebar on `/tatib/100/`
- WHEN the operator Tabs from the rail
- THEN the order is filter, template/dated toggle, chevron, add, list, and the actions of the ring's
  row — six presses, and the page's tabbable total falls from 1037 to 198

#### Scenario: the other sidebars keep their owner's order
- GIVEN the Bible book sidebar / the Bible chapter sidebar / the songbook sidebar / the song sidebar
- WHEN the operator Tabs from the rail
- THEN the book sidebar answers three (filter, chevron, list; 69 before), the chapter sidebar two
  (chevron, list; 53 before), the songbook sidebar filter, chevron, add, list, group (38 before; 4
  when the held row is a hymn songbook with no actions, 5 otherwise), and the song sidebar filter,
  sort, chevron, add, list, group

#### Scenario: arrows walk the rows and the action group follows
- GIVEN the ring is on a row that has actions
- WHEN the operator presses Tab
- THEN focus lands on that row's Edit, Arrow Right reaches its Delete and Arrow Left returns, and a
  second Tab leaves the list; a row with no actions offers no group

#### Scenario: a re-render keeps one stop
- GIVEN a row opens a page in place
- WHEN the shell arrives and the next Tab is pressed
- THEN the list is still one stop, the ring is on the destination's row, and the next Tab leaves the
  list rather than walking the next row — the `reconcileNode` case pinned by
  `test_the_list_keeps_one_stop_after_a_row_opens_a_page`

#### Scenario: the entries list and its grip
- GIVEN a service order's entries list
- WHEN the operator Tabs into it
- THEN it is one stop (24 row stops before), Tab from an entry lands on its reorder grip, and a
  further Tab leaves; Arrow Up/Down on the grip moves the row and keeps the ring on the grip as the
  row travels

### R81 — Stage clusters are one stop each

A stage cluster marked `role="group"` or `data-nav-group` SHALL be exactly one stop in the document's
Tab order: one of its links, buttons or fields holds it, the rest take `tabindex="-1"`, and Arrow
Left/Right (Home/End) SHALL move the ring inside the cluster. The stop SHALL open on the member that
carries the current choice (`aria-pressed` or `aria-checked` = true), else its first member, and SHALL
follow the member that last took focus. Clusters SHALL keep one stop each across in-place re-renders
and stage swaps, re-applied when the member set, `tabindex`, `hidden`, `disabled`, `aria-pressed` or
`aria-checked` changes. The stage rules SHALL apply only outside a `<dialog>`; the dialog rules (R82)
SHALL apply only inside one. The song page's verse actions SHALL NOT be a cluster: each verse's grip
and edit SHALL be a stop of its own, in that order, alternating down the page. A verse's grip SHALL
move that verse with Arrow Up/Down, one place per press, repainting the verse numbers and writing the
order once (`/editor/verse/reorder/`), and SHALL keep the ring; a song with a single verse SHALL keep
the grip disabled, as today. The Media Library's file list is excepted since spec 282
(`media-library/R9`): the list is one stop on the focused row, arrows move between rows, and
Tab enters that row's buttons — a file row's actions are not a stage cluster of their own.

#### Scenario: the Bible stage is two presses
- GIVEN a Bible chapter
- WHEN the operator Tabs into the stage
- THEN it answers two presses — the TB/SIM toggle (one stop for its two buttons, opening on the
  edition the page shows) and the Project button, in that order

#### Scenario: the service stage groups its rows and actions
- GIVEN a service order with three entries
- WHEN the operator Tabs into the stage
- THEN the media-files button, the projector-window button and Project each take one press, then the
  add row (four tiles, walked with Left/Right) and each entry's actions (Preview/Edit/Delete, walked
  with Left/Right); a three-entry service costs nine presses where it cost twenty-seven, and
  `/tatib/327/` answers 9 stage stops (27 before) with the page at 20

#### Scenario: the song page alternates grip and edit
- GIVEN a song with three verses whose book allows editing
- WHEN the operator Tabs into the stage
- THEN the order is Add verse, Project, then grip/edit alternating per verse — six stops for the
  verses — and the Media Library answers Transfers, Settings, local media status, the six filter pills
  as one stop, sort, the file list as one stop on its focused row (Tab then entering that row's
  buttons, since spec 282), with the service links still their own

#### Scenario: the grip reorders and keeps the ring
- GIVEN focus is on a verse's grip
- WHEN the operator presses Arrow Up or Arrow Down
- THEN that verse moves one place, the verse numbers repaint, the order is written once, and the ring
  stays on the grip; verified live on `/songs/1817/` (1,2,3 → 2,1,3 → back, persisted across a
  reload)

#### Scenario: a modal keeps the stage out
- GIVEN a `<dialog>` is open
- WHEN the operator Tabs through it
- THEN the reading surface's stage clusters (R81) do not reach into it, and R82 defines the dialog's
  own choice groups and pickers

### R82 — Dialog choice groups and pickers

Inside an open dialog, each choice group SHALL be exactly one stop: the text form's screen mode
(`[data-create-screen-mode]`), the media form's source tabs (`[role="tablist"]` with
`[data-media-tab-button]`) and the song form's verse grid (`[data-verse-tiles]`). All members but one
SHALL carry `tabindex="-1"`; the holder SHALL be the member with `aria-pressed`/`aria-selected` true,
else a checked verse, else the first. Arrow Left/Right (Home/End) within a horizontal group SHALL move
the ring to the next/previous/first/last member and SHALL activate it the way a click does — the hidden
field, `aria-pressed`/`aria-selected`, the visible panel and the helper text all follow. The verse grid
SHALL be arrowed in two dimensions: Left/Right along the row, Up/Down to the row above or below the
same column, Home/End to the first/last square, holding at the ends; arrows SHALL NOT toggle a square.
Space or Enter on the held verse square SHALL toggle it and leave the ring on it; the summary and the
live readout SHALL repaint as a click does. A picker trigger (`[data-picker-trigger]`) in a dialog SHALL
open its menu when keyboard focus arrives on it — Tab or Shift+Tab, no Enter or Space — and SHALL leave
the ring on the trigger. Arrow Down/Up, Enter or Space on the trigger SHALL move into the list (first
option when nothing is chosen, the next after the current choice otherwise), where typing, arrows, Enter
(commit) and Tab (commit and close) behave as today; Escape on the trigger SHALL close the menu without
changing the value, and Tab away SHALL leave without committing. The dialog rules SHALL re-apply when
the form's content is replaced — a song picked re-renders the verse grid, a 400 re-fetches the form —
keeping exactly one stop per group and the ring on the same verse or the first. All/Clear SHALL use
`aria-disabled` instead of `disabled`, so All stays a stop when every verse is ticked.

#### Modified 2026-12-12 by 278-chooser-accent-curve (ITEM-343)

The chosen option's marker is the row's own 3px `--active-bg` left border on a full-size
transparent layer with `border-radius: inherit`, so it curves with the row's 10px corner like
`.edit-toast`; spec 266 FR-021's "clipped by the row's own corner rounding" is amended. The
marker remains chosen-only; unchosen and merely selected rows draw nothing. Regression: none
known; the marker/opacity e2e stays green except its pre-existing light-theme ink assertion,
which fails identically on the base.

#### Scenario: the screen-mode pair is one stop
- GIVEN a new text entry
- WHEN the operator Tabs to the default screen mode
- THEN Multi-line and Single-screen are one stop, opening on the mode the form will save; ArrowRight
  switches to Single-screen and the hidden field, `aria-pressed` and the helper line all change as a
  click would; the next Tab leaves the pair

#### Scenario: the verse grid is one stop in two dimensions
- GIVEN a new or edited song entry
- WHEN the operator Tabs to the verse squares
- THEN the whole grid is one stop, opening on a picked verse or the first; arrows move along the row
  and down the column without toggling; Space or Enter toggles the square under the ring and the
  summary and live readout repaint; the ring stays; picking another song re-renders the grid and it is
  still one stop

#### Scenario: a picker opens on focus and commits on Tab
- GIVEN a new or edited passage entry
- WHEN the operator Tabs to Chapter
- THEN its menu is already open with the ring still on the trigger — no Enter or Space was pressed;
  ArrowDown enters the list; Tab commits the highlighted option and closes; Escape closes without
  changing; Tab away commits nothing; and Tab right after closing (Escape) leaves the trigger instead
  of reopening the same dropdown

#### Scenario: All stays a stop when every verse is ticked
- GIVEN the song form with every verse ticked
- WHEN the operator Tabs through the verse grid and the All/Clear pair
- THEN All is `aria-disabled` but focusable and the ring reaches All before Clear; the song-picker Tab
  commit focuses All even when it is aria-disabled, waiting for the verse panel to reveal

### R83 — Preview the current value in a service entry's new/edit modal

Every service entry modal — Text, Passage, Song and Media, in Create and Edit — carries a
**Preview** control at the left end of its action row, before **Cancel** and **Save**. Pressing it
opens the existing read-only `#previewModal` built from the form's current values, not from the
saved row, so unsaved changes appear; a media file chosen but not saved is read from the browser's
file bytes, and a slides file chosen but not saved is imported to the Media Library first so its
slides can render. The preview is read-only: it shows the value, it does not edit it, and no save
request is sent. For a text entry whose line shape has changed, the preview shows the reset split
the way Save will store it, with the reset notice. The control is disabled until the form can be
previewed — empty text, a passage without book/chapter/start verse, a song without a song or
verses, and media without a chosen file or library item — and it follows Save's availability.
Escape or a click on the overlay closes only the preview; the entry modal stays open with its
values and focus returns to Preview. The dialog sits above the page sidebars, and its confirm layer
is hidden while its popover is closed. (spec 167; the preview dialog is documented by spec 032 and
its header by spec 085; added 2026-12-13 by `281-entry-modal-preview` (ITEM-305))

#### Scenario: a new text entry previews its words and mode
- WHEN a new Text entry has non-blank text and the operator opens Preview
- THEN the dialog shows the words under the selected Multi-line/Single-screen mode, read-only,
  with no editable gap and the mode in the footer

#### Scenario: an edited text entry previews the unsaved words and the saved split
- WHEN an existing Text entry is edited, its text and line shape are unchanged, and Preview is opened
- THEN the preview shows the current words and the saved custom split; when the text is edited so
  its line shape changed, it shows the default-mode split with no custom breaks and the reset notice

#### Scenario: a passage, song or media preview shows its current value
- WHEN a Passage with book/chapter/start verse, a Song with a song and at least one verse, or a
  Media entry with a chosen file or library item has Preview opened
- THEN the dialog shows the reference and every verse in the range, the heading and the selected
  verses under their tabs, or the image/audio/video/PDF/slides from the value; a chosen file is
  read from the browser and a library file by its sha256

#### Scenario: Preview is disabled when the form cannot be previewed
- WHEN a form has empty text, no passage book/chapter/start verse, no song/verses, or media with
  no chosen file or library item
- THEN Preview is disabled, as is Save where Save is disabled, and no preview is sent

#### Scenario: closing the preview leaves the entry modal open
- WHEN Preview is open and Escape or an overlay click is used
- THEN only the preview closes, the entry modal stays open with its values, and focus returns to
  Preview

#### Scenario: a read-only preview never saves
- WHEN any control in the preview is activated
- THEN no save or screen-break request is sent and the entry modal's values are unchanged

### R84 — A note entry carries one line of operator text in the editor

The editor SHALL offer a note entry beside text, passage, song and media in every add surface —
the start bar, the between-entry rows and the empty-service tiles (five 52px tiles in one
300px row). Its form SHALL carry only a single-line text field capped at 64 characters — the
widget's `maxlength` mirrors the server's `max_length=64`, which accepts 64 and refuses 65
with the field's "at most 64 characters" validation message — and blank text SHALL be refused
in the form and by the server. A note's new/edit modal SHALL NOT carry the Preview control;
its action row carries Save and Cancel only, with Save disabled while the text is empty. On
the stage the note renders like an untitled text entry — its text as body paragraphs with no
heading and no three-paragraph clamp or trailing `…` — still carrying
the folded-page kind mark in the 64px column scripture/song reserve (60px at narrow widths),
so the icon never overlaps the text; in the contents its row is labelled by the text
with the same mark. A note stored longer than 64 (before this change, or outside the form)
still renders whole on the stage; the 64 cap applies to new and edited entries. It edits, reorders and deletes like other entries, a template's note is
carried into a generated service at its relative position, template slots never resolve to a
note, and reading-page search matches the note's text as it matches a text entry's body.
(spec 287; 64 cap, no note-modal Preview and no note-stage clamp from spec 292)

#### Scenario: a note is added between entries
- WHEN the operator adds a note after an entry and saves one line of text
- THEN the note stands in the contents at that position with its kind mark, and the following
  entries' order numbers shift by one

#### Scenario: blank text is refused
- WHEN a note is saved with empty or whitespace-only text
- THEN no entry is created or changed, and the form names the refusal

#### Scenario: a note is capped at 64 characters
- WHEN a note is entered with 64 characters and saved
- THEN it is saved with exactly those 64 characters
- WHEN a note is entered with 65 characters and saved
- THEN the save is refused with the field's "at most 64 characters" validation message and no entry is created
- WHEN the operator types beyond 64 in the new-note input
- THEN the input holds at most 64 characters

#### Scenario: the note modal has no Preview and the stage never clamps a note
- WHEN a new or existing note's edit modal renders
- THEN it has no Preview control and its action row carries Save and Cancel only
- WHEN a note of any stored length renders on the reading stage
- THEN its body is the full text with no trailing `…` and no Preview, and its actions are Edit and Delete

#### Scenario: a template note is carried into generation
- WHEN a dated service is generated from a template holding a note
- THEN the generated service carries the note at the same relative position among settled entries

#### Scenario: search finds a service by its note
- WHEN the reading search matches a word in a note's text
- THEN the service and the note entry are listed, as for a text entry's body

### R86 — Confirmation buttons hold their disabled state until the dialog closes

An opener button that raises a confirmation SHALL be disabled for exactly as long as that
confirmation is open, and enabled again on every route that puts it away. This applies to the
Edit modal's **Copy as template** header button, the Generate dialog's footer **Create**, a
sidebar record's delete button, a preview's mode button and a Media Library file's **Remove**.
A Leave guard over an open confirmation counts as still open, so Stay does not unlock the
opener. A press that does not open a confirmation SHALL NOT disable its opener — a Generate
**Create** refused for a missing name or date, a protected Media Library file, or a sidebar
delete blocked by its editor gate.

Each confirmation's accept/Delete button SHALL stay disabled after its request fails until the
confirmation closes and is next opened. Reopening restores the existing gate (Copy: enabled
unless the Name is blank; sidebar delete: still disabled when the record is referenced).
Editing the copy Name after a failure does not unlock its accept for that opening. In-flight
disabling, successful navigation, focus behaviour on close, and the endpoints themselves are
unchanged. Verse delete (its opener is replaced and both paths reload), the OBS media switch
prompt (no button opener and no request), and the legacy Fomantic delete modals are excepted.
(spec 291)

#### Scenario: opening a confirmation locks its opener
- WHEN a listed opener is pressed and its confirmation appears
- THEN the opener is disabled while the confirmation is up, and enabled again after Cancel,
  Escape, scrim/backdrop/layer click or the copy Leave guard's Leave

#### Scenario: a failed accept stays locked
- WHEN a confirmation's request fails while the dialog stays open
- THEN its accept button stays disabled; editing the copy Name does not unlock it

#### Scenario: reopening restores the gate
- WHEN the confirmation is closed and reopened
- THEN the opener is enabled again and the accept button follows today's gating for that dialog

#### Scenario: a refused opening locks nothing
- WHEN Generate **Create** is pressed with no name or no date
- THEN no confirmation opens and **Create** stays enabled
### R85 — A list change lands in place with motion

When a save adds, edits or deletes a row on the reading shell — a sidebar song, songbook or
service row, or a service entry on the stage and in the contents list — the change SHALL land in
place under the same-page save refresh of R61. Rows and entries unchanged by the save SHALL keep
their live DOM nodes; a changed row SHALL reconcile in place wherever the reconciler's identity
key (`data-i`, `data-name`, `data-entry-pk`) matches. A row or entry that appears SHALL enter at
its correct sorted or grouped position with the 180ms enter motion, then flash with its surface
cue. An edited row SHALL carry the `row-flash` cue in a sidebar, an edited stage entry the
`tatib__flash` cue and an edited contents quicklink the `songrow.tatib__flash` cue, all
running the shared soft flash of R100 — `targetFlash`, 1.8 s with `var(--ease-timing)`, the
tint at full by 8% of the cycle, held to 40%, transparent by 100% — in place of the retired
2.6 s linear row flash and 1.3 s stage flash, so save cues and target cues look and time the
same; only a row whose own displayed content changed, or a row that appeared, SHALL receive
a flash cue. Client-only presentation state (focus and Tab stops,
keyboard-navigation markers, quiet-focus restoration, selection, earlier cue classes and inline
motion styles, filter-hidden state) and order or position bookkeeping (a song row's order index,
a contents row's position number after an add, delete or reorder) SHALL NOT count as a row
change, so renumbered, reordered and previously cued unchanged rows stay unflashed. A sidebar
row that leaves SHALL fade out over 150ms with its controls dead, then be removed, its group
retiring as R64 requires and focus settling on a neighbour as before that rule; a deleted stage
entry leaves at the reconcile and its following entries renumber in place. Neighbours that move
because a row entered, left or reordered SHALL slide with a 200ms transform-only FLIP rather than
jump, and filter, sort choice, scroll offset and panel state SHALL survive as R57 and R73
require. Under `prefers-reduced-motion: reduce` no row SHALL travel or fade out over time —
changes apply instantly, an appearing row skips the enter motion, and only the flash colour may
remain on rows whose content changed or that appeared. Navigation to a genuinely new destination
keeps R61/R62 pending state. (spec 293; modified 2026-12-24 by `311-in-place-changed-row-flash`; modified 2026-12-29 by
`320-consistent-target-cue`)

#### Scenario: a song is edited
- WHEN a song is edited and saved
- THEN its row shows the saved values in place with the flash cue, no placeholder, bar or
  `aria-busy` appears, a neighbouring row is the same DOM node as before, and only that row
  receives the flash cue even when the edit reorders the list or shifts a row index

#### Scenario: an entry is edited
- WHEN an entry of an open Tata Ibadah is edited and saved
- THEN only that stage entry receives `tatib__flash`, unchanged stage entries carry no flash cue,
  and a contents row flashes only when its own label changed

#### Scenario: an entry is added
- WHEN an entry is added to an open Tata Ibadah and saved
- THEN the new entry enters on the stage and in the contents list at its server position, then
  each flashes with its surface cue, unchanged entries and contents rows keep their DOM nodes
  and carry no flash cue, and contents rows that only renumber stay unflashed

#### Scenario: an entry is deleted
- WHEN an entry of an open Tata Ibadah is deleted and saved
- THEN it leaves at the reconcile, the remaining entries and contents rows keep their nodes, and
  unchanged or renumbered rows carry no flash cue

#### Scenario: a sidebar row is deleted
- WHEN a songbook or service row is deleted off-stage and the delete confirms
- THEN only that row fades and leaves, its neighbours keep their nodes and slide into its place,
  and focus lands on a neighbour

#### Scenario: a row with client-only state is re-rendered
- WHEN an unchanged row carries focus or keyboard state, an earlier cue class or inline motion
  style, or a shifted order index
- THEN it stays unflashed and keeps its DOM node

#### Scenario: reduced motion
- WHEN a row is added, edited or deleted under `prefers-reduced-motion: reduce`
- THEN the change applies instantly with no enter, exit or slide travel, and a row whose content
  changed or that appeared keeps only the flash colour

### R86 — One placeholder per destination, however it is requested

A destination's pending placeholder SHALL be chosen from the destination kind and its known seed,
never from the request method. An in-page refresh of an open chapter, song, service, search-result
set or Media Library page SHALL resolve that page's kind and seed from the current `#read` content
and URL, so its placeholder matches the click or refresh that opened it. A search-result click SHALL
pass the row's own kind and seed: a song row uses the song anatomy with its title and eyebrow, a
service row uses the Tata Ibadah anatomy with the service name, and a passage row uses the
chapter/passage anatomy with the reference parsed into book and chapter. A direct Media Library open
SHALL render the same three skeleton file rows, with the same classes and content offsets, as the rail
placeholder. The same destination reached by any two user-initiated in-page methods SHALL produce the
same placeholder classes, seed text and content offsets at a given viewport. A save-triggered refresh
SHALL remain quiet: no lock, bar, `aria-busy`, placeholder or announcement. On settlement, failure and
supersede the lock, bar, `aria-busy` and placeholder SHALL clear or retarget; a full-page fallback keeps
the pending state until unload. Reduced motion SHALL stop the bar sweep while keeping the pending
state. No endpoint, schema, permission, navigation-destination or save/update behaviour changes.
(spec 295)

#### Scenario: an in-place refresh
- WHEN an open chapter, song, service or search-results page is refreshed in place
- THEN the placeholder is that page's own anatomy and seed, not a generic Bible skeleton

#### Scenario: a search-result click
- WHEN a song, service or passage result row is clicked
- THEN the placeholder uses that row's kind — song, Tata Ibadah or chapter — seeded with the row's
  title/meta or parsed reference

#### Scenario: a direct Media Library open versus the rail
- WHEN `/media-library/` opens directly and the Media Library rail tile is clicked
- THEN both show the same three skeleton file-row classes and content offsets, and the count reads
  “Loading files…” until the data resolves

#### Scenario: supersede, failure and reduced motion
- WHEN a second fetch starts while one is pending, a fetch fails, or the user prefers reduced motion
- THEN the pending state retargets or clears on settlement, a failed fetch falls back to a full page
  load with the pending state until unload, and the bar does not sweep while the lock, `aria-busy`,
  skeleton and seed text remain

### R87 — Phone row actions live in one shared backdrop sheet

At ≤720px, holding a sidebar row that carries edit/delete controls (a non-hymn songbook, its songs, a Tata Ibadah service or template) SHALL open the shared backdrop sheet naming that record, with labelled Edit and Delete actions running the existing editor and confirmation flows; tapping the row SHALL navigate exactly as today. The sheet SHALL be one bottom-anchored native dialog in the app's tokens (canvas fill, `--backdrop` scrim, dialog shadow), open one at a time, dismiss by scrim tap, Escape, or choosing an action, and return focus to the row on close. A hold SHALL arm at 500ms on coarse pointers, cancel into scroll on meaningful movement, suppress the row's tap on release, and do nothing on hymn, disabled, or pending-locked rows. (spec 296)

#### Scenario: hold a songbook row
- WHEN a non-hymn songbook row is held at 390px
- THEN the sheet opens naming it, with Edit songbook and Delete songbook; choosing one runs today's flow and the sheet closes first

#### Scenario: tap still navigates
- WHEN the same row is tapped
- THEN the songbook opens and no sheet was opened

#### Scenario: movement cancels
- WHEN a held pointer moves beyond the hold's tolerance
- THEN no sheet opens and the list scrolls

### R88 — The phone toolbar carries the reading identity; the stage scrolls below it

At ≤720px a Bible chapter page's toolbar SHALL show `<book> <chapter>` and the TB/SIM toggle; a song page's SHALL show the song title with its songbook citation as sub-header; a Tata Ibadah page's SHALL show the service name with its long date (or `Tata Ibadah` for a template) as sub-header, and a template's Use template button SHALL sit in the toolbar while a dated service's Media files button SHALL NOT be drawn. Pages showing an identity SHALL NOT draw the toolbar logo; other phone pages keep it. The two-line identities SHALL use a 66px toolbar height (58px single-line), tokenised so drawer and stage offsets follow. At ≤720px the stage SHALL be its own scroller below the toolbar — its scrollbar track starts at the toolbar's bottom edge — with scroll position and the search landing's centre (R15) preserved. Above 720px stage headers, toggles, and document scrolling are unchanged. (spec 296) **Modified by spec 296 owner review (2026-12-15)**: a template's Use template button stays in the stage head at ≤720px, drawn full width there, instead of sitting in the toolbar; the Media files button remains undrawn on phone.

#### Scenario: a chapter page
- WHEN a chapter opens at 390px
- THEN the toolbar header reads the book and chapter, TB/SIM sits at its right end, and the stage head does not repeat them

#### Scenario: the scroller
- WHEN the stage is scrolled at 390px
- THEN the scrollbar thumb travels only within the stage's box below the toolbar, and the document does not scroll

#### Scenario: the landing after the toolbar change
- WHEN the search landing renders at 320–720px
- THEN its field's centre stays within 1px of the window's middle (R15)

### R89 — Alkitab's phone books and chapters

At ≤720px the books drawer SHALL draw no collapse/mini control; the chapter drawer's back control SHALL span the drawer's width with the visible label "Back to books" returning to the books list; chapter numbers SHALL lay out in a grid across the drawer (tiles at least 44px, current selected, no-data dimmed/inert); and the chapter scroll chevrons SHALL NOT be drawn. Tapping a chapter, the desktop chapter rail, and mini above 720px are unchanged. (spec 296)

#### Scenario: a 50-chapter book
- WHEN its drawer opens at 390px
- THEN numbers form rows across the width, the back bar reads "Back to books" full-width, and no chevron bars appear

### R90 — Song verses on phone: tap edits, hold reorders

At ≤720px a verse row on an editable ordinary song SHALL draw no grip/edit gutter buttons and keep its number painted; tapping the verse SHALL open its edit modal; holding it SHALL run the existing reorder gesture (compact collapse, ghost, single write on drop, renumbering) from the row itself. A hymn song's verses SHALL stay inert — except that under a valid owner session (R40) tapping a hymn verse SHALL open its lyric-only edit modal and holding it SHALL NOT reorder — and a read-only ordinary song's verses SHALL stay inert; a single verse SHALL NOT reorder, and a hold released without movement SHALL open nothing. Above 720px the grip, pencil, and keyboard reorder are unchanged. (spec 296; hymn-owner tap modified by spec 303)

#### Scenario: reorder by hold
- WHEN a verse is held and dragged above another at 390px
- THEN the order writes once on release and the verses renumber, as a grip drag does today

**Modified by spec 303 (2026-12-16)**: under a valid owner session a hymn verse tap opens the lyric-only modal (R40) at phone width too; the hold-reorder gesture still never applies to hymn verses.

### R91 — The Tata Ibadah stage on phone: tap-to-sheet entries, explicit add rows

At ≤720px a service entry SHALL draw no floating Preview/Edit/Delete cluster and reserve no controls column; tapping the entry outside its title link SHALL open the backdrop sheet (R87) with that entry's own actions — Preview where previewable, Edit, Delete in danger styling, choice options as their own rows, a section break Delete-only — each running today's flow, while the title link still jumps. Each seam that has an add bar (start seam included) SHALL instead draw an explicit in-flow full-width ＋-only row in the add buttons' dashed style; pressing it SHALL open the sheet listing that seam's kinds (Text, Song, Passage, Media, Note; plus Fill-in and Choice on a template), and choosing one SHALL open its existing editor at that insertion point. The empty-service invitation is unchanged, as is everything above 720px. (spec 296)

#### Scenario: add at a seam
- WHEN a ＋ row between entries is pressed at 390px and Song is chosen
- THEN the song editor opens for that seam, and saving lands the entry there

#### Scenario: a template's kinds
- WHEN a ＋ row is pressed on a template page
- THEN the sheet also offers Fill-in and Choice

### R92 — Media Library rows on phone open the sheet on tap

At ≤720px a Media Library file row SHALL draw no remove button; its cloud control SHALL stay on the row in today's three states (Share online, available-with-days-remaining, cancel-upload with progress). Tapping the row outside its service-use links and cloud control SHALL open the backdrop sheet (R87) naming the file, offering Preview (today's dialog) and Remove (today's confirmation, absent/disabled exactly where the row's button is today); the row SHALL NOT open Preview directly. Above 720px row-click preview and button reveals are unchanged. (spec 296)

#### Scenario: tap a file row
- WHEN a file row is tapped at 390px
- THEN the sheet offers Preview file and Remove from this computer, and no preview is open yet

### R93 — Preview screen-break gaps take two taps on coarse pointers

Where the primary pointer is coarse, tapping an editable Preview gap SHALL first reveal only — the dotted accent line with "Add break" on an unset gap, the danger line with "Remove break" on a set gap, exactly today's hover paint — saving nothing; tapping the same gap again SHALL confirm through today's save flow. Tapping elsewhere, tapping a different gap, or scrolling with touch/wheel intent SHALL dismiss the reveal unsaved. Pointer-fine behaviour (hover/focus reveal, one-click save) and read-only previews are unchanged. (spec 296)

#### Scenario: add a break by two taps
- WHEN an unset gap is tapped twice at phone width
- THEN the first tap paints the reveal with no request made, and the second saves the break

#### Scenario: dismiss by tapping away
- WHEN a revealed gap's line is tapped instead
- THEN the reveal clears and nothing is saved

### R94 — Phone pickers: sheets, number grids, and a modal date dialog

At ≤720px the Book and Song pickers SHALL present as bottom sheets (R87's surface family): the search field pinned at the sheet's top at 16px text, grouped options of at least 44px scrolling beneath, the current selection checked, and today's commit and cascade outcomes on pick. The Chapter and From/To verse pickers SHALL present as number grids in the sheet (tiles at least 44px; the in-menu filter is not drawn), with the chosen From–To span painted between its ends when the To picker reopens. The date field SHALL present a modal date dialog: the selected date as headline, month paging, day taps setting a pending selection only, and explicit Cancel/OK where OK commits and Cancel/Escape discards. Above 720px every picker keeps today's anchored menu, filters, and commit-on-tap date calendar. (spec 296)

#### Scenario: pick a book
- WHEN the book menu opens at 390px and a book is tapped
- THEN the sheet closes, the chapter picker arms, and the hidden value is the book's

#### Scenario: cancel a date
- WHEN a pending day is chosen and Cancel tapped
- THEN the field keeps its previous date

### R95 — Every dialog fits the phone viewport; nested stacks keep their contracts

At phone sizes (320×568 and 390×844, portrait) every dialog — large editor frame, compact editors, Preview, chooser, confirmations, transfers, service-media, media dialogs, date calendar — SHALL sit inside the visual viewport with margin, its header and actions reachable, and content scrolling inside the dialog where it exceeds the height; dialog height caps SHALL use `dvh` and the viewport meta SHALL allow the layout viewport to resize with the software keyboard. In a nested stack the child SHALL be fully usable at phone width, the parent's form state and scroll SHALL be untouched underneath, Escape/backdrop SHALL dismiss only the innermost layer, and closing the child SHALL return focus to its opener. The entry modal's Preview button SHALL be icon-only at ≤720px (accessible name unchanged). Desktop geometry of every dialog is unchanged. (spec 296)

#### Scenario: the large frame, short viewport
- WHEN New text opens at 320×568
- THEN the whole form including Save/Cancel is inside the viewport and the text field scrolls internally if needed

#### Scenario: preview over the editor
- WHEN Preview opens from a dirty entry editor at 390px and is dismissed
- THEN the editor is still open with its text intact and focus back in the form

### R96 — The open service and song page can undo and redo its own edits

On an open Tata Ibadah service (dated or template) or song page, every successful
stage save — entry and verse create, edit, delete and reorder, legacy row create,
edit and delete, template slot, choice and media entries, screen-break arrangement
changes, hymn lyric edits by the signed-in owner, and sidebar edits of the open
record — SHALL be recorded in a tab-local history keyed to that page. A floating Undo/Redo pill SHALL sit at the
top centre of the reading stage on the `.read__head-top` line (34px tall, 10px
radius, glyph-plus-label buttons), morphing in from its centre over 220ms and out
over 180ms (120ms when the freshness badge forces it; no motion under reduced
motion). It SHALL be hidden at rest, SHALL appear only while the page holds
undoable or redoable edits (the unavailable direction disabled, each button's
accessible name naming its edit), and SHALL hide while the freshness badge shows (including while an in-place update
announces itself, spec 324), returning unchanged when the badge clears without a page change. Undo SHALL replay
the inverse write through the same editor endpoints with fresh version guards and
refresh the stage in place; Redo SHALL reapply. A new save after an undo SHALL
discard the redo branch. The history SHALL be discarded on any stage-changing
navigation to another identity (service, song, Bible, search, Media Library) and
SHALL NOT survive a reload or tab close; same-page in-place refreshes keep it.
Bible pages never paint the pill. No keyboard shortcut drives it. A failed undo or
redo write SHALL leave stage and history pointer unchanged and report the failure.
Undo of a deleted legacy TataIbadahItem row SHALL recreate the row as a
TataIbadahItem with its kind, title/text and original order number — the rows at
or after that number shift back up — never as a ServiceEntry; Redo SHALL delete
the recreated row. (spec 310; spec 311)

#### Scenario: edit, undo, redo a service entry
- WHEN an entry is edited and saved on the open service page
- THEN the pill shows top-centre with Undo enabled naming the edit, and Undo then Redo restore and reapply the exact prior stage and server state

#### Scenario: delete a legacy row, undo, redo
- WHEN a legacy Tata Ibadah row is deleted on the open service page (dated or template)
- THEN the pill shows Undo enabled naming the delete, and Undo recreates the row as a TataIbadahItem at its original order number, and Redo deletes the recreated row

#### Scenario: at rest and under the badge
- WHEN a service page opens with no edits, or the freshness badge is showing on a page with history
- THEN no pill is painted or focusable; when the badge clears without navigation the pill returns with its prior state

#### Scenario: page change discards
- WHEN the operator moves to another service, song, Bible page or search, or reloads the tab
- THEN the history is gone and the arrived page starts at rest

#### Scenario: failed undo keeps its place
- WHEN the record an undo would rewrite was deleted or changed elsewhere since
- THEN the write is refused, the stage keeps its state, the pointer does not move, and the failure is reported


### R97 — The corpus filter is a first-class filter surface, separate from the list

The search-results page's right-side panel (Bible, Songs, Services) SHALL be a first-class filter
surface, not a styling of the result list. Its selection SHALL be persisted in the URL (query
parameters), survive reload and Back/Forward, and be reflected in the result count and the list.
On ≤720px it SHALL collapse to a Filter sheet (R87) opened from the compact bar, naming the active
corpus. The filter SHALL be combinable with the search text and the date range, with a visible
clear-all, and SHALL NOT reorder or paginate the list beyond the page's own paging (R62). A filter
change SHALL retarget the stage placeholder and bar (R61) rather than full-page reload, and SHALL
NOT change the endpoint, schema, permission or navigation-destination behaviour. (spec 303-search-results-placeholder; reconciled from the spec's R96, which is the undo/redo requirement of spec 310)

#### Scenario: filter persists across reload and Back/Forward
- WHEN a corpus filter is applied and the page is reloaded or navigated Back
- THEN the same corpus, result count and list are restored, and the URL carries the filter

#### Scenario: filter on narrow screens
- WHEN the page is at ≤720px with a corpus applied
- THEN the panel is a Filter sheet opened from the compact bar, naming the active corpus, and the list is unchanged

#### Scenario: filter retargets in place
- WHEN the corpus is changed on an open search-results set
- THEN the bar and placeholder retarget (R61) and the list re-filters without a full page load

### R98 — Mini Bible book and chapter tiles share their row tops at rest

When the books panel is mini and the chapter rail is open, the mini book list SHALL reserve the same
3px above its first tile that the chapter list reserves (R52), so at rest — both scrollports at the
top, no scroll chevrons shown — the first book tile top and the first chapter tile top coincide, and
the columns keep their shared 60px pitch (44px tiles + 16px gap; the 40px token below 560px viewport
width applies to both tile rules as before). The book column's one-off 62px pitch at the testament
seam, each list's independent scrolling and chevrons, tile sizes, fills and typography SHALL NOT
change, and neither SHALL the expanded book list or any ≤720px layout (R89). (spec 317)

#### Scenario: both lists at rest on a desktop viewport
- WHEN the mini book panel and chapter rail are shown with both scrollports at the top
- THEN the first tile tops coincide (delta 0px, in either theme) and row *n* aligns with row *n* up to the testament seam

#### Scenario: the chapter reserve is kept
- WHEN the first chapter tile takes keyboard focus
- THEN the second-level list still reserves 3px above it and its ring paints in full without the list scrolling (R52)

#### Scenario: phone chapter drawer
- WHEN the viewport is ≤720px and the chapter drawer is shown
- THEN the number grid and its 48px tiles are unchanged (R89)

### R99 — The reading page selects only the texts the owner named

The reading page SHALL keep its present selection and copy behaviour except in the regions the owner
named. The reading shell's chrome — the main rail (`aside.rail`, already unselectable), the sidebar list
(`aside.panel`), the chapter rail (`aside.chapters`) and the phone Filter sheet dialog
(`dialog.search-sheet`) — SHALL never enter a selection, while the search fields inside it
(`#bookFilter`, `#songFilter`) SHALL be selectable only by hand inside the field — a drag within it selects and copies the dragged span, typing replaces the dragged selection as today — and `Ctrl+A`/`Cmd+A` pressed while one of them holds focus SHALL leave the field and select the reading stage's text instead of the field's value. While a filter is unfocused its value and placeholder SHALL paint no selection highlight, and a drag inside the focused field paints its selection as today. The reading header
(`header.read__head`) SHALL be unselectable except its eyebrow (`.read__eyebrow`) and its title
(`.read__title`); its action buttons, the Bible edition switch and the edit history SHALL NOT select.
On the search-results page everything SHALL keep selecting — the results, the intro, the desktop
filter panel (`aside.search-aside`) and `#searchQuery` — except the Filter sheet dialog. The Bible and
song reading text SHALL select as today; the Tata Ibadah (service) text SHALL select as today except
the add-row button labels, the service entry action button labels and their ≤720px form, the shared
action sheet's actions (`.sheet__actions`). In the entry preview modal (`dialog.preview`) the entry
text SHALL select as today, except the break labels (`.preview__gap`), the break-mode labels
(`.preview__screen-mode`) and the read-only footer that replaces the switch
(`.preview__mode-readonly`). The existing unselectable verse number (`.v__n`), the ≤720px verse rule,
and the existing shell behaviours (R50, R79, R80, R97) SHALL NOT change. (spec 318)

#### Scenario: reading a chapter, a song or a service
- WHEN the reader presses `Ctrl+A` with focus outside a field on a Bible chapter, a song list or a Tata Ibadah page
- THEN the selection is the stage's own text, the eyebrow and the title alone, and the shell, the header controls and the named service labels are absent

#### Scenario: only the header eyebrow and title select
- WHEN the reader double-clicks the eyebrow or the title, or drags from the eyebrow across the title
- THEN the eyebrow and title text select, and the header's action buttons, edition switch and edit history do not

#### Scenario: search keeps its filter panel and the Filter sheet selects nothing
- WHEN the reader selects on the search results, or opens the phone Filter sheet and selects in it
- THEN the results and the desktop filter panel select as before, and the Filter sheet selects nothing

#### Scenario: service labels and preview-modal labels do not select
- WHEN the reader selects on a Tata Ibadah page, in the entry preview modal, or on a break label or a screen-mode switch label
- THEN the reading text selects and the service's add-row and entry-action labels and the modal's break and screen-mode labels do not

#### Scenario: the shell search fields select by hand; Ctrl+A takes the stage
- WHEN the reader drags within `#bookFilter` or `#songFilter`, or presses `Ctrl+A` while one of them holds focus
- THEN the drag selects and copies the dragged span (typing replaces it), `Ctrl+A` leaves the field and selects the reading stage's text instead of the field's value, and the unfocused filter paints no highlight
### R100 — Every target opens with one shared soft flash cue

When the reading shell opens a destination at a target — a Tata Ibadah contents row picked on the
stage entry (`#ti-<anchor>`), a Bible passage target (`?v=<start>&to=<end>`) opened from an entry
header or a search result, a song opened from a song entry at its named verses (`?verses=<ids>`), or
an item-level Tata Ibadah search result (`#ti-<anchor>`) — the target SHALL be brought into view and
SHALL receive one temporary `.target-flash` cue: the shared `targetFlash` animation of R85 (1.8 s
with `var(--ease-timing)`, the tint at full by 8% of the cycle, held to 40%, transparent by 100%),
ending with no class and no tint. At most one target cue runs at a time: a new pick during a running
cue releases the previous target at once and gives the new target the full cue, and no pick is
ignored or queued. A contents-row pick scrolls the stage entry smooth; a verse target scrolls the
first target instant plus the settle timeout; only visible targets are cued — a target that is
missing, out of range or only in a hidden edition block opens with no flash, no error and no lock.
The target cue runs only when the stage arrives at a new target identity: a freshness poll, an
unrelated save or any same-URL re-render of the same target adds no `.target-flash`; Back/Forward to
the target URL and a fresh page load cue again. A song entry carries the verse IDs it names as
`?verses=<ids>`; a legacy entry with none carries `?verses=all` and the whole lyric body is the
target; a song with no active verses opens with no flash. An item-level Tata Ibadah result cues its
stage entry only and centres its contents row without a flash; a song or whole-service search result
adds no target cue. Under `prefers-reduced-motion: reduce` the reveal is instant and no
`.target-flash` class is added. The cue is background-only: no focus lock, pointer block or overlay,
and it ends on its own timeline. (spec 320)

#### Scenario: a contents row picked
- WHEN a Tata Ibadah contents row is clicked, and clicked again on another row while the first cue runs
- THEN the stage entry scrolls into view, the first entry is released at once, the new entry flashes once with the shared cue for its full 1.8 s, and after the cue no class or tint remains

#### Scenario: a Bible passage target
- WHEN a passage entry header or a passage search result opens a chapter with `?v=<start>&to=<end>`
- THEN the first target verse is brought into view (no scroll when already in view) and every visible target verse flashes once with the shared cue, on full load and in place, and clears after 1.8 s

#### Scenario: a song entry opens its named verses
- WHEN a song entry header opens a song with `?verses=<ids>`, a legacy song entry opens it with `?verses=all`, or a song with no active verses is opened from its entry
- THEN the first named verse scrolls into view and every named verse flashes once, the legacy entry flashes the whole lyric body, and the song with no active verses opens with no flash

#### Scenario: the same target reconciled, not arrived
- WHEN the stage re-renders on the same target URL from a freshness poll, an unrelated save or a same-URL arrival of the same target
- THEN no `.target-flash` is added, and a later arrival at a different target still flashes once

#### Scenario: a new pick during a save cue
- WHEN a new target is picked while a save cue is still running
- THEN the save cue keeps its own cue and the new target gets the shared target cue, with no queue

#### Scenario: hidden or missing target
- WHEN the target URL names verses that are missing, out of range or only in a hidden edition block
- THEN the destination opens normally with no flash, no error and no lock

#### Scenario: reduced motion
- WHEN `prefers-reduced-motion: reduce` is on
- THEN the target is brought into view instantly and no `.target-flash` class is added
