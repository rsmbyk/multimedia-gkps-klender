# Research — spec 293: in-place list updates

## D1 — Quiet same-page refresh (no pending state)

- **Decision**: Add a distinct `quiet` navigation option. A quiet `navigate()`
  fetches and applies exactly as today but shows no stage placeholder, no bar,
  no `aria-busy` and no item lock. The `editor:saved` same-page refresh in
  `reading.js` passes `quiet: true` alongside its existing
  `backgroundRefresh: true`; the on-stage sidebar delete in `editors.js` passes
  `quiet: true` on its `refresh` navigation. Destination navigations
  (rail, row clicks, destination-opening creates per specs 209/225/234) are
  unchanged and keep R61/R62 pending state.
- **Rationale**: `backgroundRefresh` already means "the operator did not
  navigate" but today only suppresses focus stealing and nav/ch restoration;
  overloading it with pending suppression would also quiet the freshness
  badge's explicit Reload (`freshness.js` uses a plain `refresh`), which the
  operator asked for by clicking. A separate flag names the intent in one
  place — `navigate()` is the single choke point R61 already mandates.
- **Alternatives considered**: (a) Make every `refresh` quiet — rejected:
  the stale-badge Reload is a deliberate re-read whose pending state R74
  relies on ("badge stays until reload completes"), and a slow refresh with
  no signal at all reads as a freeze. (b) Skip the fetch and patch rows from
  the save response — rejected by spec 134's accepted research: the server
  page is the source for labels, related rows and counts; deriving them
  client-side duplicates server rendering.
- **Provenance**: research — code traced at `reading.js:1472` (pending-state
  ownership), `reading.js:1930` (`refresh` in `swapsStage`),
  `reading.js:2444` (editor:saved refresh options), `editors.js:550`
  (on-stage delete navigation).

## D2 — Change detection hangs off the reconciler's existing identities

- **Decision**: In `applyPage`, for a quiet refresh only, snapshot the live
  list containers (`#panelBody`, `#chList`) and the stage entries
  (`[data-entry-pk]`, `[data-old-item-pk]`) before reconciling: identity →
  element, its `top`, and its `outerHTML` (sidebar containers only). After
  the existing reconcile + sort/filter passes, diff:
  - identity absent before → entered: add `freshness-row-enter` to the new
    `li`/entry element.
  - identity present, `outerHTML` changed → edited: sidebar rows take
    `row-flash` on their `a.book`/`a.songrow`; stage entries take
    `tatib__flash`. (The saved row's focus target already receives
    `row-flash` in `restoreRequestedFocus`; re-adding the class is a no-op
    restart, and entries gain the cue they lack today.)
  - identity present, `top` moved → FLIP: `translateY(delta)` with
    transition disabled, then a rAF to `transform 200ms var(--ease-timing)`.
    Rows with zero-height rects (filtered out) are skipped.
  - identity gone after → left. For sidebar rows the leaving node is
    pre-marked before reconcile (see D3); stage entries are removed by the
    reconcile itself, so their exit motion is the neighbours' FLIP — the
    leaving entry's own fade is covered where removal is local (D3).
- **Rationale**: `nodeIdentity()` already keys every row/entry the change
  touches (`data-i`, `data-name`, `data-entry-pk`, href fallback), and R73
  requires exactly this diff for external changes. Measuring `top` before
  and after in the same task cannot observe a scrolled-between state, and
  the transform-only FLIP matches the drag-reorder precedent
  (`#chList li { transition: transform 160ms … }`, components.css:3632).
- **Alternatives considered**: (a) Annotate the fresh DOM before reconcile
  and let `reconcileNode` copy classes — rejected: attributes are synced
  from the fresh node, so a marker class would be wiped or leak into
  `isEqualNode` comparisons. (b) FLIP via the Web Animations API
  (`element.animate`) — rejected for consistency: the codebase's list
  motion is CSS-transition based (reorder, freshness), and WAAPI here buys
  nothing.
- **Provenance**: research — `reading.js:200` (`nodeIdentity`),
  `reading.js:277` (`reconcileChildren`), `freshness.js:67` (R73 diff shape),
  `components.css:698` (`freshness-row-in`), `components.css:1798` (flashes).

## D3 — Leaving rows exit before removal, in the two places removal is local

- **Decision**: (1) Sidebar off-stage delete already removes locally in
  `editors.js:applyDelete` — it gains the exit: add `row-exit`
  (`modal-out` keyframes, 150ms), `pointer-events: none`, wait for
  `animationend` (fallback timeout), then remove and retire the group as
  today; focus moves after removal as today. (2) Library file removal
  through `render()` defers the leaving row's removal by the same 150ms
  inside its reconciler (pre-marked rows are skipped by the removal sweep
  and removed on a timer; reduced motion removes immediately). Neighbours
  FLIP at removal time (D2), not before. Entry delete through the server
  refresh is the exception in the next paragraph: the leaving entry is
  removed by the reconcile itself and its exit motion is the neighbours'
  FLIP on both surfaces.
- **Rationale**: An exit animation after the node is gone is impossible, so
  the fade must precede removal wherever removal is deferred-able without
  delaying the save's settlement contract: `applyDelete` is synchronous
  local DOM work (150ms is invisible to the POST, already settled), and the
  library's own `refresh()` already took its time fetching. Entry delete is
  the one path where deferral would delay `viewUpdate` settlement that
  `entries.js` awaits before its local fallback — there the entry leaves
  with the reconcile and the FLIP carries the motion.
- **Alternatives considered**: (a) Optimistic local removal everywhere
  (entries delete included, via the existing `removeDeletedLocally`) —
  rejected: `entries.js` deliberately verifies against the server page
  first (spec 221 fallback exists for when verification fails); making
  local-first the normal path inverts an accepted contract for 150ms of
  polish. (b) Height-collapse transitions on survivors — rejected per
  spec UI/UX: layout properties on every row for one leaving row.
- **Provenance**: research — `editors.js:459` (`applyDelete`),
  `entries.js:1788` (viewUpdate wait), `entries.js:90`
  (`removeDeletedLocally`), `components.css:1000` (`modal-out`).

## D4 — Media Library renders by reconciling `data-sha`, reusing the shell pattern

- **Decision**: Rewrite `render()` in `media-library.js` to build the
  desired child sequence (bucket headings + rows, same filter/sort/group
  logic) and reconcile it against the live list like `reconcileChildren`:
  rows keyed by `data-sha` keep their nodes; a row whose signature changed
  (name/family/size/date/uses/cloud/job state, stored on the element at
  build time) is rebuilt in place via `replaceWith` at the same position;
  new rows enter; left rows exit-then-remove (D3); survivors FLIP when
  they move. Headings are reused by `data-bucket` where the sequence
  allows, else created/removed. The first render into an empty list gets
  no enter animation. `syncRowStops()` and the one-stop keyboard model
  (spec 282) run after, unchanged; focus inside a replaced row is restored
  to the same action by sha + position when the row held it.
- **Rationale**: `replaceChildren()` is the whole complaint in the library;
  keying by the `data-sha` the row already carries is the same identity
  contract as the shell. Signature-on-element avoids a second state map
  drifting from the DOM (the helper's files array is replaced wholesale on
  every refresh anyway).
- **Alternatives considered**: (a) Keep `replaceChildren` and add FLIP by
  measuring all rows before/after — rejected: focus/hover/node survival
  (FR-005, R10) is the requirement, not just motion; rebuilding still
  drops them. (b) Incremental per-action row surgery (remove this row on
  Remove click, patch this row on Share) with full render only on poll —
  rejected: three special cases that must each re-derive grouping/counts,
  against one reconciler used by every path including the poll.
- **Provenance**: research — `media-library.js:159` (`render`),
  `media-library.js:399` (poll guard, spec 283), R10 in
  `docs/spec/media-library.md`, spec 148's one-draw rule.

## D5 — One new CSS class, reusing shipped keyframes

- **Decision**: Add `.row-exit` (and its reduced-motion suppression) to
  `components.css`, animating with the existing `modal-out` keyframes at
  150ms. Enter reuses `.freshness-row-enter`; edited reuses `.row-flash` /
  `.tatib__flash`; FLIP transitions inline from JS use
  `transform 200ms var(--ease-timing)`. JS checks
  `prefers-reduced-motion` before any FLIP/enter/exit deferral.
- **Rationale**: The animate skill's extend-don't-fork rule: every number
  here already ships (180ms enter, 150ms exit recipe, 200ms `--ease`,
  existing flashes). One class is the smallest honest addition — the
  pointer-events lockout during exit has no existing home.
- **Alternatives considered**: (a) A new `row-out` keyframes copy —
  rejected: byte-identical to `modal-out`; a second name invites drift.
  (b) WAAPI `element.animate()` for exit — rejected with D2's rationale.
- **Provenance**: research — `components.css:698`, `:995`, `:1798`;
  `tokens.css:68` (`--ease` 200ms, `--ease-timing`).

**Unknowns remaining: 0.** No question remains that research cannot decide;
the three owner decisions are recorded in spec.md §Clarifications.
