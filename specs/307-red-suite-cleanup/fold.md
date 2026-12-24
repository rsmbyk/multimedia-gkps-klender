# Fold — spec 307 (ITEM-331)

**Date**: 2026-12-19
**Capabilities touched**: `search` (added), `reading` (no behaviour change — restoration),
`projector` / `display-state` (no behaviour change — restoration), `testing` (slice-local only).
**Operations**: `added` 1 (`search/R1`); `modified` 0; `removed` 0; `renamed` 0.
**Convergence**: see `converge.md`; every red family was re-measured before its expectation moved.

## What folded

- **Added — `search/R1`** in `docs/spec/search.md`: phrase full-text ranking remains on
  PostgreSQL; other vendors answer the same query shape with a case-insensitive lyric substring
  in ID order, with deleted song/book/verse filtering on both. Source: FR-001 and
  `multimedia/api/search/views.py`. The earlier draft of that file called the fallback
  token-AND; the code is a phrase substring, so the fold now says what the endpoint does.
- **No behaviour change — `reading`**: product repairs restore rules already folded there.
  Editor focus returns to the created row after the delayed dialog close (specs 209/225/234);
  empty invitation tiles mirror the server's kind set (spec 287); the editor title band and
  divider are restored to R10/R54; the phone landing field centres in the stage below the
  toolbar (R15/R88); hymn rows keep the server's number order (R57); a dated-service
  `#ti-<anchor>` result reveals its contents row; the single-screen text preview keeps break
  editing on a dated service (specs 069/070) while a template page and choice option stay
  read-only (spec 279). No new `R<n>` was needed.
- **No behaviour change — `media-library`**: spec 290 row reconciliation keeps its cursor valid
  when a changed row is removed, so the full file list and the available-online glyph paint
  after a status change (restores the already-folded row rendering, not a new rule).
- **No behaviour change — `projector` / `display-state`**: picker sheet-search injection is
  gated to the narrow breakpoint (spec 296 FR-017); Escape belongs to the topmost non-closing
  dialog (spec 273 FR-003); punch-out HUD idle does not hide while a popup is open; the keys
  sheet is the topmost layer so the corner cue hides under it (spec 187 FR-017); the freshness
  poll is single-flight so a slow stale response cannot rewind the page version; a failed
  Go To fetch clears the applied pointer so the next notice retries instead of sticking;
  the dock's re-read seeds its known version from the fetched page rather than adopting
  whatever its first poll sees; a delayed picker close no longer clears `aria-expanded`
  on a picker that reopened inside the close window.
- **Slice-local only — `testing`**: test helpers dismiss drawers through the designed gesture,
  scope editor locators to the open dialog, pin a theme where colour is asserted, settle
  animations before geometry reads, bind fixture verses by PK, hold only the first Go To
  chapter fetch, scope the reading search field by id, and measure rest tint with the pointer
  away. No assertion was deleted, skipped or quarantined.

## Contract conflict recorded (do not silently edit history)

- `docs/spec/reading.md` R30 still carries the older scenario "saving a verse-less song → error /
  Save disabled" without a superseded marker. Spec 286 FR-286-03 (2026-12-13) made Save
  disabled with the named refusal; the product follows spec 286. This needs a separate spec
  clarification before folding one canonical reading rule. Historical spec 162 preview assets
  were not edited.

## Evidence (this run)

- Unit lane: **934 OK on Postgres** and **934 OK on SQLite** (`unit-pg-2.log`, `unit-sqlite-2.log`).
- E2E targeted green: projector 82/82 serial, reading 102/102, obs_dock 17/17,
  obs_dock_follow, dock_keys, entry_pickers, entry_preview, editor 48/48, entries 16/16,
  tatib_templates 49/49, use_template_progress 18/18, media_library 66/66,
  navigation_pending 24/24, search_results_layout, live_reading_freshness 14/14,
  app_settings, single_screen_text_breaks + unified_text_screen_mode, preview_body_ring 7/7.
- Full per-module sweep: **124/124 modules OK** in the final all-serial run
  (`converge.md` Pass 31); the preceding sweep's two reds were root-caused in product
  code (picker aria reset, Go To fetch poison) and fixed there.
- Per-family attributions and commands: `research.md` and `converge.md` (Pass 0–31).

## Known-red card re-attribution (T013)

- All 16 absorbed cards carry a dated 2026-12-19 evidence note and a closure proposal.
- Statuses were left at backlog: BRD-11 reserves closing for the owner.

## Not folded — accepted gap

- `docs/spec/reading.md` R30's unmarked superseded scenario (contract conflict above) was not
  rewritten; a clarification slice owns it.

## Bump

`bump: none` (test repair plus behaviour restoration; no user-visible change beyond FR-001's
dev-mode answer — VER-05).
