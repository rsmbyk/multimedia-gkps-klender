# Data model: Media Library file-row actions and click-to-preview (spec 282)

No persisted entity changes: no model, migration, endpoint or companion change. This note
records the client-side shapes the slice reads and writes.

## File row (existing, read-only here)

Drawn by `static/web/media-library.js` `row(file)` from the companion's file record:

| Field | Source | Use in this slice |
| --- | --- | --- |
| `sha256` | companion `/files` | row identity (`data-sha`), preview payload host, opener anchor |
| `name` | companion `/files` | filename cell, preview title (escaped), button labels |
| `family` | companion `/files` | icon, meta line, preview payload branch |
| `size`, `uploaded_at` | companion `/files` | meta line (unchanged) |
| `delete_at` | companion `/files` | unused label (unchanged) |
| service uses | Django references (`uses[sha]`) | service-use links (unchanged rendering, Tab order after actions) |
| protected flag | Django references (`protected`) | remove hidden + disabled (unchanged) |
| cloud state | `media:status` event (`online[sha]`, transfers) | share button / cancel ring / available-online glyph + days |

## Keyboard focus state (new, client-side only)

| State | Where | Meaning |
| --- | --- | --- |
| `focusedSha` | `media-library.js` module variable | SHA-256 of the row holding the list's one Tab stop; survives re-renders so a refresh keeps the stop on the same file when it is still listed |
| row `tabindex` | DOM, owned by `syncRowStops()` | `0` on the focused row, `-1` on every other row |
| action-button `tabindex` | DOM, owned by `syncRowStops()` / the acts key handler | only the focused row's holder button is `0`; all other rows' buttons `-1`; disabled buttons (protected remove) are never holders |

## Preview payload (new, client-side only)

One `.entry__preview-src[data-preview-for="<sha256>"]` script template per row, mirroring
`reading/_preview_src.html`'s media branches: family host (`data-preview-image` / `-audio` /
`-video` / `-pdf` / `-slides`) carrying the SHA-256, filename as `preview__ref` title, and
the family's existing unavailable block. Consumed by `static/web/preview.js` exactly as an
entry payload is; no new dialog, loader or endpoint.
