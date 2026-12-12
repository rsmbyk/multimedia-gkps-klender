# Feature Specification: Projector media screens show a loading indicator instead of blank

**Slice**: `specs/280-projector-media-loading`
**Branch**: `feat/280-projector-media-loading`
**Card**: ITEM-304
**Created**: 2026-12-12
**Status**: Accepted
**Input**: "i want you to add some kind of loading indicator when loading/rendering a media entries in projector window instead of blank"

Stepping onto a media screen paints blank canvas until the media settles. The projector
(`static/web/projector.js`) hides every media element from the moment its screen becomes
active until its load resolves: the image until `GKPSMediaImage.load` returns the decoded
picture, the audio player until the recording reports ready, the video until
`loadedmetadata`, and the PDF/slides canvas until the document loads and each page
finishes painting (a page turn replaces the canvas with a blank clone). Only a failure
paints anything — the missing-file glyph. A pending media screen is therefore
indistinguishable from the built-in blank rest that follows every media entry
(`projector/R11`), so neither the operator nor the congregation can tell "coming" from
"nothing there".

This slice paints a quiet ring in the media area for exactly that pending window: the
same ring the Go To already uses (`.cue-loading` / `goto-load-spin`, spec 136), enlarged
for the stage and centred in the media box, from the moment the screen becomes active
until the media — or the missing glyph — takes its place. It appears immediately, as the
Go To ring does; it carries no text. Resting screens, word screens and the display-off
state are untouched.

This modifies `projector/R3` (its "fetch has not settled" scenario gains the ring) and
folds one new cross-family pending rule (`projector/R20`). It adds no route, view, model
field, payload key or colour literal.

## User Scenarios & Testing

### US1 — A pending media screen shows it is loading (P1)

**Why this priority**: the owner's request is the whole of it. The blank is what a slow
companion fetch or a PDF paint looks like today, mid-service, on the congregation's
screen.

**Independent Test**: project a service holding one entry of each media kind. Hold each
kind's companion response (the `test_image_display.py` pending pattern) and step onto its
screen: the ring is centred in the media box, the box is `aria-busy`, and neither the
media nor the glyph is painted. Release the response: the media paints and the ring is
gone. For PDF, step to page 2 with the paint held the same way.

**Acceptance scenarios**

1. **Given** an image entry whose bytes are held, **when** its screen becomes active,
   **then** the ring is centred in the image box and `aria-busy` is set on the box.
2. **Given** the held image bytes are released, **when** the decode resolves, **then**
   the picture paints at its fit and the ring is gone.
3. **Given** a PDF page turn, **when** the new page is painting, **then** the ring shows
   in the PDF box until the page paints.
4. **Given** an audio or video entry whose file is held, **when** its screen becomes
   active, **then** the ring shows in place of the player (audio) or the play button
   (video) until the media reports ready.

### US2 — Settling replaces the ring, failure included (P1)

**Why this priority**: a ring that outlives its load would lie about state; the missing
glyph is the existing failure signal and must take the ring's place, not share it.

**Independent Test**: serve a 404 for the image (the existing unavailable pattern): the
glyph paints alone and no ring is present. Step away from a pending screen and back:
each visit starts clean — ring while pending, media when it settles, glyph when it fails,
never a leftover ring.

**Acceptance scenarios**

1. **Given** a media fetch that fails, **when** it settles, **then** the missing glyph
   paints alone and the ring is gone.
2. **Given** a screen left while pending and revisited, **when** it becomes active again,
   **then** its own fetch decides what paints; no state from the earlier visit survives.

### US3 — Non-media and hidden states never show the ring (P2)

**Why this priority**: the ring means "media coming". Word screens, rests and the
display-off state must stay exactly as they are — a ring there would invent a load that
is not happening.

**Independent Test**: step through a service with text entries and a rest after a media
entry: no ring on any of them. Hide the display (`Space` with no media) while a media
screen is pending: the stage goes dark and no ring is painted.

**Acceptance scenarios**

1. **Given** a text, song, passage, break or rest screen, **when** it becomes active,
   **then** no ring is painted on it.
2. **Given** the display is off, **when** a media screen would be pending, **then** the
   stage stays dark and no ring paints.

## Edge Cases

- **When** the operator steps rapidly through media screens, **then** each screen's ring
  follows its own load token: a superseded load neither paints its media nor clears the
  arriving screen's ring.
- **When** a PDF document loads but its first paint fails (or a page paint fails), **then**
  the missing glyph paints and the ring is gone, as today.
- **When** reduced motion is preferred, **then** the ring is painted static (no rotation),
  matching the existing Go To ring's reduced-motion rule.
- **When** the window is resized while pending, **then** the ring stays centred in its
  box; the fit rules (R6–R10) are unchanged because nothing is fitted until media exists.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | While an image, PDF or slides fetch or paint is unsettled on the active projector screen, a loading ring SHALL be centred in the media box; the picture/canvas and the missing glyph SHALL both stay hidden, as today. | `modified: projector/R3`, `new: projector/R20` |
| FR-002 | While an audio load is unsettled the ring SHALL show in the audio box until the player reports ready; while a video load is unsettled it SHALL show centred in the video box in place of the play button (the button's box is preserved) until `loadedmetadata`. | `new: projector/R20` |
| FR-003 | The ring SHALL end on every settlement path: media ready (ring replaced by the media), load/paint failure (ring replaced by the missing glyph), the screen ceasing to be active, or the display hiding. A superseded load SHALL NOT clear the arriving screen's ring. | `new: projector/R20` |
| FR-004 | No ring SHALL be painted on a text, song, passage, break or rest screen, or while the display is off. | `new: projector/R20` |
| FR-005 | The ring SHALL reuse the projector's existing spinner ring treatment (track and arc colours, 800 ms rotation) at stage size, carry `role="status"` with the label `Loading media`, mark its box `aria-busy` while pending, and not rotate under `prefers-reduced-motion`. | `new: projector/R20` |

### Key Entities

- **Media box** — `.screen__image-box`, `.screen__audio-box`, `.screen__video-box` or
  `.screen__pdf-box` on the active screen; the pending scope for FR-001/FR-002.
- **Loading ring** — `.screen__media-loading`, a `hidden` span carried in each media box
  in `projector.html`, toggled by its `hidden` attribute like the missing glyphs.
- **Pending window** — from the family renderer's start on the active screen until its
  ready or failure callback settles for the current load token.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | With the companion response held, the ring is visible on the active image screen, 44×44 px and centred in the media box within 1 px, with `aria-busy="true"` on the box; on release the fitted picture paints and the ring is hidden. | New Playwright e2e (`tests/e2e/test_projector_media_loading.py`), held-route pattern from `test_image_display.py` |
| SC-002 | Audio and video screens show the ring while their loads are held and hide it on ready; the video play button is not visible while the ring shows. | Same e2e, audio/video service entries with held companion routes |
| SC-003 | A PDF screen shows the ring from activation until its first page paints, and again across a page turn until the new page paints. | Same e2e, held PDF route |
| SC-004 | A failed fetch paints the glyph alone with no ring; text and rest screens paint no ring. | Same e2e (404 image) plus the existing pending/unavailable projector tests staying green |
| SC-005 | Neighbouring suites stay green: `test_image_display`, `test_pdf_display`, `test_powerpoint_display`, `test_audio_display`, `test_video_display`, `test_projector`. | Targeted run on a throwaway database |

## UI/UX

Preview: `specs/280-projector-media-loading/preview/index.html` (six stage panels: image
loading, PDF loading, audio loading, video loading, image missing, image ready), built
from the real projector screens markup, `tokens.css` and `projector.css`, with the
proposed ring rules appended as the slice specimen. Numbers below are the specimen's;
the e2e measures the live page against them.

- **Layout / position**: centred in the media box (`position: absolute; inset: 0;
  margin: auto` inside the now-relative box), so it sits on the stage's middle exactly
  where the picture, player and page will sit — the same seat the missing glyph takes.
  No layout shift elsewhere: the media elements keep their own boxes and stay hidden.
- **Size / spacing**: **44 × 44 px** ring, **3 px** border, radius 50%. (The Go To rings
  are 12–14 px at 2 px for HUD scale; the missing glyph is 80 px. 44 px is the stage
  scale of the same ring.)
- **Colour / typography**: no new colour. Track `var(--whisper)`, arc
  `var(--quiet)` — the `.cue-loading` treatment verbatim. No text.
- **States**: loading (ring, spinning), ready (media, no ring), error (missing glyph,
  no ring), rest/words (neither), display-off (stage dark). Video: play button
  `visibility: hidden` while loading, its 58 px box preserved so nothing shifts when
  it returns.
- **Motion**: rotation reuses `goto-load-spin`, **800 ms linear infinite**. Under
  `prefers-reduced-motion` the animation is `none` (static ring), matching the existing
  reduced-motion rule for `.cue-loading`.
- **Responsive**: the ring is centred by its box at every stage size; no breakpoint.

## Assumptions

- All five media families show the ring (image, audio, video, PDF, slides) — the blank
  exists in all five, and one rule is simpler than a per-family split.
- The ring shows immediately when the screen becomes active, with no appear-delay: it
  matches the projector's own Go To ring, and the immediate signal is what separates
  "advancing to media" from "stuck". A delayed variant is a gate-1 revision away.
- The ring is congregation-visible because the blank is: the owner chose centre-stage
  over cue-only on 2026-12-12 (Clarify), accepting that trade.
- Bump `patch` (next from 1.42.x): a visible fix on an existing surface, no new capability.

## Clarifications

### Session 2026-12-12

- Q: Where should the loading indicator show while a projector media entry loads —
  centre of the media area, corner cue only, or both?
  → A: Centre of media area (owner, 2026-12-12).
- Q: Is a ≤44 px static stage preview (real screens markup, tokens and projector
  stylesheet, ring rules as specimen) acceptable for the Preview stage?
  → SKIPPED if unanswered at gate 1, assumed: yes, reopenable.
