# projector

**capability**: `projector`
**last folded**: 2026-12-31
**slices**: `322-projector-entry-position-memory`, `318-projector-selection`, `288-next-screen-cue`, `287-operator-note-entry`, `315-projector-media-loading`, `270-softer-scrollbars`, `263-cue-search-button`, `hotfix-1.37.18`, `259-live-display-transitions`, `249-goto-fullscreen-fit`, `247-projector-fullscreen-fit`, `229-cue-verse-counter`, `228-goto-cue-back-reset`, `227-goto-cue-empty-service`, `219-projector-fit-cost`, `193-reading-project-button`, `187-keyboard-parity`, `185-dock-goto`, `160-shortcuts-audio-video-groups`, `165-media-entry-rest`, `158-projector-media-fit`, `155-audio-presentation-lock`, `156-audio-play-indicator`, `161-projector-empty-notice`, `157-projector-image-missing-glyph`, `136-remove-offline-library`, `156-audio-play-indicator`, `161-projector-empty-notice`, `157-projector-image-missing-glyph`, `136-remove-offline-library`

The service projector page: what it shows the congregation, and how its operator's Go To finds and
paints a passage or a song, and how a media screen is fitted to the stage. This file starts at spec 136 — the projector's earlier behaviour
(specs 006, 091, 119) is recorded in those slices and is folded as a slice touches it.

### R1 — The Go To searches a page-memory index and fetches the content it paints

The projector page SHALL fetch a Go To index when it loads and hold it in page memory: every Bible
book with its editions' chapter and verse counts, the songbooks and the song titles — and no verse
text, no lyric. A query SHALL be answered from that index without a request. Choosing a result SHALL
fetch the whole chapter in both editions, or the whole song, and paint it; a step that leaves the
loaded chapter SHALL fetch the chapter it enters. `Update` SHALL re-fetch the index, so a song added
while the page is open is findable after it.

While any of those fetches is in flight the panel SHALL hold its loading state: the chosen row shows
a loading indicator in place of its count, a second indicator shows left of the shortcuts button in
the corner cue, the search field is disabled, Escape and the dismiss overlay do nothing, and no
shortcut or click changes the screen. The state SHALL end when the content paints, or when the fetch
fails — a failure leaves the panel open with its rows and says the content could not be loaded.

#### Scenario: the page loads
- WHEN the projector opens
- THEN one index request is made, and typing in Go To makes none

#### Scenario: choosing a passage
- WHEN a passage result is chosen
- THEN the chapter is fetched, every input is refused until it paints, and the passage appears

#### Scenario: stepping inside a chapter
- WHEN an arrow steps a verse in the loaded chapter
- THEN the verse paints with no request

#### Scenario: leaving a chapter
- WHEN a step crosses to another chapter or book
- THEN the fetch runs under the same lock, and the corner indicator shows beside the shortcuts button

#### Scenario: a go to with no service
- WHEN the shared state carries a go to and no service — one the dock's picker started
- THEN the page paints the go to exactly as it paints one over a service, and `Back` from it paints
  nothing at all

The page SHALL paint a go to that names no service from the go to's own payload, and a `Back` that
ends it SHALL leave the page idle — no screen and no detour. (spec 187)

#### Scenario: a fetch fails
- WHEN a chapter or song request fails
- THEN the lock ends, the panel stays open, the field is usable and the row says the content could not be loaded

A Go To that names the detour already open — the same content at the same position, from any
surface — SHALL neither fetch nor repaint, so the open detour keeps its place; a genuinely different
pointer, the page's own verse and screen navigation, and a fresh boot SHALL fetch and paint as
always. A Go To already carried in the display state SHALL ride on top of a boot-time adoption: the
adoption paints the service first, and the stored Go To is applied once it settles, so a cold open
shows the detour over the service, never the bare service. (spec 193)

#### Scenario: an identical Go To is inert
- WHEN a Go To arrives naming the detour already open at its current position
- THEN nothing is fetched and nothing is repainted, and the detour keeps its place

#### Scenario: a stored Go To rides an adoption
- WHEN the page boots adopting a service while the display state carries a Go To
- THEN the adoption paints the service first and the Go To is applied once it settles

The Go To SHALL be written to the display state rather than kept in the page: choosing a result SHALL
write `goto`, a step SHALL write its position, and Back SHALL write `goto: null` — the service's own
screen and edition being untouched throughout, so Back restores them. The payload the page fetched
SHALL be held as a cache keyed by the state's go to, so a step inside it paints with no request and a
go to started on another surface fetches once. A projector opened or reloaded mid-go to SHALL paint
it. The panel, corner cue, loading lock and Back SHALL keep their present look and behaviour.
(spec 185)

### R2 — The projector page renders from its own response alone

The projector SHALL paint the screens the server sent with the page. It SHALL NOT read a saved
service, wait for a library update, or promise a saved copy in its empty state; a service with no
items SHALL show the empty state. The empty state SHALL be painted only while the stage holds
nothing: while a Go To detour is on the stage the empty notice SHALL NOT be painted and SHALL take no
room in the stage's layout, so the detour is laid out in the full stage; closing the detour SHALL
bring the notice back when the service still holds nothing. A re-read that ends with screens SHALL
hide the notice in that same render, and one that ends with none SHALL leave it visible.

The corner cue SHALL name the Go To and offer its controls even when the stage holds no screens —
no service open, or a service with no entries. It SHALL show the passage or song label, a passage's
translation flip, a song's bait buttons, the screen progress and a Back control naming the service.
An empty service SHALL NOT suppress these just because its entry list is empty; the check for a
detour SHALL run before any early return caused by that empty list. Closing the Go To over an empty
service SHALL restore the notice and leave no Go To controls in the cue: its label, translation flip,
bait buttons, progress and Back SHALL all be cleared, and Back SHALL be hidden, unpressed and
unnamed. This reset SHALL hold for every path that ends the Go To — the projector's cue, the dock's
Back and an idle re-read — because each reaches the same cue renderer.

#### Scenario: a service with items
- WHEN the projector opens for a service
- THEN its screens are the response's, and no other store is read

#### Scenario: a service with no items
- WHEN the projector opens for a service holding nothing
- THEN it shows its empty state, naming no saved copy

#### Scenario: a Go To passage or song over an empty service
- WHEN a Go To detour paints over a service with no items
- THEN the empty notice is not painted, takes no room, and the detour is fitted to the full stage
- AND the cue names the passage or song and offers its translation flip or bait keys and Back
- AND closing the detour brings the notice back

#### Scenario: a Go To with no service open
- WHEN a projector that holds no service paints a Go To detour
- THEN its cue names the passage or song and offers the same controls as over an empty service

#### Scenario: Back over an empty stage
- WHEN a Go To over a stage with no screens ends, from the projector's cue or the dock's Back
- THEN the cue names neither the passage nor the song and carries no flip, baits, progress or Back
- AND the empty notice returns while no service holds entries

While the stage holds no screens and no Go To is up, the idle stage SHALL NOT offer phantom
controls. The corner cue SHALL NOT display its centre-dot separator or its next button, leaving no
visible cue text and no lone right-arrow icon. The edge and centre mouse zones SHALL take no pointer
events, so clicks cannot step, hide or show, and their custom cursors SHALL not be drawn; the pointer
SHALL NOT auto-hide. A click on the screen SHALL still fullscreen the window, and the service-list
button, keys sheet and find band SHALL remain usable. While a Go To detour is up over the same stage,
its spec 227 cue and controls SHALL be unchanged.

#### Scenario: an idle empty projector
- WHEN the projector has no service open, or a service with no entries, and no Go To is up
- THEN the cue shows no separator, no next and no text
- AND the mouse zones take no pointer events and the pointer stays visible
- AND a click still fullscreens and the service list, keys and find still open

#### Scenario: an idle empty projector with a Go To up
- WHEN a Go To detour paints over the same stage
- THEN the idle rules do not apply to its cue, which names the passage or song with its controls

#### Scenario: a re-read that brings the first screens
- WHEN the page re-reads its service and the response carries screens
- THEN the empty notice is hidden in the same render
- AND a re-read that carries no screens leaves it visible

### R3 — The projector's image placeholder appears only when the image fails

An image screen SHALL paint its picture alone when the bytes arrive, and the unavailable glyph alone when
the load fails; while the fetch has not settled it SHALL paint neither, and the loading
ring (R20) SHALL show centred in the box until the fetch settles. The glyph SHALL be hidden by its
`hidden` attribute — carried in the markup, as the audio, video, PDF and slides placeholders carry it, and
toggled by the attribute rather than by the `hidden` property, which an SVG element does not have — so the
element leaves the flex row and the picture alone is what the box centres. A screen that stops being
active SHALL drop a failed state with it.

#### Scenario: the bytes arrive
- WHEN an image screen becomes the active one and its fetch resolves
- THEN the picture is painted, the glyph is not, and the picture is centred on the stage's middle

#### Scenario: the load fails
- WHEN the fetch rejects, answers a non-image response or errors in the player
- THEN the glyph alone is painted, 80×80, on the stage's middle

#### Scenario: the fetch has not settled
- WHEN an image screen is active and its bytes have not arrived
- THEN neither the picture nor the glyph is painted, and the loading ring is centred in the box

#### Scenario: leaving a screen that failed
- WHEN the operator moves to another screen and returns to the one that failed
- THEN the screen is drawn from its own empty state and its own fetch decides what is painted

### R4 — The audio screen carries its playback control

An audio entry's screen SHALL paint its play/pause control above the seek bar: a 48 × 48 circle whose
mark follows the audio — a play triangle while paused or ended, two bars while playing — at full opacity
whenever the screen's chrome is up. When the chrome settles into its idle state the control SHALL hide the
way the bar dims, leaving its 48px of height reserved so the bar does not move; any pointer move or key
press SHALL bring it back with the bar and the times. The seek bar and the times keep their own dimming
(`.52` and `.4`) and their boxes.

The control SHALL be reachable by the pointer: no pointer zone may cover it, and the page's windowed
fullscreen reservation SHALL NOT consume its click. Clicking it SHALL toggle playback exactly as `Space`
does, and its `aria-label` SHALL read `Play audio` while paused and `Pause audio` while playing.

#### Scenario: an audio screen at rest
- WHEN an audio entry is showing and nothing has played
- THEN a 48 × 48 play triangle sits 30px above the seek bar, and the times read `0:00 / <total>`

#### Scenario: playback starts and stops
- WHEN the audio plays
- THEN the mark becomes two bars
- WHEN it pauses or reaches its end
- THEN the triangle returns

#### Scenario: the chrome settles while playing
- WHEN the audio plays and the chrome has been idle for 3.5 s
- THEN the control is hidden and takes no pointer, the bar is `.52` and the times are `.4`, and the bar has not moved
- WHEN the pointer moves or a key is pressed
- THEN the control returns at full strength with the mark for the state the audio is in

#### Scenario: the control is pressed
- WHEN the control is clicked on a windowed projector
- THEN the audio toggles and the page does not enter fullscreen
- WHEN anything else on the projected page is clicked
- THEN it enters fullscreen as before

#### Scenario: the local copy is missing
- WHEN the companion has no copy of the file, or the bytes are not audio
- THEN the player stays hidden, the missing-file mark shows, and no control is painted

### R5 — A playing recording owns the projector screen until it pauses

While an audio entry's recording plays, the projector SHALL hold the screen it is on: no page step,
entry or bait jump, page boundary, mouse zone, corner-cue control or Go To SHALL move it, and the
recording SHALL keep playing through any of them. The playing recording SHALL take the viewport the way
a playing video does — the audio screen's own box, not the page — so the corner cue and the mouse zones
are off screen; that is the reading R4's "the page does not enter fullscreen" leaves room for. The pause
that gives the screen back SHALL keep the position playback had reached.

#### Scenario: a key arrives while the recording plays
- WHEN an arrow, page or home/end key arrives — plain, Shift or Ctrl — while a recording plays
- THEN the projector stays on the recording's screen and the recording keeps playing

#### Scenario: the pointer arrives while the recording plays
- WHEN a mouse zone or a corner-cue control is clicked, or the Go To is asked for
- THEN nothing moves, no panel opens, and the recording keeps playing

#### Scenario: the screen is given back
- WHEN the operator pauses — from the control, `Space`, or the browser leaving fullscreen — or the recording ends
- THEN the normal projector screen returns, paused, holding the position playback had reached

#### Scenario: the browser refuses fullscreen
- WHEN the fullscreen request is refused while the recording plays
- THEN the recording plays on the normal projector screen and the screen stays locked until it pauses

#### Scenario: the dock drives the projector
- WHEN the display channel hides, releases, names another screen, or names a go to
- THEN the recording stops and is released before the arriving screen or go to paints (spec 185)

### R6 — An image screen is fitted to the stage, above 1:1 as well as below

A screen whose media is an image SHALL paint it at the scale `min(stage width / image width, stage
height / image height)` — the smaller of the two ratios — whether that scale shrinks the image or
enlarges it, with the whole image visible and centred and its aspect kept. The scale SHALL be
recomputed when the window's size changes. (spec 158)

#### Scenario: an image smaller than the stage
- WHEN a 182×277 image shows on a 1856×1104 stage
- THEN it paints 725×1104, not 182×277

#### Scenario: an image larger than the stage
- WHEN a 600×300 image shows on a 1376×804 stage
- THEN it paints 1376×688 — the same rule below 1

#### Scenario: the window changes size
- WHEN the window narrows to a 960×672 stage
- THEN the same 12×6 image re-fits to 960×480 without a reload

### R7 — A PDF or PowerPoint page is fitted the same way

A screen whose media is a PDF page or a slide SHALL paint it at the same smaller ratio, at the
display's pixel ratio up to the painter's 6-megapixel cap. The reader's Preview dialog keeps its own
rule and never scales a page above 1:1. (spec 158)

#### Scenario: a Letter page on a wide stage
- WHEN a 612×792 pt page shows on a 1856×1104 stage
- THEN its canvas is 853×1104

#### Scenario: the dialog is left alone
- WHEN the same page is opened in the reading page's Preview dialog
- THEN it paints at its own size, never larger

### R8 — `T` switches between fit width and fit height

With a media screen showing, `T` SHALL switch to fit width — the media spans the stage's width and the
excess height is clipped equally above and below — and a second `T` to fit height, the excess width
clipped equally left and right. The default fit is one of the two (the smaller ratio), so the first
press always offers the other. A media screen's fit SHALL return to the default when another entry's
screen shows, and SHALL persist across the pages of one document. Every other screen kind SHALL be
unaffected: `T` still flips a passage's TB/SIM. (spec 158)

#### Scenario: the two states
- WHEN `T` is pressed on a fitted 182×277 image at a 1856×1104 stage
- THEN it paints 1856×2824, cut 860 above and below; a second press returns it to 725×1104

#### Scenario: a page turn keeps it, another entry does not
- WHEN a PDF is at fit width and the operator steps to page 2
- THEN page 2 is still fit width; stepping to the next entry shows that entry at its fit

#### Scenario: a passage still flips
- WHEN `T` is pressed on a passage screen
- THEN the translation flips TB/SIM, as before

### R9 — The shortcut sheet names the key, and its frame follows its content

The projector's shortcut sheet SHALL carry a group naming images and PDFs, whose one row gives `T` for
fit width and fit height. The sheet's frame SHALL follow its tallest column rather than a fixed
height — 686 px at 1080p, measured on the running page — and SHALL never clip a row: where the content
outgrows the window the sheet scrolls inside its frame, on the app's own scrollbar (flat 3 px, `--scroll-thumb`,
a transparent track, no platform steppers, the standard properties gated behind
`@supports not selector(::-webkit-scrollbar)`). (specs 187, 158; modified 2026-12-10 by `270-softer-scrollbars`)

#### Scenario: the sheet is opened
- WHEN `K` opens the sheet at 1920×1080
- THEN the Image and PDF group is inside the frame, the frame is its tallest column and nothing scrolls

#### Scenario: a window shorter than the sheet
- WHEN the window is 1280×720
- THEN the sheet keeps to `100vh - 32px` and scrolls internally; no row is out of reach

### R10 — The overflow is panned, by drag and by wheel

While a media screen's painted size exceeds the stage on either axis, a pointer drag on the screen SHALL
pan the media within that overflow, and the mouse wheel SHALL pan it too — `deltaY` vertically, `deltaX`
or `Shift`+`deltaY` horizontally. The pan SHALL be clamped so a media edge never leaves the stage's edge,
SHALL start at the centre whenever the fit or the screen changes, and SHALL never eat the corner's click:
a press that moves no more than 4 px is still a click (enter fullscreen when windowed, then previous,
next or show/hide words). While the media overflows the pointer over the stage SHALL read `grab`, and
`grabbing` while it drags. With nothing overflowing the wheel is inert. (spec 158)

#### Scenario: dragging a zoomed page
- WHEN the fit-width image is dragged upwards on a 1856×1104 stage
- THEN it follows the pointer and stops with its top edge on the stage's top edge

#### Scenario: the wheel
- WHEN the wheel is rolled over a zoomed page
- THEN the page pans on that axis and stops at the same ends

#### Scenario: a press that does not move
- WHEN the operator presses and releases within 4 px on a zoomed page
- THEN the corner's zone still receives its click and no pan is recorded

### R11 — A media entry ends on the built-in rest every other kind ends on

A media entry SHALL contribute its media screen followed by exactly one built-in rest — the blank screen
of spec 058's rule, which is not a section break and never becomes a row in the order — for every family:
image, audio, video, PDF and PowerPoint. A media entry whose file does not resolve SHALL contribute one
screen, that rest, and SHALL NOT gain a second. The rest SHALL carry `blank: true`, an empty `header` and
`lines`, and no family payload key, `bait`, `bait_rest`, `split`, `split_total` or `translation`; the
entry's `start` SHALL be unchanged and its `end` SHALL name the rest. The media screen's own payload and
paint, the fit and pan rules (R6–R10) and the audio and video lock (R5) SHALL be unchanged, and the dock
SHALL list the rest under the media row and step onto it. (spec 165)

#### Scenario: a picture ends on a rest
- WHEN a service holding one image entry builds its screens
- THEN the image is one screen, a blank is the next, and the entry's range covers both

#### Scenario: four pictures in a row
- WHEN four image entries follow one another
- THEN each picture is followed by a rest, and no step goes from one picture to the next

#### Scenario: an entry whose file is gone
- WHEN a media entry has no file attached
- THEN it contributes one blank screen, and no second rest after it

#### Scenario: a service that ends on a picture
- WHEN the last entry of a service is a media entry
- THEN its rest is the service's last screen, so the display can be left blank by stepping

### R12 — The shortcuts sheet is grouped by subject

The projector's shortcuts sheet SHALL group its rows by the subject the keys act on, in three columns
at a window wide enough to hold them:

- **left** — `Service`, `Song`, `Image and PDF`, `Audio and Video`;
- **middle** — `Passage`, then `Library Detour`;
- **right** — `Display`, then `Find`.

`Audio and Video` SHALL be one group holding one `Play/Pause` row on the Space chord. `Passage` SHALL
be one group merging the verse rows and the library's chapter and book rows — `Flip TB / SIM`,
`First Verse`, `Last Verse`, then the chapter rows, then the book rows. `Display` SHALL hold `Show or
Hide Words`, `Show or Hide Corner`, `Keyboard Shortcuts`, `Find in Service`, `Passage or Song`, `Enter
or Leave` and `Hold to Leave` in that order, and `Find` SHALL hold `Previous Match`, `Next Match`,
`Open Match`, `Close When Empty`, `Close Find` in that order.

Below the width the three columns need — 1093 px of content plus the sheet's 32 px of air — the sheet
SHALL reflow to **one scrolling column**, the groups in the same order and no label, chord or row cut.
While it is open it SHALL be the page's topmost layer: nothing of the page's own HUD, the corner cue
included, SHALL be drawn over it.

Space SHALL keep its meaning: it toggles the audio or the video that is showing, toggles the words
when neither is, and does nothing while the sheet is open. (specs 187, 160)

#### Scenario: the sheet is opened
- WHEN `K` opens the sheet at 1920×1080
- THEN the three columns read as above, one `Play/Pause` row exists, and `Passage` carries eleven rows

#### Scenario: a narrow window
- WHEN the window is narrower than 1125 px
- THEN the sheet is one column, in the same group order, and it scrolls inside its frame

#### Scenario: the corner cue
- WHEN the sheet is open
- THEN the cue is not drawn over it, and it is back once the sheet closes

#### Scenario: Space with media showing
- WHEN an audio or video entry is on screen and Space is pressed
- THEN that media toggles play/pause once, and the words do not change

### R13 — `⌘` is the same modifier as `Ctrl`

On the projector, `Ctrl` and `⌘` SHALL be one modifier for the arrow chords and for `Home`/`End`:
`⌘+→` lands where `Ctrl+→` lands, `⌘+Home` where `Ctrl+Home` does. `⌘` with any other key SHALL leave
the page inert, so the browser keeps its own shortcut — `⌘+T` flips nothing, `⌘+C` hides nothing,
`⌘+K` opens nothing. (spec 187)

#### Scenario: the navigation chords
- WHEN `⌘+→` or `⌘+End` is pressed
- THEN the screen lands where `Ctrl+→` or `Ctrl+End` lands

#### Scenario: a browser chord
- WHEN `⌘` is pressed with any other key
- THEN the page does not take the key and the browser's own action runs

### R14 — A screen of words is fitted where it rests, and before it is asked for

A screen's words SHALL be fitted at the geometry they come to rest in, so the size a screen shows does
not depend on how it was reached: an advance and a resize SHALL agree on every screen. The fitting
SHALL measure the screen before the arrival morph puts a transform on it.

The fitting SHALL find the largest size that fits by walking the sizes from the top down, one at a
time, because a refusal is not monotone in the size — a larger size re-wraps the same words onto more,
narrower lines and can fit where a smaller one did not.

The screens either side of the one showing SHALL be fitted in idle time, and a screen already fitted
for its stage and its body SHALL NOT be fitted again on arrival; a screen that has not been fitted
ahead of time SHALL still be fitted on arrival, so nothing depends on the idle work having run. Every
remembered fit SHALL be discarded when the bundled display faces arrive. A Go To detour SHALL leave
the service's own screens unfitted while it is on the stage.

A single-screen body too long for any size SHALL have its rows dropped and its last row trimmed by
halving, keeping the same rows and the same characters as a cut made one row and one character at a
time. (spec 219)

A fullscreen transition SHALL re-fit the screen on the stage on the next frame after the signal, so
the words follow a stage that grows or shrinks even when the browser sends no `resize`: the page's
own gesture is reported by `fullscreenchange`, and the browser's own fullscreen control by a change
in `(display-mode: fullscreen)`. The Go To detour SHALL be fitted while it is on the stage, and the
screens either side SHALL be fitted again in idle time. A signal that leaves the stage unchanged
SHALL write no new size. (spec 247)

A window resize that changes the stage while a Go To detour is on the stage SHALL fit the detour
too: the detour is the screen on the stage, but the service-only `render()` path and the neighbour
fit deliberately skip it, so the resize listener SHALL fit the stage's screen directly. Both the
resize alone (F11) and a `fullscreenchange` delivered before the resize SHALL end on the same fit.
(spec 249)

#### Scenario: a screen arrives
- WHEN the operator advances into a screen of words
- THEN the screen was fitted ahead of time and the arrival costs one layout read (the stage's height)

#### Scenario: nothing was fitted ahead of time
- WHEN an advance, a jump or a resize reaches a screen that has not been fitted
- THEN it is fitted on arrival and shows the largest size that fits

#### Scenario: an advance and a resize
- WHEN a screen is fitted by an advance and again by a resize
- THEN both settle on the same size

#### Scenario: the bundled faces arrive late
- WHEN the display faces finish loading after first paint
- THEN every remembered fit is discarded and the screen showing is fitted again

#### Scenario: a single-screen body too long for any size
- WHEN the whole body cannot fit at 2px
- THEN the rows and characters kept are those a one-at-a-time cut would keep

#### Scenario: a fullscreen transition
- WHEN the stage grows or shrinks under the F key, a mouse zone or F11
- THEN the screen on the stage is fitted to the new stage on the next frame, and returning to the old stage restores the old size

#### Scenario: a Go To detour on a resize
- WHEN the stage grows or shrinks while a Go To detour is on the stage
- THEN the detour's own words are fitted to the new stage, whether the resize comes alone or after a fullscreen signal

### R15 — A move that arrives while another is still in flight cuts

A move SHALL morph — the arriving screen rising, the one it replaces fading out — only when no morph
is still running. A move that arrives inside that window (260 ms, the length of the morph it follows)
SHALL cut: the screen leaving SHALL be settled at once and the screen arriving SHALL be painted whole,
so exactly one screen is painted at any moment and two screens' words never overlap. A held arrow key
SHALL therefore cut through the service one screen at a time, and the crossfade SHALL return as soon
as the moves stop. (spec 219)

#### Scenario: the key is held
- WHEN ArrowRight or ArrowLeft is held down
- THEN each move cuts, one screen painted at a time, with no overlapping words

#### Scenario: a single move
- WHEN a move arrives after the morph window has passed
- THEN it crossfades as before, the arriving screen rising over 240 ms

#### Scenario: two moves in quick succession
- WHEN a second move arrives before the first has finished morphing
- THEN the second cuts, and the first screen it replaced is not left part-faded behind it

### R16 — A passage cue carries its current and end verse

The projector's corner cue SHALL place a `current/end` verse counter after a passage reference and
before the translation flip, separated by centre dots, whenever a Bible passage is displayed. For a
service scripture entry the current number SHALL be the verse on the active screen and the end
number the entry's end verse, or its start verse when no end is stored; stepping through the passage
SHALL move the current number and keep the end. For a passage Go To the current number SHALL be the
verse painted and the end number the last verse of the chapter currently loaded in the edition in
use; a verse step, a chapter crossing and an edition flip SHALL all keep the counter derived from
that chapter. A single-verse passage SHALL read `n/n`. A song, text, break or media cue SHALL carry
no counter, and a chapter with no verses SHALL carry none rather than `n/0`. The counter SHALL be
text inside the existing cue label — no new control, token, size or colour — so the 24px band, the
centre alignment and the translation flip are unchanged. (spec 229)

#### Scenario: a service passage steps
- WHEN a service passage spanning verses 3–5 shows verse 3
- THEN the cue reads `Matius 5:3-5 · 3/5 · TB`, then `4/5`, then `5/5`, with the reference held

#### Scenario: a single verse
- WHEN a passage with no stored end verse shows its only verse
- THEN the cue reads `Matius 5:3 · 3/3 · TB`

#### Scenario: a chapter Go To
- WHEN a Go To chapter of three verses shows verse 1
- THEN its cue reads `Matius 5:1 · 1/3 · TB`, and stepping gives `2/3` and `3/3`

#### Scenario: the chapter changes
- WHEN the Go To crosses into the next chapter
- THEN the end number is that chapter's last verse, and an edition flip leaves the counter alone

#### Scenario: another kind of cue
- WHEN a song, text, break or media screen is showing
- THEN the cue has no verse counter at all


### R17 — A service change keeps the live place unless the live content changed

Every projector payload entry carries a stable key independent of list position, the entry's
version, and separate title and content fields; screens carry their entry key, and passage and song
screens carry their verse identity. The projector SHALL notice a behind service version by a 10 s
poll or the existing same-browser `update` message, then re-read the data island in place. The
surface SHALL have at most one refresh in flight and SHALL let the latest fresh data win. A failed
poll SHALL change nothing and the next poll SHALL retry. An active Go To detour SHALL NOT be
interrupted. (spec 259)

#### Scenario: an add or a reorder
- WHEN the current entry still exists after the fresh payload arrives
- THEN the projector stays on that entry and the same screen, and the next step uses the new order

#### Scenario: a title-only edit
- WHEN the entry's title changes while its content does not
- THEN the screen position is kept

#### Scenario: changed content
- WHEN a text or media entry's content changes
- THEN that entry restarts at its first screen

#### Scenario: a passage
- WHEN the displayed verse is still inside the new passage range
- THEN its screen is kept; otherwise the passage starts at its beginning

#### Scenario: a song
- WHEN the current verse survives with unchanged lyric
- THEN the screen is kept; if its lyric changed, that verse starts again; if it was removed, the
  previous surviving verse is shown, or the first when no previous one remains

#### Scenario: a missing entry
- WHEN the current entry was deleted or removed
- THEN the previous projectable entry starts at its first screen, skipping dividers and unfilled slots

#### Scenario: no entries
- WHEN the fresh service has no projectable entries
- THEN the projector goes idle with an empty list

### R18 — The refresh re-reads the service on air, never the address alone

The projector's refresh SHALL read the page of the service that is on air, whatever its own address
says: a projector window carries no service in its URL (an OBS source loads the bare `/projector`, a
page that names no service by design), and a window opened with an older service in its URL SHALL NOT
re-read that one either. A refresh SHALL therefore leave a stage that has words painted with words, and
the display SHALL follow a newly adopted service's own content. A projector showing no service at all
SHALL still refresh itself. (hotfix 1.37.18, card ITEM-281)

#### Scenario: a refresh of an OBS source
- WHEN the projector at the bare `/projector` refreshes, by a same-browser save or by the version poll
- THEN the service on air is re-read and its screens are painted, and the empty notice does not appear

#### Scenario: a refresh after adopting another service
- WHEN the operator switches the dock to another Tata Ibadah and the projector follows in place
- THEN a later refresh paints the new service's words at every screen, not the previous service's

### R19 — The corner cue opens Go To by pointer

The projector's corner cue SHALL carry a magnifier button beside the service-list button, with a
24×24 hit box, a 19×19 icon, an accessible name of `Passage or song search`, `aria-controls` naming
the Go To panel and an `aria-expanded` state starting at `false`. A click SHALL call the same
`openFind('g')` path as the keyboard shortcut: the existing panel opens with an empty field and its
input focused, with no request beyond the index Go To already fetches. While the panel is open a
click at the button's coordinates SHALL be consumed by the panel's dismiss overlay and close it; the
button SHALL NOT be a second toggle or raise the cue above that overlay. `aria-expanded` SHALL be
`true` for the whole time the panel is open and `false` after every close path, including a panel
opened by `G`. The button SHALL be painted on an empty stage, hidden with the cue by `C`, and inert
while a recording plays or another corner layer owns the pointer. The separator, passage or song
label, baits, progress, next button and shortcuts button SHALL keep their boxes apart from the 26px
right shift caused by the added 24px button and its 2px gap. (spec 263, card ITEM-285)

#### Scenario: opening by pointer
- WHEN the operator clicks the magnifier in the corner cue
- THEN the Go To panel opens, the search field takes focus and the button reads `aria-expanded="true"`

#### Scenario: closing through the overlay
- WHEN the panel is open and the operator clicks where the button sits
- THEN the dismiss overlay closes the panel and the button reads `aria-expanded="false"`

#### Scenario: keyboard parity
- WHEN Go To is opened with `G` and closed with `Escape`
- THEN the button's `aria-expanded` follows the same open and close states as after a pointer click

#### Scenario: locked and empty states
- WHEN the service has no entries, a recording plays, or the corner is hidden
- THEN the button is still painted when the stage is empty, cannot move the screen while playback or
  another layer owns the pointer, and disappears with the cue when it is hidden

### R20 — A pending media screen shows a loading ring instead of blank canvas

While a media entry's load or render is unsettled on the active projector screen, its media box SHALL
paint a loading ring centred in the box — 44×44 px with a 3px border in the Go To ring's colours
(`--whisper` track, `--quiet` arc), rotating at 800 ms — instead of blank canvas, for every family:
image (fetch and decode), audio (until the player reports ready), video (until `loadedmetadata`, the
play button hidden with its 58px box preserved), and PDF or slides (document load and every page
paint, page turns included). The box SHALL carry `aria-busy` while pending and the ring SHALL carry
`role="status"` labelled `Loading media`; under `prefers-reduced-motion` the ring SHALL be painted
static. The ring SHALL end on every settlement: the media paints in its place when ready, the
missing glyph paints alone on failure, and leaving the screen or hiding the display clears it. A
superseded load SHALL NOT clear the arriving screen's ring. No ring SHALL be painted on a text,
song, passage, break or rest screen, or while the display is off. (spec 280)

#### Scenario: a media screen is pending
- WHEN a media screen becomes active and its load or paint has not settled
- THEN the ring is centred in its media box and the box carries `aria-busy`

#### Scenario: the media settles ready
- WHEN the load or paint resolves
- THEN the media paints in the ring's place, the video play button returns, and no ring remains

#### Scenario: the load fails
- WHEN the fetch or paint rejects
- THEN the missing glyph paints alone and no ring remains

#### Scenario: a page turn is painting
- WHEN the operator steps to the next PDF or slides page
- THEN the ring shows in the PDF box until the new page paints

#### Scenario: no load is pending
- WHEN a text, song, passage, break or rest screen shows, or the display is off
- THEN no ring is painted anywhere on the stage

### R21 — A note paints blank with its text in the corner cue

A note entry SHALL contribute exactly one blank screen, of entry type `note`, whose label is
the note's whole text. The stage SHALL paint nothing for it. The corner cue SHALL carry the
text only through the untitled-text running-label treatment — as the main label while the note
is live and in the next segment while the previous entry is live — with the fitted still copy,
hover scroll of the full line, and the still copy alone under reduced motion; the next entry's
accessible name SHALL name the note, and the service-entries panel SHALL list it by its label.
(spec 287)

#### Scenario: the note is live
- WHEN the operator steps onto a note
- THEN the stage is blank, and the cue's main label is the note's text in the running style

#### Scenario: the note is next
- WHEN the entry before a note is live
- THEN the cue's next segment shows the note's text in the running style, lit at the rest

#### Scenario: a long note at the cue
- WHEN a note's line is longer than the cue
- THEN the still copy truncates with `…`, hovering scrolls the full line, and under reduced
  motion the still copy never scrolls

### R22 — The screen before a congregational line carries the congregation mark

When the immediate next screen in the projector's screen list is a non-blank text screen
containing at least one line voiced `join` or `assembly` (spec 059), the projector's
right-edge shortcuts control SHALL show a speech-bubble mark immediately left of the
`#keys` keyboard-shortcuts button — the same 34×24 box as that button, kept in bright
`--on`, non-interactive, outside the corner cue and outside the button, carrying
`role="img"` and the label `Next screen has a line for the congregation`. The mark SHALL
follow the immediate next screen even when it starts a new entry, and SHALL be hidden
with `display: none` when the next screen is blank, is not a text screen, has no
`join`/`assembly` line, or does not exist. While the mark shows, the corner cue SHALL
reserve 42px (the mark's box plus its 8px gap) in its right constraint so the next-entry
button clears the mark; while a Go To fetch is active the mark SHALL yield to the loading
ring and re-evaluate when the load ends. The projected screen SHALL NOT change. (spec 288)

#### Scenario: the next screen is congregational
- WHEN the current screen's immediate next screen is a text screen with a `join`/`assembly` line
- THEN the mark shows immediately left of the keyboard button, bright, 34×24

#### Scenario: the next screen starts a new entry
- WHEN the next screen is the first screen of a new text entry with a congregational line
- THEN the mark shows on the current screen

#### Scenario: no congregational next screen
- WHEN the next screen is blank, a song, passage or media screen, leader-only text, or absent
- THEN no mark is painted and the cue is unchanged

#### Scenario: a Go To fetch is active
- WHEN a Go To load is in flight
- THEN the mark is hidden and the loading ring is the only loading signal; the mark re-evaluates when the load ends

### R23 — The projector page selects nothing except its two search fields

Outside an editable text field, no text on the projector page SHALL be selectable: a drag, a
double-click, a triple-click, `Ctrl+A`/`Cmd+A` with focus not in a field, and the context menu's
Select all SHALL each leave the selection empty, and a copy action with the selection empty SHALL
NOT change the clipboard. The search field in the Service entries panel (`#entry-list-search`) and
the search field in the Go To panel (`#projectorFindInput`) SHALL remain selectable and copyable —
a drag within a field selects and copies the dragged span, `Ctrl+A`/`Cmd+A` in it selects and copies
its whole value, and typing replaces the selection as today. The rule SHALL hold in every projector
state — the service screen, the Service entries panel, the Go To panel, the shortcuts sheet, the Go To
loading lock, the empty-service notice and a media screen — and the existing shortcuts, mouse zones,
corner cue and field focus SHALL NOT change. (spec 318)

#### Scenario: stage words do not select
- WHEN the operator drags across the stage lines, double-clicks or triple-clicks a word, or presses `Ctrl+A` with focus outside a field
- THEN the selection is empty and `Ctrl+C` leaves the clipboard unchanged

#### Scenario: panels, cue and sheet do not select
- WHEN the operator drags or double-clicks the corner cue, the Service entries heading and rows, the Go To label and result, the shortcuts sheet or the empty-service notice
- THEN the selection is empty

#### Scenario: the two search fields keep selecting
- WHEN the operator drags within `#entry-list-search` or `#projectorFindInput`, or presses `Ctrl+A` in it
- THEN the dragged span or the whole value is selected and copied, and typing replaces the selection

### R24 — The projector remembers the last position inside each positioned entry while the page stays open

While the projector page stays open, the projector SHALL remember, per service and per stable entry identity, the last content position shown in each PDF media entry and converted deck (its page), each multi-screen text entry (`split_total > 1`, its screen), each song entry (its non-blank verse/split screen) and each passage entry with more than one verse (its verse). The memory SHALL live only in the open page — no browser storage, cookie or server state — so every newly opened or reloaded projector page starts with no remembered position, even when the display state restores the same screen. A remembered position SHALL be written on each page/screen step and song bait jump, SHALL be restored with its cue, verse counter or bait mark on every in-window leave-and-return path (display off/on, Ctrl/Cmd+Arrow, Ctrl/Cmd+Home/End, cue controls, Service entries list, Go To then Back, Update/reflow, service switch), and SHALL be dropped or fall back to the entry's first position when content changes or the remembered page/screen/verse disappears as R17 requires; title-only edits and reorders keep it. Rest screens SHALL never be written to memory. Advancing normally onto an entry's trailing rest SHALL NOT complete the entry and SHALL keep its last position; advancing normally from that trailing rest into the next entry SHALL complete the entry and reset it to its first position for any later return; direct entry jumps never complete. First visits SHALL keep R6–R11 rules; fit, pan and passage translation SHALL NOT be remembered; Go To's own position, single-screen text, single-verse passages and other entry kinds SHALL stay unchanged (spec 322).

#### Scenario: display off and on restores the page
- WHEN a PDF or converted deck shows page 2 and the display is toggled off then on
- THEN page 2 paints again with cue `2/3`

#### Scenario: in-window paths restore positioned entries
- WHEN the operator leaves a PDF/deck, multi-screen text, song or passage entry by Ctrl/Cmd+Arrow, entry list, cue controls, Go To then Back, Update or service switch and returns
- THEN the remembered page, text screen, song verse/split screen or passage verse paints again with its cue, verse counter or bait mark

#### Scenario: the trailing rest keeps the position; advancing past it completes
- WHEN the operator advances normally onto an entry's trailing rest
- THEN the entry is not complete and leaving from the rest returns to the last content position
- WHEN the operator advances normally from that rest into the next entry
- THEN the entry is complete and a later return starts at its first position

#### Scenario: closing or reloading the window resets
- WHEN the projector window is closed or reloaded, or closed while the display is off and later reopened and shown
- THEN each positioned entry starts at its first position on the new page; a stored rest screen stays a rest screen and entering its entry starts first

#### Scenario: first visits and changed content keep their existing rules
- WHEN a PDF/deck is first visited from before it starts at page 1, or by stepping backward from after it starts at its final page; when content changes or the remembered position disappears the entry starts first; when only the title changes or the entry is reordered the remembered position is kept
- THEN those first-visit and R17 outcomes hold with no position carried across the change where the content changed
