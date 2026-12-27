# Research: Only changed rows flash after an in-place update

**Spec**: `specs/311-in-place-changed-row-flash/spec.md`
**Unknowns remaining**: 0

## D001 — Compare normalised row signatures, not raw live HTML

- **Decision**: In `static/web/reading.js`, replace the raw `rowEl.outerHTML` snapshot in `quietRecords()` with a signature built by cloning the row element and removing client-only state and order bookkeeping before serialising it. `diffQuietGroup()` compares those signatures. A row flashes when its signature changed; an added row enters and flashes; absent rows are left to the existing exit or reconcile path.
- **Rationale**: The current comparison (`old.html !== record.html`, line 380) runs on live DOM before and after `reconcileNode()`. `reconcileNode()` strips attributes and classes that the fresh server markup does not have, while client scripts and the server's own order index write them back or change them. Unchanged rows therefore differ in HTML even when nothing they show changed. Normalising both sides in one place fixes every observed cause and keeps the comparison pure and synchronous.
- **Alternatives considered**: (a) Compare `textContent` only — rejected: loses label and attribute changes such as edit-button `aria-label`, `data-m` and action markup. (b) Mark edited identities from the save event payload — rejected: misses add/delete renumbering, freshness refreshes and server-driven changes; the signature also needs to stay right after a later reconcile. (c) Clear runtime classes and attributes before taking the snapshot — rejected: mutates live DOM and drops focus or keyboard state the operator is using.
- **Provenance**: research — traced `static/web/reading.js:315-392`, `reconcileNode()` at `:232-274`, and the runtime writers in `static/web/list-nav.js`, `stage-nav.js`, `focus.js`, `preview.js`, `entries.js`.

## D002 — Name the presentation state and order bookkeeping the signature ignores

- **Decision**: On the cloned row, ignore these attributes at any depth: `tabindex`, `style`, `data-nav-group`, `data-list-nav`, `aria-describedby`, `data-tip-open`, `aria-current`. Ignore these classes at any depth: `row-flash`, `tatib__flash`, `freshness-row-enter`, `row-exit`, `focus-restore-quiet`, `is-modal-origin`, `is-hidden`, `is-dragging`, `is-grabbing`. Remove the song order index `data-o` from every row. For a contents row, also remove `data-num` from the row's `li` and link and blank the `.songrow__c` text so a position renumber does not count as a content change.
- **Rationale**: Each item has a writer outside the saved content: `list-nav.js:77-78` and `stage-nav.js:49-50` write `tabindex`; `stage-nav.js:102-103` writes `data-nav-group="on"`; `focus.js:15-18` and `entries.js:28-29` add `tabindex="-1"` and `focus-restore-quiet`; `preview.js:582` and `entries.js:210` add `is-modal-origin`; `reading.js:425,483` and `list-nav`/`tip` code write `aria-describedby`; `reading.js:262,351-356` and `reorder.js:113-117` write inline transition/transform styles; `reading.js:1015,1056` toggles `is-hidden` on row parents; `reading.js:374-380` and `entries.js` write earlier cue classes. `_song_list.html:3` renders `data-o="{{ forloop.counter0 }}"`, so editing a song in last-modified order changes every song row's index. `_toc.html:6,20-24` renders `data-num` and `.songrow__c` from the item position, and `entries.js:123-130` renumbers them after a delete. `aria-current` is selection state, not displayed content.
- **Alternatives considered**: (a) Ignore only `tabindex` — rejected: the observed red runs still flashed every song row through `data-o` and every contents row through renumbering. (b) Ignore whole `li` classes — rejected: class names such as `songrow--cont` carry displayed style and meaning; only the named runtime classes are ignored. (c) Ignore every `data-*` attribute — rejected: `data-i` is identity, `data-txt` and `data-num` on song rows carry content, and `data-m` is edited-row state.
- **Provenance**: research — code traced in the files above; templates `_song_list.html` and `_toc.html`; runtime writers in `static/web/`.

## D003 — Contents position renumbering is ignored; a song's own number stays content

- **Decision**: Treat a contents row's number as position bookkeeping. Detect a contents row by the `.songrow` link carrying `data-txt` (only `_toc.html` renders that attribute; `_song_list.html` renders `data-t` and `data-m`). Song rows keep `data-num` and `.songrow__c` in the signature, so editing a song's own hymn number still flashes that row.
- **Rationale**: Both surfaces share the `songrow` class and `data-num`, but the attribute means different things: a hymn song's number is content, while a contents row's number is its index in the service order. Detection by `data-txt` follows the templates exactly.
- **Alternatives considered**: (a) Match `#chList .songrow` — rejected: the songbook page also renders song rows inside `#chList`; those must keep their number as content. (b) Match `li[data-move-row]` — rejected: a legacy or non-movable contents row may lack the marker while still renumbering.
- **Provenance**: research — `multimedia/web/templates/reading/_toc.html:20-24`, `_song_list.html:3-5`, `entries.js:121-131`.

## D004 — An added row enters, then flashes, using a combined CSS animation

- **Decision**: In `diffQuietGroup()`, a row whose key is new receives `freshness-row-enter` (when motion is allowed) and its surface flash class (`row-flash` for sidebar and contents rows, `tatib__flash` for stage entries; the flash class is added under reduced motion too, while the enter class is not). `static/styles/design/components.css` gains two rules inside `@media (prefers-reduced-motion: no-preference)`: `.row-flash.freshness-row-enter` runs `freshness-row-in 180ms cubic-bezier(.2,.8,.2,1) both, tatibRowFlash 2.6s linear 180ms 1`; `.tatib__item.freshness-row-enter.tatib__flash` runs `freshness-row-in 180ms cubic-bezier(.2,.8,.2,1) both, tatibFlash 1.3s var(--ease-timing) 180ms 1`. The enter class stays on the row, as it does today.
- **Rationale**: Both `.row-flash` / `.tatib__flash` and `.freshness-row-enter` set the single `animation` shorthand, so whichever rule wins in the cascade erases the other. A combined rule sequences enter (180ms) then flash (existing duration and keyframes, 180ms delay). Per the owner decision at gate 1, added rows flash as well as enter. Keeping `freshness-row-enter` on the row preserves the existing spec 293 assertion in `test_added_entry_enters_and_deleted_entry_leaves_with_neighbours_sliding`. Reduced motion skips enter by not adding its class; the flash colour still plays, as R85 allows. CSS owns the timing, so no JS timers can race a second save or a test.
- **Alternatives considered**: (a) JS `setTimeout` that removes the enter class and adds the flash after 180ms — rejected: duplicates the CSS timing, makes the class state time-dependent, and breaks the existing instant class assertion. (b) Reorder the CSS rules so flash wins — rejected: the enter motion would disappear. (c) A new keyframe combining enter and flash — rejected: duplicates the shipped keyframes; the existing numbers are reused.
- **Provenance**: owner decision at gate 1 (2026-12-24: added rows also flash); research — `static/styles/design/components.css:642,739,743,1839,1845`, `reading.js:374-380`, `tests/e2e/test_inplace_updates.py:203`.

## D005 — Tests extend the existing in-place E2E module and keep its cases unchanged

- **Decision**: Add ten focused Playwright E2E tests to `tests/e2e/test_inplace_updates.py`, one behaviour per test, asserting classes on every row/entry and DOM-node identity for unchanged rows. Leave every current test in that module unchanged. Run targeted modules only and record that no full-suite result is claimed.
- **Rationale**: The acceptance is user-visible browser behaviour; the module already owns spec 293's in-place harness, helper methods and fixtures. Existing tests assert the behaviours that must not regress (SC-005), so leaving them untouched is real evidence.
- **Alternatives considered**: (a) A new E2E module — rejected: duplicates the fixture and helpers for no isolation gain. (b) JS unit tests for the signature helper — rejected: the repo's convention puts user-visible acceptance in Playwright E2E; the signature is internal to the DOM reconciler.
- **Provenance**: research — `tests/e2e/test_inplace_updates.py`, `docs/PROCESS.md` TDD repo block, `scripts/run_e2e.py`.

## Open

<!-- empty when Phase 0 is finished; anything here blocks Phase 1 -->
