# Contracts: Go To search button in the projector corner cue

**Spec**: `specs/263-cue-search-button/spec.md`

none — the slice exposes no HTTP endpoint, message channel, storage schema or cross-surface event.
It calls the projector page's own `openFind('g')` function and reuses the existing Go To panel; the
button's DOM id and `aria-expanded` attribute are internal product markup, not an external
interface. No consumer outside this page reads them, and no contract file is needed.

## Not exposed

- No new REST/JSON contract, request or response field.
- No new `gkps-display` field or `localStorage` key — the existing `find-open` state is reused.
- No new event name for the OBS dock or overlay; their display channel is untouched.
- No exported library API: `GKPSProjectorLibrary` is only called through its existing `ready`,
  `load` and `lookup` methods by the unchanged Go To path.
