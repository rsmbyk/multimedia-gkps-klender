# Research: Dock item click keeps hidden words

**Spec**: `specs/275-dock-item-click-keeps-hidden/spec.md`
**Unknowns remaining: 0** — the scope (item clicks only, incl. the Next band) and the idle case
were both closed by the owner before gate 1.

## D001 — Preserve the flag inside the shared verbs, as an optional argument

- **Decision**: `gkpsDisplay.show(service, screen, shown)` and `gkpsDisplay.screen(screen, shown)`
  take an optional third/second argument; omitted means shown (`true`), byte-for-byte today's
  behaviour for every existing caller. The dock's item-click path passes the current `on` value
  when a service is on air.
- **Rationale**: one write, one broadcast, no flash on any surface; the state module stays the
  single writer of `on` (spec 119), and `stepGoto`/`flip` already preserve the flag the same way.
- **Alternatives**: a new verb (`jumpTo`) — grows the public surface for one caller; rejected.
  `screen()` followed by `hide()` in the dock — two writes and two broadcasts, and the projector
  would flash the words between them; rejected.
- **Provenance**: `static/web/display.js` `show`/`moveTo`/`write`; `static/web/obs-dock.js`
  `projectScreen`.

## D002 — The `show` broadcast carries `on`; absent reads as shown

- **Decision**: the display module posts `{type: 'show', service, screen, on}` with its own
  written flag. Receivers (the display module's channel handler, the projector) honour
  `message.on` when present and treat a missing `on` as shown — which is what every pre-existing
  sender means, since the projector only posts `show` while showing.
- **Rationale**: without this, a hidden-preserving move would still flip every other tab and the
  projector to shown, defeating FR-004 in the very browser the operator is driving.
- **Alternatives**: post `hide` after a hidden move — flashes in every receiver; rejected.
- **Provenance**: `display.js` channel handler; `projector.js` `show` branch (both the adopt and
  same-service paths set `showing`).

## D003 — Only the two item-click branches opt in; `projectScreen` keeps its default

- **Decision**: `projectScreen(index, keepShown)` — the screen-row and Next-band click branches
  pass `keepShown = true`; transport, keys, Home/End and bait chips call it without the flag and
  keep today's shown-on-move behaviour. Inside, `shown = keepShown && state.service != null ?
  state.on : true`, which is also the idle rule (FR-003) in one line.
- **Rationale**: the owner's scope answer names item clicks only; R15 already classifies the Next
  band as an item click, so it takes the same branch treatment — one parameter, two call sites.
- **Alternatives**: preserving inside `screen()` for every caller — changes transport/keyboard
  behaviour the owner explicitly left out of scope, and breaks the eye button's resume path,
  which relies on `screen(state.screen)` showing the words; rejected.
- **Provenance**: `obs-dock.js` click handler (screen-row and band branches), `step`, keyboard
  Home/End paths, `blankBtn` handler; `docs/spec/dock.md` R14/R15.

## D004 — The overlay needs no change

- **Decision**: no edit to `obs-overlay.js`.
- **Rationale**: it re-reads the stored state on every channel message (except `state`), storage
  event, focus and visibility; the stored `on: false` is the same single write, so it paints
  nothing exactly as it does after `hide`.
- **Alternatives**: none needed.
- **Provenance**: `obs-overlay.js` message/storage/focus listeners and `readState`.

## D005 — The eye button's resume path is untouched

- **Decision**: `blankBtn` keeps using `screen(state.screen)` to resume (shown-on-move), because
  D001's default is true.
- **Rationale**: with the optional argument, no existing caller changes meaning; the diff stays
  inside the item-click path plus the broadcast flag.
- **Alternatives**: rewriting the resume through `resume()` — equivalent today, but churns a
  working path for no behaviour gain; rejected.
- **Provenance**: `obs-dock.js` blank-button handler; `display.js` `resume`.
