# Research: Show service media in the OBS media scenes

**Spec**: `specs/276-obs-media-source/spec.md`
**Unknowns remaining**: 0

Evidence base: the spec's Clarifications session (2026-12-11/12) for owner
decisions; obs-browser master source (fetched 2026-12-12: `README.md`,
`browser-app.cpp`, `obs-browser-plugin.cpp`, `obs-browser-source.cpp/.hpp`)
for D001–D003; the repo's projector/dock/overlay code for D004–D010.

## D001 — Scene-entry cues come from listening, never from configuration

- **Decision**: the source listens for `obsSourceActiveChanged` (per-source)
  and `obsSceneChanged` (program scene). Restart rule (FR-008): becoming
  active → restart+play; program scene change while active → restart+play;
  becoming inactive → pause+rewind. No scene names anywhere.
- **Rationale**: the owner rejected URL configuration outright (forgotten,
  unmaintainable) and the source only ever sits in media scenes, so presence
  *is* the correctness condition. Studio Mode preview firing "active" is
  accepted behaviour (restart on preview entry), because program entry
  restarts again from the beginning either way.
- **Alternatives considered**: scene-name matching via URL param (rejected by
  the owner); dock-detected scene changes (the dock would need the same
  events plus a second state hop; the source is the surface that must react).
- **Provenance**: owner decision (Clarifications) + research (events exist,
  README "Register for event callbacks").

## D002 — Autoplay with sound is permitted by obs-browser's CEF flags

- **Decision**: rely on programmatic `play()` with audio for FR-008, verified
  on the projector machine by the quickstart spike; if the installed OBS
  behaves otherwise, FR-008's fallback (dock play only) applies with no
  design change.
- **Rationale**: `browser-app.cpp` launches CEF with
  `--autoplay-policy=no-user-gesture-required`; nothing in the source page
  needs a gesture. The owner's installed OBS version is the only variable,
  hence a spike rather than an assumption.
- **Alternatives considered**: muted autoplay + dock-started audio (changes
  the cue the congregation gets; rejected while the flag path exists).
- **Provenance**: research.

## D003 — No control level blocks the design; no `obsstudio` calls are needed

- **Decision**: the page makes no `window.obsstudio` calls at all. It only
  registers DOM event listeners.
- **Rationale**: new sources default to `ReadObs`
  (`DEFAULT_CONTROL_LEVEL`, `obs-browser-source.hpp`); `DispatchJSEvent`
  broadcasts frontend events to every browser with no level check
  (`obs-browser-source.cpp`), and per-source active/visible events dispatch
  to their own source. Permission levels gate the *method* calls
  (`getCurrentScene` and up), which this design never makes — so even a
  source deliberately set to None still receives the events it listens for.
- **Alternatives considered**: `getCurrentScene` polling (needs ReadUser,
  adds a poll loop, and still cannot say whether *this* source is in the
  scene — the presence inference in D001 is strictly stronger).
- **Provenance**: research.

## D004 — State lives in two browser-profile records with single writers

- **Decision**: `gkps-media` (dock-owned commands: held entry key, page,
  fit, transport intent, pan rate while held) and `gkps-media-info`
  (source-owned facts: entry key, page count, playing, position, overflow)
  plus `gkps-media-memory` (source-owned per-entry memory). Transient
  pan-rate rides the existing `gkps-service-display` BroadcastChannel
  pattern on its own channel name; persistent fields ride `storage` events.
  Neither record is session-stamped: Saturday's cue must survive an OBS
  restart (the display session of spec 184 governs captions, not held
  media).
- **Rationale**: single-writer-per-field avoids merge races inside one
  profile; the dock and source already share exactly this shape
  (`gkps-display` + channel). The source's island re-read keeps the
  overlay's 10 s poll, overridable the way the dock's freshness interval
  is, so E2E does not wait real seconds.
- **Alternatives considered**: extending `gkps-display` with media fields
  (the projector in Chrome reads the same shape in its own profile and the
  whitelisting `read()` in each surface would silently drop or misread new
  fields per surface); one shared record written by both (write races on
  page/position updates).
- **Provenance**: research.

## D005 — The switch guard sits at the dock's navigation choke point

- **Decision**: guard inside `obs-dock.js`'s navigation layer, before any
  call that moves the live entry/screen (`show`/write paths in
  `display.js` as reached from row clicks, transport arrows, strips,
  recenter, Go To selection and the picker return). The guard reads
  `playing` from `gkps-media-info`.
- **Rationale**: every method the owner enumerated converges on the dock
  asking the display layer to move; one guard there covers all of them and
  no method needs its own prompt. Putting it in `display.js` itself would
  also bind the Chrome projector (a different operator and profile),
  which the owner scoped out.
- **Alternatives considered**: per-control prompts (misses methods);
  guarding in `display.js` (widens blast radius to the projector);
  source-side refusal (the source does not own the pointer).
- **Provenance**: research; choke-point enumeration verified against
  `obs_dock.html` controls during Implement (T008 task text).

## D006 — Byte reconcile is a small dock-side module, not a handoff refactor

- **Decision**: the dock gains a minimal reconcile using the existing
  endpoints — companion token/files (`/v1/...` via the patterns in
  `media-handoff.js`), Django manifest and signed download
  (`/media-library/cloud/manifest/`, `/media-library/cloud/<sha>/download/`,
  `/media-library/cloud/<sha>/complete/`) — triggered when a media entry is
  live and on the freshness poll, showing ready/downloading/missing in the
  transport slot. Reading pages keep their own handoff UI untouched.
- **Rationale**: `media-handoff.js` loads only through `reading/base.html`
  (verified) and wires dialogs the dock does not have; extracting a shared
  core would touch every reading surface for one consumer. The dock needs
  only manifest→download→state, which is small.
- **Alternatives considered**: loading `media-handoff.js` on the dock
  (dialog/listener surface sized for the reading shell); extracting a core
  module now (better long-term, wrong blast radius for this slice).
- **Provenance**: research.

## D007 — Fit/pan math mirrors spec 158 in a new module; deck exclusion is ours

- **Decision**: `static/web/media-fit.js` carries the projector's pure math
  (fit scale by mode, centred overflow, pan clamp) for the source's use;
  the projector's monolith is untouched. Pan velocity is proportional to
  axis overflow (full travel ≈ 2 s at full deflection), deadzone 0.12 of
  travel — the preview's tuning values, judged again at Converge.
- **Rationale**: the projector's fit code is entangled with its DOM hosts
  and pan-by-drag; the pure functions are small and the semantics must match
  (centre-split overflow, recenter on fit change) while the deck
  contain-only divergence (owner's call) means the source cannot simply
  reuse the projector's host logic anyway.
- **Alternatives considered**: refactoring `projector.js` to share the
  module (touches the room surface this slice must not change); CSS-only
  `object-fit` (cannot express fit-width overflow + pan).
- **Provenance**: research (`projector.js` fitScale/setFitOverflow/applyPan,
  spec 158).

## D008 — Route and page shape mirror the caption overlay

- **Decision**: `GET /obs/source/media` → `reading_views.obs_media` →
  `reading/obs_media.html`, styled by a small `obs-media.css` over the
  overlay's stage rules, driven by `static/web/obs-media.js`. No server
  payload changes: the islands already carry `*_sha256` per family and the
  entry boundaries (`_projector_data`).
- **Rationale**: the overlay (spec 119) is the proven pattern for a
  listen-only OBS page in this repo; a sibling route keeps the two pages'
  lifecycles independent exactly as the owner required (different sources,
  different responsibilities).
- **Alternatives considered**: a mode parameter on the overlay route (couples
  the two pages' caching, scripts and failure modes); client-side-only page
  under `/archive/` patterns (no such pattern for live surfaces).
- **Provenance**: research.

## D009 — Page counts publish back from the source; the dock never guesses

- **Decision**: after loading a PDF/deck the source writes `page_count`
  into `gkps-media-info`; the dock renders that many page chips (the bait
  strip's own sideways scroll absorbs long decks) and clamps page commands
  to it. Before the count arrives the strip shows the current page only.
- **Rationale**: only the source has loaded the document (pdf.js
  `numPages` / the slides loader); the dock's manifest/references payloads
  carry no page count, and guessing from bytes is not possible.
- **Alternatives considered**: companion endpoint for page count (new
  server surface for one integer the source already knows); dock-side
  pdf.js load (double-downloads and double-renders on the operator machine).
- **Provenance**: research.

## D010 — Event ordering is verified by spike, with the fallback pre-decided

- **Decision**: the restart rule's ordering assumption (active events track
  the transition; `obsSceneChanged` lands at transition completion) is
  verified by the quickstart spike on the owner's machine during
  Implementation's first task; the spec's FR-008 fallback applies without a
  design change if ordering differs.
- **Rationale**: OBS core emits the frontend scene-changed event when the
  transition completes (documented behaviour and the standing stinger-delay
  complaint), and `SetActive` follows render visibility — but the exact
  interleaving in Studio Mode is empirical. The design degrades safely:
  worst case the clip starts on the dock's play press instead.
- **Alternatives considered**: designing for one fixed order blind
  (unverifiable from here); polling `document.visibilityState` (conflates
  preview and program — the D001 trap).
- **Provenance**: research + owner-confirmed fallback at gate 1.

## Open

None blocking Phase 1. The D002/D010 site spike runs as an Implementation
task (T003) with its fallback pre-decided in FR-008; it verifies the
installed OBS, it does not choose the design.
