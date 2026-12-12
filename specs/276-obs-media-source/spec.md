# Feature Specification: Show service media in the OBS media scenes

**Slice**: `specs/276-obs-media-source`
**Branch**: `feat/276-obs-media-source`
**Created**: 2026-12-11
**Status**: Accepted at gate 1, 2026-12-12
**Input**: "i wanna add a feature to display the media in obs source" — settled
in design conversation with the owner, 2026-12-11 (see Clarifications).

This slice adds a **second OBS browser source**, for media, beside the caption
overlay. Today media entries are invisible on the livestream: the overlay
paints nothing for them (`overlay/R6`: "a media payload SHALL paint nothing …
the projector shows the image"), and the projector that does render them runs
in Chrome on the room computer, driven by a different operator from the one
running OBS to YouTube. The owner's setup is preset scenes — main camera with
lyrics, podium camera, and media scenes (side-by-side and corner-camera) — run
from the OBS dock in Studio Mode, with slides and images prepared *before*
the transition into a media scene, never loaded on air.

The new source therefore exists only in the media scenes, follows the media
entry the dock last pointed at, and holds it across songs and text. It is
driven from the dock's existing transport row — page strip, play/pause/stop,
and for images and PDFs a fit toggle and pan joystick — with no new dock, no
changes to the entry list or expanded entries, and nothing configured in any
source URL. Bytes come from the on-machine companion by entry identity, as
the projector's loaders already fetch them.

The slice does not change the caption overlay or its R6 rule for text
screens, the room's Chrome projector or its fit/pan behaviour, audio-only
entries, or the two-computer operation: preparation, the Saturday download
ritual, and mid-service uploads (from a phone, via the companion-free upload)
keep today's shapes, and coordination between the two operators stays human.

## User Scenarios & Testing

### US1 — Media is prepared in the media scene before the transition (P1)

**Why this priority**: it is the request. A presenter mid-service must be able
to have the right image, page, or deck already rendered where the audience
will see it the instant the scene changes — prepared during singing or
preaching, checked in Studio Mode preview, revealed by the transition.

**Independent Test**: point the dock at a media entry while program shows a
camera scene; open the media scene in preview and observe the correct
image/page/clip; transition to program and observe it instantly, with no
loading state on air and no other scene disturbed meanwhile.

**Acceptance scenarios**

1. **Given** the dock points at an image entry and the media scene is in
   preview, **When** the operator looks at preview, **Then** the image is
   painted contain-fit in the media source; **And** program is unchanged.
2. **Given** the dock points at a PDF or deck entry, **When** the media scene
   is previewed, **Then** the remembered page is painted; **And** the dock's
   page strip names that page as current.
3. **Given** the dock pointer moves from a media entry to a song or text
   entry, **When** the media scene is rendered (preview or program), **Then**
   the held media stays painted; **And** the caption overlay paints the
   song/text as today.
4. **Given** no media entry has been pointed at in this service, **When** the
   media source renders, **Then** it paints nothing (transparent).

### US2 — A cued video plays by scene, resumes by hand, and cannot be navigated away from silently (P1)

**Why this priority**: video is in the owner's confirmed scope, and its
mistakes are the visible ones — a clip starting late, mid-clip, or vanishing
under a misclick plays to the home audience exactly as made.

**Independent Test**: cue a video entry, preview the media scene (clip starts
from the beginning), pause it from the dock, step the dock to a song and
back (frozen frame at the paused position), press play (resumes there); then,
while it plays, attempt to step away by row click and by the transport
arrows and observe the confirmation prompt both times.

**Acceptance scenarios**

1. **Given** a video entry is held and the media scene becomes active in
   preview, **When** it becomes active, **Then** the video restarts from the
   beginning and plays; reaching program likewise restarts it from the
   beginning.
2. **Given** a video is playing and the operator (by any method: entry click,
   prev/next, strips, recenter, Go To selection, back to the service list)
   attempts to move the dock pointer, **When** the move is attempted,
   **Then** the dock prompts before switching; confirming pauses the video
   (position remembered) and switches; cancelling or Escape leaves both the
   pointer and the playback untouched.
3. **Given** a video was paused by a confirmed switch and the operator points
   the dock back at its entry, **When** the entry becomes live again,
   **Then** the frozen frame at the remembered position is shown and playback
   does not resume until the operator presses play in the transport row.
4. **Given** the media scene leaves both preview and program, **When** it
   becomes inactive, **Then** the held video pauses and rewinds to the
   beginning.
5. **Given** the live video entry, **When** the operator presses stop in the
   transport row, **Then** playback pauses and the remembered position is
   forgotten (next play starts at the beginning); pause alone keeps the
   position.

### US3 — Images and PDFs fit and pan under the operator's hand; updates arrive without a refresh (P2)

**Why this priority**: presenting a tall PDF page or a wide banner image
inside a fixed source box needs fit choice and scroll; without them the
streamed page is cropped or shrunk unreadably. The live-update half is what
makes the source trustworthy mid-service, when files arrive by WhatsApp and
are uploaded from a phone.

**Independent Test**: with a tall PDF page held, toggle fit to width, scroll
to the bottom with the joystick, step to another entry and back (same fit,
same scroll), and toggle back to contain (pad row gone); then, mid-service,
upload a new image entry from a phone and observe it appear in the dock and
become cueable on the source without refreshing any page.

**Acceptance scenarios**

1. **Given** a held image or PDF page taller than the source box, **When**
   the operator toggles fit to width, **Then** the content fills the width
   and overflows vertically; **And** the joystick row morphs in above the
   transport row.
2. **Given** the joystick row is shown, **When** the operator holds the nub
   displaced downward, **Then** the content scrolls down at a speed
   proportional to the displacement, clamped at the overflow edge; releasing
   springs the nub to centre and stops the scroll dead.
3. **Given** fit shows no overflow (contain, or a page whose aspect fits),
   **When** the entry or page is shown, **Then** no joystick row is present.
4. **Given** a new media entry is saved to the live service (companion-free
   upload from any device), **When** the dock's next poll lands, **Then** the
   entry appears in the runner; pointing the dock at it loads its bytes from
   this computer's companion — fetched automatically if not yet present —
   and the source paints it, all without refreshing a page.
5. **Given** the file under a held entry is replaced mid-service, **When**
   the source's next poll lands, **Then** the new bytes replace the held
   content at that entry's remembered page where the family allows, with
   playback state reset for video (paused at the beginning).

### Edge Cases

- **When** the operator misclicks another *media* entry and immediately
  clicks back, **Then** the wrong media may show for a glimpse; this is
  accepted by the owner and no debounce is specified (Clarify, 2026-12-11).
- **When** a held entry is deleted from the service, **Then** its remembered
  state is forgotten and the source paints nothing until another media entry
  is pointed at.
- **When** the file's bytes are neither local nor available online, **Then**
  the source shows the error placeholder with the failure's message
  (FR-005/FR-006/FR-020); the transport row narrates no byte state.
- **When** Escape is pressed during the switch prompt, **Then** the prompt is
  dismissed and playback continues (FR-010).
- **When** a Go To detour is on air, **Then** the media source keeps holding
  its media entry unchanged; the detour belongs to the caption overlay and
  the projector (Assumptions).
- **When** the video ends while held and playing, **Then** its last frame
  stays painted; pressing play restarts it from the beginning, as pausing at
  the end otherwise behaves (Assumptions).
- **When** the source box is resized in OBS, **Then** fit and pan re-clamp to
  the new box on the next paint, as the projector's fit does.
- **When** browser storage refuses writes, **Then** per-entry memory is
  best-effort for this session, as saved state already is elsewhere.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A listen-only media browser source page SHALL exist beside the caption overlay, transparent, with no controls, focusable elements or chrome of its own; it SHALL paint its held media whenever OBS renders it and nothing otherwise. | `new: overlay` |
| FR-002 | The source SHALL follow the last media entry the dock's display state points at (by entry identity), holding that entry across non-media entries and Go To detours, which it SHALL ignore. | `new: overlay` |
| FR-003 | Each media entry SHALL remember its display state in this browser profile: PDF/deck page, video position, and (images/PDFs) fit and pan. Remembered state SHALL reset when the entry's file identity changes or the entry is deleted, and pan SHALL reset on page change. | `new: overlay` |
| FR-004 | Returning the dock pointer to a held entry SHALL restore its frozen frame or page; video playback SHALL NOT resume on re-selection — resume is always the operator's play press (FR-009), except the scene-entry restart of FR-008. | `new: overlay` |
| FR-005 | Bytes SHALL come only from the local companion under the entry's verified identity, reusing the projector's loaders (a direct media-element stream from the companion URL is refused by Chromium's media pipeline — octet-stream + nosniff — verified live 2026-12-12); unavailable bytes SHALL paint transparent — never a spinner, icon or error — on the source. | `new: overlay` |
| FR-006 | When the live media entry's bytes are not local but are eligible online, the dock SHALL fetch them through the existing manifest/auto-download machinery (silently — no byte-state text in the transport row, by owner call); the source SHALL paint the content once local, without a refresh, and its placeholders (FR-020) are the only byte feedback. | `new: overlay` |
| FR-007 | Video SHALL always paint contain-fit, loaded paused at its remembered position (the beginning the first time). | `new: overlay` |
| FR-008 | When the held video's source becomes active (preview entry) it SHALL restart from the beginning and play; when the program scene changes while the source is active it SHALL likewise restart from the beginning and play; when the source becomes inactive in both it SHALL pause and rewind. This behaviour is conditional on the Plan Phase 0 spike (Assumptions): if the events or unmuted programmatic playback are unavailable on the projector machine, scene-entry restart drops away and the dock's play press (FR-009) is the only start — the rest of the slice is unaffected. | `new: overlay` |
| FR-009 | The dock transport row SHALL offer one play/pause toggle button and a separate stop button for the live video entry, icon-only: the toggle's glyph morphs between play and pause and its face follows the action it offers (primary while offering play, outline while offering pause, spec 266 faces); stop is the danger face. Play resumes from the remembered position, pause keeps it, stop forgets it (rewind). The pad row SHALL host a seek slider for the live video entry — position/duration readout, thumb following the published position when not dragged, committing a seek on release. These controls SHALL be live whenever the live entry is that video, whether or not its scene is in preview or program. | `new: overlay` |
| FR-010 | While the held video is playing, any dock navigation that would move the live entry — entry click, prev/next, strips, recenter, Go To selection, back to the service list, Hide (the eye stop button, incl. its Space key) and Go To stepping — SHALL prompt first, styled and behaving like the reading page's confirmations in dock tokens (centred card over a dimmed layer, title + lead, actions packed right), except that Enter is swallowed like every other key while the prompt is up so no stray press can confirm; Escape or a scrim click stays. Confirming (the Pause & switch button) SHALL pause the video (position remembered) and switch, cancelling SHALL leave pointer and playback untouched. The guard lives in the dock only. | `new: overlay` |
| FR-011 | Images, PDFs and decks SHALL paint contain-fit by default. Decks SHALL always contain-fit: no fit toggle, no pan, whatever the projector allows. | `new: overlay` |
| FR-012 | For PDF and deck entries the transport row's contextual slot (the bait strip's place) SHALL show a page strip that scrolls sideways with the bait fades and centres the current page chip like the bait strip; tapping a page SHALL paint that page and become the entry's remembered page. The transport prev/next arrows (and plain arrow keys) SHALL move pages within a live PDF/deck entry, stepping screens only at the page boundaries. | `new: overlay` |
| FR-013 | For image and PDF entries the transport SHALL offer an icon-only fit toggle at the start (left) of the transport row, cycling contain → width → height → contain. Its glyphs SHALL be the owner's directional set — four diagonal arrows pointing outward to the corners for contain, left-and-right arrows for width, up-and-down arrows for height — morphing between modes; the entry's fit SHALL be remembered (FR-003). The toggle SHALL also be bound to the dock's fit shortcut — `T` while an image or PDF entry is live, mirroring the projector's contextual `T` (spec 158) — and SHALL be listed in the dock's keyboard menu (keysheet). | `new: overlay` |
| FR-014 | The transport SHALL have a second row, directly above it and below the next-entry strip, as part of the transport block: for images/PDFs it contains only a D-pad of four hold-to-pan buttons (up/down/left/right), centred horizontally and carrying no text labels, appearing — morphing in — only while the current fit overflows; for video entries it contains the seek slider (FR-009) instead. Holding a direction button SHALL pan at full rate in that direction, clamped at the edges (a direction at its travel end SHALL be disabled); releasing SHALL stop dead. The pad is mouse/pointer-only; no keyboard binding. | `new: overlay` |
| FR-015 | Pan SHALL clamp to the measured overflow on each axis (natural size scaled by the current fit against the source box; overflows under 2px ignored). Changing fit SHALL recenter the pan; neither fit nor pan SHALL be offered for decks or video. | `new: overlay` |
| FR-016 | Overflow and pan detection SHALL be recomputed on load, page change, fit change and source resize, from the same scaled-size arithmetic the projector's fit uses. | `new: overlay` |
| FR-017 | The dock SHALL gain no new panel and no section; the entry list and expanded entries SHALL be unchanged. Media controls SHALL exist only in the transport rows (main row contextual slot, plus FR-014's conditional row). | `new: overlay` |
| FR-018 | The main transport row's navigation (prev/next entry) SHALL keep its current meaning for every entry kind, except that within a live PDF/deck entry the arrows move pages first (FR-012); the contextual slot SHALL show verses for songs and the edition chip for passages exactly as today, and media controls only while a media entry's own screen is live. While any entry's rest row is live — its trailing blank, or a song bait's rest, in the service or in a go to — the contextual slot SHALL reset to neutral: no bait strip, edition chip, page strip, fit toggle, video transport or pad row paints or presses, a held D-pad direction or seek drag stops dead, and Space/`T` keep their non-media meaning; the prev/centre/next navigation is unaffected, and stepping back to a screen restores that entry's controls with its memory intact. While a media entry is on air (its rest row included) the eye (hide) control SHALL be disabled — media entries cannot be hidden — and on a live video screen Space SHALL toggle play/pause instead of hide/show, listed in the Media group of the dock's keyboard menu alongside the fit shortcut. | `new: overlay` |
| FR-019 | Entry and file changes SHALL propagate without refreshing any page: the source SHALL resolve its held entry by identity on the same ≤10 s re-read the overlay uses, and the dock SHALL keep its existing freshness poll, so new entries appear and replaced files take over on the held source. | `new: overlay` |
| FR-020 | The source SHALL paint a fullscreen placeholder instead of a blank page: **empty** (nothing held, the held entry at rest, or the display hidden), **loading** (bytes in flight), and **error** showing the failure's message; placeholders SHALL morph in and out. | `new: overlay` |

### Key Entities

- **Media source** — the new listen-only browser page (`/obs/source/media`
  proposed; route settled at Plan). Holds one entry at a time; reads the
  display state and its own per-entry memory; writes nothing back except
  playback/page/fit/pan memory and any publish-back the dock's strip needs.
- **Held entry** — the last media entry (`ServiceEntry` kind media) the dock
  display state pointed at, identified by service + entry identity (never a
  SHA snapshot), resolved to current bytes through the projector islands.
- **Per-entry media memory** — browser-profile record keyed by entry
  identity: `{page, video_position_s, fit, pan_x, pan_y}`. Reset rules in
  FR-003. Shape and storage key are Plan details.
- **Transport media controls** — the dock transport row's contextual slot
  (page strip, fit toggle, play/pause/stop, byte state) and FR-014's
  conditional pad row. The dock remains the only control surface.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A pointed-at image, PDF page or deck page is visible in the media scene's preview before any transition, and on program immediately at the cut with no loading frame. | Manual in OBS Studio Mode against the live preview (dock + source + companion), recorded in `converge.md` as `manual` with steps; the same assertions automated where the page alone suffices (E2E). |
| SC-002 | A misclicked song entry freezes (not blanks or rewinds) a playing video; clicking back and pressing play resumes at the paused position. | E2E (`tests/e2e/test_obs_media_source.py`): drive display state through the dock, assert the source holds the frame and position across the detour. |
| SC-003 | Scene-entry restart: preview entry and program entry each restart the held clip from 0:00; no gesture in the page is needed. | Spike result recorded at Plan (real OBS), plus E2E dispatching the OBS events to the page both ways. |
| SC-004 | No navigation method moves the pointer away from a playing video without the prompt; confirm pauses in place, Escape never switches. | E2E over each method named in FR-010 (click, arrows, strip, recenter, Go To, back). |
| SC-005 | Fit-to-width on a tall page overflows vertically only; joystick hold scrolls proportionally and stops dead on release; toggling back to a non-overflowing fit removes the pad row. | E2E geometry assertions on the source page (sizes, transforms, row presence) at two box aspects. |
| SC-006 | A mid-service companion-free upload becomes visible in the dock and paintable on the source with no page refresh, newcomer bytes fetched by the dock reconcile. | E2E with the fake-R2 harness of spec 273 extended to the dock path; entry visible within one poll cycle (≤10 s + request). |

## UI/UX

The preview is the static page at
`specs/276-obs-media-source/preview/index.html`, assembled from the real dock
markup and stylesheets (`obs_dock.html` transport classes, `tokens.css`,
`obs-dock.css`) with the slice's markup added in place, every state above
reachable by hand. It is static, and that is a named gap: this slice changes
what fetches (companion bytes, projector islands), which a static page cannot
show (SDD-06). Fetching behaviour is therefore verified live at
Implement/Converge and by the Plan Phase 0 OBS spike; gate 1 judges layout,
states, motion and the fit/pan math. The chat mockups drawn during the design
conversation (2026-12-11) are *not* the preview.

Measured from `obs-dock.css` at preview build:

- **Layout / position**: entry list and expanded entries unchanged. Main
  transport row: the icon-only fit toggle at the row's start (left, image/
  PDF only), then the contextual slot (`baits`, flex `1 1 auto`) showing
  page chips (PDF/deck), byte state (image/PDF) or icon-only
  play/pause/stop (video), then navigation (`navpair`/`navbtn`) unchanged
  at its end. The transport block pads `12px 14px 14px` with `10px` gaps;
  FR-014's pad row sits directly above the transport row, below the
  next-entry strip, pad only and horizontally centred, with no text.
- **Size / spacing**: chips are the existing `transchip`/`bait` geometry —
  `34px` high, `9px` radius, `8px` strip gaps, bait `min-width 32px`, chip
  type `650 11px` with `.08em` tracking; the icon-only fit toggle is a
  square `34×34px` (the `navbtn` box), not a text chip; the bait strip scrolls sideways
  with masked edges when long, which the page strip inherits unchanged
  (long decks scroll, never wrap). The joystick pad is `56×56px` with a
  `20px` nub and `18px` travel radius (preview values; tuning is a
  Converge-pass judgement, not a gate-1 fork).
- **Colour / typography**: dock tokens only (`obs-dock.css`); no new colours.
  Fit toggle and video transport are icon-only (glyphs in the dock's own
  `navbtn`/`transchip` idiom, state in `title`/`aria-label`). The fit glyphs
  are the owner's directional set (FR-013): diagonal-out arrows for contain,
  left/right arrows for width, up/down arrows for height, thin (1.8)
  strokes at 18px spread corner-to-corner so the four contain arrows stay
  separate and never merge into a cross. The fit toggle takes the primary
  face (`--active-bg` fill, `aria-pressed`) whenever a non-contain fit is
  active, and the plain chip face at contain. Play/pause are one toggle button whose single glyph alternates with
  play state — play glyph in the primary face (`--active-bg` fill) while
  paused, pause glyph in the outline face while playing (spec 266 faces);
  stop is the danger face (`--danger` fill, the confirm buttons' face). Every new
  control carries the dock's own button discipline exactly — `transchip`/
  `iconbtn` hover (focus border + `--icon-hover-bg`, filled faces unchanged),
  the inset `--row-press-wash` press shadow (no scaling anywhere), `opacity:
  .45` disabled, all transitioned on `var(--ease)` (200ms
  `cubic-bezier(.32,.72,.28,1)`); the fit toggle's active face is the
  transchip's own `aria-pressed` face. The pad's crosshair sits under the
  nub (nub stacks above it); pad hover is the same focus border. Dragging
  the nub toward an edge scrolls the content that way (down reveals the
  bottom). The pause prompt is the reading confirmations' shape in dock
  tokens: centred card over a dimmed layer, Enter confirms, Escape or a
  scrim click stays.
- **States**: pad row hidden (no overflow / wrong family) · morphing in/out ·
  nub centred · nub held displaced (any of 4 directions, axis-locked to the
  overflowing axis) · pan clamped at an edge · page chip current ·
  downloading silently (no transport text) · missing (source error
  placeholder) · source placeholder empty/loading/error morphing in/out ·
  video playing/paused/ended · switch prompt open (dock keyboard focus
  trapped by the prompt, Escape = stay). Hover/focus/active
  faces reuse the transport buttons' existing rules.
- **Motion**: pad row morphs in/out as a height animation (the bandswap
  pattern: clipped row growing/shrinking `0fr → 1fr`) over `200ms
  var(--ease-timing)` with a `var(--ease)` fade; reduced-motion users get a
  cut (the overlay's R7 rule). Fit glyph and play/pause glyph morph between
  states on `var(--ease)`; button faces transition on `var(--ease)` and
  press settles with the inset wash, exactly like the existing chips.
  Joystick pan is a direct rate follow — no easing, no inertia, stop dead
  on release (nub springs home on `var(--ease)`).
- **Responsive**: the dock is a fixed-purpose panel at the transport row's
  existing geometry — the contextual slot flexes (`1 1 auto`) and the bait
  strip scrolls sideways, so the page strip inherits long-deck behaviour
  without new breakpoints. The source paints at whatever box OBS gives it;
  fit math reads the box at paint time.

## Assumptions

- The source is only ever placed in media scenes (owner's operating rule), so
  becoming active is a correct cue without any scene-name configuration;
  nothing in any source URL is load-bearing beyond the page address.
- Go To detours and non-media entries leave the held media untouched
  (FR-002); the caption overlay owns text entirely, as today.
- Stop means pause + rewind + forget position; play on an ended video
  restarts it. (Owner-confirmed shape: play/pause/stop in the transport row.)
- Fit cycling includes a return to contain, diverging from the projector's
  width↔height toggle because the held entry persists across entry switches
  where the projector resets on entry; the owner added the `T` shortcut +
  keysheet line at Clarify and did not correct the cycle (FR-013). Pan resets
  on page change and recenters on fit change, mirroring the projector
  (spec 158).
- FR-008's scene-entry restart is conditional on the Plan Phase 0 spike on
  the projector machine (event delivery under the source's control level,
  event order, unmuted programmatic playback, HTTPS→loopback fetch from
  OBS's browser). If any leg fails, scene-entry restart is dropped and the
  dock's play press is the only start; no other requirement depends on it.
- Slice and card numbers are 276 / ITEM-301 because a parallel slice claimed
  275 / ITEM-300 in flight (`fix/275-dock-item-click-keeps-hidden`); numbers
  are never reused (SDD-02).
- The switch guard is dock-only and fires only while *playing*; a cued or
  paused video never prompts, because it already holds safely.
- A wrong-media glimpse on a double misclick is accepted (owner, 2026-12-11);
  no debounce.
- Audio-only entries stay out of the media scenes and this slice.
- Decks contain-fit always, diverging from the projector by the owner's
  explicit call; slides still page via the strip.
- Capability home: all FRs read `new: overlay` for the draft; whether the
  dock half folds into `overlay` or `reading` is a Plan decision (CHK014).

## Clarifications

### Session 2026-12-11

- Q: Where does the operator control media — Chrome or OBS? → A: the OBS
  dock, always; Chrome is a different browser profile and unreachable.
- Q: A separate dock for media? → A: no; no new panel, nothing added to the
  expanded entries, and no big new section (the transport row is tight).
- Q: Which families? → A: images, PDFs, PPT/PPTX decks, and video. Audio-only
  out.
- Q: Scene-name in the source URL for autoplay? → A: rejected — forgotten
  URLs are unmaintainable; the source lives only in media scenes, so any
  transition into it is correct by construction.
- Q: How does a playing video behave on entry switches? → A: it ends the
  moment you move on; any navigation method prompts first (FR-010).
- Q: Does re-selecting a video entry auto-resume? → A: no; resume is always
  a manual play press. Scene entry (preview or program) is the one automatic
  restart, from the beginning, either way.
- Q: Does the source unload when the dock points at a song? → A: no; it holds
  the last media entry paused (per-entry memory), deaf to text entries.
- Q: Fit modes and overflow? → A: fit toggle for images/PDFs only (decks and
  video contain); a spring-back rate joystick (displacement = speed, release
  = stop dead), mouse-only, in its own conditional row that morphs in only
  while the current fit overflows (FR-013/FR-014/FR-015).
- Q: Mid-service files? → A: received by WhatsApp, uploaded from any phone or
  idle operator computer via the companion-free upload; the source and dock
  must catch up with no refresh (FR-006/FR-019).
- Q: Fit toggle cycle — back to contain, or the projector's width↔height
  only? → A: owner added a requirement instead of choosing: register the
  keyboard shortcut and add it to the keyboard menu (FR-013 gains the `T`
  binding while an image/PDF entry is live, mirroring the projector's
  contextual `T`, plus a keysheet line). The cycle including contain stands
  as the recorded assumption above; reopenable at gate 1.
- Q: Joystick feel? → A: a control, not a position indicator — displacement
  is scroll speed, release stops dead (no coast, no spring-back lag).
- Q: Transport space for fit + pages + pad? → A: two rows. Main row keeps
  fit toggle, page strip and navigation; the pad-only row morphs in above
  the transport row, below the next-entry strip, only while the current
  image/PDF fit overflows (FR-014).
- Q (gate 1 feedback, Preview re-entry): pan presentation? → A: pad row
  centred horizontally with all its text removed; pan moves in straight
  directions only (up/down/left/right, dominant axis wins); the pad's
  horizontal rule must not cover the nub. Fit toggle: icon-only, at the
  start (left) of the transport row. Play/pause/stop: icon-only, faces
  primary / outline / danger respectively (FR-009/FR-013/FR-014, UI/UX).
- Q (gate 1, second feedback): fit glyphs, play/pause occupancy, effects?
  → A: the first glyph set does not best represent contain/width/height —
  replaced with content-rect-against-frame glyphs that morph (FR-013);
  play and pause share one toggle button whose glyph morphs and whose face
  follows the offered action, stop separate (FR-009); morph, hover and
  press effects applied to all new components, matching the dock's own
  buttons (UI/UX Motion/Colour).
- Q (gate 1, third feedback): fit glyphs again, and the play/pause toggle?
  → A: owner supplied the fit direction — four diagonal outward arrows for
  contain, left+right arrows for width, up+down arrows for height (FR-013);
  the toggle's single glyph alternates with play state, play face primary
  and pause face outline (FR-009). Two further candidate sets were drawn
  in chat and not chosen.
- Q (gate 1, fourth feedback): contain arrows read as a square with a cross
  at 16px → A: first boldened (rejected by the owner), then spread
  corner-to-corner with thin 1.8 strokes at 18px so the four arrows stay
  separate (UI/UX); width/height arrows thinned to match.
- Q (post-implementation fixes, owner list 2026-12-12): nub direction,
  transport gap, page arrows, placeholders, guard coverage, keysheet
  group, unhideable media, Space play/pause → A: nub inverted (drag toward
  an edge scrolls that way); pad row moved out of the transport grid so its
  collapsed state leaves no gap; prev/next move PDF/deck pages with screen
  stepping only at boundaries; fullscreen empty/loading/error placeholders
  morph in/out (FR-020); guard extended to Hide/stop and Go To stepping;
  fit + play/pause shortcuts live in a Media keysheet group mirroring the
  projector's contextual groupings; eye disabled while a media entry is on
  air and Space toggles video playback on video entries (FR-010/012/018).

## Open questions

None blocking gate 1. Carried to Plan/preview as recorded details, not
markers: the FR-008 spike legs (event delivery and order, unmuted autoplay,
HTTPS→loopback fetch in OBS's browser — Plan Phase 0, fallback in
Assumptions); joystick deadzone and top speed (preview tuning values);
page-strip behaviour on long decks inherits the bait strip's sideways
scroll (UI/UX), confirmed in the preview.
