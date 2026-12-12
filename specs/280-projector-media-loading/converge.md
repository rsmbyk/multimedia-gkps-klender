# Converge: projector media loading indicator

**Slice**: `specs/280-projector-media-loading` · **Card**: ITEM-304

## Pass 1 — 2026-12-12

**What was checked**: every row of `plan.md`'s traceability table by its declared
method, against the working tree (product diff: `projector.html`,
`static/styles/design/projector.css`, `static/web/projector.js`; evidence:
`tests/e2e/test_projector_media_loading.py`).

### Evidence

- New suite: `tests.e2e.test_projector_media_loading` — **6 tests OK in 35.7 s**
  (sqlite dev-mode harness, main checkout's venv). Covers FR-001 (image, PDF),
  FR-002 (audio, video — play button hidden while pending, visible after),
  FR-003 failure path (glyph alone, no ring), FR-004 rest screen (no ring),
  FR-005 measures in the image test (44×44 px within 1.5 px tolerance, centred
  ≤1.5 px, `aria-busy="true"` then removed, label `Loading media`, computed
  `animation-name: none` under reduced-motion emulation).
- Red proof (TDD-02): with the three product files stashed to base, the image
  test fails by `wait_for_function` timeout — the ring never appears; restored,
  it passes (6.6 s). An earlier red attempt was masked by a bug in the new
  test's own route handlers (two-argument handlers receive `(route, request)`
  in Playwright Python); fixed to one-argument factories before the recorded
  red/green pair above.
- Media neighbours (SC-005 part): `test_image_display` 13/13 OK. Across
  image/pdf/powerpoint/audio/video: 50 ran, 45 passed; the 5 failures
  (`test_preview_turns_pages_and_follows_landscape_size` ×2,
  `test_preview_plays_seeks_and_closes` (video), and the two
  display-off tests) were **reproduced identically on the unmodified tree**
  (same 5, stash comparison) — pre-existing in this environment, not slice
  regressions. The Go To chapter-crossing test in `test_projector` likewise
  times out identically on base and slice here (recorded during T002).
- `test_projector`: 82 ran in 372 s — 70 passed, 5 failures + 7 errors. The 12
  were re-run on the unmodified tree (product files stashed): identical set,
  identical classifications — pre-existing in this environment (Go To
  held-route timeouts, hover/colour and fit measurements), zero slice
  regressions. One of the 12 is the missing-PDF projector test, which touches
  this slice's paths and is likewise base-identical.

### Inspection rows (read from `static/web/projector.js` / `projector.css`)

- **FR-001 PDF page-turn paint**: `paintPDFScreen` calls
  `setMediaLoading(host, true)` at paint start and `false` on both settle
  paths inside the existing token/signal guards; document load keeps the ring
  set from `renderPDFScreen` through the first paint. ✓ checked by inspection
- **FR-003 leaving / superseded**: each `clear*Screen` calls
  `setMediaLoading(<own host>, false)` before dropping the host; every settle
  callback keeps its pre-existing token guard, so a superseded load touches
  neither the arriving ring nor its media. ✓ checked by inspection
- **FR-004/US3 AC2 display-off**: the four `render*Screen` host expressions
  still require `showing && !detour` (unchanged), so hiding the display routes
  through the clears and paints no ring. ✓ checked by inspection
- **FR-005 reduced motion**: the stylesheet's reduced-motion rule now lists
  `.screen__media-loading` beside `.cue-loading`; the image test additionally
  measures `animation-name: none` live. ✓ checked by inspection (+ test measure)
- **US2 AC2 revisit**: leaving a screen clears its ring via `clear*Screen`;
  re-entry starts a fresh render/token. ✓ checked by inspection

### Findings

None. No `missing`, `partial`, `contradicts` or `unrequested` gaps: every
`test` row is green, every `inspection` row was read in the code above, and
the diff contains only the template spans, ring CSS and setter wiring the
plan declares (51 insertions, 13 deletions across the three product files at
pass-1 writing). The five neighbour failures are base-identical environment
reds, dispositioned above — not slice findings.

### Outcome

Pass 1 outcome: **Converged** — every row checked by its declared method, zero
gaps, and SC-005's projector count base-compared identical. No second pass
needed. Folded in `fold.md` (SDD-23).
