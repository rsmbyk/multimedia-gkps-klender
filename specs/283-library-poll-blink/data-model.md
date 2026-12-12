# Data model: idle-poll redraw guard (spec 283)

No persisted entity changes. The slice adds one comparison over two existing client-side
values:

| State | Where | Role after this slice |
| --- | --- | --- |
| `cloud` | `media-library.js` module variable | The `online` map (SHA-256 → deadline) the rows were last drawn from; now also the guard's left-hand side |
| `jobs` | `media-library.js` module variable | The `transfers` array (incl. per-job `bytes_done`) the rows were last drawn from; guard's right-hand side |
| incoming `event.detail.online` / `.transfers` | `media:status` event from `media-handoff.js` | Compared by `JSON.stringify` equality against `cloud`/`jobs`; equal → no render, different → adopt + render |

`files` in the same event is not consumed by the library (its file list comes from its own
`refresh()`), so it plays no part in the guard. No new persisted state, no shape changes.
