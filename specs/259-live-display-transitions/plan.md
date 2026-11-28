# Plan: live display transitions

**Spec**: `specs/259-live-display-transitions/spec.md`
**Branch**: `feat/259-live-display-transitions`
**Delivery**: ITEM-274 (projector), ITEM-275 (dock)
**Declared bump**: patch (from 1.37.15 → 1.37.16)

## Seams checked

1. **Django payload seam** — `ProjectorMetadataTests` in `multimedia/web/tests.py` already reads `projector_entries` and `projector_screens_data` from the rendered context. This is the highest-value seam for FR-001–FR-002: a test can prove stable keys and comparison fields without a browser.
2. **Playwright seam** — `tests/e2e/test_projector.py` and `tests/e2e/test_obs_dock.py` already drive both surfaces with LiveServerTestCase. Service data can be written from another thread while a page is open, so FR-003–FR-014 are measurable end to end.

The question about seams timed out; this plan uses the recommended default above.

## Order (every phase starts with one failing test)

### Phase 1 — Payload identity

1. `multimedia/web/tests.py` — extend `ProjectorMetadataTests`: every entry, including a legacy row, has a stable key independent of index; each carries its version and the fields needed to tell title from content; passage screens carry a verse number, song screens carry a verse id. Run the single test red.
2. `multimedia/web/reading/views.py` — update `_projector_data()` to emit those fields while preserving the existing `screens`/`entries` contract. Run the test green.

### Phase 2 — Detection and refresh

3. `tests/e2e/test_live_display_transitions.py` — add `ProjectorDetectsServiceChangeTests`: a second-thread write changes the service version and the projector's 10 s poll refreshes its entry list; a failed poll keeps the display; at most one refresh is in flight. Run red.
4. `static/web/projector.js` — add a version poll with an in-flight guard, reuse the existing same-browser `update` message for immediate refresh, and refresh the entry list in place. Keep Go To detours untouched.

### Phase 3 — Keep / reset / fallback on the projector

5. `tests/e2e/test_live_display_transitions.py` — add `ProjectorPlaceTests` with one test per decision: add/reorder keeps place and changes the next entry; title-only keeps; content edit restarts; passage keep/reset; song lyric edit; verse deletion fallback; entry deletion fallback skipping dividers and unfilled slots; empty service goes idle. Run each red before its implementation.
6. `static/web/projector.js` — compare fresh and current payloads by stable key and fields, then apply the decision table. Track the live place by entry key plus screen index, never by list index.

### Phase 4 — Dock mirror

7. `tests/e2e/test_live_display_transitions.py` — add `DockMirrorsProjectorTests`: the dock reaches the same entry key and screen index after add, title-only, content, passage, song and deletion changes, repainting only changed rows. Run red.
8. `static/web/display-transitions.js` — extract the pure `decidePlace(oldPayload, newPayload, place)` helper used by both surfaces; include it in the projector page and the dock page after the data islands and before their scripts.
9. `static/web/obs-dock.js` — apply the shared decision to the dock's active row and bait list.

### Phase 5 — Fold

10. Fold the verified behaviour into `docs/spec/projector.md` (next `R17`) and `docs/spec/dock.md` (next `R21`).
11. Set `VERSION` to 1.37.16, add the changelog line, mark ITEM-274/ITEM-275 done on the same PR, and record the bump. No new issue anchors are required.

## Coverage map

| Requirement | Phase / task | Verification |
| --- | --- | --- |
| FR-001 | 1–2 | `ProjectorMetadataTests` stable-key/version assertions |
| FR-002 | 1–2 | `ProjectorMetadataTests` field assertions |
| FR-003 | 3–4 | Playwright cross-client poll + same-browser message |
| FR-004 | 3–4 | Playwright refreshed entry list |
| FR-005 | 5–6 | `ProjectorPlaceTests` add/reorder |
| FR-006 | 5–6 | `ProjectorPlaceTests` title-only |
| FR-007 | 5–6 | `ProjectorPlaceTests` content edit |
| FR-008 | 5–6 | `ProjectorPlaceTests` passage keep/reset |
| FR-009 | 5–6 | `ProjectorPlaceTests` lyric and verse deletion |
| FR-010 | 5–6 | `ProjectorPlaceTests` entry deletion and skip rule |
| FR-011 | 7–9 | `DockMirrorsProjectorTests` |
| FR-012 | 3–4 | Playwright in-flight request log |
| FR-013 | 3–4 | Playwright failed-poll assertion |
| FR-014 | 3–4 | Playwright Go To detour assertion |

## Task list (absolute paths)

- [ ] T001 `multimedia/web/tests.py` — failing payload identity tests (Phase 1)
- [ ] T002 `multimedia/web/reading/views.py` — emit stable keys, versions and comparison fields (Phase 1)
- [ ] T003 `tests/e2e/test_live_display_transitions.py` — failing projector detection tests (Phase 2)
- [ ] T004 `static/web/projector.js` — poll, in-flight guard, in-place refresh, detour guard (Phase 2)
- [ ] T005 `tests/e2e/test_live_display_transitions.py` — failing projector place tests (Phase 3)
- [ ] T006 `static/web/projector.js` — keep/reset/fallback decision table (Phase 3)
- [ ] T007 `tests/e2e/test_live_display_transitions.py` — failing dock mirror tests (Phase 4)
- [ ] T008 `static/web/display-transitions.js` — shared pure decision helper (Phase 4)
- [ ] T009 `static/web/obs-overlay.js` and the two page templates — mirror the decision on the dock (Phase 4)
- [ ] T010 `docs/spec/projector.md`, `docs/spec/dock.md` — fold R17/R21 (Phase 5)
- [ ] T011 `VERSION`, `CHANGELOG.md`, `backlog/board.md`, both cards — release record and close (Phase 5)

## Risks and mitigations

- **Payload churn** — adding fields to the data island can break the projector's established screen-list interface. Mitigation: keep `screens` and `entries` shapes additive; run the existing projector metadata tests in every phase.
- **Concurrent refresh** — two version changes in quick succession can race. Mitigation: one in-flight guard per surface and latest-data-wins in the completion handler.
- **Divider / unfilled slot fallback** — a simplistic `previous` can land on an unprojectable row. Mitigation: fallback scans backwards for the nearest projectable entry, with a test that includes both kinds.
- **Dock divergence** — duplicating the decision table can drift. Mitigation: `static/web/display-transitions.js` is the single pure helper both surfaces call, and the dock E2E asserts it reaches the projector's decision.
