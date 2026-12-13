# Fold: Add a media file from a link

**Capability**: `docs/spec/media-library.md`
**Folded at**: 2026-12-13

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `R12` | A file can be added to the library from a link: Media Library Add from link modal with companion-side parse preview (declared values for Drive/direct, extracted auto-chosen format for YouTube), background companion download shown in Transfers with service and source, the unchanged 200 MB streaming cap, signature-verified import like an upload, SSRF-guarded fetching, and no entry created by the flow. |
| `modified` | `R10` | The status-poll redraw comparison now also covers the event's `files` payload (the event already carried it; only the Media Library's comparison widens), so a file imported on this computer appears without an idle-poll blink. Event shape, cadence, and the no-redraw-on-unchanged rule are otherwise as R10 stated. |

Requirement count for `media-library`: 11 → 12 (R1–R10 untouched — R11 is spec 285's, folded first on develop; R8's 200 MB limit unchanged). Renumbered from R11 at merge: both slices claimed R11 in parallel.

**Not folded — accepted gaps**: none (see `converge.md`; the manual live-YouTube leg was discharged there).

## Drift guard

- **Files changed in this capability**: `multimedia/local_link_downloads.py` (new), `multimedia/local_transfers.py`, `multimedia/local_media.py`, `multimedia/web/templates/reading/media_library.html`, `static/web/media-library.js`, `static/web/media-handoff.js`, `static/styles/design/components.css`, `Dockerfile`, `tests/e2e/test_media_library.py`, `docs/local-media-companion.md` — every changed file is accounted for by R12/R10 above or by the test harness that proves it. `multimedia/test_link_downloads.py` is new test code for the same rows.
- **Declared no behaviour change**: no — this slice adds behaviour (the link path) and widens R10's redraw comparison as above; upload, library picking, R2 sharing/acquisition, and every existing limit are unchanged and covered by their suites (see `converge.md` for the pre-existing failures reproduced on unmodified develop).
