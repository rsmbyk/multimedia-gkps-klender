# Data model: upload progress and control (spec 321)

**Spec**: [`spec.md`](spec.md) (Accepted — gate 1, 2026-12-29) — **Slice**:
`specs/321-upload-progress-and-cancel`

**No persisted entity is added or changed.** No migration, no new table, no new column, no new
field on an existing model. The spec's Key Entities section stands as written: `Transfer` (the
companion's SQLite `transfers` row) and the Django `MediaShare` / `MediaIdentity` models are
untouched; the new states are browser view state and one companion constant.

## Invariants (what the implementation must keep true)

| # | Invariant | From |
| --- | --- | --- |
| I1 | The companion's `transfers` schema is unchanged: `bytes_done` keeps being the count of bytes sent, `status` the same five values (`active`, `completed`, `cancelled`, `failed`), `ended_at` set when the worker ends. | FR-010, FR-016 |
| I2 | `DELETE /v1/transfers/<id>` keeps answering `200 {'cancelled': <bool>}` synchronously after setting the job's cancel event — it does not wait for the worker. | FR-010, FR-016 |
| I3 | `GET /v1/transfers`, `POST /v1/transfers`, `/v1/status`, `/v1/files`, `/v1/import`, `/v1/inspect` keep their request and response shapes. | FR-016, FR-015 |
| I4 | The companion's download path (automatic downloads, link downloads, the scheduler) is unchanged; only the upload block read size and its progress write cadence change. | FR-016 |
| I5 | `MediaShare` rows and the seven-day expiry are untouched; the new `configured` answer reads `GKPS_R2_*` and writes nothing. | FR-013, FR-014 |
| I6 | The Django `MediaIdentity` registration (`media_register`, `_register_media`) is unchanged; a refused save creates no entry. | FR-013 |
| I7 | The entry modal's form fields (`media`, `media_filename`, `title`) and the validate/save submit sequence are unchanged; after a successful upload the handler still sets `form.dataset.mediaReady = 'true'` and re-dispatches submit. | FR-004 |
| I8 | A save that moves no bytes (settled fill-in reopened unchanged, or a library selection already registered) still saves through the existing path and does not leave the button relabelled. | FR-005 |
| I9 | The render signature on a Media Library row (`el._gkpsSignature`) keeps identifying every input `row()` drew from; after D006 it must include the upload identity and state but not `bytes_done`, plus the share state — no stale reuse. | FR-009 |
| I10 | No new global is added beyond the existing `window.gkpsMediaEntry`, `window.gkpsMediaHandoff`, `window.gkpsMediaLibrary`-free surfaces: `gkpsMediaHandoff` keeps `{share, download, poll, open, glyph, getState}`. | FR-016 |

## View state (browser only — not persisted)

- **`media-entry.js` closure**: `uploadState = {xhr, cancelled, busy, saving}` (one new boolean
  `saving`); `onlineConfig = null | true | false` (the server's answer for the current dialog
  open); the drop area's `[data-media-checking]` block.
- **`media-library.js` closure**: `sharing = {<sha>: true}` (pending Share click until the
  handoff answers), `dismissed = {<jobId>: true}` (a job whose cancel the companion acknowledged,
  ignored by `row()` until `jobs` no longer lists it active).
- **CSS state hooks** in `components.css`: `.media-handoff__ring--pending`,
  `.media-handoff__ring--cancelling`, `.media-handoff__ring[disabled]`; the
  `[data-media-checking]` block in the drop area.
