# Contracts: One consistent target highlight cue

**Spec**: `specs/320-consistent-target-cue/spec.md`

`none` — the slice adds no external HTTP API, message channel, event, storage
or persistence interface. It changes only internal reading-shell presentation:

- the internal CSS class contract (`.target-flash` for destination targets;
  existing `.row-flash` / `.tatib__flash` for save recipients, all bound to
  one `targetFlash` keyframe);
- the reading-shell JavaScript target-cue controller;
- the song route's internal query parameter `?verses=<ids|all>`, read by the
  existing `SongDetailView` and emitted by the existing `_entry_jump()` helper
  for entry-header song links. Search-result song URLs stay unchanged.

None of these crosses the server API or a document boundary beyond normal page
navigation.
