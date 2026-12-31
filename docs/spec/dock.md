# dock

**capability**: `dock`
**last folded**: 2026-12-31
**slices**: `323-dock-download-progress`, `287-operator-note-entry`, `275-dock-item-click-keeps-hidden`, `259-live-display-transitions`, `248-dock-top-pin-early`, `250-dock-entry-kind-icons`, `242-dock-top-pin`, `208-dock-stuck-corner`, `204-dock-entry-open-reset`, `205-dock-centre-pace`, `203-dock-long-word-wrap`, `200-dock-centre-triggers`, `198-dock-entry-toggle`, `195-hotfix-batch`, `193-reading-project-button`, `187-keyboard-parity`, `185-dock-goto`

The OBS dock — the operator's surface for running a Tata Ibadah from inside OBS. Its earlier
behaviour (spec 119's runner and picker, spec 132's buckets, spec 164's fluid width) is recorded in
`reading.md` and in those slices; this file starts at the go to, which is the first behaviour folded
to a capability of the dock's own.

### R1 — A Go To starts from either view, and from the picker it stands alone

The dock SHALL offer a Go To on the runner — by `G` or by the control in its head — and on the
picker by `G`, with the same layer, field, lookup and keys. Choosing a result from the runner SHALL
put that song or passage on air at its first screen or verse, adopting the browsed service
underneath it when nothing is on air, so Back always has a place to return to. Choosing from the
picker SHALL NOT adopt a service: the go to SHALL be written with no service beside it, the dock
SHALL show its runner holding the go to's block alone, and `Back` SHALL end the go to, leave every
surface idle and return the dock to the picker. (specs 187, 185)

#### Scenario: the runner is open
- WHEN `G` is pressed, or the head's control is clicked
- THEN the find band opens over the dock with the field empty and holding the focus

#### Scenario: the picker is open
- WHEN `G` is pressed on the picker
- THEN the band opens over the picker, the field holds the focus and the index is read once

#### Scenario: a result is chosen on the picker
- WHEN a result is chosen with no service chosen
- THEN the go to goes on air with `service: null`, the runner shows the block alone, and the
  marked service is never adopted

#### Scenario: a go to that stands alone ends
- WHEN `Back` is pressed
- THEN the display is idle — no service, nothing on air — and the dock is on the picker

#### Scenario: nothing is on air on the runner
- WHEN a result is chosen from the runner's band with no display state
- THEN the browsed service is adopted at screen 0 and the go to is written over it

### R2 — The find band answers from the projector's own index, read once

The dock SHALL answer a query from the projector's lookup over `/projector/goto/index/`, held in page
memory: the same module, the same grammar and the same labels the projector uses. The index SHALL be
read once, at the first opening of the band — not with the dock page — and typing SHALL make no
request. A row holding a match SHALL wear the selected tint and show its `n / n` count; no query, no
match, loading and failure SHALL each say so plainly. Choosing a result SHALL fetch that chapter or
song once, and a step inside the loaded chapter SHALL make no request. (spec 185)

#### Scenario: the band opens
- WHEN the band is opened for the first time on a page
- THEN the index is fetched once, and the row says the search is loading until it arrives

#### Scenario: the operator types
- WHEN a reference, a book name, a bare number or a songbook reference is typed
- THEN the suggestion and the count change and no request is made

#### Scenario: nothing matches
- WHEN the query matches nothing
- THEN the row says there is no matching passage or song, and Enter does nothing

#### Scenario: the content cannot be loaded
- WHEN the chosen chapter or song request fails
- THEN what is on air does not change and the row says the content could not be loaded

### R3 — What is on air is the list's live block, and the transport acts on it

While a go to is on air the runner's list SHALL hold the go to and nothing else: a pinned header
naming it with `Back`, and beneath it the go to's own screens — a song's bait heads and lyric rows, a
passage's numbered verses — with the one on air marked and every row a jump. The service's own rows
SHALL NOT be drawn, and no row SHALL wear an `On screen` marker. A go to that names no service SHALL
be shown the same way, its head reading `Go To` with no date line, and the switch-service control
SHALL stay usable — there is no service to lose, and it returns to the picker.

The transport SHALL act on the go to, and so SHALL the keys, in the projector's own grammar: plain
arrows step the go to's screen or verse, `Shift` a bait or a chapter, `Ctrl`/`⌘` a book; a chapter or
book step SHALL fetch exactly the chapter it enters and a verse step inside the loaded chapter SHALL
make no request; a bait chip takes a bait, a flip the go to's edition. The service's own screen and
edition SHALL NOT change until Back, and `Back` SHALL restore them exactly as they stood. (specs 187,
185)

#### Scenario: a go to is on air
- WHEN the dock is looked at
- THEN the block names the go to and draws its screens, and the service's rows are gone

#### Scenario: the arrows are pressed
- WHEN an arrow, a bait chip or `T` is pressed while a go to is on air
- THEN the go to moves or flips, and the service's own place does not change

#### Scenario: a chapter is entered
- WHEN `Shift+→` crosses the last verse of the loaded chapter
- THEN exactly that chapter is fetched, nothing on air changes until it lands, and the go to lands on
  its first verse

#### Scenario: a go to stands alone
- WHEN the block is looked at with no service on air
- THEN the head reads `Go To`, the date line is not drawn, and the switch-service control is usable

#### Scenario: Back is pressed
- WHEN `Back` is pressed
- THEN the service's rows return, its screen and edition are what they were, and the block is gone

#### Scenario: a row is clicked
- WHEN a row of the block is clicked
- THEN the go to moves to that screen or verse and stays on air

### R4 — The find band is a layer, and the exit stays visible

While the find band is open the rest of the dock SHALL be covered by a layer in the product's
backdrop: every pointer over it SHALL close the band and do nothing else, no covered control SHALL
act, and the transport keys SHALL be inert. `Escape`, a click on the layer and `Backspace` on an
empty field SHALL each close it; closing SHALL put the transport back and leave the dock where it
was. The band SHALL cover whichever view is showing: opened from the picker, the footer that carries
it rides that view and folds away with the band.

While a go to is on air the switch-service control SHALL be disabled rather than hidden — the head
keeps its width and the exit stays visible — and SHALL return the moment the go to ends. (specs 187,
185)

#### Scenario: the layer is clicked
- WHEN any point of the layer is clicked
- THEN the band closes, nothing goes on air, and the transport is back in place

#### Scenario: the band opens on the picker
- WHEN `G` is pressed on the picker
- THEN the band covers the picker, the picker's list keeps its place behind it, and closing returns
  the list untouched

#### Scenario: a go to is on air
- WHEN the head is looked at
- THEN the switch-service control is drawn disabled, and no press of it changes the view

#### Scenario: the go to ends
- WHEN `Back` or a service screen ends the go to
- THEN the switch-service control is usable again

### R5 — `Esc` returns to the picker on a hold, not a tap

On the runner `Esc` SHALL return to the picker only when held for 900 ms. A press released earlier
SHALL do nothing, and a hold SHALL be cancelled by the key's release, by the window losing focus, by
the tab hiding, or by a layer opening. `Esc` SHALL keep closing the find band, the shortcut sheet and
the service list on the tap. (spec 187)

#### Scenario: the key is tapped
- WHEN `Esc` is pressed and released inside 900 ms
- THEN nothing moves; the runner stays the view and what is on air does not change

#### Scenario: the key is held
- WHEN `Esc` is held past 900 ms
- THEN the picker becomes the view and what is on air is untouched

#### Scenario: a layer is open
- WHEN `Esc` is pressed while the band or the sheet is up
- THEN that layer closes on the tap and the view does not change

### R6 — The picker moves on `↑` and `↓` only

On the picker `↑` and `↓` SHALL move the mark and clamp at either end; `Enter` SHALL open the marked
service and `G` SHALL open the Go To band. `←`, `→`, `PgUp` and `PgDn` SHALL do nothing there.
(spec 187)

#### Scenario: the pad is pressed
- WHEN the picker holds the keyboard and any of `←`, `→`, `PgUp`, `PgDn`, `Home`, `End` is pressed
- THEN the mark does not move

#### Scenario: the arrows are pressed
- WHEN `↓` is pressed past the last row, or `↑` past the first
- THEN the mark stops at the last, or the first, row

### R7 — `K` lists the dock's own keys

`K` SHALL open a shortcut sheet over the dock on either view, and `K` again, `Esc`, its close control
or a click on the 8 px frame around the panel SHALL close it. The sheet SHALL be a layer: no control
behind it acts, no other key acts, and it SHALL never be open beside the band.

The sheet SHALL list the dock's own keys in five groups — the service's screens, a song, the passage,
the display, and the find — one row per direction, with the projector's own wording verbatim and in
the projector's own order wherever the projector has the same shortcut. Only the rows the projector
does not have — `Move the Pick`, `Open the Service`, `Back to Services (hold)` — SHALL be worded for
the dock, and the last of them SHALL name `Esc`'s hold. The picker's own two keys SHALL lead the
sheet only while the picker is the view. (spec 187)

#### Scenario: the runner's sheet
- WHEN `K` is pressed on the runner
- THEN the sheet lists five groups and does not offer the picker's keys

#### Scenario: the picker's sheet
- WHEN `K` is pressed on the picker
- THEN the picker's own two rows lead the sheet, above the service's

#### Scenario: the frame is clicked
- WHEN the 8 px frame around the panel is clicked
- THEN the sheet closes and no control behind it acts

### R8 — A fetch in flight takes no input

While a go to's content is being fetched, or a chapter or book step is in flight, the dock SHALL
refuse every key and every pointer action that would change what is on air, and the block's header
SHALL read `Loading…` until the fetch settles. The guard SHALL end when the go to paints or the fetch
fails. (spec 187)

#### Scenario: a crossing is in flight
- WHEN keys and transport presses arrive while a chapter fetch is pending
- THEN nothing on air changes, and the chord that asked for the crossing lands where it asked once
  the fetch settles

### R9 — Home and End act on the unit on show

On the runner, with no go to up, `Home` and `End` SHALL act on the unit on show, by the projector's
own arithmetic: the first or last screen of the live bait when the live entry is a song, of the live
entry otherwise — never the first or last screen of the service. `Shift` with them SHALL take the
live entry's first or last bait when it is a song, and the entry's own first or last screen when it
has none, a blank trailing rest skipped. `Ctrl`/`⌘` with them SHALL take the service's first or last
entry, and with the live screen between entries nothing SHALL move. (spec 187)

#### Scenario: a text entry is live
- WHEN `End` is pressed
- THEN the live row is that entry's last screen, and the service's end is only reachable with `Ctrl`

#### Scenario: a song's bait is live
- WHEN `End` is pressed
- THEN the live row is that bait's last lyric, and `Shift+End` takes the last bait

#### Scenario: a text entry is live with `Shift`
- WHEN `Shift+Home` / `Shift+End` is pressed
- THEN the live row is that entry's first / last screen, as the projector's fall-through does

### R10 — The band keeps the keyboard

While the find band is open the dock SHALL keep the keyboard in its field: the field SHALL take the
focus as soon as it is usable — at open when the index is ready, and the moment the index arrives
when it is not; a window that regains focus, a pointerdown in the dock, and any focus landing outside
the panel SHALL each leave the focus in the field rather than on the panel; and closing the band
SHALL return the focus to the panel. A refocus SHALL NOT change the query, the chosen match or the
list's scroll. (spec 187)

#### Scenario: the window comes back
- WHEN the dock window loses focus and regains it with the band open
- THEN `document.activeElement` is the band's field and typing appends to the query

#### Scenario: the band closes
- WHEN `Esc` closes the band
- THEN the focus is back on the panel

### R11 — A refresh lands where the operator is

On load the dock SHALL open what is on air rather than the picker: the service the state names, in
its runner with that service's live screen marked; or, when a go to stands with no service, the
runner holding the go to's block, its head reading `Go To`. It SHALL stay on the picker when nothing
is on air, and when the state names a service this picker does not list. (spec 187)

#### Scenario: a service is on air
- WHEN the dock is reloaded
- THEN its runner opens that service with the live row marked, and nothing on air changes

#### Scenario: nothing is on air
- WHEN the dock is reloaded
- THEN the picker is the view

#### Scenario: a go to stands alone
- WHEN the dock is reloaded while a go to with no service is up
- THEN the runner is the view and the go to's block is drawn

### R12 — A reading page starts a Go To

The song page and the Bible chapter page SHALL start a Go To through their Project control
(`reading/R42`): the display state gains the same pointer the dock's find band writes —
`{kind: 'song', song_id, index: 0}` for the open song, `{kind: 'passage', book_id, chapter, verse,
translation}` for the open chapter, `verse: 1` and the page's own shown edition — and `{type:
'goto'}` is broadcast on the display channel. The control SHALL NOT adopt or release a service, and
an adopted service keeps its screen and edition underneath the detour. The dock's own re-pick stays
an explicit restart: the never-reset rule is the reading control's, not the shared verb's. (spec 193)

#### Scenario: the pointer
- WHEN a reading page's control is clicked with this detour not already open
- THEN the state carries the same pointer shape a dock find writes, with the service untouched

#### Scenario: the control never resets
- WHEN the stored state already opens that song or chapter
- THEN the pointer is left untouched (hidden words resume where they kept), and the dock keeps
  re-picking from its own first screen or verse

### R13 — A saved change re-reads the open service

The dock caches each service's screen and entry data for its session; a saved change SHALL reach it
anyway. A re-read message (`update`) SHALL drop that cache and load again, and — because OBS is its own
browser, separate from the one editing the service — the dock SHALL also re-read the open service on a
timer (10 s), only while the page is visible, rebuilding the step list in place. A re-read SHALL land
where the operator already is (R11's rule). (spec 195)

#### Scenario: an entry edited in another browser
- WHEN the dock's open service has an entry edited in the editing browser
- THEN within one poll interval the step list and the painted screen follow the change, without a reload

#### Scenario: a background tab
- WHEN the dock's page is hidden
- THEN the timer does not fetch; OBS paints its docks continuously, so the guard rests while the dock shows

### R14 — An entry header expands its block; only an item jumps

The entry list's headers are disclosure controls, never projection controls. A header click SHALL toggle only
its own block — morphing its height over 230 ms on the shared ease — and SHALL NOT write the display state,
move the selection, scroll the list or select a screen; an item inside the block remains the only projection
path from the list. An item click SHALL also keep the display state's shown/hidden flag — the eye button's
state (`display-state/R2`): when a service is on air the move writes `on` unchanged, in the same single
write that moves the screen, so clicking a row while the words are hidden never flashes them onto a
surface; from idle (nothing on air) the click starts the display shown, as it always did. The sticky
Next band is an item click for this too (R15). Every other projection path keeps its own flag behaviour
(spec 275; jump and toggle rules from specs 198, 204, 206).
centred vertically on the line: right-pointing at rest, rotated 90° down when open. The live entry's header
SHALL render no chevron and SHALL NOT collapse; a section break or an entry whose block is empty SHALL render
no chevron and its click SHALL be a no-op. Hand-opened blocks SHALL survive a live-entry crossing and a
re-read of the open service, but SHALL NOT survive an explicit open of a service — a picker row's click,
`Enter` on the marked picker row, or the on-load resume of the service on air — nor a reload. An open SHALL
start every block shut except the live entry's, whose block stays open because liveness is read from the
display state rather than from the override; the reset SHALL write no display state, broadcast nothing and
animate nothing. Under reduced motion every swap SHALL be instant, with no morph or transition. A
hovered header SHALL tint its whole line, chevron included, while the live row keeps its selected family of
fill (never the generic hover face). An open header SHALL wear one flat wash of its rail mixed 4 % ink —
`color-mix(in srgb, var(--rail-bg) 96%, var(--ink))` — for as long as its block stands open, a step softer
than the hover face so the pointer stays the louder state; the wash rides the row's own 200 ms background
ease and adds none of its own, and the live row's selected fill always outranks it (specs 198, 204, 206).

#### Scenario: a header expands without projecting
- WHEN the operator clicks a non-live entry's header
- THEN only that block opens and its chevron turns down, while the display state, the selected screen and the scroll position stay as they were

#### Scenario: an open header wears the wash
- WHEN a non-live header's block stands open
- THEN its whole line, chevron included, carries the 4 % rail-and-ink wash — softer than the hover face, which replaces it under the pointer — and closing the block returns it to bare rail

#### Scenario: an item inside the block jumps
- WHEN the operator clicks a screen row inside an open block
- THEN exactly that screen goes on air — the header click never does

#### Scenario: an item click keeps the words hidden
- GIVEN a service is on air with its words hidden (the eye pressed)
- WHEN the operator clicks a screen row inside an open block, or the sticky Next band
- THEN that screen becomes the live screen, the words stay hidden on every surface, and the eye stays pressed (spec 275)

#### Scenario: the live header stays locked open
- WHEN the live entry's header is clicked
- THEN nothing changes: its block stays open, the row shows no chevron, and its selected fill holds

#### Scenario: a service is opened after a hand-open
- WHEN the operator opens another service from the picker, or the same one again, after opening blocks by hand
- THEN every block in the opened service is shut except a live entry's, and nothing on air changes

#### Scenario: the on-air service is opened
- WHEN the operator opens the service that is on air
- THEN its live entry's block is open and every other block is shut

#### Scenario: a hand-opened block forgets the reload
- WHEN the page reloads after the operator opened several blocks by hand
- THEN no override survives; only the live entry's block is open

### R15 — The dock follows the live entry while following, and only re-centres on named acts

The dock has two modes. It **begins following** on load: an advance of the service — forward or
backward, within an entry or across one — keeps the live row centred, with other entries open and
with the words hidden, provided the dock shows the service that is on air on the projector and
overlay. A go to on air suspends following. **Scrolling the list or expanding another entry** ends
following; in that browsing state the same advances change what is on air but leave the list where
the operator put it, and the transport's Next and Back buttons never change the mode.

Four acts bring following back: a new centre control in the transport between Previous and Next;
a click on an item inside an entry — which includes the sticky **Next** band, whose screen belongs
to the **next** entry, so that click also moves the live pointer and marks that entry's first row,
and keeps the shown/hidden flag as R14 now states (spec 275);
a successful 15 s idle re-centre; and nothing else. The centre control is disabled with no live row
and centres the go to's marked row when a go to is up. The idle clock is restarted by a scroll, a
click or a press held down — a drag included — and by a key press, never by plain pointer movement;
while a press is held the count is suspended until release. When the clock fires it centres only if
the runner shows the service on air with words up and no go to, no layer is open, no other entry's
block is open, and the live row lies entirely outside the scrollport; the conditions are read at
that moment. A centring is one 200 ms sine in-out motion (half-cosine ease, `½ − cos(πt)/2`), shared
by the glide and the crossing morph's carried scroll so expand, collapse and scroll remain one
motion. Clamped at the list's ends, instant under reduced motion, and cancelled by a hand on the
list; the operator's hand block-toggle keeps its own 230 ms ease-in-out (R14). (spec 200; pace and
curve modified by spec 205)

#### Scenario: a service runs undisturbed
- WHEN the service advances forward or backward, including across an entry
- THEN the live row stays centred, even with other entries open or the words hidden

#### Scenario: the operator takes the list over
- WHEN the operator scrolls the list or expands another entry's block
- THEN following ends, and later advances change the screen but leave the list still

#### Scenario: the centre control returns following
- GIVEN the dock is browsing
- WHEN the operator presses the new control between Previous and Next
- THEN the list glides the live row to the middle and the next advance follows without another press

#### Scenario: the Next band is an item
- GIVEN the dock is browsing
- WHEN the sticky Next band is clicked
- THEN the live pointer moves to the next entry, its first row is marked, that row is centred and following returns

#### Scenario: the transport buttons are mode-neutral
- WHEN the operator presses the transport's Next or Back button in either mode
- THEN the mode is unchanged — they centre only when already following

#### Scenario: the idle return
- GIVEN the words are up, this service is on air, nothing is open, no other block is expanded and the live row is entirely off screen
- WHEN 15 s pass with no scroll, click, held press or key
- THEN the list centres the live row and following returns

#### Scenario: a held press is not idleness
- WHEN a button is held down past the 15 s with the live row off screen
- THEN the count is suspended until release and nothing moves

#### Scenario: opening the service on air
- GIVEN the dock is browsing a different service while another service is on the projector and overlay
- WHEN that on-air service is opened from the picker
- THEN following returns and the list centres that service's live entry as part of the open

### R16 — The runner's text wraps at its own box

A run of text wider than the box that owns it SHALL wrap at that box's edge in the dock's runner — the
service title, every entry header shape (a media filename, an untitled entry's quiet lines, a song's
reference and title) and a screen row inside an open block — and SHALL NOT be painted past it. The runner
body SHALL NOT scroll horizontally because of text.

Wrapping SHALL NOT change the layout's own measuring: a run that already fits keeps its line count, height
and width; the number column keeps its width and its place; every chevron keeps its trailing offset and its
vertical centre on the row. A run that already carries break opportunities — a hyphenated filename — wraps
exactly as it did before. No line clamp is added: a header grows to as many lines as its run needs, and the
live row pins at its own taller height.

A label that declares its own cut SHALL keep truncating: the Next band's label and the off-strip's label stay
one line ending `…`. The picker's service name keeps the wrap it already had; this requirement adds nothing
to the picker. (spec 203)

#### Scenario: an unbroken service name
- WHEN a service whose name is 64 characters with no spaces is opened in the runner at a 320, 456 or 900px panel
- THEN the title wraps inside its own column, no part of it is painted past that column, and the head's buttons keep their place beside it

#### Scenario: a pasted URL as an entry and as a screen
- WHEN an untitled Text entry's body is a URL wider than the header's text box
- THEN the header's quiet line wraps inside the header, and the same URL drawn as a screen row inside the open block wraps inside that row

#### Scenario: a filename with no break opportunity
- WHEN a media entry's filename is an unbroken run wider than the header's text box
- THEN it wraps inside the header rather than running past it, and the runner body does not scroll sideways

#### Scenario: text that fits
- WHEN a name, filename or title already fits its box
- THEN it keeps the same line count, height and width, and the row's number column and chevron keep their geometry

#### Scenario: a wide panel
- WHEN the panel is wide enough that the whole service name fits
- THEN the title stays on one line at the same height and width; a run wider than the panel itself still wraps

#### Scenario: a label that truncates
- WHEN the Next band names an entry whose label is wider than the band
- THEN the label stays one line ending `…`, and the picker's service name still wraps as it did


### R17 — The live header's top corners follow its pin state

The runner's live entry header SHALL wear square top corners (the `.is-stuck` face, painted top radius
0 px) **if and only if** it is pinned: its top at the scrollport's top edge within 0.5 px and its block
still reaching below that edge. A header scrolled out of view above the list is not pinned; a header at
rest in flow keeps its 9 px top radius. Only the live header wears the class, and a header that loses
liveness loses the class in the same paint.

The corner state SHALL be re-evaluated on every path that moves or resizes the list — scroll frames,
state sync, each frame of a centring glide, a crossing morph and a hand block-toggle morph, their
landings, and window resize. The NEXT band's motion guard SHALL NOT suppress it. Under reduced motion
the reconciled state SHALL paint in the same frame. The top pin's own geometry (sticky `top: -4px`,
flush at the edge, z-index), the open-header wash (R14) and a go to's `.offstrip` are unchanged.

#### Scenario: a pinned header wears a flat top after advancing
- GIVEN a live entry deep in a long song with its header pinned at the top edge
- WHEN a screen advance lands and the list rests without a hand scroll
- THEN the header carries `.is-stuck` with 0 px top radius

#### Scenario: a crossing lands an in-flow header with round corners
- WHEN a crossing makes the live header rest in flow below the top edge
- THEN it has no `.is-stuck` class and keeps its 9 px top radius

#### Scenario: a hand toggle above the header reconciles without a scroll
- WHEN an operator opens a block above the pinned live header, with no scroll event
- THEN the corners match the header's new geometry on that paint

#### Scenario: the corners track the pin line during a glide
- WHEN the list glides to re-centre the live row
- THEN on every sampled frame the class matches the geometry — pinned means flat, in flow means round

#### Scenario: only the live header is flat
- WHEN liveness crosses to another entry
- THEN the old live row loses the flat class on the crossing paint and the new live row's own state governs

### R18 — The live header pins at the bottom edge too

The runner's live entry header SHALL also have a bottom-pinned representation. When its bottom reaches
the NEXT band's top edge (`row.bottom > bandRect.top`), a faithful clone of the header — number, name,
verse subtitle, chevron, in the selected face — SHALL stand with flat bottom corners (0 px) and round
top corners (9 px), directly above the band, abutting its measured top with no gap or overlap. At that
boundary the clone covers the real header (one header-height tall, bottom at the band's top), so it
takes over without adding a second band's height. Before that boundary the header is clear and no pin
shows. With no NEXT entry the pin takes the edge itself. A go to's `.offstrip` has no bottom pin.

The NEXT band SHALL be always visible while a next entry exists, regardless of that row's position,
through a list-level slot that is never caged by its live block. To pin even when all entries fit the
viewport, the runner list fills the scrollport (`min-height: 100%`, flex column, slots at the flow
bottom) and its body has no bottom padding, so the band lands flush at the edge in scroll and no-scroll
states alike. Its click and label are unchanged (R15).

The strip's state SHALL be tracked per frame on the same paths as the top state; scrolling the header
back into full view removes the strip on that same frame, and reduced motion paints it instantly.
Clicking the strip SHALL re-centre the live row, keep the current screen and return to following — the
centre control's act (R15) — and SHALL NOT write a different screen to the display state.

#### Scenario: the pin clips at the band, not a row early
- GIVEN a live header above the NEXT band with its bottom still clear of it
- WHEN the list scrolls until the header's bottom touches the band's top
- THEN the faithful clone stands over the real header, abutting the band, with no added height

#### Scenario: one visible header, never a second band
- GIVEN the bottom pin is up
- THEN it covers the departing header — one visible header, never a separate band above it

#### Scenario: the pin stacks above an always-visible NEXT band
- GIVEN a next entry exists, whether or not its row is on screen
- WHEN the list rests or scrolls, including when all entries fit the viewport
- THEN the NEXT band is shown and pinned flush at the edge, and the pin abuts its top with no gap

#### Scenario: scrolling back removes the pin on the same frame
- WHEN the header returns fully into view
- THEN the strip is gone on that frame without a hand scroll

#### Scenario: clicking the pin is the centre act
- WHEN the operator clicks the pinned strip
- THEN the live row glides back to centre, the screen on air is unchanged, and following returns

#### Scenario: reduced motion paints the pin instantly
- GIVEN `prefers-reduced-motion: reduce`
- WHEN the header's bottom reaches the band
- THEN the pin lands in that paint with no stale frame (spec 208)


### R19 — The live header pins at the top as soon as it is clipped

When the runner's live entry header reaches the top edge — its block's top crossing the scrollport
(`li.top <= box.top + 0.5`), while the block still straddles the fold — a faithful clone of its
header (number, name, verse subtitle, chevron, selected face) SHALL stand in a list-level
zero-height slot at the head of the list, flush at the top edge with a flat top (0 px) and the
header's 9 px bottom radius. The clone SHALL take over from the native sticky header at that exact
point: the source row is hidden with `visibility: hidden` while the clone owns the edge, so exactly
one header is painted and no list geometry moves. The same clone SHALL hold once the whole block is
above the fold. A header that loses liveness loses its pin in the same paint, and a go to's
`.offstrip` is unchanged — a service pin during a Go To is pre-existing behaviour, not part of this
requirement (research D006 of spec 248). The state SHALL be reconciled on every path that moves or
resizes the list — scroll, sync, the first paint and every frame of a centring glide, morphs,
landings and resize — and under reduced motion in the same paint. Clicking the pinned copy SHALL
re-centre the live row, keep the current screen and return to following, writing no display state.
(spec 242; boundary and one-header rule modified by spec 248)

#### Scenario: the header reaches the fold
- GIVEN a live entry deep in the service with its block on screen
- WHEN the list scrolls until the header's own top reaches the scrollport edge, while its block still
  reaches below
- THEN one faithful copy of its header stands flush at the top edge with no takeover hop, and the
  source header is hidden so only one is painted

#### Scenario: the whole block clears the fold
- GIVEN the pin already owns the edge
- WHEN the list scrolls until the whole block is above the scrollport
- THEN the same clone stays at the edge, one header-height tall and at 0 px, unchanged by spec 242's
  former takeover boundary

#### Scenario: the real header takes the edge back
- WHEN the block returns to the fold, a crossing changes liveness, or the operator scrolls by hand
- THEN the pin is gone on that frame, the source header is visible again, and the native sticky
  header alone is shown

#### Scenario: the pin tracks the glide per frame
- WHEN the operator clicks the pinned copy
- THEN on every sampled frame the pin's visibility equals the block's geometry (the header-edge
  boundary), the live row glides to the centre, the current screen stays on air and following returns

### R20 — Each entry header names its kind beside the chevron

Every non-break service entry header in the runner SHALL carry one 16px kind mark immediately
left of its chevron — an open book for a passage, a flagged note for a song, a framed play mark
for media, and three rules for text — drawn from the product's own contents-row glyphs on the
same 24-unit grid. The mark SHALL be decorative (`aria-hidden`, no pointer, no accessible name),
SHALL keep the chevron at the row's trailing edge and both 0 px off the centre of the whole row
however far the header wraps, and SHALL travel with any pinned clone of the header. A section
break is a hairline and carries neither mark nor chevron. On the live header, where the chevron
is hidden, the mark SHALL remain at the trailing edge in the live ink. (spec 250)

#### Scenario: a service covers every kind
- GIVEN text, passage, song, media and break entries in one service
- WHEN the runner list renders
- THEN the first four headers each carry one mark of their own beside their chevron, and the
  break carries none

#### Scenario: a header takes several lines
- GIVEN a long media filename or a song title with a Bait line that wraps the header
- WHEN the row lays out
- THEN the mark and the chevron are both centred on the whole row and keep their 10 px gap

#### Scenario: the live header has no chevron
- WHEN an entry is projected and its chevron is hidden
- THEN its kind mark stays at the row's trailing edge in `--ink`, and both pinned copies carry
  the same mark as their source header


### R21 — The dock follows the same service transitions as the projector

The dock SHALL use the projector's data islands and the same pure decision function as the
projector. On a behind service version it SHALL drop its cached payload, re-read the islands and
move its live row to the screen the projector would choose. Its 10 s poll SHALL use the same
cadence as the projector; the same-browser `update` message SHALL refresh it immediately. Only
rows that changed SHALL be repainted, and the dock's current view and browsing position SHALL be
kept. (spec 259)

On fresh data the dock SHALL reconcile the runner list in place by entry key (`data-entry-key`):
an unchanged row SHALL keep its DOM node, its hover and focus, and take no cue; a changed header
SHALL update in place and wear the shared soft flash (`targetFlash`, 1.8 s); an entry whose
screens changed SHALL rebuild only its block's screen rows; an added entry SHALL enter at its
ordered position and a removed one SHALL leave — while the live row, hand-opened blocks, the
scroll offset, the pinned strips and a Go To block's rows stay as they were. A re-read of the
service the dock shows SHALL land in place in the browsing state too (the shown service not on
air) and SHALL write no display state then. The shared decision SHALL treat a text entry whose
text is unchanged but whose screen layout changed as a layout change: the live place lands on the
new screen that holds the first line of the screen that was on air (a rest stays a rest), never
on the trailing rest by a carried offset. (modified 2026-12-31 by `323-dock-download-progress`)

The 10 s poll was paused briefly in 1.37.19 and restored in 1.37.20 (ITEM-282 retracted): the
reported freeze came from the projector's empty stage, not from either surface.

#### Scenario: an add elsewhere
- WHEN a new entry is added while a row is live
- THEN the new row appears in its ordered place and the live row and screen stay put

#### Scenario: a title-only edit
- WHEN only the live entry's title changes
- THEN the dock repaints that row and keeps the current screen

#### Scenario: a content edit or deletion
- WHEN the live entry's content changes or the entry disappears
- THEN the dock starts that entry at its first screen or falls back to the previous projectable
  entry, exactly as the projector does

#### Scenario: a title is edited elsewhere
- WHEN one entry's title is edited and the dock re-reads
- THEN that header row updates in place and flashes with the shared soft flash, every other row
  keeps its DOM node and no unchanged row flashes

#### Scenario: the same data is re-read
- WHEN the re-read brings the same service data while a row is hovered and a block is open
- THEN every row keeps its DOM node, the block stays open, hover stays, the scroll offset is
  unchanged and no row flashes

#### Scenario: a text entry's screens are merged
- WHEN screens 1 and 2 of a text entry are merged and the dock (or the projector) re-reads
- THEN the dock's screen rows show the merged screen and the removed screen's row is gone, the
  entry's header row keeps its node, and the projector on that entry lands on the screen that
  holds the lines that were on air

### R22 — A note is a real step in the runner

A note entry SHALL be a step in the runner like every other entry: its header carries the
16px folded-page kind mark beside its chevron and shows the note's full text, wrapping at its
box; its block lists its one Rest row. Stepping onto it makes it the live entry — marked,
centred while following — and the sticky Next band names it before the step and the following
entry after it. Its header remains a disclosure control that projects nothing; its Rest row
remains the only projection path from its block, keeping the eye's flag on an item click.
(spec 287)

#### Scenario: stepping onto a note
- WHEN the operator advances from the previous entry's last screen
- THEN the note becomes the live entry, its Rest row is the live row, and following centres it

#### Scenario: the note is named before the step
- WHEN the entry before a note is live
- THEN the Next band shows the note's text on one truncated line

#### Scenario: the header is not a projection
- WHEN a non-live note's header is clicked
- THEN only its block toggles, and the display state does not change


### R23 — A media entry tells whether its file is here, downloads without being live, and the sweep of stale screens

Every media entry in the dock runner SHALL carry a download-state mark in its header row, live or
not, trailing beside its 16 px kind mark: **available** (the file is in this computer's companion
library), **available online** (not local, listed by the cloud manifest), **not available**
(neither), **downloading** (an active transfer or a pending automatic download — with the
transfer's percentage when its size is known, indeterminate when it is 0), **failed** (the last
transfer failed with no retry pending, the error in its title), and **unknown** while the
companion has not answered or is unreachable — never not available then. The mark's glyph SHALL
be `aria-hidden`; its state in words SHALL be the mark's accessible name and title. A poll that
advances the transfer's `bytes_done` SHALL move the mark in place, the row never rebuilt;
completion SHALL turn it available without a refresh, and a cancelled transfer SHALL return it to
its previous state. The dock SHALL auto-download every media entry's file of the open service
regardless of which entry is live: the manifest's whole hash set synced to the companion
(`/v1/auto-downloads/sync`), each non-local eligible file's download permission fetched
(`/media-library/cloud/<sha>/download/`) and an automatic companion transfer started once; the
companion's own scheduler retries until the file is in the library or is no longer available
online. The marks' companion poll SHALL run at 2 s only while a media entry is unsettled (a
download active or retrying, or unknown) and SHALL NOT run while the page is hidden; the picker
carries no mark. The overlay and the media source SHALL resolve what they paint through the
shared decision against the payload they last painted, never by indexing the fresh screens with
the stored screen number; the reading shell SHALL broadcast the same-browser `update` message on
every save (an entry, a screen-break or mode save, a verse edit); and a surface that corrects
the live screen SHALL write the corrected screen to the browser-local state. (spec 323)

#### Scenario: a media entry at rest
- WHEN a media entry's file is in the companion library, or only online, or in neither, or the companion is unreachable
- THEN its header row shows available, available online, not available, or unknown respectively

#### Scenario: the download advances
- WHEN a poll advances the transfer's `bytes_done`
- THEN the mark's ring and its label move in place on the same row node

#### Scenario: every media entry downloads
- WHEN the open service holds several media entries, none local, all online, and none is live
- THEN each file's automatic download is asked of the companion once and the marks read downloading

#### Scenario: screens merge while a surface is on a removed screen
- WHEN a text entry's screens are merged while the overlay (or the media source) is on air on a removed screen
- THEN it paints through the shared decision — never the screen the raw index now names

#### Scenario: a reading save reaches the same-browser surfaces
- WHEN the reading shell saves a change to the on-air service
- THEN the `update` message is broadcast at once and the surfaces re-read without waiting for the poll
