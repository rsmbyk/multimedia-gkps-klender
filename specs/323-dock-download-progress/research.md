# Research: dock download state, in-place list updates and the stale-screen sweep

**Spec**: `specs/323-dock-download-progress/spec.md` (Accepted — gate 1, 2026-12-31)
**Unknowns remaining**: 0

## D001 — The download-state mark derives from what the dock already fetches

- **Decision**: the mark's state is computed in the dock from three existing sources — the
  companion's `GET /v1/files` (local), `GET /v1/transfers` (its `transfers` and `retrying` lists)
  and the server's `GET /media-library/cloud/manifest/` (online eligibility) — with no new
  endpoint, model field or companion route.
- **Rationale**: FR-002 says so, and the dock already calls all three for the live media entry
  (`obs-dock.js` `refreshCompanion276`, `maybeReconcile276`, `wireReread` → `fetchService`); the
  manifest is server-built from `MediaIdentity` joined to active dated `ServiceEntry` rows today
  or later (`views.py` `media_manifest`, `eligible_until` = the latest such date).
- **Alternatives considered**: a server endpoint returning per-entry state — rejected: the
  server does not know this computer's local files, and a new endpoint would be a second truth
  beside the three lists the dock already reads; deriving the mark from the projector island —
  rejected: the island carries identity (sha) but not local, online or transfer state.
- **Provenance**: research.

## D002 — The state vocabulary and its precedence

- **Decision**: one state per media entry, chosen in this order: **unknown** while the companion
  has not answered or is unreachable (never "not available"); **available** when `/v1/files`
  carries the entry's SHA; **downloading** when `/v1/transfers` holds an active transfer for that
  SHA or its `retrying` list holds the SHA (a pending automatic download); **failed** when the
  SHA's latest transfer ended `failed` and is not in `retrying`; **available online** when the
  manifest lists the SHA; otherwise **not available**. The mark's glyph is 16 px in a 20×20 box;
  the mark element carries `role="img"` with the state's words as its `aria-label` and `title`,
  the svg itself `aria-hidden`.
- **Rationale**: FR-001/FR-002/FR-004; `local_transfers.py` `TransferManager.list()` returns
  `retrying` from `auto_downloads` (`attempts`, `next_attempt`), and the companion's `_schedule`
  deletes a row when the file verifies, `expires_at` passes, `eligible_until` < today (Jakarta) or
  a permanent 404 fails it — so "retrying" and "failed with no retry pending" are both readable
  from the companion's own lists, with no client-side retry bookkeeping.
- **Alternatives considered**: a single "downloading" for a failed-but-retrying transfer —
  rejected: the owner asked to know whether a file is available; "downloading (retrying)" tells
  the truth while the companion will still try; a separate "failed" state is kept only when no
  retry is pending.
- **Provenance**: research (owner's Clarify answer: "keep trying to download until it is
  downloaded (or the file being unavailable elsewhere)").

## D003 — Auto-download is asked for every media entry of the open service, once per file

- **Decision**: on each reconcile the dock computes the open service's media entries whose SHA
  is not in `/v1/files` and is listed in the manifest; for each it (a) syncs the manifest's
  **whole** hash set to the companion (`POST /v1/auto-downloads/sync`, which prunes rows not in
  the set — so the set sent is the manifest's, not the open service's), (b) fetches
  `/media-library/cloud/<sha>/download/` for permission and (c) posts `POST /v1/transfers`
  `{direction: 'download', automatic: true, eligible_until, …permission}`; the companion's
  `auto_downloads` row and its 1 s scheduler do the retrying (backoff 5 s → 300 s + jitter).
  The dock remembers the SHAs it has already asked for in memory (never persisted) so a poll
  does not re-ask; a changed manifest or service clears the memory.
- **Rationale**: owner decision at Clarify (2026-12-31): "i want it to automatically downloads
  all media entry's files regardless of it being the live-entry or not. and keep trying to
  download until it is downloaded (or the file being unavailable elsewhere)". The existing
  `maybeReconcile276` does exactly this for the live entry; this generalises it to every media
  entry and keeps the companion's persisted scheduler as the retry owner.
- **Alternatives considered**: a dock-driven retry loop — rejected: duplicates the companion's
  persisted scheduler and dies with the page; sending only the open service's hashes to the
  sync — rejected: the sync prunes rows not in the set, which would delete the retry rows of
  other services.
- **Provenance**: owner decision (Clarify, 2026-12-31) + research.

## D004 — The mark's CSS is the approved preview specimen, in `obs-dock.css`

- **Decision**: `.entrydl` — 20×20 box, `margin-left: auto` (the trailing pair's one auto margin,
  moved off `.entryicon` with `.entrydl + .entryicon { margin-left: 0 }`), `align-self: center`,
  16 px svg, colour `var(--head-ink)` at rest and `var(--ink)` on the live header, `--danger` for
  failed; downloading is a 14 px conic-gradient ring driven by `--progress` (indeterminate
  quarter-arc, 800 ms linear spin, static under `prefers-reduced-motion`); the row's own flash is
  `targetFlash` 1.8 s `var(--ease-timing)` (the components.css keyframes are global).
  `obs_dock.html` loads only `tokens.css` and `obs-dock.css`, so the rules go in
  `static/styles/design/obs-dock.css`, beside the `.entryicon`/`.entrychev` rules they mirror.
- **Rationale**: the preview's measured numbers (20×20 box, 10 px gap — the row's own gap —, row
  height 38 px unchanged) are the gate-1 approved UI/UX; research shows `components.css`'s
  `targetFlash` keyframes are already in the cascade of the reading pages, not the dock, so the
  dock needs its own `@keyframes targetFlash` (identical numbers) in `obs-dock.css`.
- **Alternatives considered**: a text label beside the mark — rejected by the owner (placement
  chosen: header row, trailing beside the kind mark; no text); a spinner in the transport row —
  rejected: spec 314's owner call keeps the transport free of byte state.
- **Provenance**: research (preview measurement) + owner decision (gate 1 placement).

## D005 — In-place reconciliation of the dock's runner list by entry key

- **Decision**: `obs-dock.js` gains `reconcileList()` replacing the `entryList.replaceChildren()`
  rebuild inside `applyFreshData`: for each entry of the fresh payload it looks up the live
  `li.entryli[data-entry-key="<entry.key>"]`; an unchanged entry (same rendered header content and
  same screen rows) keeps its node; a changed header re-renders its own row in place
  (`entryRowContent`) and takes the shared flash class; an entry whose screens changed rebuilds
  only its `.entryinner__body` rows; an added entry enters at its ordered position with
  `freshness-row-in`; a removed entry leaves; the three pinned slots and the NEXT band stay the
  same nodes. Hover/focus, open blocks (`entryOverrides`), `runBody.scrollTop` and the go to block
  are untouched; `sync()` then re-runs as today.
- **Rationale**: FR-007/FR-009; the identity the dock already carries is `li.dataset.entryKey`
  (spec 259 — the projector island's `entry.key`) and `data-screen`; the reconciler must not
  rebuild the list, which is what loses hover, scroll and hand-opened blocks today.
- **Alternatives considered**: reusing `reading.js`'s `reconcileChildren` in the dock — rejected:
  the dock is a separate IIFE with its own list grammar (NEXT band, pins, live block) and the
  reading reconciler keys on ids it does not set there; a full rebuild only when `lastLoad` JSON
  differs — rejected: any change still repaints every row.
- **Provenance**: research.

## D006 — The dock applies a re-read in the browsing state too (FR-011)

- **Decision**: `applyFreshData(id, data)` drops its `if (state.service !== id) return;` gate:
  the fresh payload is always applied in place; the `decide(...)` + `gkpsDisplay.screen(...)`
  write stays only for the on-air service (`state.service === id && state.goto == null`). When
  the shown service is not on air the dock repaints its list, screens and marks and writes no
  display state.
- **Rationale**: the gate is why a browsing dock never applied any re-read — an old screen row
  after a merge, an edited title, a new entry. FR-011; the 10 s poll and the `update` message
  already target `dock.service`.
- **Alternatives considered**: keeping the gate and re-fetching on view switch — rejected: the
  dock shows one service at a time and re-reads only that one; without the gate the browse view
  is simply current.
- **Provenance**: research (audit case A).

## D007 — Overlay and media source resolve what to paint through the shared decision (FR-013)

- **Decision**: `obs-overlay.js` `sync` and `obs-media.js` `sync` (and its `stillOn`) keep the
  payload they last painted (`prev = {entries, screens}`) and on fresh data compute
  `next = GKPSDisplayTransitions.decide(prev, fresh, state.screen)` and paint `next` instead of
  `fresh.screens[state.screen]`. Both pages already load `display-transitions.js`; no payload key
  changes. When `state.goto` is set both keep their existing go-to paths.
- **Rationale**: FR-013; today `data.screens[Math.max(0, latest.screen)]` picks the next entry's
  screen, a rest or null after any screen-count change (audit case B). `decide` is the shared
  rule (spec 259) that both already rely on for the service-level case.
- **Alternatives considered**: a local clamp — rejected: clamping still names a different screen;
  the shared decision is the one rule both surfaces can agree on.
- **Provenance**: research (audit case B).

## D008 — `decide()` lands a re-laid-out text entry on the screen that holds the lines (FR-014)

- **Decision**: in `display-transitions.js` `decide`, for an entry whose type is not passage or
  song (text), after the existing passage/song branches: if the entry's screens changed at all
  (the list of screens' line text differs), return the index of the new screen that contains the
  first line of the old screen that was on air, or `newEntry.start` if no screen holds it;
  otherwise keep the existing `min(newEntry.end, newEntry.start + offset)` result. The check
  compares screen line text (not `content`/`title`, which do not change when breaks do).
- **Rationale**: FR-014, US4/AC9 — audit case C: `content` for a text entry is its text, so a
  break merge or mode change reads as "unchanged" and the old offset lands on the trailing rest.
- **Alternatives considered**: the reading shell's `content` gaining the breaks — rejected: the
  island's `content` is also the projector's change-detection key for the entry's reset rule and
  changing it would reset text entries on a break change; locating by first line keeps the
  decision local to `decide`.
- **Provenance**: research (audit case C).

## D009 — The reading shell broadcasts `update` on every save (FR-015)

- **Decision**: `reading.js`'s `editor:saved` listener calls `gkpsDisplay.changed()` (which
  broadcasts `{type: 'update'}` only when the reading page's own service is the one on air —
  `isHere()`), so an entry save/delete, a screen-break/mode save and a verse edit reach the
  projector, dock, overlay and media source at once instead of at the next 10 s poll. The
  reorder drag's existing call stays. Pages without `gkpsDisplay` are unaffected (the call is
  guarded).
- **Rationale**: FR-015; dock/R13 and overlay/R1 say the `update` message covers the same-browser
  case; today only `reorder.js` calls `changed()` (audit case D).
- **Alternatives considered**: calling `update()` directly — rejected: it would broadcast from
  pages whose service is not the one on air and force a re-read of everyone; `changed()` is the
  existing gate.
- **Provenance**: research (audit case D).

## D010 — A corrected screen is written back to the state (FR-016)

- **Decision**: in `projector.js` `reflow`, after `decide` returns `next` different from the
  state's stored screen, write the corrected screen (and the current `on`/translation) to the
  display state with the existing `write()` and post the usual `show`/`hide` message — as a
  `render()` without `silent` already does. `gkpsDisplay.screen(next)` is not used: the
  projector's `write` carries the whole state and the messages the readers expect.
- **Rationale**: FR-016, US4/AC11 — audit case E: `render(true)` is silent so the state keeps the
  old number for other readers.
- **Alternatives considered**: `gkpsDisplay.screen(next)` — rejected: the projector's own
  `write()`/`post()` is the path the module already uses and keeps the channel's message shapes.
- **Provenance**: research (audit case E).

## D011 — Test seams

- **Decision**: four new Playwright modules (`tests/e2e/test_dock_download_state.py`,
  `tests/e2e/test_dock_inplace_updates.py`, `tests/e2e/test_dock_screen_breaks.py`,
  `tests/e2e/test_stale_screen_sweep.py`) driving the real dock page (`/obs/dock`), the projector
  (`/projector?service=<id>`), the overlay and media source pages; the companion's HTTP endpoints
  are intercepted with Playwright `page.route('http://127.0.0.1:63174/**')` and answered with
  fixtures (the harness pattern of spec 321's E2E); the display-state reads/writes go through the
  page's own `localStorage` key and `BroadcastChannel` as the surfaces use them. `decide()` is
  exercised through those surfaces, plus a Node check if the existing JS-test seam
  (`tests/test_freshness_js.py` pattern) applies.
- **Rationale**: FR-001..016 are user-visible; the repo's rule is Playwright for user-visible
  acceptance; hitting the real companion is not available in CI.
- **Alternatives considered**: a live companion — rejected: not present in CI or on every dev
  machine.
- **Provenance**: research.
