# Data Model: dock download state, in-place list updates and the stale-screen sweep

**Spec**: `specs/323-dock-download-progress/spec.md` (Accepted — gate 1, 2026-12-31)

## Entities

n/a — no persisted entity: the slice adds no model, migration, table column, payload key or
stored state. The companion's `transfers` and `auto_downloads` tables and the projector islands
(`projectorEntryData`, `projectorScreenData`) are read as they exist today; the download-state
mark, the in-place reconciler's change kind and the corrected screen are presentation facts of a
page's own life.

## Browser-side view state (not persisted, named for the plan)

### Download-state mark (per media entry, `obs-dock.js` page memory)

| Field | Source | Meaning |
| --- | --- | --- |
| `state` | derived (D002) | `available` · `online` · `missing` · `downloading` · `failed` · `unknown` |
| `progress` | transfer `bytes_done` / `size` | 0..1 when `size` > 0; `null` = indeterminate (`size` 0) or not downloading |
| `error` | transfer `error` | shown in the mark's title only when `failed` |

**Validation / precedence** (FR-001, FR-002, FR-004): companion not answered or unreachable →
`unknown`; SHA in `/v1/files` → `available`; SHA in `/v1/transfers` with `status: active` or in
`retrying` → `downloading`; the SHA's latest transfer `status: failed` and not in `retrying` →
`failed`; SHA in the manifest → `online`; else `missing`.

### In-memory "asked" set (`obs-dock.js` page memory)

The SHAs the dock has already asked the companion to auto-download in this page life; cleared
when the manifest set or the service changes. Never persisted (FR-005, D003).

### Media file state (per SHA, derived from the existing sources)

What the mark is derived from — local files, active/retrying transfer rows, the cloud manifest
rows with `eligible_until` — as listed in the spec's Key Entities. Nothing is written by the
slice: the writes are the existing companion endpoints (`/v1/auto-downloads/sync`,
`/v1/transfers`) and the existing display-state verbs (FR-013, FR-015, FR-016).

### Corrected live screen (`display.js` state, written by the correcting surface)

The existing browser-local display state `{service, screen, on, translation, goto}`; the slice
only writes a corrected `screen` through the existing `write()` / `gkpsDisplay.screen()` verbs
when the shared decision lands somewhere other than the stored screen (FR-016).

## Invariants

- I1 — The state precedence of D002 never returns `missing` before the companion answered and
  never `unknown` once it did (FR-002).
- I2 — A poll that advances a transfer's `bytes_done` changes only the mark's `--progress`,
  `data-progress`, `aria-label` and `title`; no row, block or list node is rebuilt (FR-003,
  FR-007).
- I3 — The manifest hash set sent to `/v1/auto-downloads/sync` is the whole manifest's, never the
  open service's alone (D003), so pruning never deletes another service's retry rows.
- I4 — The dock writes the display state only when the service it shows is the one on air and
  the decision moved the screen (FR-011).
- I5 — An unchanged row keeps its DOM node, its hover/focus and takes no flash class (FR-007).
- I6 — After a re-read, a screen row exists in the dock only for a screen in the fresh island; a
  removed screen's row is gone (FR-007, FR-010, FR-012).
- I7 — The overlay and the media source never index the fresh screens with the stored screen
  number; every paint goes through `GKPSDisplayTransitions.decide` (FR-013).
- I8 — `decide` keeps its passage, song and title-only rules unchanged; only a text entry whose
  screen layout changed takes the new landing rule (FR-014, D008).
- I9 — No new identifier: `li[data-entry-key]` and `data-screen` are the reconciler's keys
  (FR-009).

## Not modelled

- A persisted "download state" for an entry — the mark is derived on every paint from the three
  existing sources; nothing is stored.
- A dock-side retry counter or backoff — the companion's `auto_downloads` row owns retries
  (D003).
- A user-facing "start download" command for a non-live entry — owner decision (Clarify
  2026-12-31): downloads are automatic for every media entry; the mark is report-only.
