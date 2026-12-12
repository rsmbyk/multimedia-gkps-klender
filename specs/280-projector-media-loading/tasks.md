# Tasks: projector media loading indicator

**Spec**: `specs/280-projector-media-loading/spec.md` · **Card**: ITEM-304
**Plan**: `specs/280-projector-media-loading/plan.md` · **Bump**: patch 1.42.0 → 1.42.1

| ID | Task | Acceptance | Depends on |
| --- | --- | --- | --- |
| T001 | Gate 2: owner accepts plan, traceability, unticked checklist, tasks and analysis. | Acceptance recorded in `analysis.md` history; no code before it. | — |
| T002 | Write the failing e2e `tests/e2e/test_projector_media_loading.py` (image held→ready, image failed, audio held→ready, video held→ready with play hidden, PDF held→ready, rest has no ring) following the held-route patterns of `test_image_display.py` / `test_audio_display.py` / `test_video_display.py` / `test_pdf_display.py`. Run it on the unmodified tree and read the failures. | Tests fail for the right reason (no `.screen__media-loading` in the page, TDD-02); the failure output is recorded for Converge. | T001 |
| T003 | Add the ring span (`role="status"`, `aria-label="Loading media"`, `hidden`) to the image, audio, video, PDF and slides boxes in `multimedia/web/templates/reading/projector.html`. | Every media box carries exactly one ring span, hidden by attribute; no other markup change. | T002 |
| T004 | Add the ring rules to `static/styles/design/projector.css`: relative image/PDF boxes, 44px ring (3px, whisper/quiet, `goto-load-spin` 800ms), `[hidden]` guard, video play hidden under `.is-loading`, reduced-motion `animation: none`. | Computed ring is 44×44px centred in its box (measured by T002's assertions); no new colour literal. | T003 |
| T005 | Wire pending state in `static/web/projector.js`: one setter for ring + `aria-busy`, called at each renderer's start and `paintPDFScreen`, cleared on ready, failure and in each `clear*Screen`, all under the existing token guards. | T002 tests pass; ready/error/rest assertions green; no token-guard regression (neighbours in T006). | T004 |
| T006 | Run the new e2e plus neighbours (`test_image_display`, `test_pdf_display`, `test_powerpoint_display`, `test_audio_display`, `test_video_display`, `test_projector`) on a throwaway database. | New suite green; neighbour failures, if any, named against base — never silently absorbed. | T005 |
| T007 | Converge: check every traceability row by its declared method, write pass 1 to `converge.md`, append `## Phase 1: Convergence` here with the inspection verdicts read from the code. | Every row has a result; gaps typed missing/partial/contradicts/unrequested; 0 CRITICAL to Fold. | T006 |
| T008 | Fold: modify `projector/R3`'s unsettled scenario and add `projector/R20` in `docs/spec/projector.md` (slice listed, `last folded` moved), VERSION 1.42.1 + one `CHANGELOG.md` `[Unreleased]` line, card/board to In progress (`spec`/`branch` already recorded), write `fold.md`. | Capability delta idempotent and dated 2026-12-12; version/changelog consistent; card not Done (no PR number exists yet). | T007 |
| T009 | Prepare the delivery commit (spec pack, code, tests, fold records) with the suite green; do not push until the owner's word (GIT-07). | Closing report shows shipped scope, verification split, convergence, folded capabilities, branch/commits, version/changelog line, PR title/body — and asks about pushing (SDD-27). | T008 |

## Phase 1: Convergence (2026-12-12)

Pass 1 in `converge.md`: **Converged**, zero gaps. New suite 6/6 green (red
proven on base first); media neighbours and `test_projector` failures
reproduced identically on the unmodified tree (stash comparison) —
pre-existing in this sqlite/dev environment, named in `converge.md`, never
absorbed silently. Inspection rows (PDF page-turn paint settle paths,
clear/superseded-token behaviour, display-off gate, reduced-motion rule)
read in `projector.js`/`projector.css` and recorded there. Fold follows in
`fold.md`; the delivery commit is prepared locally and unpushed (GIT-07).
