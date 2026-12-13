# Convergence: Add a media file from a link

**Spec**: `specs/284-media-link-download/spec.md`
**Passes**: 2 of 3

## Pass 1 — 2026-12-13

Each traceability row was checked by its declared method against the finished code.

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| Live YouTube merged download (the `manual` leg of FR-008, analysis A1) | `partial` → closed by live run | FR-008, SC-002 | In the rebuilt companion image: `parse_link` on a real watch URL previewed the chosen merged 1080p pair estimating 146,178,264 bytes; `fetch_link_file` then downloaded and merged it (146,405,832 bytes) and `import_stream` filed it as family `video`. A direct HTTPS PDF link likewise fetched and imported live earlier in design probing (family `pdf`). One intermediate attempt drew a transient stream-host HTTP 403 from yt-dlp itself; the retry minutes later completed — surfaced to operators as a named failed transfer, per FR-004/FR-009. |

**Outcome**: 0 open findings against the traceability table. All other rows are `checked by test` (runs below) or `checked by inspection` (FR-005's row rendering exercised in the browser lane; FR-012/SC-004 by diff inspection: no Django model, URL, or view file changes — endpoints exist only on the companion). Neighbour-suite failures observed are pre-existing on unmodified `develop` @ `75987246` (identical test names and assertion values re-verified there): 2 in `multimedia.web.test_media`, 3 pixel-exact layout assertions in `tests.e2e.test_media_library`. They are not gaps in this slice and no tasks were appended for them.

Runs (worktree containers, this pass):
- `multimedia.test_link_downloads` + `multimedia.test_local_media` + `multimedia.web.test_media` + `tests.test_docker_compose`: 126 tests, only the 2 pre-existing failures above.
- `tests.e2e.test_media_library` + `tests.e2e.test_media_library_poll`: 64 tests, only the 3 pre-existing failures above; the 3 new link cases and spec 283's poll cases pass.
- `manage.py check` clean; `makemigrations --check --dry-run` reports no changes.
- Companion image rebuilt: `yt-dlp` and `ffmpeg` both run inside it.

## Pass 2 — 2026-12-13

Re-checked the rows Pass 1 touched and the seams with spec 283 (merged on this base): the `media:status` handler now includes the polled file inventory in its existing change comparison, so idle polls still skip the redraw (283's poll tests pass in the run above) while a completed link download's file appears without reload (FR-011, covered by the new e2e case). Diff inspection confirms FR-012: changed files are the companion modules, the Media Library template/JS/CSS, the Dockerfile, tests, and docs — no Django model, URL, or view changes.

**Outcome**: Converged — nothing remains. No `## Phase N: Convergence` tasks appended (no findings to append).

## Accepted gaps

| Gap | Type | Severity | Accepted on |
| --- | --- | --- | --- |
| none | — | — | — |
