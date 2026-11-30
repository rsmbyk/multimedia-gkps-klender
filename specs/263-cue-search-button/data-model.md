# Data Model: Go To search button in the projector corner cue

**Spec**: `specs/263-cue-search-button/spec.md`

## Entities

No new entity. The slice does not add a model, migration, request body, stored record or
`localStorage` key. Every object it touches already belongs to the projector page.

| Existing object | Type | What the slice does with it | From |
| --- | --- | --- | --- |
| `button#cue-find` | DOM control | Added to `div#corner-cue`; exposes `aria-expanded`, `aria-controls="projectorFind"`, an accessible name and a title. | FR-001 |
| `symbol#search-icon` | inline SVG symbol | Added to the cue's existing sprite sheet; drawn by the button's 19×19 `<svg>`. | FR-001 |
| `body.find-open` / `body.find-closing` | CSS state class | Already owned by `openFind` / `closeFind`; the button reads them and mirrors them on `aria-expanded`. | FR-003 |
| `#projectorFind`, `#projectorFindDismiss`, `#projectorFindInput` | existing panel nodes | Opened and focused by the same call the button makes; untouched internally. | FR-002, FR-007 |
| `audioPlaying()`, `gotoBusy`, `keys-open`, `entry-list-open`, `corner-hidden` | existing guards | Continue to decide whether the button can act; no new guard is introduced. | FR-004, FR-005 |

**Relationships**: `button#cue-find` — *opens* → `section#projectorFind` — *uses* → the existing
library index; it has no relationship to the dock, overlay or display-state store.

**Validation**: the button's hit box is 24×24 with a 19×19 icon; its `aria-expanded` value is
`true` only while `body.find-open` is set, and `false` otherwise (FR-001, FR-003).

**State transitions**: `false → true` on button click or `G` → `openFind('g')`; `true → false` on
`Escape`, overlay click or `closeFind()`; no separate button-side toggle (FR-003, FR-004).

## Invariants

- The button is present for every service state, including an empty stage (FR-005).
- While a recording plays or another cue layer owns the pointer, the button cannot move the screen
  (FR-005, FR-007).
- Following cue children shift uniformly by 26px; the shortcuts button's box does not move
  (FR-006, SC-002).

## Not modelled

- The Go To result rows, detour and Back state — owned by `projector/R1` and `projector/R2`.
- Audio playback locks and loading flags — owned by `projector/R5` and the existing fetch guard.
- Server-side service or entry records — no endpoint or field is added by this slice.
