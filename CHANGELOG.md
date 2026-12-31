# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **An open reading page that changed elsewhere now updates itself in place.** Instead of going stale when another computer or tab saves the open service, template or song, the page fetches its own URL and swaps the fresh content in place, with the badge saying it was edited elsewhere and is being updated while the fetch runs (hidden when the content lands). The update sets no stale state, disables no control and keeps an open dialog as it was with its typed text; a dialog closes only when its own entry was removed by the update. A save refused as a conflict keeps the typed text and re-opens the entry with the fresh content so one more Save applies it. When the update cannot be fetched (offline, server error, 404) today's stale invalidation applies meanwhile and the next poll retries until the update lands or Reload is pressed. (spec 324, ITEM-360)

- **The OBS dock's runner now shows each media entry's file state and progress, and downloads every media file it lists.** A media entry's header row carries a download-state mark — available on this computer, available online, not available, downloading with its transfer's percentage, failed with the error, or unknown while the companion is unreachable — and a poll that advances the transfer moves the mark in place without rebuilding the row. Every media entry of the open service starts its automatic download regardless of which entry is live, the companion retrying until the file is in the library or no longer available online. The runner list now reconciles in place on a service re-read: unchanged rows keep their DOM nodes, hover and open blocks, a changed row updates in place and flashes with the shared soft flash, added rows enter and removed rows leave; a dock showing a service that is not on air applies the re-read too. A text entry whose screen breaks or mode changed lands on the screen that holds the lines that were on air, the overlay and media source paint through the shared decision instead of the stored screen number, the reading shell broadcasts the update message on every save, and a corrected live screen is written back to the state. (spec 323, ITEM-356, ITEM-357, ITEM-358)

- **Media entry saves now show their progress on the Save button, and the save cannot be cancelled or have its file replaced while it runs.** Pressing Save changes the button's own label in the same frame — `Saving…`, then `Uploading… N%` while the bytes move (the companion import and the online upload alike), then `Saving…` again while the identity registers — and after a file is chosen the drop area shows its name with `Checking…` until the companion has inspected it. While the save runs the Cancel button is disabled, the modal's backdrop and Escape do nothing, the cancel-upload confirmation no longer opens, and the Choose another file buttons, the file input and the Media Library picker rows are disabled (a dropped file is ignored); a failed save puts `Save` back on the enabled button and names the cause. (spec 321, ITEM-353)

- **One consistent target cue across the reading shell.** Choosing a Tata Ibadah contents row, opening a Bible passage or a song from an entry header, or opening a target from a search result now reveals the target the same way: it scrolls into view and flashes once with one shared soft cue (1.8 s, tint at full by 8%, held to 40%, transparent by 100%) that clears itself, with no persistent tint and no per-surface timing. A new pick during a flash releases the old one at once, a hidden or missing target opens without a flash, and a freshness refresh or unrelated save never replays the cue. The in-place save flashes now run the same shared cue with the same recipients as before. (spec 320, ITEM-351)

### Changed

- **Text selection now follows the owner's map on the projector page and the reading pages.** The projector page selects nothing outside its two search fields (Service entries and Go To); on the reading pages the shell (rail, sidebar list, chapter rail, phone Filter sheet), the header's controls, the service's add-row and entry-action labels and the entry preview modal's break and screen-mode labels select nothing, while the reading text, the header's eyebrow and title, search (except the phone Filter sheet) and the search fields still select and copy; Ctrl+A pressed in a sidebar filter takes the reading stage's text and the filter itself paints no highlight, selecting by hand inside it as before. (spec 318, ITEM-349)

### Fixed

- **The projector now remembers where you left each PDF, deck, multi-screen text, song, and passage entry while the projector page stays open.** Display off/on, entry jumps, the Service entries list, Go To then Back, Update, and service switches return to the last page, screen, verse, or song split; reaching an entry's trailing rest keeps that position and only advancing past the rest into the next entry resets it; closing or reloading the projector window resets every entry to its first position. The memory lives only in the open projector page. (spec 322, ITEM-355)

- **Share online now answers at once, and cancelling an upload stops it.** Clicking Share online replaces the button with an indefinite upload ring at once and turns into the determinate cancel ring when the transfer starts; pressing that ring (or the Transfers stop) disables it at once, the companion's upload loop checks its cancel event every 64 KB block (was once per megabyte) and the transfer ends `cancelled`, and the row shows Share online again as soon as the cancel is acknowledged without waiting for the next poll. A progress poll moves the ring in place. (spec 321, ITEM-354)

- **A media entry upload with the local library unavailable now tells the truth.** When the companion cannot be reached and this server has no online sharing configured, the dialog says so in the Upload tab before a file is chosen instead of promising a seven-day share, and a save attempt is refused naming the missing configuration, making no upload request and creating no entry; with sharing configured the existing fallback still uploads. `GET /media-library/cloud/config/` answers `{"configured": bool}` for that check. (spec 321, ITEM-352)

- **Mini Bible book and chapter tiles now line up.** With the book panel collapsed to its mini rail, the book tiles sat 3px above the chapter tiles beside them; both lists now reserve the same 3px above their first tile, so the rows share their tops. (spec 317, ITEM-348)

- **Escape minimizes the Bible book sidebar.** Pressing Escape on the open Alkitab book list now minimizes it (`data-nav=mini`) and leaves the chapter list open, with focus on the Alkitab rail tile; from `mini`, a second Escape closes it. Kidung/Tata Ibadah, the contents list and the ≤1272px stack are unchanged. (spec 319, ITEM-350)

## [1.53.0] - 2026-12-27

### Added

- **Undo a deleted legacy Tata Ibadah row.** A service page's old rows can now be undone after a delete: Undo recreates the row as a TataIbadahItem with its kind, text and original order number, shifting the rows after it back up, and Redo deletes it again (dated or template services). (spec 312, ITEM-336)

### Fixed

- **Only changed rows flash after an in-place update.** A same-page save on the reading stage now flashes only the row or entry whose own displayed content changed — or one that appeared — instead of every sidebar row and stage entry; client-only state and order or number shifts no longer count as a change, so neighbours that only renumbered stay calm and keep their DOM nodes. (spec 311, ITEM-338)
- **The song picker's list stays closed after Escape.** Escape that closes the song picker's list no longer lets the list reopen when the field regains focus; the list opens again on the next deliberate interaction. See ITEM-333.

## [1.52.0] - 2026-12-24

### Added

- **Undo and redo on the open reading stage.** The open service or song page keeps a per-page history of your own successful edits — entry and verse create, edit, delete, reorder, template slots, choice groups, media entries, screen-break changes, hymn lyric edits and sidebar edits of the open record — and shows a floating top-centre Undo/Redo pair whenever the page holds history; the unavailable direction is disabled, the pair hides while the freshness badge shows, and the history dies on any page change, reload or tab close. Undo/redo replay through the same editor endpoints with fresh version guards and refresh the stage in place; a failed write leaves the stage and pointer unchanged and reports the failure. (spec 310, ITEM-335)
- **A grabbed reorder can be cancelled with Escape or the right mouse button.** While a service entry or song verse is being dragged to a new position, Escape or a right-button press puts it back where it was — order, numbers and stage restored, nothing saved — instead of finishing the move; an interrupted verse drag likewise restores instead of saving a half-dragged order. (spec 308, ITEM-332)
- **Hymn verse lyrics editable by the signed-in owner.** While signed in at `/settings/`, a hymn song's verses can have their words corrected on the reading page — lyric only, never added, deleted or reordered — and the songs API no longer accepts hymn writes from anyone. (spec 316, ITEM-347)
- **The reading pages reworked for phones.** At phone width the toolbar carries the reading identity (Bible book/chapter and TB/SIM, Tata Ibadah name/date, song title and songbook) with the stage scrolling only below it, and browser Back unwinds the open drawers one level at a time; sidebar and Media Library rows drop their inline buttons for a tap/hold backdrop sheet, song verses tap to edit and hold to reorder by dragging, Tata Ibadah entries open their actions on tap with an explicit ＋ row per seam for adding, the chapter picker gains a labelled back button and a number grid, and every dropdown presents as a sheet or a grid with its own filter while the form field keeps the last pick. Entry editors fit the screen with the keyboard open (the large modal and nested dialogs scroll instead of overlapping), the Preview dialog's screen-break gaps take two taps and it gains a full-width Close footer, and the three empty views centre vertically. (spec 296, ITEM-318)
- **Operator notes cue the next display.** A service order can now hold a one-line note entry written for the operator: it is a real step in the dock, stays blank on the projector stage and on the stream overlay, and shows its text in the projector's corner cue, so the operator at the projector knows what comes next and when to display it. (spec 287, ITEM-309)
- **The screen before a congregational line is marked.** The projector's right-edge control now shows a bright speech-bubble mark immediately left of the keyboard-shortcuts button when the immediate next screen has a line the congregation speaks (`join`/`assembly`), so the operator sees the congregational moment coming without reading ahead; the projected screen is unchanged. (spec 288, ITEM-311)
- **Add a media file from a link.** The Media Library page gains an Add from link button: paste a YouTube, Google Drive, or direct file link, preview what the companion parses from it (declared name/type/size, or the video's title and automatically chosen format), and begin — the companion downloads it in the background under the same 200 MB limit, shows the job in Transfers with its service and source link, verifies the real content type from the bytes, and files supported files in the library like an upload. (spec 284, ITEM-346)

- **Media Library rows preview on click.** A file row's Share and Remove buttons now sit side by side and appear only while the row is hovered or focused (always on touch), the row takes the hover fill, and clicking a row — or pressing Enter on it — opens that file in the Preview dialog; the list is one Tab stop walked with the arrow keys. (spec 282, ITEM-345)
- **Preview the current value in a new/edit entry modal.** Every entry modal (text, passage, song and media, create and edit) carries a Preview control that opens the existing read-only preview built from the form's current values, so the operator sees the rendered text, passage, selected verses or media before saving; a file chosen but not yet saved is previewed from the browser's bytes, and uploaded or library slides preview their pages. (spec 281, ITEM-305)
- **Errors answer a proper page, site-wide.** A wrong address, a refused request or a server error now shows a friendly page in the site's own design — the status, a plain heading, and a way back home — instead of Django's bare page, while machine requests (the API, the reading shell's fetches) keep their JSON answers and development keeps Django's technical pages. (spec 294, ITEM-316)
- **Core public endpoints for probes, search engines, icon, and security.** The site now serves `/healthz` (zero-query liveness, Railway host-safe), `/status` (database readiness and version), staging-safe `/robots.txt` and dynamic `/sitemap.xml` covering public Bible, songbook, and song reading pages, a direct multi-size `/favicon.ico`, and an RFC 9116 `/.well-known/security.txt`. (spec 297, ITEM-319)
- **Hidden owner settings console, content directories, and activity logs.** Added the unlinked, dual-authenticated `/settings/` owner console (6-digit TOTP with on-demand QR setup modal plus superuser password fallback, replacing the disabled `/admin/` route), read-only `Bible translations` and `Hymn books` directory tables (with backfilled testament labels and `Asia/Jakarta` timestamps), and chronological `Activity logs` tracking creates, edits, and deletes across songbooks, songs, song verses, services, service entries, and choice options with synchronized pagination and in-header multi-select filters. (spec 298, ITEM-320)
- **Search results get a two-region layout with a corpus filter.** The search page and its pending placeholder now sit in a left main region beside a right-hand Bible/Songs/Tata Ibadah filter with match counts; the filter survives reload and Back/Forward in the URL, collapses to a Filter sheet on narrow screens, and the placeholder mirrors the settled layout within 1px. (spec 303, ITEM-325)

### Fixed

- **Media Library row buttons no longer stay visible after the preview dialog closes.** Closing a file's Preview left its Share and Remove buttons painted until something else was clicked; they fade out with the pointer again, and a keyboard-opened preview still returns focus to the row with its buttons showing. (spec 304, ITEM-326)
- **Held confirmation buttons stay disabled until their dialogs close.** The Copy as template header button, the Generate footer Create, a sidebar record's delete button, a preview mode button and a Media Library file's Remove now read disabled while their confirmation is open and hand back on every dismissal; a failed accept keeps its button disabled until the dialog is reopened, instead of re-enabling at once. (spec 291, ITEM-315)
- **Lists update in place after add/edit/delete.** Editing, adding or deleting a song, songbook, service entry or Media Library file now changes only that row — flashing, entering or leaving where it stands with its neighbours sliding — instead of refreshing the whole list and bringing the stage placeholder back. (spec 293, ITEM-314)
- **Note entries no longer collide with their icon.** A note on the reading page now shows its text as body paragraphs like an untitled text entry, with its folded-page icon in the reserved column scripture and song use, instead of the icon painting over the first letters. (spec 289, ITEM-310)
- **Escape closes only the sidebar that holds keyboard focus.** Above 1272px Escape closes the sidebar that has focus and leaves the other open; a filter with text clears and closes nothing, and an empty filter closes the list that holds it; below 1272px the drawer stack still closes as a whole. (spec 290, ITEM-312)
- **A same-song re-pick keeps its verses, and Save follows the ticked set.** Re-picking the selected
  song now carries the ticked verse IDs (dropping any the returned list lacks; an empty kept set
  stays empty), and every programmatic verse render re-runs the Save gate, so a pick that
  auto-ticks verse 1 enables Save and a cleared checklist disables it. (spec 286, ITEM-308)
- **Media Library list no longer blinks on idle polls.** The companion's 2-second status poll no longer rebuilds the file list when nothing changed, so the rows stop repainting twice a second and hover and keyboard focus survive the poll. (spec 283, ITEM-306)
- **Share online works for every local file.** A Media Library file the server has never registered — one no saved entry referenced — now registers at share time and uploads instead of failing with a JSON parse error, and every share refusal is answered in plain words. (spec 285, ITEM-307)
- **Note entries are capped at 64 and never previewed on the stage.** A note's form caps at 64 characters (client and server), its new/edit modal has no Preview (Save/Cancel only), and the reading stage never clamps or previews a note, including notes stored longer than 64; other entry kinds keep their clamp/Preview. (spec 292, ITEM-313)
- **One placeholder per destination, however it is requested.** An in-page refresh, sidebar/rail click, search-result click or direct Media Library open now shows the destination's own placeholder — chapter, song, service, results or the same three file-row skeletons — seeded from the destination, never a generic Bible skeleton; a save-triggered update stays placeholder-free. (spec 295, ITEM-316)
- **TOTP setup QR code now scans reliably in authenticator apps.** Fixed ISO/IEC 18004 format-bit ordering, split-strip coverage, and fixed dark-module preservation in the `/settings/security/` QR generator while leaving the manual setup key, URI, and endpoint contract unchanged. (spec 299, ITEM-321)
- **TOTP authenticator entries show only "Multimedia GKPS Klender".** Removed the default `settings` account suffix and redundant `issuer` query parameter from the default `otpauth://` provisioning URI (QR dialog and `manage.py generate_settings_totp`), while keeping explicit `--issuer`/`--label` overrides supported and failing closed on empty labels. (spec 300, ITEM-322)
- **Custom error page is centred, and drops its way home at `/`.** The site-wide error card now sits centred in the viewport at every width instead of hugging the left edge on desktop screens, and an error answered for the home page itself no longer offers a Back to home link that would only reload it. (spec 301, ITEM-323)
- **Single-operator reading pages no longer falsely report external edits.** Freshness polling now tracks the live connected reading stage across in-page navigation, clears stale state on stage swaps while preserving it on list-only swaps, fences overlapping polls and own-save refreshes, synchronizes entry/verse reorder and same-tab Kidung song-edit version baselines, tracks service template pages via `kind=template`, enforces `no-store` on freshness responses and shell fetches, and quietly refreshes pages restored from back/forward cache. (spec 302, ITEM-324)

### Security

- **Runtime dependencies moved to supported releases.** Django 4.0.1 → 5.2.17, asgiref → 3.14.0,
  djangorestframework → 3.18.3, gunicorn → 27.0.1, sqlparse → 0.6.1, Pygments → 2.21.0,
  Markdown → 3.11.4 and pypdf → 6.21.4, closing 110 distinct open advisories (5 critical,
  38 high) and adding a grouped weekly Dependabot policy. No user-visible behaviour changed;
  the unit suite's remaining failures were proven identical on the previous release. (spec 305, ITEM-329)
- **The remaining dependency advisories are closed.** Django 5.2.17 → 5.2.20 and pypdf 6.21.4 → 7.2.0 clear the 16 advisories the weekly audit still reported (15 Django, 1 pypdf); the unit suite stays green at 791 tests.

### Changed

- **A chooser text option preview is read-only.** A text option's Preview from the Generate chooser is read-only for editors and viewers: every gap disabled, the mode control replaced by a read-only label, and no save sent; an ordinary multi-line entry preview stays editable, and an ordinary single-screen entry preview is read-only with no gap rows and a `Single-screen` footer. (spec 279, ITEM-303)
- **Keyboard navigation follows the eye's groups.** Tab now costs one stop per composite control —
  the rail, each sidebar list and its row actions, each stage cluster, and each dialog choice group
  or picker — with arrows moving inside the group and no stop that paints nothing; the song's verse
  grip reorders with the arrow keys and persists. (spec 276, ITEM-301)
- **The Generate chooser's chosen accent curves with the row.** The chosen option's 3px accent
  is now the row's own left border on a full-size layer with the row's 10px radius, so it
  curves like the notification toast instead of a straight slab clipped by the corner;
  unchosen rows draw nothing. (spec 278, ITEM-343)
- **Scrollbars are softer.** Flat 3px bars (was 5px) with dimmer resting tones that morph
  bright while scrolling and snap bright while dragging; padded panes reserve the lane in
  their padding so content never jumps, the grab-assist strip absorbs near-misses beside
  the thumb, and the service entries sidebar gained its missing bar. (spec 270, ITEM-292)
- **Production and staging move to Render Free.** The Cloud Run services are replaced by two Render Free web services (production on `main`, staging on `develop`) built from `Dockerfile.cloudrun`. GitHub Actions applies the Neon migrations before triggering the Render deploy, waits for `live`, and smoke-checks `/` and `/api/songs/books/`; auto-deploy is off. The daily media cleanup runs as a GitHub Actions schedule. The old Cloud Run workflows and DuckDNS names are retired after the Render smoke. See ITEM-290.

### Added

- **Projector media screens show they are loading.** While an image, audio, video, PDF or slide
  entry loads or renders on the projector, a quiet ring now sits centred where the media will
  appear instead of blank canvas; it clears when the media paints, gives way to the missing-file
  glyph on failure, and never shows on rests or while the display is off. (spec 315, ITEM-344)
- **Service media reaches the livestream.** A listen-only OBS media source shows the pointed-at
  image, PDF, deck or video in the media scenes (prepared in preview, revealed instantly), and
  the dock transport gained its page strip, fit toggle with D-pad pan, video transport with seek,
  and a guard that prompts before any navigation away from a playing video. (spec 276, ITEM-301)
- **Use template progress can be discarded.** The leave confirmation gained a danger Discard
  button left of Stay: it clears the saved seven-day draft and closes, so reopening starts
  empty, instead of keeping the progress for later as Leave does. (spec 274, ITEM-295)
- **A media entry's file can now be uploaded without the local Media Library companion.** When the
  companion is unreachable, the browser identifies the file itself, uploads it to temporary online
  storage, and saves the entry pointing at it, so media can be prepared from any computer. Closing
  the dialog mid-upload asks for confirmation first, and a cancelled upload saves nothing. The
  projector computer acquires the file from temporary online storage as usual. (spec 273, ITEM-293)

- **The new passage modal opens with the Bible book filter open.** Add Passage opens with the
  book list open and Book focused; Edit stays closed and keeps the stored book. See ITEM-299.
- **A media entry's file can be replaced.** Editing a media entry now offers the same Upload and
  Media Library picker as create: the current file is preselected, a replacement from the library
  or a fresh upload repoints the entry while keeping its title and position, a missing current file
  can be recovered the same way, and the old file stays in the library, unused. The title-only edit
  rule from spec 103 is superseded (spec 271, ITEM-291).
- **Enter takes the modal's primary action.** Pressing Enter when a confirmation (leave / copy as
  template / generate confirm or leave) is open activates that confirmation's primary button
  wherever focus sits, and pressing Enter in a field of a form inside a modal submits the modal's
  primary (the entry form's Save, the Generate modal's Next/Create). Picker menus and textareas
  keep their own Enter. The delete confirmation keeps its own handler (spec 256). Implemented in
  `static/web/enter-primary.js`, loaded in the reading base; spec 266 US6.

### Changed

- **Nested dialogs recess with a shadow, not a ring.** A modal with a confirmation above it loses
  the 1px `--divider` ring and keeps the dimmed dialog shadow, so the strong edge is the top card's.
- **Escape / overlay click inside a modal closes only the open picker** (book / chapter / verse /
  date / choice chooser), never the modal.

### Fixed

- **Dock item clicks keep the words hidden.** Clicking a screen row inside an entry (or the sticky
  Next band) in the OBS dock moves the live screen but keeps the eye button's shown/hidden state,
  instead of flashing the words back on after they were hidden. (spec 275, ITEM-300)
- **Picker menus fade out with the entrance.** Closing a picker now runs the same 190ms
  modal-out morph on the panel and modal-backdrop-out fade on the scrim while the popover stays
  open, then hides it; reduced motion closes instantly. (spec 277, ITEM-301)
- **Editing a settled fill-in reopens its form filled.** **Edit** in the Generate modal now opens
  the fill-in's form with the values it was settled with — words and screen mode, song and ticked
  verses, passage in its settled edition, media file preselected — under an `Edit <kind>` heading,
  instead of a blank form; saving unchanged settles the same values, with no upload for media.
  (spec 280, ITEM-304)

## [1.37.22] - 2026-11-30

### Added

- **The projector corner cue now opens passage or song Go To with a pointer.** A magnifier beside
  the service-list button calls the same Go To panel as the `G` key: the field focuses, the panel's
  overlay owns the click that closes it, and `aria-expanded` follows both pointer and keyboard
  openings. The button is present on an empty stage, hidden with the cue by `C`, and inert while a
  recording plays or another corner layer owns the pointer; the following cue controls shift 26px and
  the shortcuts button stays put. See ITEM-285.

## [1.37.21] - 2026-11-30

### Fixed

- **A sidebar row's edit and delete buttons no longer paint over its date while a fetch is pending.**
  The pending lock was forcing the row's controls up at 0.45 opacity, while the rule that clears the
  date and Today badge only fired on hover or focus: moving the pointer away mid-fetch brought the
  marks back under the buttons. Every sidebar row now hides its locked controls while the fetch runs
  and keeps its date, badge, name, number and title; the dim, bars and hover/focus reveal are unchanged.
  See ITEM-284.

## [1.37.20] - 2026-11-29

### Fixed

- **The projector no longer keeps refreshing itself when its window has no service in its address.**
  The service page's "Open projector window" control opens the bare `/projector`, so the page's own
  version was 0 while the service's was not: the 10 s check read that as a change on every tick and
  re-read the address, which named no service, wiping the stage to the empty notice. Adoption now
  records the adopted service's version, and the refresh reads that service's page.

### Changed

- **The dock's and the caption overlay's 10 s checks are back.** They were paused in 1.37.19 on
  suspicion of freezing the words; the freeze was the projector's empty stage, and no defect was
  reproduced in either surface. See ITEM-282 and ITEM-283.

## [1.37.19] - 2026-11-29

### Fixed

- **The dock and the caption overlay no longer freeze on one screen while the position moves.**
  Both surfaces ran a 10 s poll: the dock re-fetched the service and repainted the runner from its
  change decision — which could write the display back mid-step — and the overlay dropped its cached
  screens and waited on a full page fetch, freezing the words for the length of that fetch. Both polls
  are paused; every step and every same-browser save still repaints at once.

## [1.37.18] - 2026-11-29

### Fixed

- **The projector no longer loses its words when the service is refreshed.** A save in the same
  browser, or a change made anywhere else that the 10 s version poll noticed, re-read the page's own
  address — and an OBS source loads the bare `/projector`, which names no service — so the stage was
  replaced with the empty page: *Nothing to show yet: this Tata Ibadah has no items.*, with every
  later step moving the position and nothing left to paint. The refresh now re-reads the service that
  is on air.

## [1.37.17] - 2026-11-29

### Added

- **Use template progress is kept per template and resumed for seven days.** Settled slots, the step, the name and the date are written to this browser's local storage as they change and restored when that template's Use template reopens; the record lasts seven days from the last change, and a template with a live draft marks its Use template button with a corner dot whose accessible name says a draft is saved. Closing a modal with saved work by Cancel, the backdrop or Escape now says the progress is saved for seven days, with Stay and Leave; a clean modal still closes silently, and Create clears the draft (ITEM-270, spec 253; ITEM-276, spec 255).
- Entity versions on services, legacy items, entries, songs, songbooks and verses; stale writes are refused with a 409 carrying the current version.
- A shared delete refusal for referenced verses, songs and songbooks, counting distinct Tata Ibadah including templates.
- Open service and song pages detect a stale version within 10 s, disable their edit controls and offer an in-place Reload badge.
- Sidebars reconcile external edits, deletions and insertions by row id, preserving filter, sort and scroll.
- The projector and OBS dock follow a changed service within 10 s, keeping the live entry and screen unless the live content actually changed.

### Changed

- Passage, song and fallback transitions now use one shared decision function on both surfaces.
- The delete confirmation is 560px wide so its reference note stays on one line.

### Fixed

- **Generated entries now carry the template slot's title.** A text or media entry created from a fill-in or choice is named after that fill-in or choice instead of the title typed into **Set** or the chosen option's title, and the text/media **Set** modal opens with the slot's title prefilled and locked — after a field error too, while ordinary Add/Edit and a choice's `+ Add option` stay editable (ITEM-280, spec 260).
- **Deleting the last item of a grouped sidebar no longer leaves its heading behind.** Service date buckets, the Templates group and the songbook groups now retire their whole section with the last row; under a filter the group hides until the filter is cleared, and a fresh render no longer emits an empty bucket or Templates group (ITEM-269, spec 252).
- **Enter now accepts an open delete confirmation.** Pressing Enter deletes from the sidebar, stage, verse or Media Library removal confirmation wherever focus sits; one press is one deletion, and non-destructive confirmations keep their own keys (ITEM-278, spec 256).
- **An open modal no longer passes the wheel to the page behind it.** When a modal's own view reaches its end — or has nothing to scroll — the document stays still, and a nested picker no longer moves the editor under it; every modal scrollport keeps its own range, layout and focus behaviour (ITEM-277, spec 257).

## [1.37.9] - 2026-11-28

### Added

- **Every entry header in the OBS dock now shows its kind beside the chevron.** A passage carries an open book, a song a note, media a play-frame, and text three rules — the marks the reading page already uses, seated immediately left of the chevron. A section break stays bare, a wrapped header keeps both centred, and the live header keeps its mark after the chevron hides (ITEM-267, spec 250).

### Fixed

- **Add, edit and delete work again on the live sites.** Cloud Run terminates TLS before Django sees the request, so the CSRF origin check compared the browser's HTTPS Origin with an http:// host and rejected every write. Django now reads the proxy's forwarded protocol, and the local HTTP path is unchanged (ITEM-268, spec 251).
- **The live entry header now pins at the top as soon as it is clipped, mirroring the bottom pin.** The pinned copy takes over when the header reaches the top edge instead of waiting for the whole entry block to pass; it sits where the sticky header was, with the source hidden so only one header is painted. Clicking it still returns to the live row without changing what is on air (ITEM-265, spec 248).
- **The projector's words now follow the stage when switching between full screen and windowed.** A fullscreen transition that grows or shrinks the stage re-fits the screen on the stage on the next frame, by the F key, a mouse zone or F11; the Go To detour is fitted too, and the cue, controls and existing resize answer are unchanged (ITEM-264, spec 247).
- **A Go To detour now follows the stage on a resize as well.** When the stage changes while a passage Go To is on screen — the browser's own F11, or a fullscreen signal that arrives before the viewport grows — the detour's words are re-fitted to the new stage instead of keeping the windowed size (ITEM-266, spec 249).
- **Opening Alkitab from the rail while Media Library is on stage now fetches the books instead of showing "No books yet."** The library page carries its own section identity, so the first Alkitab click is a section change rather than a toggle over an empty sidebar; the Media Library tile and its pending state are unchanged (ITEM-263, spec 246).

## [1.37.3] - 2026-11-27

### Added

- **The live entry header now stays pinned at the top when its entry scrolls off-screen.** Once the entry's whole block passes above the runner, a faithful copy of its header holds the top edge with a flat top and round bottom; clicking it returns to the live row without changing what is on air. The bottom pin, Next band and go to are unchanged (spec 242).
- **A passage cue now shows where it stands in the passage.** The projector prints a `current/end`
  verse counter after the reference, before the TB/SIM flip: a service passage counts its own verses
  and a chapter Go To counts against the chapter it loaded (spec 229).

### Changed

- **Add Passage now uses the song search field for Book, and the chapter and verse popovers can be filtered.** Book became the same type-to-filter search combobox as the song picker; Chapter, From verse and To verse keep their button popovers but each menu gained a filter field above its options. The cascade, translation toggle, saved values and To verse's optional state are unchanged. Pressing Tab in any search dropdown now commits the highlighted (or first visible) match and moves focus to the next field; arrow-key highlights scroll their own menu into view, and the chapter and verse popovers open with the stored option highlighted (ITEM-253, spec 238).
- **Media Library filter pills now answer the pointer.** Unpressed type and Unused pills take the app's focus-border and hover-fill treatment; a pressed pill keeps its accent fill (spec 239).
- **An empty song now names itself in the song entry's Verses section.** Picking a song with no
  live verses no longer hides the field: the label and panel stay, collapsed to the single line
  `This song has no verses`, with no tiles, helper row or separator. No song still hides the field,
  and songs with verses keep the full picker (spec 235).
- **Add verse now sits beside Project in the song header.** A song with verses offers the control
  in the header, immediately left of Project; an empty song keeps only its centred invitation (spec 231).

### Fixed

- **The picker popouts' scrollbars now meet the menu edge.** The Book search and Chapter/verse menus paint their 5px bar against the popout's border instead of floating 9px inside it; option, heading and filter boxes keep their places, and a one-option menu still draws no bar (ITEM-259, spec 244).
- **Rail and sidebar fetches now show where they are working.** The clicked rail icon dims in place
  and the row dims with its edit/delete/add controls disabled; a bar runs at the top edge of the
  section that will refresh. A list-only click leaves the reading page untouched, while a song,
  passage or service shows a seeded placeholder in that page's real layout. Another click cancels
  or coexists by write class (ITEM-258, spec 243).
- **A reordered Tata Ibadah now keeps every entry, with the contents and the stage in agreement.**
  Saving an entry no longer pushes the break divider to the top of the sidebar, and a drag to the
  top writes the dropped order once instead of rewinding to the pre-drag order; no section falls
  out of the stage. The song list still keeps its chosen sort (spec 241).
- **The large entry dialogs draw their title band again.** New text, Edit text and New media restore the 26px/20px inset and the divider under the title; spec 226's verse header keeps its own single rule, and the compact media Edit form is untouched (ITEM-255, spec 240).
- **The kind mark in a service entry row now sits at the row's centre.** Its 16px box shares the order number's vertical alignment on one-line, wrapped and song rows, and on the drag copy; the columns, row heights and slot badge stay in place (ITEM-252, spec 237).
- **The song entry modal no longer paints a scrollbar on its own edge.** The shared editor dialog clips overflow at its rounded edge while the form keeps scrolling inside its content wrapper; the new and edit song forms, the verse-panel animation and the fixed results menu are unchanged (ITEM-251, spec 236).
- **A newly created Tata Ibadah Template now opens on the reading stage.** Saving a Template lands on `/tatib/<id>/?mode=template` from either Tata Ibadah list, with the same in-place navigation, panel state and restored focus a dated service gets; edits, refusals, generation and copy-as-template are unchanged (spec 234).
- **The reason a referenced verse cannot be deleted now sits beside the button.** The verse editor's
  action row leads with `Used in <count> Tata Ibadah — delete unavailable`, the disabled Delete reads
  neutral instead of faded red, and at narrow widths the note drops above the buttons (spec 232).
- **The song list keeps its chosen order after a refresh.** Creating, editing or deleting a song, opening a row or returning to Kidung no longer resets an alphabetical sort to last-modified order, and the sort control keeps agreeing with the rows (spec 233).
- **Add verse works on a song opened from the sidebar without a refresh.** The reading shell boots the verse script at page load instead of relying on a script tag inside the swapped-in song fragment, so Add verse and Edit are bound on the first click (spec 230).
- **Back clears the Go To from the projector cue when nothing is underneath it.** With no service,
  or on a service with no entries, leaving a Go To no longer leaves its passage or song label, flip,
  baits and Back painted on an idle cue (spec 228).
- **The corner cue keeps naming a Go To when there is nothing underneath it.** A projector with no
  service, or on a service with no entries, still shows the passage or song label, its translation
  flip or bait keys, and Back while the Go To is on air (spec 227).
- **The verse editor's header draws one rule.** `New verse` and `Edit verse n` no longer paint a short line above the header divider; the title sits 16.5px above the single rule, matching the other editors (spec 226).
- **A newly added songbook or song opens as soon as it is created.** The new songbook is selected
  with its song list open; the new song opens on the reading stage with its title in the header.
  Both happen in place, with no second click and no reload; edits and refusals are unchanged
  (spec 225).
- **Deleting the song or service you are reading no longer drops you on the search page.** The reading
  stage stays up with a centred empty-screen icon, "Nothing open." and a short hint, while the parent
  list stays in the side panels. The state lives in the URL, so a reload keeps it and Back never
  revisits the removed record (spec 221).
- **The Add song button stays where the songs list is.** Collapsing only the songbooks sidebar no
  longer hides the button for the open songbook; it keeps its 38px box and opens the same editor
  (spec 222).
- **The focus ring on the first song row is drawn in full.** The list reserves 3px above its first
  row, so the browser's outline is no longer cut off by the edge of the scrollport (spec 223).
- **An empty song offers `Add verse` once, at the same height as an empty Tata Ibadah.** The control
  after the last verse is no longer drawn when there is no last verse, so the empty invitation's own
  button is the only one; that invitation sits in the same quarter-band as the Tata Ibadah empty
  state (spec 224).

- **Search and Media Library rail fetches now show where they are working.** The clicked tile locks, the reading stage gets a progress bar and a placeholder built from the destination's own layout; direct Media Library loads show a loading line with a spinner until files arrive (ITEM-260, spec 245).

## [1.36.6] - 2026-11-22

### Added

- **A service entry's row in the contents sidebar now carries that entry's kind mark.** After the
  order number a 16px mark names the entry at a glance: an open book for a passage, a beamed note for a
  song, a framed play mark for media and three rules for text; a legacy text row is marked as text.
  Fill-ins and choices keep their dashed slot mark and gain the corner badge naming the kind they will
  become, as on the stage. Section-break dividers keep their rule and stay unmarked. The number box
  narrows to 24px so the label column moves only 8.39px, and both themes and the hover and selected
  fills keep the mark legible (spec 214).
- **The copy of a Tata Ibadah is now named where it is asked for.** **Copy as template** opens a
  confirmation of its own — a second dialog over the edit modal, its card centred on the window while
  the modal stays open and dimmed behind it — carrying a Name field that starts as the source's name
  plus ` (Copy)`. A click on the field selects all of it, so typing replaces the name in one go, and
  the copy is created under whatever it holds; the source keeps its own name, and a blank or
  over-long name cannot be accepted. The dialog states the three consequences as three statements
  rather than one sentence, Cancel, Escape and a click on the scrim all close it without closing the
  modal, and the edit modal's height never changes (spec 215).

- **A fill-in and a choice now say which kind of entry they will become.** On a template's page each
  slot's mark in the gutter carries a 13px badge at its bottom-right corner — a beamed note for a song,
  an open book for a passage, a framed play mark for media and three rules for text — so the four kinds
  are told apart without reading the `Fill-in · Song` line beside them. The mark's own dashed frame and
  its `+` / `◎` are unchanged, the badge takes no pointer and states nothing to assistive technology,
  and no row moves: every entry's box, every title's column and the page's height are exactly as they
  were. A slot whose stored kind cannot be read draws the mark alone (spec 213).

### Changed

- **The song entry's pickers now work from the first frame.** The Song search takes focus as the Add
  form opens, selects its text whenever it gains focus, and its results can run past the dialog without
  resizing it; an Edit form no longer pulls focus into the field. The Verses field is an inline,
  bordered section of five-across tiles where a click ticks one verse, a held drag previews a range
  until release, and its summary states the choice as `Bait 1–2` — a form now shared by the entry's
  `Bait` lines, generate rows and option previews, which collapse a pair too. Songs with no verses hide
  the section and its label, a one-verse song mutes it, and a server-rendered checklist comes back as the
  same tile grid after an error. Verse IDs and the existing song search rules stay unchanged (spec 210).

### Fixed

- **Holding an arrow key now cuts through the screens instead of piling them up.** Every move started
  a 240 ms crossfade and a held key sends a move every ~35 ms, so each move restarted a crossfade the
  previous one had not finished; the part-faded screens stacked behind the new one — up to seven were
  painted at once, and their words read as one garbled block. A move that arrives while a morph is
  still running now cuts: the screen it leaves is gone at once and the screen it lands on is painted
  whole, so a held key shows one screen at a time (7 → 1 screens painted, 64 → 1 frames of overlap).
  A single move, after a quiet moment, still crossfades exactly as before (spec 219).
- **A text screen now arrives as fast as the entries beside it.** The projector fits a screen's words
  by walking the font size down from 200px a pixel at a time, asking after each step whether the words
  still fit; every question lays the page out, and the page holds every screen of the service at once.
  An advance into a screen of words therefore spent 130–280 layout reads between the key and the frame
  that paints it, and the body decided how many — a short lyric settled high, a text entry came down
  furthest — which is why the text entries, the ones the operator reads from, were the slow ones
  (16.4 ms median, 66.9 ms worst on a 171-screen service). The screens either side of the one showing
  are now fitted in idle time, so an advance on the operator's beat costs one read and paints in
  3.7 ms (worst 7.4 ms), and a screen nothing has fitted yet is still fitted on arrival exactly as
  before. The fitting also measured the arriving screen 14px below where it comes to rest, because it
  ran after the arrival morph had started: the same screen was fitted to 131px on an advance and 135px
  on a resize, 53 of 126 screens disagreeing with themselves. It now runs before the morph, so every
  screen shows the size its own at-rest fit gives, and the arrival animation is no longer stalled
  while the words are measured. A single-screen text too long for any size is cut by halving instead
  of one character at a time — 81.5 ms for a 400-row body instead of 2 992 ms, keeping the same rows
  and characters (spec 219).
- **The search landing is ready for typing.** Opening the public site — the root, `/search`, or any of
  the three section indexes — puts the caret in the search field, so a query starts without a click.
  Focus changes neither the field's value nor the page's scroll, and the landing stays one window tall.
  Search results never take the focus by themselves: a submission from the landing hands it back with
  the query left in the compact bar, and a results URL opened directly leaves focus where it was.
  Reading pages are untouched (spec 220).
- **A launcher start that cannot reach the media companion now says why.** `Container … is restarting`
  names nothing; the launcher now prints the companion's own last log line — the one that reads
  `set: Illegal option -` — and names `docker compose build`, because an image older than the checkout
  reproduces the previous failure exactly. A healthy companion is asked for no log, and the start's
  exit status is still what the launcher returns (spec 218).

- **The web service now starts from a checkout made on Windows.** The last fix cleaned the entrypoint
  inside the image, but the local stack mounts your checkout over `/app`, so the file that actually ran
  was the one on disk — still CRLF — and `/bin/sh` refused it at `set -e` while the app and the
  companion restarted in a loop. The container now runs the image's own copy, at `/usr/local/bin`,
  outside anything the stack mounts; whether your checkout is CRLF or LF no longer matters, and the
  commands that copy runs are unchanged. Rebuild once (`docker compose build`) — the path is baked into
  the image (spec 217).

- **The stack now starts from a checkout made on Windows.** Git for Windows writes text files out
  with CRLF by default and the repository pinned nothing, so a Windows clone built an image whose
  entrypoint began `set -e\r` — `/bin/sh` refused it on the second line, both the app and the media
  companion exited, and the restart policy turned that into a loop that no start could escape. The
  image now strips the carriage returns before it makes the entrypoint executable, so an existing
  checkout starts without being re-cloned, and the shell scripts are pinned to LF so a Windows
  checkout does not produce them in the first place (the PowerShell launcher keeps its own line
  endings). The launchers' post-start font check also stops aborting the whole script when it cannot
  reach the companion: it names the companion and points at `docker compose logs media`, and the
  start's own exit status is what the launcher returns (spec 216).

- **The Copy as template confirmation now sits over the edit modal instead of stacking under its
  form.** Pressing the header button dims the form and centres one card on it — the dialog keeps its
  height, the form's own Save is no longer reachable, and the two answers sit on the card's right edge —
  where the confirmation used to paint as a second, left-aligned Save row below the first (spec 212).

## [1.35.2] - 2026-11-21

### Fixed

- **A newly created Tata Ibadah now opens on the reading stage right after save.** The saved service's
  URL, name and empty order appear in place—no second click and no document reload—while Template
  creates, edits and refused saves keep their current behaviour (spec 209).
- **A speaker's continuing line now hangs under the marked line's words in the OBS overlay.** An
  unmarked line that carries the previous speaker's voice is indented by the screen's shared mark
  column and gap, so a turn reads as one block instead of a ragged stack; a screen with no mark, a
  cue and ordinary text stay flush (spec 211).

## [1.35.0] - 2026-11-20

### Added

- **The live entry's header pins to the bottom of the OBS dock's runner too.** When the header's bottom
  reaches the Next band, a faithful copy of the header takes over directly above the band, with the same
  flat edge as the top pin; clicking it re-centres the live row. The Next band is now always shown and
  pinned flush at the edge, even when every entry fits the window — no duplicate row, no dangling band
  (spec 208).
- **The OBS dock follows the live entry only while following.** A centre control between Previous and Next
  sits filled while the dock is following and outlined while browsing; scrolling or expanding another entry
  drops to browsing, and the control, an item click (including the sticky Next band), or a gated 15 s idle
  return brings following back. Re-centring is one 400 ms soft in-out motion, and opening a service already
  on the projector and overlay follows it immediately (spec 200).
- **An open entry header in the OBS dock wears a whisper of a tint.** While a header's block stands open
  its whole line, chevron included, carries a flat wash of the rail mixed 4 % ink — half the generic
  hover face, so the pointer stays the louder state and a closed header still reads as bare rail. The
  wash rides the row's own 200 ms ease, adds no transition of its own, and the live entry's selected
  fill always outranks it (spec 206).
- **Entry headers in the OBS dock now expand and collapse their own block.** Each header carries a chevron
  for its state; projection happens only when an item inside the block is clicked. The live entry stays open
  and chevronless, breaks and empty blocks are inert, and reduced motion swaps instantly (spec 198).

### Changed

- **The first sidebar now rests for fifteen quiet minutes before collapsing, not sixty seconds.**
  Activity restarts the whole wait; the narrow drawer still keeps its panel open (spec 199).

### Fixed

- **The live entry header's top corners now follow whether it is actually pinned.** A pinned header used
  to keep its round top, and a header at rest in flow could wear the flat face — the flat-state toggle sat
  behind the Next band's motion guard and never re-ran after a glide, a crossing or a hand-opened block.
  The corners now reconcile on every frame that moves the list, including reduced motion (spec 208).
- **Opening a service in the OBS dock starts its entry blocks shut.** A block opened by hand no longer
  reappears at the same position in the next service opened — or in the same service opened again. The live
  entry keeps its open block, and a crossing or a re-read still keeps what the operator opened (spec 204).
- **A service's date stays visible after its row is clicked.** A click leaves the link focused; the date
  and Today badge no longer stay hidden once the pointer leaves, while hover and keyboard action focus
  still clear them (spec 201).
- **Scrolling the first sidebar's list counts as activity again.** A scrollbar-thumb drag emits
  `scroll` at the list inside the panel, where the old listener could not see it; the panel no longer
  collapses mid-scroll. A drag or dialog that ends now gives a full interval at that moment, rather
  than leaving the old deadline standing (spec 199).
- **The dock's pinned date-group header sits flush under the toolbar.** The strip above the label belongs to
  the head, so the row above no longer paints through it, and the label keeps its height whether the list is
  at rest or scrolled (spec 197).
- **A dock picker's date groups are separated by more air.** A group's label sits 26px below the previous
  group's last row, from 10px; the extra space scrolls away and never rides the pinned head (spec 197).
- **The song caption's size follows the stage height.** It rests at 5 % of that height and shrinks to fit two
  lines no smaller than 2 %; the words stay in proportion on any OBS source size (spec 202).
- **A long word wraps in the OBS dock's runner.** A service name with no spaces, a pasted URL or a filename
  with no hyphens now breaks inside the box that owns it — the title, the entry header and the screen row —
  instead of painting past it and giving the list a horizontal scrollbar. Text that already fits, the row's
  number and chevron, and the labels that truncate are unchanged (spec 203).
- **The dock's following-mode centring keeps pace with fast advancing.** The live row re-centres over
  200 ms on a plain sine instead of 400 ms on a softened curve, so stepping quickly no longer leaves the
  list lagging and bobbing up and down; a single centring still lands smooth, and the hand block-toggle
  keeps its own pace (spec 205).

## [1.32.1] - 2026-11-15

### Fixed

- **The Today badge steps aside while a row's actions are revealed.** Hovering or focusing a today
  Tata Ibadah row no longer paints the edit and delete controls over the badge — it hides the way the
  row's date already does, and returns at rest; the accessible name keeps it (spec 195).
- **Copy as template stands in the edit modal's header.** The button sits right of the title at its
  accepted 34×137.8 under a hairline rule instead of falling below it as an unstyled element; the
  confirmation flow is untouched (spec 195).
- **The date picker opens in the create-from-template dialog.** The dialog arrived with a stage swap
  the picker never saw, so its Date field was dead; the calendar now initialises whichever way the
  dialog arrived — sidebar click or deep link (spec 195).
- **A new song entry saves with the verses that were picked.** The checklist submits verse IDs as the
  storage expects, its summary names verse numbers (`Verses 1, 3`) in both the fresh and the
  server-rendered checklist, and the empty-verses refusal stays (spec 195).
- **A song lyric never paints more than two lines on the overlay.** A lyric that would wrap shrinks its
  type until the block fits two visual lines (floor at the stylesheet's 11px); a screen that already
  fits keeps the accepted numbers (spec 195).
- **A saved change reaches the on-air surfaces.** The overlay and the dock drop their per-service cache
  on the re-read message and re-read the on-air service every 10 seconds while visible, so an edit made
  in another browser repaints them without a reload (spec 195).

## [1.32.0] - 2026-11-15

### Added

- **The old addresses answer the new app.** Every retired OBS dock answers `/obs/dock`, every retired
  overlay source `/obs/blank` — a transparent page carrying only a faint `Old OBS source` corner note,
  legible on hover with the live overlay's address — while `/home/` and every `/manage/…` address
  answer `/` in one 302; `/archive/<old path>` keeps the old version reachable for this one release,
  resolving to the live successor in a single hop; the three `/songs/books*` moves keep their 301 and
  re-point at the reading pages (spec 194).

- **The media companion configures this computer's origins on its own page.** `http://127.0.0.1:63174/`
  records, edits and removes the browser origins the companion accepts — the exact-origin grammar
  naming the first broken rule under the form, duplicates refused, deletions renumbering — beside the
  read-only local seeds and the font directories the converter sees, each with its family count; the
  set is enforced on every request, a refusal names the page, and the web app's local-media popup
  shows that reason when the companion is unavailable. The stack needs no `.env` anymore: the required
  `GKPS_MEDIA_PRODUCTION_ORIGIN` is gone, plain `docker compose up` starts everything, and both
  launchers name the font directories they mount together with each one's on-disk source (spec 192).
- **Project buttons on the song and Bible chapter pages.** One click puts the open song or chapter on
  the projector as a Go To detour and opens the projector window; the detour already open is never
  reset or re-fetched, and Back on the projector returns to the service.

- **Delete controls in the reading sidebars.** Non-hymn songs, songbooks and Tata Ibadah services and
  templates are removed through a confirmed, guarded delete — trash beside the pencil, revealed on
  hover/focus, confirmed in the shared modal with the record's kind named; a dated service row hides
  its date while the actions are revealed, and deleting the record on stage returns to the parent list
  with history replaced (spec 190).
- **The team's old bookmarks now stand as services.** Every active, dated bookmark holding at least
  one song becomes a dated Tata Ibadah of song entries — its songs in its order, with its verse
  numbers — beside any service already standing on that name and date; the bookmarks themselves are
  left untouched, so the legacy dock keeps reading them.
- The dock and the projector answer **one keyboard grammar**. `Esc` returns the dock to the picker
  only when held for 900 ms — a tap does nothing — while `G` now works on the picker and a go to it
  starts there stands on air with no service underneath it, the dock's Back leaving every surface
  idle; inside a go to the dock's arrows step a verse, a chapter and a book with the projector's own
  chords, fetching exactly the chapter it enters and nothing at all inside the loaded one; the picker
  moves on `↑`/`↓` only; `K` opens the dock's own shortcut sheet, 32 rows in five groups in the
  projector's wording and order (34 and six on the picker, whose two keys lead it); a fetch in flight
  refuses every key and click and reads `Loading…` until it settles; `Home`/`End` act on the unit on
  show — the live bait, or the entry, never the whole service — by the projector's own arithmetic,
  `Shift` taking the bait or the entry's ends and `Ctrl`/`⌘` the service's first or last entry; a
  refresh opens whatever is on air instead of the picker; and the find band keeps the keyboard in its
  field when the window comes back. On the projector, `⌘` is the same modifier as `Ctrl` for the
  arrows and `Home`/`End` while every other `⌘` chord stays the browser's, and a go to that names no
  service is painted from its own payload, `Back` leaving the page idle.
- A surface that stays open no longer paints a display its browser no longer owns: the dock and the projector read the display state again when their page becomes visible, when their window takes focus and when the page is restored from the back/forward cache, and paint nothing when the stored state belongs to an earlier browser session — the case where the session marker, a cookie, has gone while `localStorage` survived. The state module compares that re-read with what it holds and tells its surfaces only when something changed, so focusing a surface that is already in step repaints nothing, and no key, message or timer is added.
- The dock can put a passage or a song on air from the runner itself: `G`, or the magnifier in the runner's head, opens a find band over a dimmed dock, typing answers from the projector's own index with no request, and choosing puts that passage or song on air at its first screen or verse. What is on air is drawn as the list's live block — the label with `Back`, then the go to's own baits and lyrics or its verses — while the service's rows and the switch-service control wait behind it, the arrows, bait chips, `T` and `Space` act on the go to, and `Back` restores the service at the exact screen and edition it stood on. The go to is one field of the browser-local display state, so the projector's own `G` and the caption overlay follow the same one, and it ends with the browser session like the service.
- The local stack starts on a computer that does not export `HOME` — the font mount now defaults to a folder inside the checkout instead of a home-directory path that a Windows shell never provides — and, started through `docker/up.ps1` or `docker/up.sh`, it reads the fonts that computer already has: an installed Calibri, Cambria or Britannic Bold is drawn in its own face instead of the image's substitute, a directory Docker cannot read is skipped and named rather than mounted empty, and the operator's own folder still wins a same-family clash.
- A Tata Ibadah is now a **service or a template**: the type is chosen when it is created, kept paired with its date by the model, a database constraint and every writing endpoint, and never changed by an edit — an existing date-less record is a template and a dated one a service. Templates carry two new entry kinds, a **fill-in** (a title and the kind it will resolve to, holding no content) and a **choice** (a title and ordered options, each a complete entry of that kind added from the choice's own row), and the projector controls give way to **Use template**: settle every slot through that kind's own modal — validated, never written to the template — and the normal name and date form, in two steps, then one atomic create that copies the template's order with each slot replaced in place. Editing any Tata Ibadah offers **Copy as template**, which converts nothing. A template never projects, never appears in the dock, and its media counts as a use without ever being auto-downloaded.
- The OBS overlay now paints by the kind of what is on air: a song keeps its subtitle caption, a passage becomes a quotation card naming its Bible reference and the verse's own title above a hairline, and a liturgy becomes a left-aligned script panel carrying its title and its speaker turns, each mark in a column of its own so wrapped rows hang under the words. The panels arrive and leave with a short motion, a step to the next verse morphs the panel's box instead of re-entering, and a machine asking for reduced motion gets a cut.
- A passage row and a song row on the Tata Ibadah stage now carry a mark of their own — a small grey open book for a passage, a single note for a song — sitting on the media chip's centre line and with the title starting on the media filenames' own column, so the stage holds one left rail and a file is never mistaken for a passage or a song. The mark is decorative, takes no pointer and adds no height; a song title may take one more line at a narrow reading pane, where the media column is 250px.
- The projector's Go To now searches a small index held in the page itself, so its suggestions appear as you type without a request; choosing a passage or a song fetches it — the whole chapter in both editions, or the whole song — while the panel refuses every key, click and dismissal and shows a loading indicator on the chosen row and beside the shortcuts button. A step that leaves the loaded chapter fetches the next one under the same lock, and the page's Update re-reads the index so a song added mid-service is findable.
- The projector's images and PDF pages now fill the stage instead of painting at their own size — a 182×277 photo reads 725×1104 on a 1856×1104 stage — with `T` switching between fit width and fit height and the excess panned by dragging or with the wheel; the shortcut sheet lists the key under Image and PDF.

### Changed

- The projector's shortcut sheet is grouped by subject in three columns and folds to one scrolling
  column when the window is too narrow for them: one `Display` group (words, corner, the sheet itself,
  finding and fullscreen), one `Find` group ordered `Previous Match`, `Next Match`, `Open Match`,
  `Close When Empty`, `Close Find`, one `Audio and Video` group with a single `Play/Pause`, and one
  `Passage` group merging the verse rows with the library's chapter and book rows; the media groups
  end the left column and the middle carries `Passage` and `Library Detour`. Its frame follows its
  tallest column (686 px at 1080p, where it was fixed at 677), scrolls on the app's own 5 px capsule,
  and no longer has the corner cue drawn over it. Below 1125 px the sheet is one column of the same
  groups, in the same order, scrolling inside its frame.
- The active Tata Ibadah lasts only the browser session now: reopening the browser or OBS opens with nothing on air instead of repainting the previous service, while closing a surface inside a session still changes nothing.
- A media entry ends on the projector's built-in rest now, the blank every text, passage and song entry already draws after itself: a picture, a recording, a video, a PDF page or a slide deck is followed by one blank screen before the next entry, so no step goes from one picture straight to the next and a service that finishes on a picture can be left blank by stepping. The rest belongs to the entry — it is not a row in the order — the dock lists it under the media row and steps onto it, and an entry whose file is gone still keeps its one rest. The media screens themselves do not move: same payloads, same fit, same lock.
- The operator dock fills whatever panel it is given: the page used to cap itself at 560px and centre in the window, leaving a strip of background on both sides of an OBS dock the operator had widened — it now takes the panel's whole width, and the picker's rows run with it (1424px of a 1440px dock, its date on the row's right edge). The picker stays one column at every size, its bucket heads still stick, and nothing below 560px moves: a narrow OBS dock paints exactly as it did.
- A playing recording now owns the projector screen the way a playing video does: its own screen fills the viewport, the corner cue and the mouse zones are off screen, and no arrow, page, home/end, entry jump, mouse zone, cue control or Go To moves the projector until the recording is paused. A stray `ArrowRight` used to jump to the next screen and tear the player down, so a 5:02 recording two seconds in came back at `0:00`. `Space` pauses and returns the normal screen at the position playback had reached, leaving fullscreen by the browser's own gesture pauses it too, the end of the recording returns on its own, and a browser that refuses fullscreen keeps the screen locked while the recording plays.
- The main rail names its sections with the marks the stage already draws: the Bible is an open book
  with a Latin cross above it — in the rail, in the Alkitab panel's empty state, on a passage row and on
  the empty stage's Add Passage tile — the beamed note is one drawing on the rail, on a song row and on
  the Add Song tile, and Tata Ibadah's document is a clipboard. An audio file no longer wears the song's
  note: it draws a five-bar waveform in the stage's chip, the Media Library, the service-media dialog and
  the upload preview, so a media file is never mistaken for a hymn. Every mark keeps its box — 24px in
  the 44px rail button, 20px on a row, 23px in the 42px chip — and its own ink.
- The Transfers dialog's scrollbar is the dialog's own edge now: it runs against the right border and down to the bottom border, where it used to sit 22px inside the panel and stop 23px short of the bottom. The rows, the title, the age headings and the list's top do not move, the last row still keeps 22px above the border at the end of the scroll, and the dialog clips the bar to its rounded corner so nothing paints over it.
- A song's verse tabs in the Preview dialog stand on a row of their own under the title now, so a long title takes the header's whole width before it ellipsizes — 660px at the 704px dialog, where it had 570px — and the header closes with one rule beneath them, 14px under the tabs, the lyrics still starting 22px below it. The dialog opens on its reading body instead of on verse tab `1`, so no tab carries a focus ring; `Tab` moves from the body to the selected tab and `Shift+Tab` back, and every preview without verse tabs — passage, text, image, audio, video, PDF — is unchanged.

- The projector's shortcuts sheet names audio and video in groups of their own: `Audio` and `Video` each head one `Play/Pause` row on the Space chord, and the combined `Audio/Video Play/Pause` row is gone from `Display`, which keeps `Show or Hide Words`, `Show or Hide Corner` and `Keyboard Shortcuts`. The two groups join the sheet's middle column, so its box stays 676px tall at 1080p and 720p and nothing inside it scrolls; Space itself is unchanged — it still plays or pauses the media that is showing and hides or shows the words when none is.
- The Transfers dialog draws the boundary between the transfers that finished while you were not looking and the older ones once: the row above the seam no longer stacks its 1px border under the divider's 2px line, and the seam keeps 9px of space either side. A list taller than the dialog now scrolls inside it — the title stays put, the dialog's bottom padding survives, and no row paints over the page; before, nine rows ran 19px into that padding and fifteen painted 451px outside the dialog.
- The Media Library list groups its files by age now — `Last 30 days`, `Earlier this year`, `Older` — instead of one heading per upload day, and the Transfers dialog groups its history into `Last 24 hours`, `Last 7 days`, `Last 30 days`, `Earlier this year` and `Older`, dated by when each transfer started. Both take the Tata Ibadah list's own windows and words, with the day taken in `Asia/Jakarta`; a size sort draws no heading, an ascending sort reverses the buckets so the list still reads oldest first, and the transfer rail's progress flyout keeps its shape and draws none. Active transfers still come first, inside the bucket their start time gives them.
- A service entry no longer moves when its add row opens: each row keeps a 20px slot in the page and draws its bar on top of it, centred on a faint seam line, so the entry under the pointer stays where it is — it used to drop 31.6px, and a sweep of the pointer down the list accumulated 234.8px of movement. The bar is centred on the column, its hit area stops at its buttons so the entry's own controls stay clickable, and the gap between entries is 20px with the first seam matching it.
- A Tata Ibadah entry draws nothing at rest now: the fill that composited to three of 255 levels off the canvas and the 1px ring that carried all the signal are gone, from every kind — text, scripture, song, media and the section break. The box itself stays (its 56px floor, its padding, the reserved column for the controls), and pointing at an entry, reaching it with the keyboard, or opening its editor still fills it with the rail's own hover tint.
- The Tata Ibadah stage's entry titles read as the page's own ink with no resting underline now, and underline 3px under the text only on hover or when reached by keyboard. The preview, edit and delete controls moved into a column of their own — labelled where the reading pane is 700px or wider, icons below it — so a title is never drawn under them.
- The landing page's search field is centred on the window's middle now, with the logo above it, from a 1920px desktop down to a 320px phone; it used to sit 49px low on a desktop and 85px low on a phone, because the page centred the logo and the field as one block and, below 720px, measured the section against the wrong padding.
- Below 1272px the sidebars no longer squeeze the page: opening one leaves the reading pane's width untouched and floats it over the page as a drawer that slides out from under the main rail. Only one section's stack is open at a time, a service's contents cover their own list exactly instead of sitting beside it, a click on the dimmed page or Escape closes the whole stack, and the rail reopens the level last used. Above 1272px the columns push the page exactly as before.
- A phone gets a top toolbar — the drawer control beside the logo at the left, the light/dark control at the right — and the rail's icon strip becomes a full-width menu drawer that names its destinations. The control opens the menu when nothing is open and closes whatever is, never stepping back one level; choosing a section slides its list over the still-open menu. A service offers no contents drawer there, so its rows open the service and close the drawer, and the Project control is no longer drawn.
- A sidebar row's edit control now shows on a touch screen, where nothing can hover — the exemption the entry controls and the add tiles already carried. At the phone width a row stacks its date under its name instead of clipping it beside that always-visible control, and every toolbar icon is drawn at one size.
- A service-order row in the Tata Ibadah sidebar is three lines now, whatever it holds — a text body's first three lines, a media or passage title, a song's heading above its `Bait …` line, a legacy row — and a row that hides text ends `…`. The 60-character cut is gone, so a 64-character title is shown whole; a song's heading spends at most two lines so its `Bait …` line always shows; and a run wider than the pane, such as a pasted link, wraps inside the row instead of running past its edge with the ellipsis clipped away. The saved copy draws the same rows.
- A text entry now opens in the same large dialog as `+ Media` — 840×760, with the same title band, gutters and action row — on both Create and Edit, and its Text box fills the height the frame leaves instead of sitting in a 131px box. The passage, song and media-edit forms keep their compact dialog. Every editor dialog is now placed against the window rather than the document, so a service scrolled under it no longer opens the dialog above the page's top edge.
- The Tata Ibadah sidebar groups its services by age now — `Upcoming`, `Last 30 days`, `Earlier this year`, `Older` — instead of by calendar month. Today's services come first inside `Upcoming` and carry a `Today` badge, so a service dated today is no longer buried under every future one; the day is the congregation's (`Asia/Jakarta`), so a service does not change group at 07:00. A bucket with no services draws no heading and no divider. The operator dock's picker uses the same four groups and the same badge, in place of its today and upcoming row tints, and a saved page draws them too, so the list does not regroup when it goes offline.
- The Kidung sidebar now reads its hymn songbooks first — Haleluya, Kidung Jemaat, Pelengkap Kidung Jemaat, Nyanyikanlah Kidung Baru — then one divider, then the ordinary songbooks A–Z, with no heading on either side. A group the filter empties takes the divider with it, and a saved Kidung page draws the same two groups, so the list does not reorder when the online page arrives.
- An empty Tata Ibadah's five add actions are now one row of square, icon-only tiles — 52px, 10px apart, the glyph alone on the face, the sentence kept as the tooltip and the accessible name — instead of a stack of full-width labelled buttons. `Add Media`, the one action that never had a glyph, now wears a frame with a play triangle. A reading column too narrow to give five tiles 44px each takes them three and two at full size rather than shrinking them.
- Every reading page's browser tab now names the site `Multimedia GKPS Klender`, the name the rest of the application already uses, and the index's tab stops there: the search-first landing's tab reads `Multimedia GKPS Klender` instead of trailing the tagline the tab strip truncated anyway. A reading page keeps its leading text — `1 Musa 1`, `PKJ 4`, a service's name, `Results for “…”`, `Media Library` — and appends the name; the saved copy and an in-place Bible edition switch write the same titles, so a tab never renames itself mid-session. The page's own heading, the search field's label and the logo's alt text keep the congregation name `GKPS Klender`.

### Removed

- The app no longer keeps a saved copy of the public library: the browser database, the service worker and its page shells, the rail's offline status panel and the saved-copy paint are gone, so reading and projection always show the server's own page. The four `/offline/…` routes and `/service-worker.js` answer 404, and a browser that still holds the old library drops it on its next visit.
- The **Break** service entry kind is retired: no add row, no start bar and no empty-service tile offers one, and the editor endpoints refuse it, so a break cannot be created from any surface — a stale page or a direct request included. The breaks already written still draw their full-width divider on the stage and their row in the sidebar, still contribute their projector screen, and still reorder and delete as before; the stored kind and its rows are untouched. The empty service now offers four tiles, one row of 52px squares that stays centred.

### Fixed

- The local Docker Compose stack returns by itself after a machine restart. The web and database services carried no restart policy, so the daemon's shutdown kill left them exited — the web process ending 255 — until someone ran the stack again by hand, while the media service, which already carried `unless-stopped`, came back on its own. Both services now declare the same policy in the compose file, pinned by a guard test, so a reboot or a Docker Desktop restart brings the whole stack up with no manual step, while a stack stopped on purpose (`docker compose stop`) stays stopped across daemon restarts (spec 191).
- A long run in the OBS overlay's text — a lyric with no space in it, a pasted link in a liturgy turn, an unbroken verse title or an entry title — now wraps inside the panel that owns it instead of being painted across the frame: the surface declared no `overflow-wrap` anywhere, so a 120-character run left the plate by 710px and a 66-character lyric left the caption by 2,035px. One declaration on the overlay's stage is inherited by every text it paints, which is why the plate's body rows, its words column, its kicker and title and the song's caption all break at their own edge; a speaker's mark keeps its own `nowrap` column, each panel keeps its width, anchor and padding and grows taller only by the rows a wrap adds, and text that already fits is laid out exactly as before.
- The template page and its **Use template** dialog now match the preview they were accepted on, and the choice block is one block: its options are drawn inside it, behind one rule with a dot at each option's place, each option a row of its own lines centred against its own controls, capped at three lines of title and two of meta, and the gap between two entries carries one add bar instead of one per option. Every title on the page reads in the entry heading — a choice's serif step is gone — with an option one size below it, and the media meta, the bait line, an option's meta and a choice's count share one meta style. A choice keeps every entry's labelled top-right controls, an option is icon-only and opens only under its own pointer. In the dialog, the rows name the picked option instead of listing every option, an option's file name and verses sit in the quiet column while its type and title stay in the row's ink, a chosen prayer keeps its title and its words apart, **Set** and **Choose** are the filled action and **Change** the outlined one, **Use template** is the page's filled button, the muted rows carry their kind marks and their media glyphs, the date reads in the picker's own long form, and the overlay, Escape and a reopen all behave: a click on the backdrop dismisses it, Escape closes the preview opened above it before the dialog, and a dismissed dialog opens blank again. Four faults behind the surface are fixed with it: the footer counted rows the dialog no longer had and said one entry was left with every row settled, a settled song's verses collapsed to the last of them so creating the service answered that the row was not settled, the confirmation drew its lines over the form instead of on a card of its own, and a file name with no spaces pushed the dialog into a sideways scroll. The sidebar no longer lists an option as a row of its own: a drag could take one out of its choice's block and leave the order numbering two rows under one entry.
- A PowerPoint shown on the projector now lands where the deck draws it. The companion's image carried only Liberation fonts, so Calibri — every table, heading and list in the worship decks — was drawn in Liberation Mono: the cover's title collapsed into a 300 × 275 px column where the deck draws 477 × 199, a schedule table's words moved up to 250 pt, and the offering page's two totals wrapped onto lines of their own and clipped the slide's edge. The converter now runs LibreOffice 25.2 and draws each family the decks name in its metric-compatible face; a build refuses a monospaced fallback; a deck converted by an older renderer is converted again on its next projection instead of serving the old PDF; and fonts that ship only with Office — Britannic Bold, Berlin Sans FB Demi — can be dropped into `~/.local/share/gkps-fonts` and are picked up when the companion restarts.
- Closing the file picker no longer closes the New media dialog: the form keeps its tab, its chosen file, its typed title and its Save button. The picker's own dismissal event was reaching the dialog's Escape handler; Escape on the dialog still closes it.
- Playing or pausing a preview with the space bar no longer draws a focus ring around the dialog. The body that holds focus for arrow-key scrolling was being marked as keyboard-focused by the key press, and in an audio or video preview that body is the whole dialog, so its 2px inset ring read as a border on the modal. The ring still appears for a reader who reaches the body with Tab, and a Tab brings it back after the shortcut has taken it away.
- A song entry now says `This song has no verses` when the picked song carries none, instead of `Pick a song first` — the line it shows when nothing is picked at all — and the field stays shut; a save refusal for that song reads `This song has no verses: pick another song.`, while clearing a song's own boxes still asks for one to be kept.
- The audio projector screen paints its play/pause control: the 48px circle was in the markup but 0×0, because its size and its two marks live in a stylesheet the page does not load. It now sits above the seek bar with a triangle while paused and two bars while playing, hides with the idle chrome — keeping its height so the bar does not move — and takes a click, which no longer spends its first press on fullscreen.
- An image on the projector no longer shows the unavailable-image glyph beside it: the placeholder now appears only when the bytes fail, and nothing is painted while they are still arriving, so the picture alone is centred — it sat 40px left of the middle on a 1920-wide display.
- An audio file's Preview reads its two times as one `current / total` pair now, right-aligned under the seek bar: the played time sits beside the total, 5px either side of a slash, with the total's right edge on the bar's. It used to stand 456.4px away at the bar's left end, and the line's own text was two numbers with nothing between them (`0:000:10`).
- The Media Library's list is drawn once on the page's first refresh again: that refresh wrote its service references before it had the companion's write token, the write was refused, and the list fell back to `Service uses unavailable` on every row until the next action. The token now arrives with the refresh that uses it, so the first draw carries the references.
- The Media Library's file list no longer jolts while it refreshes: every action that re-reads the local library — **Share online**, **Remove**, **Save setting** and the page's own first load — drew the list twice, the first pass without the services each file belongs to, so every row shrank and the list below the first row jumped up 22–68px and back within a frame or two. It is drawn once now, already carrying its service references, and a failed references read still says so in one pass.
- Every row of the Transfers dialog now keeps its icon column: a file name too long for the dialog used to pay for its own overflow by squeezing that 32px column down to the width of its glyph, so those rows' icons sat 5.5px and their names and status labels 11px left of every other row. The column is fixed at 32px and the name ends in an ellipsis inside the space the row reserves, from the 580px dialog down to the 382px one a 420px window gives.
- A Tata Ibadah service that is on air now offers the way back to its projector window: a square control beside **Stop projecting** reopens it on the screen that is on air — or brings an already-open window forward without loading it again — so closing the window no longer forces a release and a restart from the first screen, and a playing video is not restarted by the control that was meant to bring it forward. The control is drawn only while this page's service is the live one, never on a phone, and the group wraps inside a narrow pane rather than crossing its edge.
- The projector page adopts the service and screen the browser left on air again: an undeclared variable left behind when the offline library was removed made the hand-over stop before it painted, so a `/projector` window opened without a service — the way back to a closed projector — came up blank instead of on the screen that was on air.
- A long title or body now wraps inside its pane on every reading page instead of running past it — a 64-character service or song title, a Bible pericope heading or verse, a pasted link in a text entry, a search result and a Preview line — and the page no longer scrolls sideways; the rows that truncate on purpose, the sidebar's service and songbook rows, the media filenames and a contents row's three lines, still end `…`.
- A sidebar edit now reaches every visible reading view at once: renaming a Tata Ibadah, a songbook or a song updates its sidebar row, the stage that shows it, and any open search results and group counts in place — no reload, no reopened sidebar, and no stale result left beside a fresh one. The query, selection, sidebar pane states, filters, scroll and focus stay where they were, an edit made while another section's page is open leaves that page and its route alone, and a rejected save changes nothing.
- The reading sidebars' empty states are one block now — a glyph, a title and a hint, centred on the list's pane — instead of a sentence stranded in the pane's bottom-left, and they say which nothing they are: a list with no rows invites its first (`No sections yet.`, `No songs yet.`, `No songbooks yet.`, `No books yet.`), while a filter that matched nothing says so under a crossed-out magnifier (`No matching sections.`, `No matching songs.`, …) with `Try a different search.` beneath it. Both columns are covered, each naming its own list; the block is announced as a status, does not take the pointer or the wheel, is painted before the first keystroke on a page that arrives empty, is hidden in the collapsed panel and beside the Bible's chapter tiles, and is written the same way by the saved renderer — so an offline Kidung or Tata Ibadah page no longer borrows the Bible's copy.
- An empty service no longer leaves its invitation in the top third of a blank page: the block — heading, hint and tiles — has its centre a quarter of the way down the reading area the header leaves, not at its middle, and it clears the header at every width (measured 132.8px clear at 1440×900, 12px at the tightest). The header's and the body's own margins come off in this state only, so a service that holds items is untouched. The saved copy of the page and the rebuild that follows deleting the last entry paint the same row.
- A song page's header now names its songbook the way the rest of the app does — `PKJ 4` instead of `Pelengkap Kidung Jemaat 4` — and the browser tab follows it, so the header and the sidebar row beside it agree. The saved copy writes the same header for the same route. An ordinary songbook's page keeps its full name, and a hymn songbook with no short name still falls back to it.
- A hymn-book song opened from the reading sidebar no longer flashes the song sort control beside "Filter songs…": the saved copy now follows the server's rule and offers the control only for a songbook that is not a hymn book, so the song filter keeps its width while the page settles. An ordinary songbook's song page still offers it.
- A Tata Ibadah page's date header now reads as the same element as every other reading page's header — the shared size, weight, tracking, and colour a songbook header uses — instead of the 11px left behind when the media controls joined that row. When the stage is too narrow for both, the Project action wraps beneath the date rather than the date shrinking.
- Opening or moving between chapters of a Bible book whose TB and SIM book translations share a name (Rut, Ezra, Nehemia, …) through the reading sidebar keeps the verse text on the stage; the two edition blocks no longer collapse into one hidden block, so a reload is no longer needed.
- A media size now reads in the unit that still shows its number — `512 B`, `2 KB`, `12.3 KB`, `1 MB` — on the New media card, in a Media Library row and in the Media Library Total, drawn by one function; a file under 50 KB used to read `0.0 MB` on the card, one under 500 bytes read `0 KB` in the library, and the library rounded a 12,345-byte file to `12 KB`.
- The projector's empty-service notice no longer sits under a Go To passage or a song: it leaves the stage while a detour is shown — so the words take the full stage, 984px instead of 945.6 — returns when the detour closes, and hides itself when a re-read brings the service its first entries.

## [1.20.1] - 2026-10-21

### Fixed

- Saved Bible, Kidung, and Tata Ibadah pages now show the same route-specific sidebar labels, songbook references, song headings, and empty-service action icons as a direct load, including while offline.
- Saved song sort keys now trim the same leading number and spacing as the server's song list.

## [1.20.0] - 2026-10-20

### Added

- The operator dock at `/obs/dock`: pick a Tata Ibadah (grouped by month), browse its entries, and run it. Entry and screen rows project that screen, the keyboard steps screens, baits, or entries by unit, and the appearance control cycles dark, system, and light with the public site's own glyphs.
- One browser-local display state (`gkps-display`, channel `gkps-service-display`) shared by the dock, the projector, and the caption overlay. Opening any surface catches up to what is on air, tabs agree, and closing every surface keeps the display until it is released.
- The projector at `/projector` follows the dock and adopts `?service=<id>` in place — no navigation, no second window per service. Its screen lines balance their wrapped rows.
- The caption overlay at `/obs/source/overlay`: a control-free OBS browser source that captions the state's current screen in the bundled Source Sans 3 at the measured broadcast proportions. Media screens stay blank there in this slice.
- Bundled display typefaces: CMG Sans Bold and Source Sans 3 (with their licences) under `static/assets/fonts/`, so the surfaces no longer depend on machine installs.

### Changed

- The project button opens `/projector?service=<id>`; on a projecting service it becomes Stop project, which releases the display outright.
- Hide and release are distinct: hiding keeps the service and screen for a resume in place, and nothing ends the display but release.

### Removed

- The projector's heartbeat ("beat") and the shell's reaper, along with the "one Tata Ibadah per browser" step-aside.
- The per-service projector routes `/obs/service/<id>/`, `/lookup/`, and `/detour/` (no redirects; nothing was published to production on them).

## [1.19.2] - 2026-10-20

### Fixed

- Projector Go To checks the online Bible and song library when opened, so changed records appear in suggestions without a page reload while saved suggestions remain available on failed checks.

## [1.19.1] - 2026-10-20

### Fixed

- Online reading navigation now settles on current server rows and search results while retaining the saved fallback when the network fails. Saved Tata Ibadah services follow the server's same-day creation order.

## [1.19.0] - 2026-10-20

### Added

- PowerPoint PPT and PPTX entries can be previewed and projected one static slide at a time. The local companion verifies the original file, converts it with LibreOffice Impress into a private disposable PDF, and keeps the original file as the only Media Library identity. Missing or unreadable slides show a quiet unavailable state.

## [1.18.0] - 2026-10-19

### Added

- PDF entries can be previewed and projected one page at a time from verified local Media Library bytes. The dialog follows each page's size, projector navigation crosses PDF page boundaries within the service, and missing or unreadable files show a quiet unavailable state.

## [1.17.0] - 2026-10-19

### Added

- Audio entries play from verified local Media Library bytes in Tata Ibadah Preview and on the projector. The projector starts paused, supports Space to play or pause, and stops audio on navigation or display-off; unavailable files show a quiet missing state.
- Video entries can be previewed and projected from verified local Media Library bytes. Playback starts manually, requests fullscreen on the projector, returns to the normal view on pause, and stops on navigation; unavailable files show a Video-specific state.

## [1.16.0] - 2026-10-18

### Added

- Image entries can be previewed from Tata Ibadah and displayed directly on the projector from verified local Media Library bytes. Images fit without cropping; missing files have an operator message and a quiet projector icon.

## [1.15.1] - 2026-10-18

### Fixed

- Direct visits to Media Library now set the CSRF cookie required to share files online.

## [1.15.0] - 2026-10-18

### Added

- Media Library files can be temporarily shared through a private Cloudflare R2 bucket for seven days. The local companion owns direct uploads, verified downloads, transfer progress, and history across browser closure.
- Missing online media for today and future Tata Ibadah services downloads automatically with bounded retries; past services provide a manual download action.
- Media Library and Tata Ibadah show online and local availability, and files required by today or future services cannot be removed from the local library.
- Daily cleanup, an R2 configuration/smoke command, and setup guidance for the eight-day bucket lifecycle backstop.

## [1.14.6] - 2026-10-17

### Changed

- The Media Library connection row pairs Connected with a green check-circle and Unavailable with a neutral theme-muted minus icon.

## [1.14.5] - 2026-10-17

### Changed

- Tata Ibadah media entries have more vertical breathing room, with compact insets on narrow screens and long filenames wrapping within the row.

## [1.14.4] - 2026-10-17

### Fixed

- The Media Library sort control keeps its order icon when the selection changes, and the main sidebar uses a folder icon for mixed media. Tata Ibadah media titles align beside their file icons, while the upload hint separates supported formats from the emphasized 200 MB limit and groups PPT/PPTX.

## [1.14.3] - 2026-10-17

### Fixed

- Tata Ibadah media entries and add-media actions remain visible when a saved service opens
  through in-place navigation.

## [1.14.2] - 2026-10-17

### Fixed

- The New media source tabs use a sliding selection surface with reduced-motion support, and the
  Media Library sidebar highlight now follows main-menu selection and in-place page history.

## [1.14.1] - 2026-10-17

### Changed

- The Tata Ibadah New media modal keeps a consistent tall layout across its source tabs, presents a spacious empty Media Library state, and gives the inactive tab the same hover feedback as the app's other switches. The supported-files label now matches the size of its descriptive text.

## [1.14.0] - 2026-10-17

### Added

- A Docker Compose Media Library companion stores verified image, audio, video, PDF, and PowerPoint files in a named volume, shared by Chrome and the OBS dock on that computer.
- Tata Ibadah media entries keep immutable fingerprint references with optional titles. The service page shows a missing-file state, while media Preview and projector content remain blank in this first slice.
- The Media Library page lists local files and their service uses, offers type and unused filters, date and size sorting, local removal, and per-computer unused-file retention.

## [1.13.6] - 2026-10-17

### Changed

- The search page reads a query grammar: symbols separate words, `"quoted phrases"` match as one
  phrase, and `-word` excludes. Results rank by how many tokens they match, then by how many
  appear in the query's order, then by title; partial matches still list below full ones. The
  status line and page title show the purged query, a lone exclusion explains why it lists
  nothing, and the saved copy follows the same grammar. This replaces the score ladder spec 104
  introduced on the page; the field set and the projector Go To are unchanged.

## [1.13.5] - 2026-10-17

### Added

- Service entries are searchable: an entry-only Tata Ibadah is found by its own name, and each
  text entry by its title or body.

### Changed

- The public search page matches only the six listed fields — verse text and title, song title
  and lyrics, service name, row title, and text-entry body. Book and songbook names, Bible and
  songbook references, bare song numbers, dates, and row section labels no longer list anything;
  the saved copy follows the same field set. The page has its own matcher, so the projector Go To
  is untouched.

### Removed

- The home search hint line (`Try Yoh 3:16 or HAL 411`).

## [1.13.4] - 2026-10-17

### Fixed

- A dated Tata Ibadah opened from the sidebar keeps the date above its title; the saved-copy
  header previously read Tata Ibadah until a full page refresh.

## [1.13.3] - 2026-10-16

### Fixed

- The TB/SIM label on a passage opened through the projector's Go To brightens for about one
  second after the flip, matching a service passage cue.

## [1.13.2] - 2026-10-16

### Changed

- Bible book labels follow the active TB/SIM edition, including SIM abbreviations, Simalungun
  testament headings, and the visible translation's chapter title. Both editions' book codes work
  in sidebar, projector, and passage-picker searches; the three main rail popups use Bibel,
  Doding, and Agenda in SIM.

### Fixed

- Existing SIM translation rows receive abbreviations in place, and fresh Bible seeding stores the
  same 66 codes without replacing full names or verse links.

## [1.13.1] - 2026-10-16

### Fixed

- The Bible Version choice stays selected in the Bible sidebar and returns on a compatible Bible
  chapter after switching from Kidung or Tata Ibadah in the same tab. It still resets on refresh
  and remains isolated per tab.

## [1.13.0] - 2026-10-16

### Added

- Edit requests for songbooks, songs, Tata Ibadah, service entries, reorder, and custom screen
  breaks now share per-action progress and result toasts, with modal and duplicate-action guards
  while writes are pending.

### Fixed

- Service-entry deletion stays locked until its updated reading view is applied; a failed readback
  now reconciles the accepted deletion locally. In-page navigation patches changed reading and
  sidebar components while keeping unchanged nodes mounted.
- Sidebar and service-entry Add/Edit forms open a cancellable loading dialog immediately, ignore
  repeated opens, and discard late responses after dismissal.

## [1.12.0] - 2026-10-15

### Added

- The public reading app and service projector can open from saved browser shells and an offline library of Bible, songs, and Tata Ibadah data.
- The offline library syncs changed records in the background, exposes its status, and supports local Go To search in the projector.
- Reading navigation uses the saved shell and retains independent search history state per tab.

### Changed

- Bare-number projector Go To now cycles through every matching song number across hymn books, ordered by exact, prefix, then substring match.

## [1.11.0] - 2026-10-14

### Added

- The mirrored Tata Ibadah projector now has a quiet corner cue, entry list, shortcut sheet, keyboard and mouse navigation, and temporary passage or song detours.

### Changed

- Projected headers stay at the top while text fits the remaining stage; the HUD and pointer fade after inactivity and return on activity unless the HUD was deliberately hidden.

## [1.10.11] - 2026-10-14

### Fixed

- Selecting another Bible book from the mini sidebar keeps the book panel mini while opening that book's chapter list. The selected book can still toggle its chapters, and the expand control still opens the panel.

## [1.10.10] - 2026-10-13

### Fixed

- The Preview header's verse-tabs container is no longer named `preview__tabs-host`, whose name contains the `preview__tab` substring the "a single-verse song shows no tabs" test probes for. Rendering is unchanged; the served markup now says what it means.

## [1.10.9] - 2026-10-13

### Fixed

- Opening a Tata Ibadah service from the first-level panel brings its contents pane with it again. The sidebar state preserved on a stage-only swap is the first-level panel's (`data-nav`), not the contents pane's (`data-ch`) — a regression from 1.10.1.

## [1.10.8] - 2026-10-13

### Fixed

- The scrollbars no longer carry the platform's up/down buttons, and they are slimmer and softer: 5px instead of 6px, with a lighter thumb (and a still-clearly-stronger hover) in both themes. The root cause was the standard properties and the custom pseudo-elements both being set — in Blink the standard ones win, which reinstates the platform's 10px bar with its stepper buttons and ignores every `::-webkit-scrollbar` rule; they are now gated behind `@supports not selector(::-webkit-scrollbar)`.

## [1.10.7] - 2026-10-13

### Changed

- Modals (the entry form and the entry Preview) now separate from the page properly: a deeper scrim behind them, a lift of their own, and a hairline edge, so a dialog reads as a sheet above the page instead of a barely-different panel in it. The confirm layer inside the Preview follows the same scrim.

## [1.10.6] - 2026-10-13

### Added

- The entry Preview dialog names what it is showing: a Text entry's title, a passage's reference, or a song's heading, in a header that stays put while the body scrolls. A song's verse tabs move up beside the heading. An entry with no name still opens the headerless dialog it had before.

## [1.10.5] - 2026-10-13

### Changed

- The search-first home's helper line now reads "Try Yoh 3:16 or HAL 411"; both examples resolve against the corpus.

## [1.10.4] - 2026-10-13

### Changed

- The Bible translation switch (TB/SIM), in the reading header and in the passage picker, now fills the hovered option the way the Text screen-mode switch does, instead of only darkening its label.

## [1.10.3] - 2026-10-13

### Fixed

- The Tata Ibadah sidebar lists only the services of the mode it is showing: a dated order no longer appears under the templates (and the other way round) as a "Currently open" card. The open service is highlighted when it is in the list on screen.

## [1.10.2] - 2026-10-13

### Fixed

- The row being dragged in a Tata Ibadah's contents list now counts up with the order it is taking, instead of showing the number it had when it was picked up.

## [1.10.1] - 2026-10-13

### Fixed

- Opening a page from a second-level sidebar — and saving a service entry — keeps a collapsed or mini first sidebar as it was, instead of springing it open again.

## [1.10.0] - 2026-10-13

### Added

- Tata Ibadah uses one Text entry with Multi-line or Single-screen projection selected on Create and changed from Preview. Custom screen breaks stay editable in Preview, with confirmation before changing back to a default.

### Changed

- Existing Single-screen Text entries now use the unified Text kind while retaining their words, order, custom breaks, and projector screens.

## [1.9.4] - 2026-10-13

### Fixed

- Switching Tata Ibadah between dated orders and templates now keeps the open service and entry sidebar, with its exact service selected and visible in either list.

## [1.9.3] - 2026-10-13

### Fixed

- Switching reading menus now clears both sidebar filters and restores full lists while keeping the home search query.

## [1.9.2] - 2026-10-13

### Fixed

- Home search and both reading sidebar filters now use matching, centered clear controls with enough input space for typed text.

## [1.9.1] - 2026-10-13

### Fixed

- Tata Ibadah service-entry quicklinks can replay the stage flash after it finishes; activations during a flash no longer restart or queue another one.

## [1.9.0] - 2026-10-13

### Changed

- Mouse and pen reordering of Tata Ibadah service entries now starts from the entire sidebar row while preserving quicklink clicks, touch scrolling, and keyboard grip controls.

## [1.8.1] - 2026-10-13

### Fixed

- Song verse tabs in the Tata Ibadah Preview modal now keep equal 30 × 30px circular shapes for single- and double-digit numbers, with horizontal scrolling on narrow screens.

## [1.8.0] - 2026-10-13

### Added

- The first reading sidebar now collapses after 60 seconds without interaction when it matches the open reading page; Bible uses its mini sidebar state.

## [1.7.0] - 2026-10-13

### Added

- Tata Ibadah Text entry previews let editors place and remove projector screen breaks, with automatic two-line grouping until customized.
- Single-screen Text entry previews now use the same break controls, starting with one fitted screen and allowing custom screens across paragraph spacing.

## [1.6.8] - 2026-10-13

### Fixed

- Clicking text in a long Tata Ibadah Preview now lets arrow keys scroll its body without moving the page behind the dialog.

## [1.6.7] - 2026-10-13

### Changed

- Tata Ibadah service entries and section breaks use the approved quiet fill, inset outline, and 8px/8px/8px/12px padding in light and dark themes.

## [1.6.6] - 2026-10-12

### Changed

- Scrollbars in the public reading UI now use a slim, rounded, theme-aware style across pages, sidebars, dialogs, dropdowns, and text fields.

## [1.6.5] - 2026-10-12

### Fixed

- The Tata Ibadah date label now aligns vertically with the Project button without changing other reading headers.

## [1.6.4] - 2026-10-12

### Fixed

- Every song entry on the Tata Ibadah stage states the verses it keeps under its heading (`Bait 1-3`), not only when some verses are left out. The stage line now always matches the sidebar's second line, and a deleted song or verse still shows only its warning.

## [1.6.3] - 2026-10-12

### Fixed

- A Tata Ibadah entry keeps its highlight and its Preview, Edit, and Delete controls while a modal opened from it is showing, so it stays clear which entry the modal is about. The highlight clears only after the modal closes.

## [1.6.2] - 2026-10-12

### Changed

- The public reading rail uses one theme button again. It cycles System, Dark, and Light, with the icon and tooltip showing the selected mode.

## [1.6.1] - 2026-10-12

### Changed

- Entry numbers in the Tata Ibadah contents list sit at the vertical middle of their row, so multi-line entries (a quoted text, or a song with its verse line) read with an even numbering column. Text position, row size, and the songbook song list are unchanged.

## [1.6.0] - 2026-10-12

### Added

- The public reading theme control now offers Light, Dark, and System. System is the default for readers without a saved preference and follows changes to the device theme while the page is open.

## [1.5.1] - 2026-10-12

### Fixed

- Service entries clear their highlight and floating controls after pointer-opened Preview, Edit, or Delete modals close with the pointer elsewhere. Real hover, visible keyboard focus, and touch controls remain available.

### Changed

- Tata Ibadah song rows now distinguish the hymn reference, song title, and selected verses with separate typography. Long titles wrap above the verse line, and dark mode keeps the smaller verse label at readable contrast.

## [1.5.0] - 2026-10-12

### Added

- Liturgy lines in a Tata Ibadah are colored by who speaks them, on the projector, on the reading page in both themes, and in the entry preview. The screen faces the congregation, so their own lines keep the ordinary off-white. A leader line (`L`, `P`, Liturgis, Paragenda, Pendeta, Pdt, Pelayan, Pemimpin, Parambilan) is a quieter warm cue (`#9C8463` on the screen, `#866B50` on the light page). A joined line (`P+K`, `L+J`, `P/J`, `PJ`, and the same joins) is a readable teal (`#8EC2CC`, light `#2B5A64`) that marks it as theirs to say. A line with no speaker keeps the previous voice within the same entry, even onto the next screen. Songs and scripture are unchanged.

### Changed

- The reading page now lifts colon speaker marks (`Paragenda:`, `Jemaat:`, `P+J:`) as well as `L.`/`P.`/`J.`, and shows each mark the way it was written.

## [1.4.0] - 2026-10-12

### Added

- The service projector rests on a blank screen after every content entry, and after every verse of a song. That blank is not a section break, so it is not a row in the order.

## [1.3.23] - 2026-10-11

### Fixed

- The single-screen text editor's Save button now follows its Text field: the client guard attached to the text form alone, so a filled single-screen field kept the button disabled until the next page load. Both text kinds share the guard now, and an empty or whitespace-only field still disables it.
- A section break no longer offers an Edit control, on the stage or in the sidebar — a break has nothing to fill in. Its Delete stays, and every other kind keeps its Edit.

### Changed

- "+ Break" adds the break at once, at its add row's position (or the end of the service from the empty-state button), instead of opening a form with no fields.
- Song entries in the Tata Ibadah sidebar now state the verses they keep on a second line (`Bait 1-3, 5, 6, 8-10`). The stage's `Bait` line uses the same run-collapsing format: three or more consecutive numbers become a range, pairs and singles stay comma-separated.

## [1.3.22] - 2026-10-11

### Changed

- Each Tata Ibadah entry is now a box that contains its floating Preview / Edit / Delete controls — at least 52px tall, its words centred on the box's centreline — replacing the 44px top band. The start bar collapses at rest and reveals with the first block like every other add row, a revealed row keeps equal 8px above and below its buttons in every state, consecutive entries sit on a uniform 12px rhythm, and the section break takes the same box with its rule centred.

## [1.3.21] - 2026-10-11

### Fixed

- The Tata Ibadah stage's entry-title links wear the theme's link colour — forest green `#1C5C3C` in light, lifted royal blue `#7C9CF0` in dark — instead of the browser's default blue, which dropped to 1.98:1 contrast on the dark canvas. The underline stays, and no other link changes.

## [1.3.20] - 2026-10-10

### Changed

- A Tata Ibadah song entry from a hymn book now reads by its short reference and title on the stage and in its preview modal (`HAL 3 — Sai puji Naibata`), like the section sidebar and the pickers; other songs keep their headings.
- A song entry that keeps only some of its song's verses now states them under its heading (`Bait 1, 3`); a full selection shows nothing.

## [1.3.19] - 2026-10-10

### Changed

- Each Tata Ibadah entry now owns the height of its Preview / Edit / Delete controls: a quiet 44px band at the top of the entry holds them, so the title or first line of text always starts below them instead of under them. The section break is unchanged.

## [1.3.18] - 2026-10-10

### Changed

- The Tata Ibadah pane's hidden add rows no longer reserve space: at rest entries sit as close together as with the editors off, and the `+ Passage / + Song / …` row expands in place when its entry is hovered or focused (touch devices see the rows outright). The section break keeps its rule with tighter margins (34px → 16px).

## [1.3.17] - 2026-10-10

### Fixed

- The New song picker searches hymn songbook short/full names and their substrings alongside song titles: `kj`, `kidu`, `maat`, and `kidung jemaat` list songs from matching hymn books within the existing 200-option cap; non-hymn book names remain title-only matches.
- The New song picker resolves a combined book-and-number-prefix reference, with an optional sub-number letter and trailing title: `kj 12` includes KJ/PKJ numbers 12 and 123 (plus sub-number variants), while `kj 12a` selects only that base number/sub-number.

## [1.3.16] - 2026-10-09

### Fixed

- The New song picker now searches songbook abbreviations, and selected hymn labels retain the short reference.

## [1.3.15] - 2026-10-09

### Fixed

- The passage editor now centers TB/SIM above the Book picker and keeps Chapter and verse pickers inside the modal at narrow widths.

## [1.3.14] - 2026-10-09

### Fixed

- Passage book picker search now hides non-matching books while matching both TB and SIM names.

## [1.3.13] - 2026-10-09

### Changed

- Untitled service-entry Text and Single-Screen Text sidebar labels now show up to the first two literal body lines, preserving blank lines, titles and the 60-character cap; the reorder grip stays centered on two-line rows.

## [1.3.12] - 2026-10-09

### Changed

- Replace the passage add/edit modal's chapter and verse selects with custom pickers, preserving dynamic options, submitted values and the disabled to-verse tip.

## [1.3.11] - 2026-10-09

### Added

- Add an in-place TB/SIM toggle to the passage-book picker; switching updates the selected translation without reloading chapter or verse controls.

## [1.3.10] - 2026-10-09

### Changed

- The add-song picker lists hymn books first by book id and in song-number order, then other songbooks by name and title order; hymn options show the short reference and title, unnumbered hymns follow by title, and the closed selection remains title-only.

## [1.3.9] - 2026-10-08

### Changed

- Passage book options now list each book once with the TB name primary and SIM name dimmed on the right; selecting stores the primary translation, filtering matches either name, and editing a saved passage preserves its current translation until another book is chosen.

## [1.3.8] - 2026-10-08

### Fixed

- The entry modal's book and song menus are capped to the viewport rather than the dialog: they may overlap the dialog's edge, never leave the window, flip up when there is no room below, and stay anchored while the dialog scrolls.

## [1.3.7] - 2026-10-08

### Changed

- In the Tata Ibadah sidebar a hymn song reads as its short reference and title (e.g. `KJ 435 Marolopolop Tondingki`); other songbooks keep their label.

## [1.3.6] - 2026-10-08

### Changed

- A section-break entry no longer has a label: the editor offers no label field and the divider shows none. A text entry keeps its title and a legacy end-of-section row keeps its note.

## [1.3.5] - 2026-10-08

### Changed

- Hovering (or focusing) an entry reveals the add row above it and the add row below it, so either side can be inserted into.

## [1.3.4] - 2026-10-08

### Fixed

- Hovering an item's add row no longer counts as hovering the item above: the row starts below the item, so the item is not highlighted and its controls stay hidden.

## [1.3.3] - 2026-10-08

### Changed

- A section break draws one clear full-width divider, the same for a legacy end-of-section row and a section_break entry, with its note beneath it.

## [1.3.2] - 2026-10-08

### Changed

- Hovering a service entry highlights the whole item with the shared hover tint, without moving the text.

## [1.3.1] - 2026-10-08

### Changed

- An entry's controls (preview, Edit, Delete) float at its top-right over the text on a brief backing, shown while the item is hovered or holds keyboard focus.

## [1.3.0] - 2026-10-08

### Added

- A read-only preview for a service entry: a headerless modal with the full text or passage, or a song's selected verses in numbered tabs, dismissed by Esc or a click on the overlay.

## [1.2.2] - 2026-10-08

### Changed

- A text entry's pane shows only its first three lines, hard-truncated with an ellipsis; the hidden remainder is marked so the preview can be offered.

## [1.2.1] - 2026-10-08

### Fixed

- The "add at the beginning" start bar gets its own markup, so it no longer collides with the per-item add controls.

## [1.2.0] - 2026-10-08

### Added

- Add a service entry at the beginning of a Tata Ibadah: a start bar above the first row inserts at order 1, shifting entries and legacy rows together.

## [1.1.0] - 2026-10-08

### Added

- A **Single-Screen Text** service entry kind: the whole body on one projector screen, the font shrinking to fit and only ellipsizing when it cannot shrink further.

## [1.0.2] - 2026-10-08

### Removed

- The projection pane no longer shows the **Update the current state** control; saved changes still reach the display on their own.

## [1.0.1] - 2026-10-08

### Removed

- The projection controls no longer print a status line beneath them; Update and the automatic stop-when-the-window-closes keep working without narrating.

## [1.0.0] - 2026-10-08

### Added

- Tata Ibadah forms use an accessible calendar popover with a default upcoming Sunday, keyboard selection, and a clear action.

### Changed

- **Breaking:** Songbooks no longer have a language field in their model, forms, or API responses. Same-name books are merged, their song references preserved, and names are globally unique.
- Tata Ibadah forms no longer expose first-section or active controls; new services start active and empty, while edits preserve activation.
- Dated Tata Ibadah headers show full Indonesian month names.
- Project and Stop projecting buttons use primary and danger treatments respectively.
- Resetting the reading home clears remembered search while ordinary sidebar browsing preserves it.
- The date picker shows a full, theme-aware Sunday emphasis and square date cells with rounded corners.
- The projection lock is removed: a Tata Ibadah's entries can be added, edited, deleted and reordered while it is being projected, from any tab of the projecting browser.
- A reorder is written as soon as it is dropped, or a keyboard move settles; the Save/Discard strip and the unsaved-order leave prompt are gone.
- The projector follows every saved change: an add, edit, delete or reorder makes the open display re-read by itself, without pressing Update the current state.

### Fixed

- Pointer-closing reading editors no longer leaves stale edit controls visible; automatic modal focus restoration no longer leaves row outlines or idle actions visible, while deliberate keyboard focus indicators remain visible.
- The Tata Ibadah date picker stays anchored above scrollable modal content and within the viewport.

## [0.11.4] - 2026-10-06

### Changed

- Songbook forms hide short name and hymn-book fields; edits preserve existing values, and new songbooks use model defaults.

## [0.11.3] - 2026-10-06

### Fixed

- Public hymn-book song lists now sort numerically by song number and case-insensitively
  by sub-number, with unnumbered legacy songs listed last.

## [0.11.2] - 2026-10-06

### Changed

- Light-theme selected reading-sidebar tint is now pale mint `#B9D7C9` for stronger near-black
  text contrast; dark-theme selection remains unchanged.

## [0.11.1] - 2026-10-06

### Changed

- Softer theme-aware selected-row tint for Bible books and chapters, songbooks, songs,
  and Tata Ibadah services; selected text remains readable in both themes.

## [0.11.0] - 2026-10-06

### Added

- The Tata Ibadah reading pane can edit or delete existing `TataIbadahItem` text and
  end-of-section rows in the shared editor dialog; the old OBS dock sees the same edits.

### Changed

- Old rows and new service entries share a contiguous running order. Existing services
  retain their visible order during migration; adding after either kind and deleting a row
  shift both kinds together. The pane, contents list, and service projector follow it.
- Existing entry reorder keeps old rows in their positions and repairs the shared order
  after a legacy API reorder. Old OBS pages, API routes, and response shapes stay in place.

## [0.10.0] - 2026-10-06

### Added

- Service entries let one Tata Ibadah hold text, scripture, song, and section-break items in
  one ordered list, with add/edit/delete controls in its reading pane.
- A separate service projector at `/obs/service/<id>/` displays the running order and keeps
  its browser-local display state separate from the existing OBS docks and sources.
- The Bible TB/SIM selector now has a persistent selected state and a transform-only moving
  highlight, synchronized on initial load and in-place reading navigation.

### Changed

- Service-entry reorder remains a draft until Save or Discard, and warns before a navigation
  can discard unsaved changes. The existing `TataIbadahItem` rows and API remain compatible.
- Songs, songbooks, and verses are soft-deleted: ordinary browse/search/API paths hide deleted
  targets, saved service entries retain their references and show a warning, and admin deletion
  records the actor and time without removing rows.
- Existing bookmark and song API payloads do not expose soft-delete metadata; writes and reorder
  reject deleted targets.

## [0.9.0] - 2026-10-03

### Added

- Sidebar editors (spec 005): a full-width accent add button below the filter in the
  songbook, song and Tata Ibadah sidebars, and a hover/focus-revealed edit control on every
  row of those lists. Each opens a modal — a native `<dialog>` in the reading design — that
  creates or edits the record through a server-rendered form, refreshes the page's regions
  in place on save, and shows validation errors beside their fields without closing.
- Songbook fields: name, short name, language, hymn flag. Song fields: number, sub-number,
  title, key — with the number required for a hymn. Tata Ibadah fields: name, date, active,
  plus an optional first section on create, because a service used to appear in the public
  lists only once it had one. (Since spec 006 every active service is listed, empty ones
  included, so an empty service can be opened and filled; its page says it is empty.)
- `SIDEBAR_EDITORS_REQUIRE_LOGIN` (default off): set it true to hide every editor control
  from anonymous visitors and refuse their writes with 403, without touching the UI code.

### Changed

- Hymn songbooks and the songs inside them are read-only: they render no edit control at
  all, checked against the data rather than a list of names, and their write endpoints
  refuse the request even when it is hand-crafted. That now includes *adding* a song: a
  hymn book shows no add button, and a hand-crafted create is refused like any other
  hymn-book write (found in review, where the create path had been left open).
- The forms mirror the models' own rules, so a duplicate short name, a duplicate
  `(book, number, sub_number)` and a numberless hymn are refused server-side; CSRF is
  required on every write.
- Song lists sort *last modified* (newest first, the file's own order breaking a tie) or
  *alphabetically*, whose key ignores a title's own leading `435. `. Without that, the two
  orders would be identical: every song in the corpus imports with one `modified` timestamp,
  so all rows tie and the alphabetical order is what the list already shows. The song list's
  add button also moved out of the toolbar to a full-width row below the filter, so the sort
  control keeps the place it has in the accepted mockup.
- Hovering a row's edit control no longer drops the row's hover styling, and the control
  carries a pointer cursor like the rest of the row.
- Escape inside an editor's modal closes only the modal: the page's own Escape handling
  looked through it and closed the sidebar behind it too.
- The Tata Ibadah mode toggle works when it is reached by clicking through from the home. Its
  link was relative (`?mode=template`), which only resolves on `/tatib/`; swapped into the home
  it became `/home/?mode=template` -- the search home -- so the panel closed and Alkitab
  appeared. It is absolute now, and it is synced (or removed) with its section, so it keeps the
  slot the mockup gives it instead of leaving the collapse there.
- Closing a sidebar no longer reveals a row's edit control: the row link kept focus, and
  `:focus-within` counted as hover.
- A rail tile's label no longer appears when a sidebar closes. Closing the panel returns focus
  to its tile on purpose (that is the focus management, and it is right), but the label was
  raised by *any* focus; it now answers keyboard focus only, via `:focus-visible`. Any tooltip
  still up when a sidebar's state changes is cleared at the transition.
- The add buttons are inserted from the page that arrives when the shell swaps a section in
  place. They sit outside the swapped regions, and the search-first home has no such button
  to update, so they used to be missing for anyone who landed on the home and clicked through
  to a section -- the path the site is designed around. Regression-tested on that path.

### Security

- **Accepted risk (owner decision, 2026-10-03): anyone may write through these forms.** The
  corpus of a publicly reachable deployment is editable by anyone who can reach it. The
  login hook above is the documented mitigation and the first thing to switch on before the
  site is exposed beyond the team.

## [0.8.0] - 2026-10-03

### Added

- Search-first public site: an icon rail (Search, Alkitab, Kidung, Tata Ibadah, theme
  toggle) and a landing page whose search spans the whole corpus — Bible books,
  references, and verse text; songbooks, titles, and lyrics; Tata Ibadah titles and
  public contents — with grouped results, counts, excerpts, and exact reference
  resolution (`Matius 5:13`, `Kidung Jemaat 120` ≡ `KJ 120`).
- Public reading views for Bible chapters (verse numbers, TB/SIM translation toggle) and
  Tata Ibadah service orders (year+month groups, Templates view, section quicklinks).
- Song-list sort control on non-hymn songbooks — *recently updated* (default, by a new
  `Song.modified` stamp; migration 0012) ↔ *alphabetical* — applied in place.
- Dark mode by rail toggle, persisted and applied before first paint, with the palette
  AA-safe in light and dark.

### Changed

- Public pages rebuilt on the design language from spec 001: hand-written CSS with no
  framework, a narrow rail with nested sidebars (mini collapse for Bible, wide song list
  for Kidung), keyboard/touch ergonomics, and print that yields reading content only.
- The shell now navigates in place: rail destinations, sidebar picks, search submits,
  result opens and *Show more* swap the affected regions under one URL, so panel
  animations play and the address bar never changes. Switching sections keeps the reading
  stage and returning rebuilds that section's lists from it.
- Sidebar clicks no longer scroll their lists: a row clipped at an edge is nudged only
  enough to become fully visible, and only reveals (opening the sidebar on the page being
  read, or opening a search result) centre a row.
- Reveals do that consistently now: the panel tile and the list row are both centred for
  every section — Tata Ibadah services included, whose rows were never revealed before — and
  the travel is animated so the rows before the target are seen. A Tata Ibadah contents item
  is flashed rather than selected, since quicklinks never carry a current state.
- The rail search icon only ever restores a real result set: a stored URL that is not one (an
  older build could leave a reading page there) is discarded instead of being opened.
- The brand logo now takes the same route as the search icon — back to the last result set
  rather than starting a fresh search.
- Every search and filter field has a clear (×) control, shown while the field holds a value;
  clearing re-runs the filter (or keeps the result set) and returns focus to the field.
- The last result set survives browsing away through the sidebars, and returning to it
  resumes the scroll offset it was left at.
- Search behaviors: any non-empty query searches — the minimum length and its inline
  message are gone — an empty submit is inert and keeps the last result set; the rail
  search icon restores the last result set, the logo starts a fresh search.

## [0.7.0] - 2026-10-01

### Added

- Maintenance mode (`MAINTENANCE_MODE`): the site root `/` serves a short notice
  (HTTP 503) while the reading home stays reachable at `/home/`.
- `[devops]` Local Docker Compose stack (`web` + `db`) on low-conflict ports
  from the IANA dynamic range, overridable via `WEB_PORT` / `DB_PORT` in `.env`.
  Container-internal ports stay conventional (`8000` / `5432`).

### Changed

- The public home moved from `/` to `/home/` while maintenance is on; `/` serves
  the home again when `MAINTENANCE_MODE` is off.

## [0.6.0] - 2026-09-30

### Added

- Public song-reading site at `/`: browse songbooks, read a song's lyrics, search by title or
  book number.
- A design language defined from scratch (`static/styles/design/`), with a palette drawn from
  the GKPS logo; public pages no longer depend on Fomantic UI.

### Changed

- The content editor moved from `/songs/…` to `/manage/…`; legacy paths redirect (301).
