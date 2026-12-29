# Research: One consistent target highlight cue

**Spec**: `specs/320-consistent-target-cue/spec.md`
**Unknowns remaining**: 0

## D001 — One soft flash definition shared by targets and saves

- **Decision**: Add one keyframe, `targetFlash`, in
  `static/styles/design/components.css`:

  ```css
  @keyframes targetFlash {
    0% { background: transparent; }
    8% { background: var(--active-flash); }
    40% { background: var(--active-flash); }
    100% { background: transparent; }
  }
  ```

  Destination targets receive a new class `.target-flash`
  (`animation: targetFlash 1.8s var(--ease-timing) 1`). The save cue keeps its
  existing recipient classes — `.row-flash` for sidebar and contents rows and
  `.tatib__flash` for stage entries — but their rules and the two combined
  enter+flash rules bind to the same `targetFlash 1.8s var(--ease-timing)`
  animation (with the 180ms enter delay where the enter class is present).
  `tatibFlash` and `tatibRowFlash` are removed. Under
  `prefers-reduced-motion: reduce`, `.target-flash { animation: none; }` is also
  declared as a safety rule; the save cue's reduced-motion rule is unchanged.
- **Rationale**: FR-002 and SC-006 require one computed animation everywhere
  (1.8 s, `var(--ease-timing)`, fade in 0–8%, hold to 40%, clear at 100%). A
  separate `.target-flash` class lets the target cue be released without
  stripping a save cue from the same element, satisfying the Edge Case that a
  target cue does not remove a save cue early or the reverse (FR-012). Keeping
  `.row-flash` and `.tatib__flash` on save recipients leaves the quiet-diff
  ignore list, reconciler class writes and existing R85 tests intact.
- **Alternatives considered**: (a) One class for both target and save cues —
  rejected: releasing the target cue would remove the save cue on the same
  node and would require renaming the class across the reconciler and tests.
  (b) Keep the two old keyframes and tune them — rejected by FR-002/SC-006,
  which retire both old timings. (c) Put the new timing in JS — rejected: CSS
  owns animation timing today and tests read computed styles.
- **Provenance**: owner decision (spec 320 Clarify 2026-12-29: soft 1.8 s cue
  for targets and saves) + research — `static/styles/design/components.css`
  lines 642, 749–753, 1717–1721, 1850–1864; `tokens.css` `--ease-timing` and
  `--active-flash`.

## D002 — One target-cue controller owns retargeting and release

- **Decision**: In `static/web/reading.js`, replace the contents-only
  `activeTatibFlash` guard with one target-cue controller:
  - `startTargetCue(elements)` releases the current target cue first (removes
    `.target-flash` from its elements, removes its `animationend` /
    `animationcancel` listeners and clears its fallback timer), then, unless
    `prefersReduce()` is true, adds `.target-flash` to each connected target
    element and listens for `animationend` / `animationcancel` where
    `event.animationName === 'targetFlash'`, plus a 2000ms fallback timer that
    releases the cue in case the animation event never fires (hidden tab,
    throttled timers).
  - `releaseTargetCue()` removes only `.target-flash` from the active target
    elements and clears their listeners/timer; it never touches `.row-flash` or
    `.tatib__flash`.
  - Re-adding the class to an element that just lost it forces one reflow
    (`void el.offsetWidth`) so the cue replays from the start.
  - Scrolling stays per surface: a contents-row click scrolls the stage entry
    with the existing smooth `scrollIntoView({block: 'start'})`; verse targets
    use the existing instant scroll plus the settle timeout in
    `revealSearchTarget`.
  - Under `prefers-reduced-motion: reduce`, scrolling/reveal happens and no
    `.target-flash` class is added, leaving no lock.
- **Rationale**: FR-001 requires at most one target flash at a time; FR-003 and
  FR-012 require a new pick during a running flash to release the old cue at
  once and give the new target the full cue, with nothing ignored or queued.
  The animation event plus fallback timer guarantees cleanup even when a
  background tab delays the event, and releasing a detached node is harmless.
  A single target set covers contents rows, Bible targets, song targets and
  stage entries without per-surface timers.
- **Alternatives considered**: (a) Keep the spec 075 ignore guard — rejected:
  owner chose retarget, and spec 320 replaces the ignore rule. (b) Remove the
  class only on `animationend` — rejected: the preview tab and background tabs
  can delay the event, leaving a stale class that blocks a later retrigger.
  (c) A JS timer alone — rejected: timing would drift from CSS and tests read
  the computed animation. (d) One target cue per element — rejected by FR-001
  (one target flash at a time).
- **Provenance**: owner decision (spec 320 Clarify: retarget, reduced motion) +
  research — `static/web/reading.js` lines 955–1005, 2991–3000, 3465–3471;
  `static/web/reorder.js` lines 168–180.

## D003 — Verse targets keep `data-search-target="true"` as the target marker without a persistent tint

- **Decision**: The server continues to emit `data-search-target="true"` on
  Bible target verses and now emits it on target song verses. In
  `components.css`, `.v[data-search-target="true"]` keeps only
  `scroll-margin-top: 24px`; its persistent `background` and `border-radius`
  declarations move to the temporary `.v.target-flash` (`border-radius: 3px`)
  rule. A shared reader helper finds visible targets in the current stage: for
  a Bible chapter it looks inside the visible `.read__ed` block (the current
  edition), for a song it looks in `readBody`; hidden editions and detached
  nodes are ignored. The first visible target is scrolled into view and all
  visible targets receive `.target-flash` through `startTargetCue`.
- **Rationale**: FR-004 and FR-005 require the whole target range to flash
  once and clear, with hidden or non-visible edition verses excluded (Edge
  Cases, FR-007). The existing attribute already survives full page loads and
  in-place swaps, and the existing server test
  `test_bible_chapter_renders_verses_and_marks_target` asserts it. Moving the
  background off the marker removes the permanent highlight (US2/AC3) while
  preserving the scroll margin.
- **Alternatives considered**: (a) Remove `data-search-target` and add a new
  target attribute — rejected: needless template/test churn with no behaviour
  gain. (b) Read `?v=&to=` or `?verses=` only in JS on arrival — rejected: the
  server already resolves edition and range, and a full-load page needs the
  marker rendered. (c) Flash every marked verse including the hidden edition —
  rejected by FR-007 and the Edge Case.
- **Provenance**: research — `multimedia/web/templates/reading/bible.html`
  lines 30, 35; `static/styles/design/components.css` lines 1717–1721;
  `static/web/reading.js` lines 2599–2615, 2991–3000, 3460–3471;
  `multimedia/web/tests.py` line 206.

## D004 — Song entry links carry `?verses=` to select target verses

- **Decision**: `_entry_jump()` in `multimedia/web/reading/views.py` appends a
  `verses` query parameter to the song URL for a song entry:
  `?verses=<comma-separated active verse PKs>` when `entry.verses` is
  non-empty, and `?verses=all` when the song entry names no verse IDs. Absence
  of the parameter means no target (sidebar song links, songbook links, and
  song search results keep the plain `/songs/<id>/` URL). `SongDetailView`
  reads `verses`: `all` marks every active verse of the song as a target; a
  numeric list marks only those PKs that are active verses of this song; a
  missing, malformed or unmatched value marks nothing. The template adds
  `data-search-target="true"` to each marked `.v[data-verse]` row.
- **Rationale**: FR-005 and FR-009 require the entry's named verse IDs to
  survive a full page load so the target range can flash and the first named
  verse can scroll into view, while a legacy entry (no verse IDs) flashes the
  whole lyric body and a search-result song row adds no target (FR-006). Bible
  targets are a chapter verse-number range (`?v=&to=`), while song targets are
  arbitrary verse primary keys, so a comma-separated PK list fits; `all`
  distinguishes a legacy whole-body entry from an ordinary song open. No
  endpoint payload, storage or schema changes.
- **Alternatives considered**: (a) Repeated `verse=` query keys — rejected:
  longer URLs and more parsing for the same list. (b) An empty `?verses=`
  value for whole-body — rejected: easy to misread and awkward in links and
  tests. (c) A separate `from=entry` flag — rejected: an extra parameter for a
  distinction `all` already carries. (d) Flash the whole body whenever a song
  page loads — rejected: would add a cue where no target is named (FR-006).
- **Provenance**: research — `views.py` `_entry_jump` lines 1893–1909,
  `_search_row` lines 2698–2716, `SongDetailView` lines 3006–3078;
  `multimedia/web/templates/reading/song.html` verse loop;
  `tatib.html` `.entry__jump` markup line 99.

## D005 — Contents rows stay unflashed for destination picks; item results flash the stage entry on both paths

- **Decision**: In `reading.js`:
  - Remove the `{ flash: true }` option from `revealCurrent()`'s Tata Ibadah
    branch and delete the unused `flashRow()` helper; the contents row is
    centred but never receives a destination flash.
  - `jumpTatibItem(anchor)` keeps its scroll into the stage entry and starts
    the target cue on `#ti-<anchor>` through `startTargetCue`, so a click
    during a running cue retargets immediately.
  - In `applyPage()`, the `kind === 'service'` arrival with an item anchor
    calls `revealCurrent(anchor)` (centres the contents row) and
    `jumpTatibItem(anchor)` (flashes the stage entry). The full-load init path
    already calls `jumpTatibItem()` for a `#ti-` hash and keeps doing so.
  - Because a search-result row click maps its result kind to `chapter`,
    `song` or `service` (and only falls back to `result`), the in-place
    stage-swap branch for `chapter` / `song` / `service` calls the shared
    visible-target reveal for verse targets, and the `result` branch keeps
    doing the same; the full-load init also calls it. This makes Bible and
    song targets behave identically on full load and in-place swap.
- **Rationale**: FR-006 (item-level Tata Ibadah result: stage entry only,
  contents row centred without flash; contents rows never flash as destination
  targets) and FR-004 (in-place and full-load paths show the same verse cue).
  Today `revealCurrent` flashes the contents row, and an in-place Bible result
  arrival only runs the `chapter` branch with no target reveal. Save refresh
  flashes on changed contents rows stay as R85 requires (FR-011).
- **Alternatives considered**: (a) Keep flashing the contents row on item
  results — rejected by the owner's Clarify answer. (b) Only add a cue in the
  `result` branch — rejected: result rows with a known kind arrive as
  `chapter`/`song`/`service`, so the cue would be skipped in place.
  (c) Call `jumpTatibItem` only on full load — rejected by FR-006.
- **Provenance**: owner decision (spec 320 Clarify: stage entry only) + research
  — `reading.js` lines 950–1005, 2599–2615, 2669–2678, 3460–3471;
  `tests/e2e/test_reading.py` lines 2245–2276.

## D006 — Save refresh keeps its recipient rules and binds to the shared animation

- **Decision**: Keep `quietRowSignature()`, `diffQuietGroup()` and the
  `QUIET_IGNORED_CLASSES` list unchanged for save classification. The save
  classes `.row-flash` and `.tatib__flash` remain on the same recipients
  (changed or added sidebar, contents and stage rows). Their CSS rules and the
  combined enter rules use `targetFlash 1.8s var(--ease-timing)`; the reorder
  stage flash in `reading.js` and `reorder.js` keeps writing `.tatib__flash`
  and therefore gets the same timing with no JS change. Added rows keep the
  180ms `freshness-row-in` enter and the 180ms-delayed shared flash under
  `no-preference`; under `reduce` the enter class is skipped and the save
  colour cue still plays as R85 requires.
- **Rationale**: FR-008 and FR-011 require changed-row identification, node
  identity, enter 180ms, exit 150ms, slide 200ms and reduced-motion rules to
  stay unchanged, with only the flash timing/animation joining the shared cue.
  Rebinding the CSS is the smallest change and keeps R85 tests meaningful.
- **Alternatives considered**: (a) Rename save classes to `.target-flash` —
  rejected: would touch the quiet-diff ignore list, reconcile writers and many
  existing test probes for no behaviour gain. (b) Route saves through the
  target-cue controller — rejected: saves can flash several elements at once
  and are owned by the reconciler; FR-001's one-at-a-time rule covers
  destination target picks, not save rows.
- **Provenance**: research — `reading.js` lines 324, 426–427, 2495–2515;
  `components.css` lines 642, 749–753, 1850–1864;
  `tests/e2e/test_inplace_updates.py` lines 440–570.

## D007 — Tests extend the existing reading and in-place E2E modules plus server tests

- **Decision**: Add focused Playwright E2E cases in `tests/e2e/test_reading.py`
  for contents retarget/repeat/clear, Bible entry-header and in-place search
  targets, song named/legacy/empty targets, item-result stage-entry only,
  stale targets and search song rows. Update the spec 075 ignore test into the
  retarget case and update `test_inplace_updates.py`'s timing pins
  (`tatibFlash`/`tatibRowFlash` → `targetFlash`, 1.8s shared cue) and add one
  shared-timing test there. Add Django server tests in
  `multimedia/web/tests.py` for the song `?verses=` link and target marks.
  Run only the targeted modules and claim only those runs.
- **Rationale**: Repo TDD convention puts user-visible acceptance in Playwright
  E2E; `test_reading.py` already owns the reading shell, contents quicklink
  flash and item-result tests, and `test_inplace_updates.py` owns the save
  harness. Server tests pin the URL/target-mark contract. The spec 075 test
  asserts behaviour the owner replaced (ignore → retarget), so it is rewritten
  under the new rule (SC-007); other existing tests stay unchanged.
- **Alternatives considered**: (a) New E2E module — rejected: duplicates
  fixtures and helpers. (b) JS unit tests for the cue controller — rejected:
  user-visible behaviour belongs in E2E in this repo. (c) Keep the old ignore
  test and add a conflicting retarget test — rejected: two tests cannot assert
  opposite rules.
- **Provenance**: research — `tests/e2e/test_reading.py` lines 2214–2360,
  `tests/e2e/test_inplace_updates.py` lines 440–570,
  `docs/PROCESS.md` TDD repo block.

## D008 — The target cue runs only on a new target arrival, never on a same-URL reconcile

- **Decision**: Gate every arrival-driven target cue on a target arrival key.
  `targetArrivalKey()` returns `ti:<anchor>` when the arrival carries a stage
  anchor, else `pathname + search + hash`. One module variable keeps the last
  key; `popstate` clears it so Back/Forward to the same URL still cues. The
  full-load init and the `applyPage` stage-swap branch call the reveal only
  when `isNewTargetArrival(key)` is true. A direct pick (a contents-row click
  through `jumpTatibItem`, a retarget) bypasses the gate and always cues.
- **Rationale**: Finding A1 (owner accepted the recommended fix). The reading
  shell re-renders the stage for a freshness poll and for a save that does not
  change the target; without the gate the timed cue would replay on every one
  of those reconciles, which the static tint never did. FR-012 and the Edge
  Case still hold: a real arrival, or a repeat pick after the cue ends, spots a
  new identity and plays the full cue.
- **Alternatives considered**: (a) Strip `?v=&to=`/`?verses=` after the first
  reveal — rejected: changes the URL the user sees and breaks Back/Forward and
  a shared link. (b) A timestamp window (skip a cue within N ms of the last) —
  rejected: a time guess instead of an identity check. (c) Compare the stage
  DOM node only — rejected: a service change keeps the node while the target
  changes.
- **Provenance**: gate 2 finding A1 in `analysis.md` + owner direction
  (2026-12-29: gate the cue on a new target identity); research —
  `static/web/reading.js` `applyPage` stage swap, `revealSearchTarget`, init
  targets.

## Open

<!-- empty when Phase 0 is finished; anything here blocks Phase 1 -->
