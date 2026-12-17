# Specs

Dated slice records. The process is declared in [`docs/PROCESS.md`](../docs/PROCESS.md);
the templates are in [`_templates/`](./_templates/).

## Index

| Spec | Title | Status |
| --- | --- | --- |
| [001](001-public-songs-reading/spec.md) | Public song reading + design foundation | Accepted |
| [002](002-local-docker-compose/spec.md) | Local Docker Compose stack | Accepted |
| [003](003-maintenance-page/spec.md) | Maintenance page at the site root | Accepted |
| [004](004-public-site-revamp/spec.md) | Public site revamp | Accepted |
| [005](005-sidebar-editors/spec.md) | Sidebar editors for Kidung and Tata Ibadah | Accepted |
| [006](006-service-entries/spec.md) | Service entries — one Tata Ibadah holds texts, scriptures and songs | Accepted |
| [007](007-service-order-editor/spec.md) | The old rows — editable, and one running order | Accepted |
| [008](008-sidebar-selection-tint/spec.md) | Softer selected-item tint in the reading sidebars | Accepted |
| [009](009-sidebar-tint-legibility/spec.md) | Higher-legibility selected sidebar tint | Accepted |
| [010](010-fast-pr-feedback-ci/spec.md) | Fast PR feedback and repository CI | Accepted |
| [011](011-hymn-song-order/spec.md) | Sort hymn book songs by number and sub-number | Accepted |
| [012](012-hide-songbook-fields/spec.md) | Hide short name and hymn-book fields in songbook forms | Accepted |
| [013](013-songbook-language-removal/spec.md) | Remove songbook language and merge duplicate songbooks | Accepted |
| [014](014-editor-focus-cleanup/spec.md) | Clear stale row-edit visibility after modal close | Accepted |
| [015](015-tatib-form-fields/spec.md) | Remove first-section and active controls from Tata Ibadah forms | Accepted |
| [016](016-tatib-custom-datepicker/spec.md) | Use a custom date picker for Tata Ibadah forms | Accepted |
| [017](017-tatib-full-month-header/spec.md) | Show a full month name in the Tata Ibadah date header | Accepted |
| [018](018-project-button-styles/spec.md) | Style Project and Stop projecting as primary and danger actions | Accepted |
| [019](019-search-reset-state/spec.md) | Clear remembered search when the home is reset | Accepted |
| [020](020-tatib-date-popover-default/spec.md) | Use a date popover with a Sunday default | Accepted |
| [021](021-hide-projection-lock-note/spec.md) | Hide the projection-lock explanation | Superseded by 026 |
| [022](022-datepicker-over-modal/spec.md) | Let the Tata Ibadah date picker overlap the editor modal | Accepted |
| [023](023-emphasize-sundays/spec.md) | Make Sundays more prominent in the Tata Ibadah date picker | Accepted |
| [024](024-square-date-cells/spec.md) | Make Tata Ibadah calendar date cells square | Accepted |
| [025](025-quiet-modal-focus/spec.md) | Avoid automatic row outlines after modal close | Accepted |
| [026](026-live-projection-editing/spec.md) | Keep editing while projecting, and keep the display in step | Accepted |
| [027](027-remove-projection-note/spec.md) | Remove the projection status note | Accepted |
| [028](028-remove-update-button/spec.md) | Remove the "Update the current state" button | Accepted |
| [029](029-single-screen-text/spec.md) | Single-screen text entry | Accepted |
| [030](030-add-entry-at-start/spec.md) | Add a service entry at the beginning | Accepted |
| [031](031-clamp-pane-text/spec.md) | Clamp a text entry in the Tata Ibadah pane | Accepted |
| [032](032-entry-preview-modal/spec.md) | Entry preview modal | Accepted |
| [033](033-float-entry-controls/spec.md) | Float the entry controls over each item, top-right | Accepted |
| [034](034-item-hover-highlight/spec.md) | Highlight a whole service entry item on hover | Accepted |
| [035](035-section-break-separation/spec.md) | Give the section break a clear separation | Accepted |
| [036](036-add-bar-outside-item-hover/spec.md) | Keep the add bar out of the item hover | Accepted |
| [037](037-add-rows-before-after/spec.md) | Reveal the add rows before and after a hovered item | Accepted |
| [038](038-drop-section-break-label/spec.md) | Remove the label from section-break entries | Accepted |
| [039](039-hymn-song-sidebar-title/spec.md) | Show the short full title for a hymn song in the service sidebar | Accepted |
| [040](040-picker-menus-past-modal/spec.md) | Let the entry modal picker menus extend past the modal | Accepted |
| [041](041-picker-book-names/spec.md) | Show TB/SIM book names in the passage modal's book picker | Accepted |
| [042](042-song-picker-sort-and-label/spec.md) | Sort and label the add-song picker like the hymn books | Accepted |
| [043](043-book-picker-filter/spec.md) | Fix the passage modal book picker's search filter | Superseded by 041 |
| [044](044-passage-translation-toggle/spec.md) | Add a TB/SIM toggle to the passage modal book picker | Accepted |
| [045](045-custom-chapter-verse-dropdowns/spec.md) | Make the passage modal's chapter/verse dropdowns custom | Accepted |
| [046](046-sidebar-text-two-lines/spec.md) | Show the first two text lines for untitled service entries | Accepted |
| [047](047-stabilise-flaky-e2e/spec.md) | Stabilise the flaky E2E tests | Accepted |
| [048](048-book-picker-filter/spec.md) | Make the passage book search hide non-matching books | Accepted |
| [049](049-passage-modal-layout/spec.md) | Center the TB/SIM switch and contain passage number pickers | Accepted |
| [050](050-song-picker-short-name-search/spec.md) | Search and label songs by songbook short name | Accepted |
| [051](051-song-picker-reference-search/spec.md) | Search songs by songbook reference and title | Accepted |
| [052](052-collapse-hidden-add-rows/spec.md) | Collapse the hidden add rows and tighten the section break | Accepted |
| [053](053-entry-controls-height/spec.md) | Give each entry the height of its floating controls | Accepted |
| [057](057-service-entry-quick-actions/spec.md) | Service entry quick fixes: single-screen Save, instant break, no break Edit, sidebar verses | Accepted |
| [059](059-speaker-colors/spec.md) | Color liturgy speakers as a congregation cue | Accepted |

| [060](060-song-label-typography/spec.md) | Give the song reference, title, and selected verses distinct styles | Accepted |
| [061](061-entry-modal-highlight/spec.md) | Clear stale service entry highlight after modal dismissal | Accepted |
| [063](063-toc-number-centering/spec.md) | Center entry numbers vertically in the Tata Ibadah contents list | Accepted |
| [065](065-entry-modal-origin-highlight/spec.md) | Hold the service entry highlight while its modal is open | Accepted |
| [066](066-stage-song-verse-line/spec.md) | Always show a song entry's verses on the Tata Ibadah stage | Accepted |
| [100](100-sim-translation-abbreviations/spec.md) | Use the requested SIM book abbreviations | Accepted; Amendments A and B accepted and implemented |
| [101](101-goto-translation-flash/spec.md) | Brighten the translation label after flipping a Go To passage | Accepted |
| [122](122-saved-reading-parity/spec.md) | Saved reading page parity | Accepted |
| [123](123-tatib-date-header-parity/spec.md) | Match the Tata Ibadah date header to the songbook header | Accepted |
| [124](124-bible-edition-block-identity/spec.md) | Keep a chapter's verse text when the reading page updates in place | Accepted |
| [125](125-saved-song-sort-parity/spec.md) | A saved hymn song page never shows the song sort control | Accepted |
| [126](126-songbook-short-header/spec.md) | A song page cites its songbook by its short name | Accepted |
| [127](127-site-name-tab/spec.md) | The tab names the site, and the index's tab stops at the name | Accepted |
| [128](128-songbook-hymn-separator/spec.md) | Hymn songbooks above one separator, the rest A–Z | Accepted |
| [129](129-sidebar-empty-states/spec.md) | The sidebars say which nothing they show | Accepted |
| [130](130-empty-service-tiles/spec.md) | An empty Tata Ibadah quarter-centres its five add tiles | Accepted |
| [131](131-retire-break-entry/spec.md) | The Break kind retires, and the breaks already written stay | Accepted |
| [141](141-projector-window-reopen/spec.md) | A closed projector window can be reopened at the screen that is on air | Accepted |
| [142](142-entry-surface/spec.md) | A service entry draws no box until it is pointed at | Accepted |
| [143](143-add-bar/spec.md) | The add bar opens over the seam, and nothing moves | Accepted |
| [144](144-passage-song-icons/spec.md) | A passage and a song carry their own kind mark | Accepted |
| [145](145-media-size-precision/spec.md) | A media size reads in the unit that still shows its number | Accepted |
| [146](146-media-and-transfer-age-buckets/spec.md) | The Media Library and the transfer history group by age | Accepted |
| [147](147-transfer-icon-column/spec.md) | A long transfer name ellipsizes instead of moving the row | Accepted |
| [148](148-media-library-refresh-flicker/spec.md) | The Media Library list holds still while it refreshes | Accepted |
| [149](149-transfer-separator-seam/spec.md) | The Transfers list draws each boundary once | Accepted |
| [150](150-references-token-order/spec.md) | The first refresh authenticates its references write | Accepted |
| [151](151-rail-icons/spec.md) | The rail says what each section is, and its marks are the stage's own | Accepted |
| [152](152-transfer-scrollbar-edge/spec.md) | The Transfers scrollbar sits at the dialog's edges | Accepted |
| [153](153-preview-tabs-row/spec.md) | The preview's verse tabs get their own row | Accepted |
| [154](154-audio-times-inline/spec.md) | An audio preview reads its times as `current / total` | Accepted |
| [155](155-audio-presentation-lock/spec.md) | A playing recording owns the projector screen until it pauses | Accepted |
| [156](156-audio-play-indicator/spec.md) | The audio projector screen shows its play/pause control | Accepted |
| [157](157-projector-image-missing-glyph/spec.md) | The projector's image placeholder waits for the image to fail | Accepted |
| [158](158-projector-media-fit/spec.md) | A small image or PDF page fills the stage | Accepted |
| [161](161-projector-empty-notice/spec.md) | The projector's empty notice leaves the stage when Go To shows a passage or a song | Accepted |
| [159](159-preview-body-ring/spec.md) | A preview's play shortcut paints nothing on the dialog's edge | Accepted |
| [160](160-shortcuts-audio-video-groups/spec.md) | Audio and video name their play/pause key | Accepted |
| [163](163-media-dialog-file-picker-cancel/spec.md) | Dismissing the file picker leaves the New media dialog open | Accepted |
| [164](164-dock-fluid-width/spec.md) | The dock fills whatever panel it is given | Accepted |
| [162](162-song-verse-empty-state/spec.md) | A song with no verses is named, not mistaken for no song | Accepted |
| [165](165-media-entry-rest/spec.md) | A media entry ends on a rest like every other entry | Accepted |
| [166](166-slides-render-fidelity/spec.md) | A converted deck keeps the deck's own layout | Accepted |
| [167](167-tata-ibadah-templates/spec.md) | A Tata Ibadah is a service or a template | Accepted |
| [180](180-overlay-text-styles/spec.md) | The overlay reads by kind: a song keeps the caption, a passage a quotation card, a liturgy a script panel | Accepted |
| [181](181-consistent-reading-navigation/spec.md) | Consistent reading navigation across saved and server data | Accepted |
| [182](182-host-font-detection/spec.md) | The computer's own fonts reach the converter | Accepted |
| [193](193-reading-project-button/spec.md) | A reading page's Project control puts its song or chapter on air | Accepted |
| [203](203-dock-long-word-wrap/spec.md) | A long word wraps in the dock runner's service title and entry headers | Accepted |
| [208](208-dock-stuck-corner/spec.md) | The live entry header's corners follow its pin state | Accepted |
| [220](220-initial-search-focus/spec.md) | Only the empty search landing takes focus | Accepted |
| [223](223-songrow-focus-ring-clip/spec.md) | The song-row focus ring is clipped at the list top | Accepted |
| [225](225-open-created-songbook-song/spec.md) | A newly created songbook or song opens as its row would | Accepted |
| [224](224-empty-song-add-verse-row/spec.md) | An empty song paints one Add verse control | Accepted |
| [226](226-verse-modal-header-rule/spec.md) | The verse modal header paints one rule | Accepted |
| [231](231-add-verse-in-header/spec.md) | Add verse sits beside Project in the song header | Accepted |
| [251](251-cloudrun-csrf-origin/spec.md) | Cloud Run writes pass CSRF | Accepted |
| [287](287-operator-note-entry/spec.md) | Operator note entry | Accepted |
| [298](298-app-settings/spec.md) | Hidden authenticated app settings page | Accepted |
| [299](299-totp-qr-format-bits/spec.md) | ISO/IEC 18004 format-bit placement for the TOTP setup QR code | Accepted |
| [300](300-totp-qr-label/spec.md) | Clean single-label TOTP provisioning URI without account suffix | Accepted |

The complete index of all 290 slice folders, including the ones not listed above, is in [INDEX.md](INDEX.md).
