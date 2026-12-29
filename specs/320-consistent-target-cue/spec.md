# Feature Specification: One consistent target highlight cue

**Slice**: `specs/320-consistent-target-cue`
**Branch**: `feat/320-consistent-target-cue`
**Created**: 2026-12-29
**Status**: Accepted — gate 1 accepted 2026-12-29; gate 2 accepted 2026-12-29
**Renumbered**: 2026-12-29 — spec 312 → 320 and card ITEM-339 → ITEM-351 when the slice was rebased onto `develop` for delivery (those numbers were already taken there); behaviour unchanged
**Input**: Owner request — "fix (or maybe revamp) how the highlight flash works when we select an entry in service entry sidebar and opening a bible/song by clicking the entry's header, what about etc? currently there are some inconsistent behavior"; direction chosen: "Make all these cues one consistent behavior."
**Capability**: `new: reading` — one target and save flash cue shared by the reading shell (allocated at Fold as `reading/R100`); `reading/R85` (modified) — the in-place save/enter flash uses this same cue.

## User Scenarios & Testing

### US1 — A Tata Ibadah contents row reveals and flashes its stage entry (P1)

**Why this priority**: This is the one surface that already has the destination cue; it
anchors the shared behavior. It keeps repeat and reduced-motion behavior from
`specs/075-toc-repeat-flash`, while a new pick during a flash now retargets immediately.

**Independent Test**: Open a dated Tata Ibadah, click a contents row, and observe the stage
entry scroll into view and carry the shared target flash once, then return to transparent;
no persistent tint or stale class remains.

**Acceptance scenarios**

1. **Given** a dated Tata Ibadah open on the reading stage **When** a contents row is
   clicked **Then** its stage entry scrolls into view and flashes once with the shared
   target cue; when the flash ends the entry has no flash class and no tint.
2. **Given** the flash has ended **When** the same contents row is clicked again **Then**
   the stage entry flashes again.
3. **Given** a flash is running on one contents entry **When** another contents row is
   clicked **Then** the old flash is released at once and the new stage entry receives
   the full shared flash; no click is ignored or queued.
4. **Given** `prefers-reduced-motion: reduce` **When** a contents row is clicked **Then**
   the entry is brought into view without the flash animation and no lock is left behind.
5. **Given** the stage is replaced by another page or service **When** a contents row on
   the new page is clicked **Then** the new target flashes normally and no reference to
   the old stage node blocks it.

### US2 — Opening a Bible passage from an entry header reveals and flashes its verses (P1)

**Why this priority**: The entry header link is the reported second surface and today
leaves a permanent tint on the target verses instead of a temporary cue.

**Independent Test**: Open a Tata Ibadah with a Bible passage entry whose verses are
partway down the chapter, click the entry header, and observe the chapter open with the
verse range brought into view and flashed once with the shared cue; after the cue ends
no highlight remains and the next interaction is unaffected.

**Acceptance scenarios**

1. **Given** a dated Tata Ibadah with a Bible passage entry **When** its header link is
   clicked **Then** the chapter opens at the entry's verse range, the range scrolls into
   view, and the verses flash once with the shared target cue, then fade to transparent.
2. **Given** the target verses are already in view at the top of the stage **When** the
   page arrives with a target **Then** the verse range flashes once without an
   unnecessary scroll leap; the flash still ends with no tint.
3. **Given** a Bible chapter opened with a verse target **When** the flash ends **Then**
   no verse keeps a persistent highlight background; selecting words, switching edition
   or any later action is unaffected.
4. **Given** the same chapter opened with a verse target from a search result **When** the
   result is activated **Then** the same reveal and flash behavior applies as from an
   entry header.

### US3 — Opening a song from an entry header reveals and flashes its selected verses (P2)

**Why this priority**: The entry header for a song currently lands on the song with no
stage cue; it is the third reported surface and completes one behavior across entries.

**Independent Test**: Open a Tata Ibadah with a song entry naming specific verses, click
the entry header, and observe the song open with all named verses flashed once with the
shared cue and the first named verse brought into view; after the cue ends no tint
remains.

**Acceptance scenarios**

1. **Given** a dated Tata Ibadah with a song entry naming verses **When** its header link
   is clicked **Then** the song opens, the first named verse is scrolled into view, and
   all verses named by the entry flash together once with the shared target cue, then
   fade to transparent.
2. **Given** a song opened with a target verse range **When** the flash ends **Then** no
   verse keeps a persistent highlight background and the sidebar song row keeps the
   existing selected state unchanged.
3. **Given** a legacy song entry that names no verse IDs but its song has lyric verses
   **When** its header link is clicked **Then** the whole lyric body flashes with the
   shared cue. **Given** the song has no active verses (deleted or empty) **When** its
   header link is clicked **Then** the song opens normally with no error and no flash.

### US4 — Search-result targets use the same cue (P2)

**Why this priority**: Search results reuse the same target URLs (`?v=&to=` for a passage,
`#ti-<order>` for a Tata Ibadah item), so one shared behavior must not diverge by entry
path.

**Independent Test**: Search, activate a Bible passage result and a Tata Ibadah item
result, and observe the same reveal-and-flash cue on each target as when opened from an
entry header or contents row.

**Acceptance scenarios**

1. **Given** search results on an open results page **When** a Bible passage result with
   a verse target is activated **Then** the chapter opens and the verse range receives the
   shared reveal-and-flash cue, both in-page and on a full page load.
2. **Given** search results **When** a Tata Ibadah item result is activated **Then** the
   service opens at its entry, the stage entry receives the shared cue, and the contents
   row is centred in its sidebar list without a flash. Full-load and in-place result
   clicks behave the same, and a contents row never flashes.
3. **Given** the target element is missing (for example a stale target URL or a removed
   verse) **When** the destination opens **Then** it opens normally with no flash and no
   error.

### US5 — In-place save flashes use the same cue (P1)

**Why this priority**: The owner included the save flash in the one behavior, so a row
that changed and a target that was opened no longer use different flashes.

**Independent Test**: Edit one sidebar row, one contents row and one stage entry, save
each, and observe the affected row or entry flash with the same target cue and timing;
only changed rows flash, and added rows still enter for 180ms before flashing.

**Acceptance scenarios**

1. **Given** a same-page save changes one sidebar or contents row (`reading/R85`) **When**
   the save settles **Then** that row flashes with the shared cue and timing; unchanged
   and renumbered rows stay unflashed with their nodes kept.
2. **Given** a same-page save changes one stage entry **When** the save settles **Then**
   the entry flashes with the shared cue and timing, and other entries stay unflashed.
3. **Given** an entry or row is added and saved **When** the save settles **Then** it
   enters for 180ms and then flashes with the shared cue; under reduced motion it skips
   the enter travel and shows only the shared cue's color rule as `reading/R85` allows.
4. **Given** an earlier flash class is still on a row **When** a later save changes only
   another row **Then** only the changed row flashes with the shared cue.

### Edge Cases

- **When** the same target URL is loaded again, or Back/Forward returns to it **Then**
  the cue plays again on arrival; the page never keeps a permanent highlight.
- **When** the target range is a single verse **Then** one verse receives the cue and
  scrolls into view the same way a multi-verse range does.
- **When** a new target is picked or a new target page arrives during a running flash
  **Then** the previous target's flash ends at once and the new target plays the full
  shared cue; nothing is ignored or queued.
- **When** a target range spans the end of one column/section to the next at any
  breakpoint **Then** every target verse receives the cue and the first is brought into
  view; hidden or non-visible edition verses do not flash.
- **When** the destination opens through an in-place reading-shell swap rather than a
  full page load **Then** the target cue behaves the same; it is not skipped on the
  in-place path.
- **When** the user scrolls, selects text, edits or switches edition during the flash
  **Then** those actions are not blocked; the flash ends on its own timeline.
- **When** `prefers-reduced-motion: reduce` **Then** target travel is instant and the
  target flash is skipped with no lock, matching the existing contents-row behavior
  (spec 075). Save rows keep `reading/R85`'s reduced-motion rule: changed rows keep the
  flash colour, with no enter, exit or slide travel.
- **When** a legacy song entry names no verse IDs but its song has active verses
  **Then** the whole lyric body is the target and flashes once with the shared cue.
- **When** the target cue runs on a stage that also reconciles a save **Then** the save
  flash uses the same shared soft flash (FR-002/FR-011), only changed rows flash, and a
  target cue does not remove a save cue early or the reverse.
- **When** the sidebar selected state, contents quicklink row or search-result row is
  looked at after the cue ends **Then** no selection state changed: a contents row stays
  a quicklink and never becomes `aria-current`; Bible chapter and song rows keep today's
  selected state; search results keep their existing layout.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Every destination target cue SHALL use one flash: the target element receives the same flash animation — the `--active-flash` background fades in, holds briefly, then fades to transparent, ending with no class or tint left — and no destination target SHALL keep a persistent highlight after the cue ends. At most one target flash SHALL run at a time. | `new: reading` |
| FR-002 | Every target and save cue SHALL use one soft flash animation: the `--active-flash` background fades in from transparent to full over ~150 ms (0% → 8% of the cycle), holds to ~720 ms (40%), then fades to transparent at 1.8 s (100%) using `var(--ease-timing)` (`cubic-bezier(.32,.72,.28,1)`). Neither the 1.3 s hold-only stage flash nor the 2.6 s linear row flash SHALL remain on any surface. | `new: reading`, `reading/R85` (modified) |
| FR-003 | A Tata Ibadah contents row click SHALL scroll the stage entry into view and flash it once with the shared cue, keeping repeat, keyboard and release-on-stage-replaced behavior. A click during a running flash SHALL retarget: release the old flash at once and start the full shared cue on the new entry (replaces the ignore-during-flash rule of `specs/075-toc-repeat-flash`). | `new: reading` |
| FR-004 | A Bible passage target URL (`?v=&to=` from an entry header or a search result) SHALL bring the target verse range into view and flash the target verses once with the shared cue, ending with no persistent background; both the full-load and in-place reading-shell paths SHALL show the same cue. | `new: reading` |
| FR-005 | A song entry opened from a Tata Ibadah entry header SHALL carry the verse IDs the entry names to the song page, scroll the first named verse into view, and flash all named verses together once with the shared cue, ending with no persistent background. A legacy song entry that names no verse IDs SHALL flash the song's whole lyric body; a song with no active verses SHALL open with no flash. | `new: reading` |
| FR-006 | An item-level Tata Ibadah search result (`#ti-<order>`) SHALL scroll its stage entry into view and flash it with the shared cue on arrival, on both the full-load and in-place paths. Its contents row SHALL be centred in the sidebar list without a flash; contents rows never flash. Search-result song rows (a song match with no verse target in the URL) and whole-service rows SHALL keep today's behavior: the destination opens normally and its sidebar row keeps the existing selected state; no stage target flash is added where no target is named. | `new: reading` |
| FR-007 | The shared cue SHALL target only content that exists and is visible: a missing, removed, hidden or out-of-range target opens the destination normally with no flash, no error and no lock. | `new: reading` |
| FR-008 | Sidebar selected state (`aria-current`, `--sidebar-selected-bg`), the contents quicklink's never-selected rule and search-result layout SHALL stay unchanged. The changed-row recipient rules, node identity, enter 180ms, exit 150ms, slide 200ms and reduced-motion rules of `reading/R85` SHALL stay unchanged; only its flash cue timing/animation joins the shared cue. | `reading/R85`, `new: reading` |
| FR-009 | Navigation behavior SHALL stay as today: a contents row scrolls the open stage without navigating; an entry header link and a search result open their destination through the existing route, preserving query parameters that carry the target. The song route SHALL accept the entry's verse IDs so a song target survives a full page load; no endpoint payload, storage or schema changes. | `new: reading` |
| FR-010 | The cue SHALL be non-blocking: focus, text selection, scrolling, editing and edition switching remain available while it runs, and the flash ends on its own timeline even if the user acts or the page changes. | `new: reading` |
| FR-011 | On a same-page save refresh, the flash on changed sidebar rows, contents rows and stage entries (`reading/R85`) SHALL use the shared target flash animation and timing instead of the separate 2.6s linear row flash; added rows SHALL keep the 180ms enter motion and then flash with the shared cue. Which rows flash SHALL stay exactly as `reading/R85` requires. | `reading/R85` (modified), `new: reading` |
| FR-012 | A new target pick or target arrival while a target flash is running SHALL release the previous target's flash at once and start the full shared cue on the new target; no pick SHALL be ignored or queued. An earlier flash class SHALL never cut the new target's cue short. | `new: reading` |

### Key Entities

- **Target**: the content an explicit pick lands on — a Tata Ibadah stage entry
  (`#ti-<anchor>`), a Bible verse range (`.v` elements for the requested `v`/`to`), or a
  song's target verses (or body, see FR-005). It exists only while the page is on stage.
- **Shared target cue**: one client-side flash state attached to the target element (the
  same animation/timing everywhere), released on animation end/cancel or when its node
  leaves the page. It is separate from the save cue in `reading/R85`.
- **Entry target link**: the URL an entry header or search result points to. Bible
  passages already carry `?v=&to=`; Tata Ibadah items already carry `#ti-<order>`; a song
  entry carries its named verse IDs on the song URL (parameter name decided at Plan).
- **Target verses**: for a Bible passage, the verses between `v` and `to`; for a song,
  all active verses whose IDs the service entry names (whole lyric body when a legacy
  entry names none).

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Contents row clicks flash the stage entry once per click with the shared cue, clear it afterwards, and a second click during a flash retargets at once. | Browser check reads the flash class on `#ti-<anchor>` before/after animation end, repeats the click, and clicks a second row while the first flash runs: the first loses the class, the second gains it immediately and still runs the full 1.8 s. |
| SC-002 | Opening a Bible passage from an entry header flashes the target verse range once and leaves no persistent tint. | Browser check opens a passage entry header: target verses carry the flash state while running, the first target is in view, and computed background matches rest after it ends. |
| SC-003 | Opening a song from an entry header flashes all verses named by the entry together once, with the first named verse in view, and leaves no persistent tint. | Browser check opens a song entry header with named verses: every named verse carries the flash state while running, the first named verse is in view, unnamed verses carry no flash state, and after it ends no tint or flash state remains. |
| SC-004 | Search-result targets show the same cue as entry headers and contents rows on both full-load and in-place paths. | Browser check activates a Bible passage result and a Tata Ibadah item result from results: the chosen target carries the same flash state and timing as the entry-header path. |
| SC-005 | Save and add flashes use the 1.8 s shared cue on sidebar, contents and stage rows, and only changed rows flash. | Focused in-place update cases read the cue class on changed and unchanged rows; timing probes read the 1.8 s animation name/duration on a sidebar row, contents row and stage entry; no full suite result is claimed from a focused run. |
| SC-006 | Target and save flashes share one computed animation: 1.8 s, fade-in to `--active-flash` over ~150 ms, hold to ~720 ms, fade-out to transparent. | Browser check reads `getComputedStyle(el).animationName/Duration/TimingFunction` on one target of each surface and one saved row; all match the shared cue and no surface uses the retired 1.3 s hold-only or 2.6 s linear row flash. |
| SC-007 | No regression to sidebar selection, search layout or in-place node identity/enter/exit behavior. | Existing focused E2E cases for contents quicklink flash, sidebar reveal and in-place node identity/enter/exit behavior pass (the spec 075 ignore-during-flash case is updated to the retarget rule; timing pins updated to the shared cue); reduced-motion case matches the answered rule. |

## UI/UX

Static preview at `specs/320-consistent-target-cue/preview/index.html` (real design
tokens, `components.css` and real markup/classes). Numbers below use the shipped tokens
and the chosen soft flash; Plan confirms or revises them before gate 2.

- **Layout / position**: the target is brought into view at the reading stage start using
  its existing scroll margin — `.tatib__item` 44px, Bible target verse 24px; song target
  uses the same 24px verse scroll margin as a Bible target. No layout box, gap or
  baseline is added.
- **Size / spacing**: unchanged — the cue paints only a background tint on the target
  element; padding and row heights do not change.
- **Colour / typography**: one tint token, `--active-flash` — light `rgba(28, 92, 60,
  .16)`, dark `rgba(124, 156, 240, .22)`; border-radius 3px on verse targets as today;
  no colour or typography change to text.
- **States**: the flash state is temporary and ends transparent at rest; hover, focus,
  active, disabled, empty, error and loading states are unchanged; sidebar selected state
  (`--sidebar-selected-bg`) is unchanged.
- **Motion**: one soft flash for targets and saves — 1.8 s, `var(--ease-timing)`
  (`cubic-bezier(.32, .72, .28, 1)`): 0% transparent, 8% (~144 ms) full `--active-flash`,
  40% (~720 ms) held, 100% transparent. Reveal scroll uses the existing reading-stage
  behavior; save enter remains 180 ms, exit 150 ms and slide 200 ms. Under
  `prefers-reduced-motion: reduce`, target travel is instant and the target flash is
  skipped; save rows keep `reading/R85`'s reduced-motion rule (changed rows keep the
  flash colour, with no enter, exit or slide travel).
- **Responsive**: unchanged at all breakpoints — phone and desktop show the same cue and
  scroll margins; narrow sidebar-close behavior on reveal stays as today.

## Assumptions

- Scope is the destination cue for content picked into the reading stage (Tata Ibadah
  contents rows, entry header links to Bible passage and song, and search-result targets
  for the same destinations) plus the in-place save/enter flash (`reading/R85`). Sidebar
  selection tint stays unchanged.
- One shared cue covers targets and saves: a new soft 1.8 s flash with `var(--ease-timing)`
  (fade in to `--active-flash` by ~150 ms, hold to ~720 ms, fade out by 1.8 s); the
  persistent `data-search-target="true"` background becomes a temporary flash that
  clears, and both the 1.3 s hold-only stage flash and the 2.6 s linear row flash are
  retired.
- Opening a Bible chapter or song from an entry header stays a normal page navigation
  through the existing URL; this slice changes what happens to the target when the page
  arrives, not how the page is requested.
- Under `prefers-reduced-motion: reduce`, scroll/travel is instant and target flash is
  skipped, matching the accepted contents-row behavior (spec 075); save rows keep
  `reading/R85`'s reduced-motion rule (changed rows keep the flash colour, no enter, exit
  or slide travel). Existing contents-row repeat and release-on-stage-replaced rules
  stay; the ignore-during-flash rule is replaced by retargeting (see below).
- A single-verse target behaves like a one-verse range; `to` below `v` or missing means a
  single verse, as the Bible view already computes.
- The song target is all verses the service entry names, matching the entry's selected
  verses; the page opens at the first named verse. A legacy song entry naming no verse
  IDs falls back to the whole lyric body; a song with no active verses flashes nothing.
  Search-result song rows and whole-service rows carry no target and stay unchanged.
- A new target pick during a running flash retargets immediately instead of being
  ignored, replacing `specs/075-toc-repeat-flash`'s ignore-during-flash rule; repeat after
  the flash ends and release when the stage is replaced stay.
- Card defaults P2 / M until the owner reprioritises; the type and bump are confirmed at
  Plan/Fold. No open clarification markers remain after the Clarify session below.

## Clarifications

### Session 2026-12-29

- Q: Which cues should this slice unify into the one destination cue? → A: Also the
  save flash. Destination target cues (contents row, entry header Bible/song,
  search-result targets) and the in-place save/enter flash (`reading/R85`) share one
  cue; sidebar selection tint stays separate. Recorded in US5, FR-002, FR-008, FR-011,
  SC-005/SC-006, UI/UX and Assumptions.
- Q: Which flash timing/animation should every target and save cue use? → A: Soft 1.8 s
  flash — fade in to `--active-flash` over ~150 ms, hold to ~720 ms, fade to transparent
  at 1.8 s with `var(--ease-timing)`; both old flash timings retired. Recorded in
  FR-002, SC-005/SC-006, UI/UX and Assumptions.
- Q: When a second target is picked while a flash is still running, what should happen?
  → A: Retarget to the newest pick. The old flash is released at once and the new target
  runs the full shared cue; no pick is ignored or queued. Replaces the ignore rule of
  spec 075. Recorded in US1, FR-001, FR-003, FR-012, Edge Cases, SC-001, SC-007 and
  Assumptions.
- Q: When a song opens from a service entry header, which part of the song should flash?
  → A: All selected verses — every verse the service entry names flashes together with
  the shared cue, and the first named verse is scrolled into view. Recorded in US3,
  FR-005, SC-003, Edge Cases and Assumptions.
- Q: When an item-level Tata Ibadah search result opens, which element should be the
  unified target? → A: Stage entry only. The stage entry scrolls into view and flashes
  with the shared cue; the contents row is centred without a flash, on both full-load
  and in-place paths. Recorded in US4, FR-006 and SC-004.
- Q: When the system's reduced-motion setting is on, what should the target cue do?
  → A: Skip the target flash and reveal instantly with no lock, keeping spec 075's
  contents-row behavior and test; save rows keep `reading/R85`'s reduced-motion rule
  (changed rows keep the flash colour, with no enter, exit or slide travel). Recorded in
  Edge Cases, FR-002, FR-008, UI/UX and Assumptions.
