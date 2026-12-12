# Research: Go To search button in the projector corner cue

**Spec**: `specs/263-cue-search-button/spec.md` (Accepted at gate 1, 2026-11-30)
**Unknowns remaining**: 0

## D001 — Reuse the existing Go To opener instead of a new panel path

- **Decision**: the button calls `openFind('g')`, the same function the `G` key uses.
- **Rationale**: `static/web/projector.js` defines `openFind(kind)` at the shared input block
  (`projector.js:1432`); it clears the field, unhides `#projectorFind` and its dismiss overlay, sets
  `find-open`, waits for the index when needed, and focuses `#projectorFindInput`. The live probe
  confirmed the button path leaves `body.find-open` set, the panel visible and focus on
  `projectorFindInput` (one click, no extra requests beyond the existing index load).
- **Alternatives considered**: a separate toggle state and panel-copy handler — rejected because it
  would duplicate the loading, lookup, detour and close paths and could drift from the `G` path.
  Opening the service list's entry search — rejected by the owner's gate-1 answer.
- **Provenance**: research (code trace + live probe). Gate-1 choice recorded in spec §Clarifications.

## D002 — The dismiss overlay, not the button, owns the second click

- **Decision**: the button has no close branch. A click at its coordinates while the panel is open
  lands on `.projector-find-dismiss` (z-index 7) above `.cue` (z-index 5), which calls `closeFind()`;
  `aria-expanded` returns to `false` there.
- **Rationale**: the first candidate handler included a button-side toggle. A Playwright probe showed
  the click intercepted: `find_open` stayed `true` after a direct second `find.click()`. Reading the
  layer stack showed why. The service-list button already lives under the same overlay, so matching
  it is the consistent rule. A toggle beneath the overlay would be dead code (FR-004).
- **Alternatives considered**: raise `.cue-find` above the overlay and keep a second toggle —
  rejected because it breaks the sheet of layers the Go To panel and the service list already use,
  and the owner's accepted spec names the overlay path.
- **Provenance**: research (computed z-index + intercepted click measured before gate 1).

## D003 — One icon symbol, one shared CSS block

- **Decision**: add a `search-icon` `<symbol>` to `projector_controls.svg` and let `.cue-find`
  share the existing `.cue-service` declarations, with only a 2px left margin of its own.
- **Rationale**: both controls live in the same 24px cue alignment band; sharing the block keeps
  colour, radius, transition and focus identical by construction. Measured after gate-1 preview:
  rest `rgb(81,77,71)` on transparent, hover `rgb(129,125,116)` on `rgb(42,39,34)`, active/open
  `rgb(232,228,220)` on `rgb(42,39,34)`, radius 5px, icon 19×19, `pointer` cursor.
- **Alternatives considered**: a new 24px control with copied declarations, or a text label —
  rejected because duplication invites drift and the cue band has no room for a label.
- **Provenance**: research (CSS trace + measured preview states).

## D004 — Mirror `aria-expanded` at the shared open/close functions

- **Decision**: `openFind('g')` sets `aria-expanded="true"` and `closeFind()` sets it to `false`;
  the click handler itself only opens. `closeLayers()` blurs the button so Escape does not leave a
  focus ring on the mirrored display.
- **Rationale**: the panel can be opened by the button or `G` and closed by Escape, the overlay or a
  programmatic `closeFind()`. Updating the attribute at the two shared functions covers every path;
  updating it only in the click handler would miss the keyboard path. Probe: `G` → true, Escape →
  false, overlay click at button coordinates → false.
- **Alternatives considered**: a `MutationObserver` on body classes — rejected as unnecessary state
  duplication for two write sites.
- **Provenance**: research (code trace + probe).

## D005 — No server, schema or display-state surface

- **Decision**: the slice changes one template, one stylesheet and one script; no migration, route,
  API shape, `localStorage` key or `gkps-display` field changes. The durable behaviour is a new
  affordance, so it Folds as a new `projector/R19` rather than a rewrite of `projector/R1`.
- **Rationale**: the button is a pointer path to an existing keyboard operation; all state it touches
  (`find-open`, `find-closing`, `findKind`, `findPanel.hidden`, `audioPlaying()`, `gotoBusy`) already
  exists and is governed by the same guards. The capability tree's R1–R18 describe the Go To panel
  and the cues, not this control.
- **Alternatives considered**: modifying `projector/R1` in place — rejected because it would erase
  the record of what R1 shipped; Fold writes a new block naming the existing panel it calls.
- **Provenance**: research (capability tree read at Specify; unmerged refs checked for R19).

## D006 — Verification split and deferral

- **Decision**: declare a new targeted Playwright module `tests/e2e/test_cue_search_button.py` for
  the pointer, state and geometry acceptance scenarios; use inspection for unchanged keyboard and
  server surfaces. The full browser suite stays deferred to the push step per the owner's standing
  preference; the frozen probe and a targeted run are the in-between evidence.
- **Rationale**: the change is pointer-visible and state-bearing, so a browser check is the honest
  evidence; the existing Go To flow itself is already covered by
  `tests/e2e/test_goto_shared_state.py` and is only called, not rewritten. A throwaway database
  (`gkps263`, giving Django `test_gkps263`) avoids colliding with another session's kept test DB.
- **Alternatives considered**: a JavaScript unit test without a DOM — rejected because it cannot
  prove focus, overlay interception or the 26px shift; a full suite run before push — deferred per
  the owner's preference.
- **Provenance**: research (repo test conventions + standing owner preference). Gate 2 states the
  split and the deferral explicitly.

## D007 — Preview chronology and version surface

- **Decision**: keep the worktree edit uncommitted until Fold; treat the gate-1 preview as the real
  code path. `origin/develop` was `868832ce` / `1.37.21` when the slice was cut; Plan declares
  `patch`, i.e. `1.37.22`, and re-checks immediately before the pre-merge stamp.
- **Rationale**: the visible decision was made on the live route, so the numbers in `## UI/UX` come
  from that worktree and from a detached base worktree on port 8788 at the same commit. Re-checking
  numbers at Plan found no sibling claiming spec 263, card 285 or `projector/R19`.
- **Alternatives considered**: writing the bump at Specify — rejected by the version grammar
  (`bump` is declared at Plan and stamped at delivery).
- **Provenance**: research (preview probe, `git show origin/develop:VERSION`, unmerged-ref scan).

## Open

None. The Clarify question was answered at gate 1, so no design question was deferred.
