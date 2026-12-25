# overlay

**capability**: `overlay`
**last folded**: 2026-12-13
**slices**: `287-operator-note-entry`, `314-obs-media-source`, `211-overlay-turn-hang`, `195-hotfix-batch`, `187-keyboard-parity`, `185-dock-goto`, `183-overlay-text-wrap`, `180-overlay-text-styles`

The OBS browser source: what the stream shows the congregation while a service runs. It is a listen-only page — the
dock drives it and the projector shows the room the same screens — so everything here is what the page *paints* from a
state it does not own. This file starts at spec 180; the caption it inherits was written by spec 119 and is recorded
as folded behaviour from here on.

### R1 — The overlay paints from the display state alone, and carries no control

The overlay SHALL render from the browser-local display state — `{service, screen, on, translation, goto}` — pushed by
the dock over its channel, and SHALL carry no control, no focusable element and no chrome of its own. A page opened with
no state SHALL paint nothing. A state that names a go to SHALL paint it instead of the service's screen: a song as the
caption, a passage as the quotation card, in the edition the go to shows — the page fetching the words itself from
`/projector/goto/*` and painting nothing while the go to is blank, hidden or gone. A page opened or reloaded mid-go to
SHALL paint the go to, and a go to that names **no service** SHALL be painted the same way — the
card comes from the go to's own payload, and `back` from it SHALL leave the stage painting nothing.
(spec 180, extended by specs 185 and 187)

#### Scenario: nothing is on air
- WHEN the overlay loads with no display state
- THEN the stage is empty and nothing in the page can take focus

#### Scenario: the dock hides the words
- WHEN the display state goes `on: false`
- THEN the words leave the stage once their exit ends, and the page keeps its place in the layout

#### Scenario: a go to comes on air
- WHEN the state's `goto` names a song or a passage
- THEN the stage paints the caption or the card that kind already uses, and the reference it names

#### Scenario: a go to with no service
- WHEN the state carries a go to and `service: null`
- THEN the caption or the card is painted from the go to, and after `back` the stage paints nothing

#### Scenario: the go to ends
- WHEN `goto` returns to null
- THEN the service's screen named beside it is painted again

The overlay fetches its service's screen and entry data once per service and caches it; a saved change SHALL
reach it anyway. A re-read message (`update`) SHALL drop that cache before the re-read, and — because OBS is
its own browser, separate from the one editing the service — the overlay SHALL also re-read the service's
data on a timer while a service is on air, only while the page is visible, and repaint only when the words
changed. (spec 165's cache; invalidation added by spec 195)

#### Scenario: an entry edited in another browser
- WHEN a service is on air and one of its entries is edited in the editing browser
- THEN within one poll interval the overlay repaints the screen it is showing with the new words, with no reload

#### Scenario: the words did not change
- WHEN the re-read returns the same screens
- THEN nothing repaints

### R2 — A song screen paints the caption

A screen belonging to a `song` entry SHALL paint the accepted lyric caption: one block of white text at weight 800,
an eight-way black outline that scales with the type, no fill, no border, no heading, centred at the caption's 5 %
inset. A lyric line wider than that box SHALL break at its own edge rather than being painted past it, keeping the
caption's centring and its balanced lines. The rest size SHALL be **5 % of the stage height** (`5cqh`), so the type
keeps its proportion on any source size. A block that would grow past two visual rows SHALL instead shrink its
`font-size` only, per paint, by 4 % of the rest size per step (exactly 15 steps from 5 % to 2 %), never below
**2 % of that same height** — until the whole block fits two
visual lines; a screen that already fits SHALL paint at the rest size. At the floor a block that still cannot fit
two rows SHALL stop there and land as it lands. (spec 180, carrying spec 119; wrap folded by spec 183; two-line cap
added by spec 195; height-bound scale added by spec 202)

#### Scenario: a two-line lyric at 1080p
- WHEN a song screen with two lines is on air at 1920×1080
- THEN the caption paints 1728×151.2 at (96, 874.8), 54 px, weight 800, transparent fill

#### Scenario: the rest follows the stage height
- WHEN the same lyric is on air at 1280×720
- THEN the caption's font reads 36 px — 5 % of the stage height, not a share of its width

#### Scenario: a lyric that would wrap
- WHEN a lyric line is long enough to wrap at the rest size
- THEN the type shrinks by 4 % of the rest size per step so the block paints at most two visual lines, never below 2 % of the stage height,
  the look (weight, outline, inset, centring) unchanged

#### Scenario: the next screen is fitted on its own
- WHEN the caption steps from a fitted lyric to one that fits at the accepted size
- THEN the sheet's size governs again — no fit carried over

#### Scenario: a lyric the floor cannot save
- WHEN even at 2 % of the stage height the block would exceed two visual lines
- THEN the type stops at that floor and the block lands as it lands — the accepted edge

#### Scenario: the entry's title is not painted
- WHEN the song entry carries a citation such as `KJ 152 Bait 1`
- THEN the caption paints the lyric only — never the citation

#### Scenario: a lyric with no space in it
- WHEN a lyric carries a 66-character run and is on air at 1920×1080
- THEN it shrinks to 23.76 px and draws 1 row inside the 1728 px box, 33.27 px tall, with no ink past the box
  (2,035.20 px past it before spec 183; 5 rows at 403.19 px before spec 202)

### R3 — A passage screen paints a quotation card

A screen belonging to a `passage` entry SHALL paint a centred card at the caption's inset: the screen header's first
line as a kicker, its remaining lines as an italic title, a hairline, then the verse. With no header the card paints
the words alone — no empty kicker, no orphan hairline. The card hugs its content between 34 % and 90 % of the frame
width, keeps a rounded `.32em` corner and a near-opaque dark fill, and its words carry no outline. A kicker, a title or
a verse line wider than the card's content box SHALL break at that box's edge instead of being painted past it, and the
card grows taller by the rows the wrap adds. (spec 180; wrap folded by spec 183)

#### Scenario: a passage with a reference and a verse title
- WHEN the screen header is `Matius 5:3` over `Kesembuhan pada hari Sabat`
- THEN the kicker reads `Matius 5:3`, the title reads `Kesembuhan pada hari Sabat`, and the verse sits under a hairline

#### Scenario: a passage with the reference only
- WHEN the screen header is a single line
- THEN the kicker paints alone and no title element or extra hairline is emitted

#### Scenario: a long verse
- WHEN a 467-character verse is on air at 1920×1080
- THEN the card takes the frame's 90 % measure before it grows taller

#### Scenario: a verse title with no space in it
- WHEN the title is one 126-character run and the card is on air at 1920×1080
- THEN the title draws 3 rows under the reference, the card 1728×364.03, and no ink sits past the card (207.39 px past
  it before spec 183)

### R4 — A liturgy screen paints a script panel

A screen belonging to a `text` entry SHALL paint a left-aligned panel at the same inset, carrying the entry's title
as its kicker when the screen has one, and the screen's lines as turns: the leader's quieter than the congregation's,
a joined line between the two. The panel is its own object — no centring, an almost square `.08em` corner, a bar on
its leading edge, and enough left padding to clear that bar. A turn or a title wider than the panel's content box SHALL
break at that box's edge instead of being painted past it, and the panel grows taller by the rows the wrap adds. (spec
180; wrap folded by spec 183)

#### Scenario: a titled liturgy turn
- WHEN a text screen titled `VOTUM, INTROITUS, DOA` carries a leader line and an `J. Amin.` answer
- THEN the panel paints 1555×201 at (182, 825) with the title above the turns, left-aligned, bar on the left

#### Scenario: the stored case, with no title
- WHEN a text screen carries no header
- THEN the panel paints 1553×145 with no kicker, no title and no hairline

#### Scenario: a single short answer
- WHEN the screen holds one three-word answer
- THEN the panel keeps its 34 % floor rather than collapsing to a chip

#### Scenario: a turn with no space in it
- WHEN a body line reads `a very <120-character run> untitled text` and is on air at 1920×1080
- THEN it draws 3 rows inside the 1728 px panel with no ink past it (710.45 px past it before spec 183), and a marked
  row wraps its words column under the mark's column
- AND a 64-character entry title at `.5em` still measures one row, because the panel grows to hold it

### R5 — A speaker mark sits in a column of its own

A liturgy line that carries a speaker mark SHALL paint the mark in its own column and the words beside it, and the
marked lines of one screen SHALL share one column sized by the widest of them, so every wrapped row and every line
begins at the same x — whatever the mark's width, `L.` or `Pelayan :`. The screen data SHALL carry the mark and the
words beside the full line the projector paints. An unmarked line with a non-empty voice on that screen SHALL begin
its words at the same column and gap, painting no mark and keeping the voice and colour it already carries; a
wrapped continuation SHALL keep every row at that x and its ink inside the plate. On a screen with no marked line
it SHALL stay flush at the plate's content edge. (spec 180, 211)

#### Scenario: a long turn wraps
- WHEN a leader line longer than the panel wraps to three rows
- THEN every row starts under the words, not under the mark

#### Scenario: two marks of different widths
- WHEN one screen carries `P:` and `P + K:`
- THEN both lines' words begin at the same x, the column sized by `P + K:`

#### Scenario: the turn continues on an unmarked line
- WHEN a marked leader line is followed by a line with no mark that carries the leader's voice
- THEN the second line's words begin at the marked line's words x, with no mark painted, and its voice
  and colour are unchanged
- AND a wrapped continuation keeps every row at that x, while a screen with no mark keeps such lines
  flush at the plate's content edge

### R6 — Blank, media, break and released screens paint nothing

A screen that is the built-in rest, a section break, or a media payload SHALL paint nothing, and `hide` or `release`
SHALL empty the stage. No object survives a rest. (spec 180) This rule governs the caption overlay; service media
paints on the separate media source (R9), never here. (spec 314)

#### Scenario: the rest after a verse
- WHEN the entry's trailing blank is on air
- THEN the stage is empty once the exit ends

#### Scenario: an image is projected
- WHEN a media screen is on air
- THEN the overlay paints nothing; the projector shows the image

### R7 — Text arrives and leaves, and a step morphs the panel

A caption or a panel SHALL arrive over 180 ms — fading in while rising, on `cubic-bezier(.4, 0, .2, 1)` — and leave
over 120 ms as it fades and sinks, after which the stage is empty. When consecutive screens of one entry are both
panels, the panel SHALL keep its place and morph its own box from the old measure to the new one over 180 ms with the
words resolving inside it, rather than re-entering; a caption simply swaps its words. A machine asking for reduced
motion SHALL get a cut. (spec 180)

#### Scenario: a passage goes on air
- WHEN a passage screen replaces nothing
- THEN the panel fades in over 180 ms while rising 18 px and growing from 97.5 %

#### Scenario: the next verse
- WHEN the next screen is the same entry's next verse
- THEN the panel keeps its place and its box moves to the new measure; nothing fades out and back

#### Scenario: the display blanks
- WHEN the screen becomes the entry's rest
- THEN the panel leaves over 120 ms and the stage is empty afterwards

#### Scenario: reduced motion
- WHEN the machine asks for reduced motion
- THEN the same changes paint and clear with no animation

### R8 — A flip repaints the heading and the words together

When the operator flips the edition, the plate SHALL paint the shown edition's header as its heading and its line as
the body, both changing together. (spec 180)

#### Scenario: flipping to the Simalungun edition
- WHEN `T` is pressed on a passage that carries a second edition
- THEN the kicker names the other edition and the body is that edition's verse

#### Scenario: flipping with no second edition
- WHEN `T` is pressed on a screen with no other edition
- THEN the plate repaints unchanged

### R9 — The media source holds the dock's last media entry

A second listen-only browser source, placed only in media scenes, SHALL paint the last media entry the dock
pointed at — image, PDF, deck or video bytes from the local companion by verified identity — and SHALL hold it,
paused if it was playing, across songs, text and Go To detours, which it ignores. Each media entry SHALL remember
its page, video position and (images/PDFs) fit and pan in the OBS browser profile; returning to an entry SHALL
restore its frozen frame or page and SHALL NOT resume playback, which is always the operator's play press in the
dock transport. Becoming active (Studio Mode preview) or reaching program SHALL restart a held video from the
beginning; leaving both SHALL pause and rewind. Decks and video SHALL always paint contain-fit; images and PDFs
SHALL paint at the entry's remembered fit (contain, width or height), panned by the dock's D-pad while a
direction is held and stopping dead on release, the pad row present only while the current fit
overflows. While the held entry's bytes load the source SHALL paint a loading placeholder; unavailable
bytes SHALL paint an error placeholder; at a rest row it SHALL paint an empty washed-logo placeholder
over the held entry. While a video is playing, any
dock navigation that would move the live entry SHALL prompt first; confirming pauses the video in place
(position remembered) and switches. (spec 314)

#### Scenario: prepared before the transition
- WHEN the dock points at a media entry while a camera scene is on program
- THEN the media scene in preview already shows that image, page or clip, and cutting to it reveals it with no loading state

#### Scenario: a misclicked song entry
- WHEN the dock pointer moves from a playing video to a song entry
- THEN the video pauses on its frozen frame in the media source, and clicking back shows the same frame, still paused

#### Scenario: scene entry restarts a clip
- WHEN the held video's scene becomes active in preview, or reaches program
- THEN the clip restarts from the beginning and plays

#### Scenario: the file under a held entry is replaced
- WHEN the entry's bytes change mid-service and the source re-reads
- THEN the new bytes take over without a refresh, that entry's remembered state reset

#### Scenario: bytes not on this computer
- WHEN the held entry's file is neither local nor downloadable
- THEN the source paints the error placeholder while the dock fetches silently in the background

### R10 — A note paints nothing

A screen belonging to a note entry SHALL paint nothing on the overlay, at any position in the
service: the stage stays empty for the note's step, and the screens before and after it paint
exactly as they do for every other kind. (spec 287)

#### Scenario: the note is live
- WHEN the display state names a note's screen
- THEN the overlay stage is empty

#### Scenario: the following entry paints again
- WHEN the operator steps from a note to the next entry
- THEN that entry paints on the overlay as it always does
