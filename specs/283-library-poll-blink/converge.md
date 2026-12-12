# Converge: idle-poll redraw guard (spec 283)

## Pass 1 — 2026-12-13

**Checked**: every row of `plan.md`'s traceability table against the working tree, by its
declared method.

**Evidence**

- `test` rows (12): `tests.e2e.test_media_library_poll` — 2 tests OK. Red proven by
  stashing the guard: `test_an_unchanged_status_poll_does_not_redraw_the_rows` fails on the
  shipped listener (nodes replaced, focus lost); restored guard turns it green, and the
  changed-payload control stays green throughout.
- Neighbours (FR-003/SC-004): spec 148's `test_a_library_refresh_never_moves_a_row` and
  `test_the_library_list_is_drawn_once_per_refresh` OK; spec 282's
  `test_media_row_actions` 12 OK (its glyph-arrival test exercises this listener through
  the real poll route); stage-keyboard media case OK. 17 tests total in the targeted run.
- `inspection` rows: US2/AC2 — transfer payloads differ by `bytes_done` each cycle, so the
  guard falls through to today's render by construction (serialized comparison, checked in
  the diff); FR-004 — `git diff` confined to the listener in `media-library.js` plus
  tests/docs; `media-handoff.js` untouched.
- Live probe (`preview/probe.py`, real 2s timer): before 4 replacements/5s with focus
  lost; after 0 with focus kept — matches `spec.md §UI/UX`.

**Outcome**: Converged, pass 1 of 3. No gaps (`missing`/`partial`/`contradicts`/
`unrequested`: none); no convergence tasks appended.
