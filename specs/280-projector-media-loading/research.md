# Research: projector media loading indicator

**Slice**: `specs/280-projector-media-loading` · **Card**: ITEM-304
Unknowns remaining: **0**.

## D1 — Placement: centred in the media box

- **Decision**: the ring sits centred in the active screen's media box, in the same seat
  as the missing glyph, for image, audio, video, PDF and slides.
- **Rationale**: the blank the owner sees is on the stage; the operator cue already
  carries a loading ring for Go To (spec 136), but a cue-only ring would leave the
  congregation's screen blank with no signal that media is coming. One seat for pending
  and for failure (glyph) keeps the box's states mutually exclusive and obvious.
- **Alternatives rejected**: cue-only (stage stays blank — owner declined); both places
  (duplicate signal, more surfaces to keep in sync — owner declined).
- **Provenance**: owner decision at Clarify, 2026-12-12 ("Centre of media area").

## D2 — Timing: immediate, no appear-delay

- **Decision**: the ring appears in the same render that activates the media screen.
- **Rationale**: the projector's own Go To ring appears immediately (spec 136), and
  immediacy is the point here: it separates "advanced to a media screen that is coming"
  from "stuck on blank" within one frame. The renderers are token-guarded, so wiring the
  ring to the same start/settle signals as the media itself adds no race.
- **Alternatives rejected**: ~300 ms delayed busy state (avoids flashing on fast local
  loads, but reintroduces a blank beat on exactly the slow loads this slice exists for,
  and needs a timer per family/token for no owner-asked benefit).
- **Provenance**: builder call, recorded in spec §Assumptions; reopenable at gate 1
  (accepted as recorded).

## D3 — Treatment: reuse the Go To ring at stage size

- **Decision**: 44×44 px, 3px border, `var(--whisper)` track / `var(--quiet)` arc,
  `goto-load-spin` 800 ms linear infinite; static under `prefers-reduced-motion`.
- **Rationale**: one spinner vocabulary per page. The HUD rings are 12–14 px at 2 px
  (spec 136); the missing glyph is 80 px. 44 px is that ring at stage scale, between the
  two, readable from the operator's seat without dominating the congregation's screen.
- **Alternatives rejected**: a new spinner component or dotted/ pulsing treatment (a
  second vocabulary on the same page); 80 px to match the glyph (reads as furniture,
  not pending state).
- **Provenance**: builder call from the preview specimen; accepted at gate 1.

## D4 — Video: the play button yields to the ring

- **Decision**: while the video load is pending, the play button is `visibility: hidden`
  (its 58px box preserved); the ring centres on the same seat.
- **Rationale**: today the play triangle paints immediately but `toggle()` already
  no-ops until `loadedmetadata` (`media-video.js`), so the button reads as ready when it
  is not. Beside the ring it would also shift the flex row. Hiding it with the box
  preserved makes pending unambiguous and costs no layout change on ready.
- **Alternatives rejected**: ring beside the button (off-centre, shifts on ready);
  ring as a halo around the button (conflates two states in one mark).
- **Provenance**: builder call, spec FR-002; accepted at gate 1.

## D5 — Hold the previous screen until media is ready: rejected

- **Decision**: do not hold the outgoing screen while the arriving media loads.
- **Rationale**: the projector's model is one screen per step with a 240 ms morph and a
  built-in blank rest after every media entry (R11/R15). Holding the previous screen
  would freeze the morph state machine around an unbounded fetch, delay every settled
  text step behind media logic, and still need a pending signal for the operator. The
  ring keeps the step instant and honest.
- **Alternatives rejected**: hold-previous (above); preload neighbours (a performance
  slice, not this one's blank fix).
- **Provenance**: builder call.

## D6 — Semantics: `aria-busy` on the box, status label on the ring

- **Decision**: the media box carries `aria-busy="true"` while pending (removed after);
  the ring carries `role="status"` and `aria-label="Loading media"`, as the cue ring
  carries `role="status"` / `aria-label="Loading"`.
- **Rationale**: the active screen is the page's presented content (`aria-hidden` false
  only there), so its pending state is worth one polite announcement; the box is the
  region being updated. Decorative-only (`aria-hidden`) would hide a real state change
  from assistive tech in exchange for nothing.
- **Provenance**: builder call from the spec 136 precedent.

## D7 — Settled signals per family (no new plumbing)

| Family | Pending starts | Ring ends (ready) | Ring ends (failure) |
| --- | --- | --- | --- |
| Image | `renderImageScreen` hosts the box | load resolves (picture painted) | load rejects → glyph |
| Audio | `renderAudioScreen` hosts the box | `onReady` (player shown) | load rejects / `onError` → glyph |
| Video | `renderVideoScreen` hosts the box | `onReady` (`loadedmetadata`) | load rejects / `onError` → glyph |
| PDF/slides | `renderPDFScreen` hosts the box, and every `paintPDFScreen` | paint resolves → page shown | load or paint rejects → glyph |

Leaving the screen or hiding the display reaches the family's `clear*Screen`, which
clears the ring with the rest of its state; token guards already in each renderer keep a
superseded load from touching the arriving screen.

## Sources

- `static/web/projector.js` (four render/clear pairs, Go To ring at `cueLoading`).
- `static/web/media-*.js` (ready/error callbacks), `static/styles/design/projector.css`
  (`.cue-loading`, `goto-load-spin`, media boxes), `docs/spec/projector.md` R3/R11/R15.
- `tests/e2e/test_image_display.py` pending pattern; specs 136 and 243 for loading
  precedents.
