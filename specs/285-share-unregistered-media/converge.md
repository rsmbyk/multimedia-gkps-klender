# Convergence: Share a local file that has no server identity yet (spec 285)

## Pass 1 — 2026-12-13

**Checked**: every row of `plan.md`'s traceability table against the working tree —
`multimedia/web/reading/views.py`, `multimedia/media_handoff.py`,
`static/web/media-handoff.js`, `static/web/media-library.js`,
`static/web/media-entry.js`, and the test suites — by the method each row declared.

**Evidence**

- `test` rows, endpoint lane (FR-001/002/003/006/007, SC-003):
  `multimedia.web.test_media` — 33 ran; the seven new cases
  (`test_begin_registers_an_unregistered_local_file_from_metadata`,
  `test_begin_without_metadata_for_an_unknown_sha_answers_json_404`,
  `test_begin_with_conflicting_metadata_answers_json_409`,
  `test_begin_with_invalid_metadata_answers_json_400_and_creates_nothing`,
  `test_unknown_share_operation_answers_json_404`,
  `test_begin_answers_json_405_to_a_get`,
  `test_begin_share_treats_an_available_share_without_expiry_as_not_live`) and all
  pre-existing share/registration/CSRF cases pass. Red was proven first, before the
  candidate existed: the registers case failed `404 != 200` with a `<!doctype html>`
  body — the reported alert's source.
- `test` rows, browser lane (US1/AC1–2, US2/AC2, FR-004/005, SC-001/002):
  the three share cases in `tests.e2e.test_media_library` pass (registers,
  alert-names-status, fresh-page CSRF). Red-by-stash: with the candidate source
  stashed, the registers case fails `404 != 200` and the alert case fails with
  `['Unexpected token \'<\', "<!DOCTYPE "... is not valid JSON']` — the user's exact
  alert — then the restored candidate turns both green.
- Full neighbouring module: `tests.e2e.test_media_library` — 61 ran, 58 pass. The 3
  failures (`test_a_long_transfer_name_still_ellipsizes_at_the_pinned_column`,
  `test_media_entry_has_roomy_spacing_and_wraps_on_narrow_screen`,
  `test_the_icon_column_holds_in_a_narrow_dialog`) and the 2 unit-lane failures in
  `test_media` (`test_the_rest_carries_only_the_built_in_blank` —
  `'entry_key'`; `test_video_has_a_screen_and_a_rest_in_service_order` —
  `<h3>Audio</h3>`) fail identically with the candidate stashed: pre-existing on the
  base commit, not gaps in this slice.
- `inspection` row (FR-005 entry-dialog half): `media-entry.js::responseJson` now
  reads text, parses tolerantly, and throws the server's `error` or an HTTP-named
  message; `uploadOnline`'s begin parse goes through it and re-attaches
  `unconfigured` on 503, preserving the submit handler's distinction
  (`media-entry.js` *Online sharing is not configured*).
- `manual` row (SC-001): the original repro loop against the candidate server
  (`127.0.0.1:8768`, R2 env loaded): unregistered `sample.pptx` sha with metadata →
  HTTP 200 permission JSON; unknown sha without metadata → HTTP 404
  `{"error": "This file is not registered on the server."}`; GET → HTTP 405 JSON;
  the same sha again with no metadata → HTTP 200 (identity now stored).
- `manage.py check`: no issues. Diff surface (tracked): the five source files above
  plus tests, board and this pack — no other surface moves.

**Outcome**: Converged, pass 1 of 3. No convergence tasks appended; nothing for the
owner to accept or reopen. Pre-existing reds above stay on the board as their own
cards, as in spec 282's pass.
