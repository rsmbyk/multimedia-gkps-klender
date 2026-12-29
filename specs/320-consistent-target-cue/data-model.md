# Data Model: One consistent target highlight cue

**Spec**: `specs/320-consistent-target-cue/spec.md`

`none` — no model, field, endpoint, template record or persistence change. The
slice is client-side presentation plus one URL query parameter read by an
existing view:

- **Target markers** are the existing DOM attributes the server already
  renders: `#ti-<anchor>` for a Tata Ibadah stage entry and
  `data-search-target="true"` on Bible and song target verses. They exist only
  while the page is on stage.
- **Target cue** is transient browser state in `static/web/reading.js`: the
  active set of target elements carrying `.target-flash`, its `animationend` /
  `animationcancel` listeners and its fallback timer. It is discarded at
  animation end, on cancel, on retarget or when its node leaves the page.
- **Save cue** remains the existing reconciler state: `.row-flash` on changed
  or added sidebar/contents rows and `.tatib__flash` on changed or added stage
  entries, plus `.freshness-row-enter` for added rows. Only its CSS animation
  changes.
- **Song entry target** is carried on the song route as `?verses=<ids>` (verse
  primary keys) or `?verses=all` (legacy entry with no named verses); absent
  means no target. `SongDetailView` resolves it to the song's active
  `Verse` rows and the template marks them with `data-search-target="true"`.
  Nothing is stored or sent.

## Invariants

- A target flash never outlives its animation: when the cue ends the target
  element carries no `.target-flash` class and no tint (FR-001, FR-002).
- At most one destination target flash runs at a time; a new target pick
  releases the old target cue at once and starts the full cue on the new
  target (FR-001, FR-003, FR-012).
- A target cue never removes a save cue early and a save cue never removes a
  target cue early (FR-012, Edge Cases).
- Target markers exist only for content that exists and is visible; a missing,
  removed, hidden or out-of-range target produces no flash and no error
  (FR-007).
- Save recipients, node identity and enter/exit/slide rules are unchanged
  (FR-008, FR-011).
