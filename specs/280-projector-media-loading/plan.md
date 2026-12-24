# Implementation Plan: Projector media loading indicator

**Spec**: `specs/280-projector-media-loading/spec.md`
**Branch**: `feat/280-projector-media-loading`
**Card**: ITEM-304
**Base**: `32bd7909` (`develop`), 2026-12-12
**Bump**: patch 1.42.0 → 1.42.1 (declared at Plan; applied at Fold)
**Preview**: `specs/280-projector-media-loading/preview/index.html` (static; also shown
on a black projector-window specimen at gate 1)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0; browser JavaScript (vanilla, IIFE modules in `static/web/`) |
| Primary dependencies | Django template `projector.html`; `static/web/projector.js` + `media-image/audio/video/pdf.js`; `static/styles/design/projector.css`; Playwright (Python) E2E via `StaticLiveServerTestCase` |
| Storage | PostgreSQL; no schema, model, migration or payload change |
| Testing | New e2e `tests/e2e/test_projector_media_loading.py` (red-first per TDD-01) using held companion routes; neighbouring media/projector e2e suites; `coverage` diagnostic only |
| Target platform | Browser projector window (congregation + operator mirrored display); no new deployment surface |
| Project type | Server-rendered Django app, standalone projector page (its own stylesheet, dark-pinned) |
| Performance goals | No new request, prefetch or render path; the ring is one hidden span per media box toggled in the existing renderers. No p95 goal |
| Constraints | No route/view/model/payload/colour change; ring reuses `goto-load-spin` + `--whisper`/`--quiet`; pending semantics per research D7; R3's picture/glyph hiding unchanged |
| Scale / scope | Five media families on one page; four renderer pairs in one JS module |

## Constitution Check

`CONSTITUTION.md` is not present at the repo root (SDD-01: optional, never
auto-created), so there is no principle table to check. Re-checked after Phase 1: still
absent; no check is owed.

## Phase 0 — Research

See `research.md` (D1–D7). **Unknowns remaining: 0.** No question needed asking: the one
owner-owned choice (placement) was answered at Clarify; the rest are builder calls
recorded with alternatives.

## Phase 1 — Design

- `data-model.md` — no persistent data; the per-token pending state and its setters.
- `contracts/README.md` — none, stated explicitly.
- `quickstart.md` — evidence commands (not-yet-runnable until implementation) and the
  by-hand path.
- Preview components are the traceability table's design entries: the six panels of
  `preview/index.html` are the ring's states at the approved numbers (44px ring, 3px
  border, 800ms spin, centred seat).

**Constitution Check after Phase 1**: still no `CONSTITUTION.md`; nothing to conform to.

## Traceability

Every `FR-###`, `SC-###` and story scenario, with its component and verification method.
`test` rows become two TDD tasks (red, then green) per contract C-SDD-TDD.

| Requirement | Component | Verified by |
| --- | --- | --- |
| FR-001 image pending ring | `projector.html` image box span; `projector.css` ring rules; `projector.js` `renderImageScreen`/`clearImageScreen` | `test` — `tests/e2e/test_projector_media_loading.py::test_an_image_screen_shows_the_ring_while_held_then_paints` |
| FR-001 PDF/slides document-load pending ring | `projector.html` pdf/slides box spans; `projector.js` `renderPDFScreen` | `test` — `::test_a_pdf_screen_shows_the_ring_until_its_first_page_paints` |
| FR-001 PDF page-turn paint pending ring | `projector.js` `paintPDFScreen` (ring set at paint start, cleared on settle) | `inspection` — read `paintPDFScreen`/`renderPDFScreen` settle paths in `static/web/projector.js` and confirm set-on-paint / clear-on-resolve / clear-on-reject with the token guard |
| FR-002 audio pending ring | `projector.html` audio box span; `projector.js` `renderAudioScreen` onReady/onError paths | `test` — `::test_an_audio_screen_shows_the_ring_until_ready` |
| FR-002 video pending ring, play button hidden with box preserved | `projector.html` video box span; `projector.css` `.is-loading .screen__video-play`; `projector.js` `renderVideoScreen` | `test` — `::test_a_video_screen_shows_the_ring_and_hides_play_until_ready` |
| FR-003 ring ends on ready | all four renderer settle paths | `test` — the ready assertions in the four tests above (ring hidden after media paints) |
| FR-003 ring ends on failure, glyph alone | image/audio/video/pdf reject paths (`missing.removeAttribute('hidden')`) | `test` — `::test_a_failed_image_load_shows_the_glyph_without_the_ring` |
| FR-003 ring ends on leaving / display-off; superseded load cannot clear the arriving ring | each `clear*Screen` + existing token guards | `inspection` — read the four clear functions and token checks in `projector.js`; confirm every exit path clears its own host only |
| FR-004 no ring on word/rest screens or display-off | renderers host only `[data-media-*]` boxes when `showing && !detour` (unchanged gate) | `test` for rest — `::test_no_ring_on_the_rest_after_a_media_entry`; `inspection` for display-off — confirm that gate in `render*Screen` |
| FR-005 ring treatment, `aria-busy`, status label, reduced motion | `projector.css` ring rules + reduced-motion rule; `projector.js` setters | `test` (size/centre/`aria-busy`/label in the image test); `inspection` (reduced-motion rule beside `.cue-loading`'s) |
| US1 AC1 (image held) | as FR-001 image | `test` — image test held assertion |
| US1 AC2 (image released) | as FR-001 image | `test` — image test ready assertion |
| US1 AC3 (PDF page turn) | as FR-001 paint | `inspection` — paint settle paths (above) |
| US1 AC4 (audio/video held) | as FR-002 | `test` — audio/video tests held assertions |
| US2 AC1 (failure glyph alone) | as FR-003 failure | `test` — failed-image test |
| US2 AC2 (revisit starts clean) | per-visit `clear*Screen` + fresh render | `inspection` — confirm clear-on-leave in the four clear functions; held-then-step-away covered by neighbours staying green |
| US3 AC1 (no ring on words/rest) | as FR-004 | `test` — rest assertion |
| US3 AC2 (display-off dark, no ring) | unchanged `showing` gate | `inspection` — render* gate read (above) |
| SC-001 (44px, centred ≤1px, aria-busy, settles) | as FR-001/FR-005 | `test` — image test measurements |
| SC-002 (audio/video held→ready, play hidden) | as FR-002 | `test` — audio/video tests |
| SC-003 (PDF first paint + page turn) | as FR-001 | `test` (first paint) + `inspection` (page turn) |
| SC-004 (failure glyph alone; words/rest none) | as FR-003/FR-004 | `test` |
| SC-005 (neighbour suites green) | whole change | `test` — targeted run recorded in `converge.md` |

Verification split: **15 test · 5 inspection · 3 test+inspection · 0 manual** (23 rows).

## Plan exit gate (SDD-14)

1. Requirement coverage — every FR/SC/scenario has a row above. ✓
2. Entity coverage — `data-model.md` states there are no persistent entities and names
   the runtime pending state. ✓
3. Interface coverage — `contracts/` states `none` explicitly. ✓
4. Decision provenance — `research.md` D1–D7 with alternatives and provenance. ✓
5. Constitution conformance — no constitution exists; checked twice, nothing owed. ✓
6. Zero unknowns — research exits at 0; the placement question was answered at Clarify. ✓
7. Verification declared — split above; `quickstart.md` commands marked not-yet-runnable
   until implementation, each to be run and recorded at Converge. ✓
