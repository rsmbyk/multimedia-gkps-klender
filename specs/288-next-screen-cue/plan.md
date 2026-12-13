# Implementation Plan: next-screen congregation cue

**Slice**: `specs/288-next-screen-cue` · **Card**: ITEM-311 · **Bump**: patch 1.43.3 → 1.45.2 (declared 1.45.1 at Plan; retaken at delivery — `develop` reached 1.45.1 via spec 289 while this branch was open; applied in the pre-merge delivery commit)
**Base**: `32c0765c` (branch point; `develop` at `0bc4c5bf` includes operator notes spec 287) · **Preview**: real page `http://127.0.0.1:8766/projector?service=336` (slice worktree, seeded service 336); static fallback `specs/288-next-screen-cue/preview/index.html`
**Timeline**: Plan 2026-12-13 · Checklist owner tick · Tasks/Analyze written 2026-12-13 · Gate 2 pending
**Status**: Implemented after gate 2 (F1/F2 accepted into FR-006/SC-006); converged pass 1 with one accepted verification gap (live Go To detour e2e skipped in this environment — see `converge.md`); fold prepared for delivery
**Spec**: `specs/288-next-screen-cue/spec.md` · **Checklist**: `specs/288-next-screen-cue/checklists/requirements.md` (unticked, owner ticks at gate 2)

## Technical Context

- **Language/version**: Python 3.12, Django 4.0; vanilla JavaScript; browser (Chrome/Playwright).
- **Primary dependencies**: `multimedia/web/templates/reading/projector_controls.html`, `static/web/projector.js`, `static/styles/design/projector.css`; Playwright (Python) E2E via `StaticLiveServerTestCase`; no new dependencies.
- **Storage**: PostgreSQL; no schema/model/migration/payload.
- **Testing**: new e2e `tests/e2e/test_projector_cue.py` (to be written at Tasks, red-first per TDD-01); real-page and static probes (scratch harnesses, not repo deliverables); neighbour projector e2e suites; coverage diagnostic.
- **Target platform**: projector window (operator laptop) mirrored to the congregation; no new deployment surface.
- **Project type**: server-rendered Django app; standalone projector page (own stylesheet, dark-pinned).
- **Performance goals**: no new request/prefetch/render path; one span toggled in the existing `renderCue()`; no p95 goal.
- **Constraints**: no route/view/model/payload change; the mark is outside the cue and outside the button (sibling, non-interactive); projected content unchanged; no new asset; the cue's ellipsis/right constraint unchanged except finding F1.
- **Scale/scope**: one projector page, one mark, two states, four widths.

## Constitution Check

No `CONSTITUTION.md` exists in this repo; the project constitution is absent. Checked before Phase 0 and again after Phase 1; nothing owed. (SDD-13.)

## Phases

### Phase 0 — Research

`research.md`: D1–D9 decisions; **0 unknowns**. Owner questions at Clarify answered (placement, size, bright colour, trigger, next-entry vs next screen, right edge, non-interactive, accessible label). Two plan findings F1/F2 recorded as gate-2 decisions, not carried as silent gaps.

### Phase 1 — Data/interface/quickstart

`data-model.md`: no persistent data; runtime `screenData`/`entries`/`current` computation; the DOM span/symbol/CSS rule; edge table.
`contracts/README.md`: none — no route/view/model/serializer/API/external interface.
`quickstart.md`: links, run evidence, by-hand, seeded-service note, not-yet-runnable e2e.
The preview components (`projector_controls.html`, `projector.js`, `projector.css`) are the traceability entries; no runtime change in this phase.

## Traceability

Every FR/SC/story/edge row has a component and a verification method. "test" means the new repo e2e `tests/e2e/test_projector_cue.py` (to be written at Tasks; not yet present).

| # | Spec row | Behaviour required | Component(s) | Verification method | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | US1 AC1 | next screen congregational → mark shown | template span + `projector.js` `renderCue` + CSS | test — new e2e (to write) | Planned |
| 2 | US1 AC2 | current screen congregational → hidden | same | test | Planned |
| 3 | US1 AC3 | next song/passage/media/blank rest → hidden | same | test | Planned |
| 4 | US2 AC1 | left of keyboard, 34×24, bright, 8px gap, centred | template/CSS/JS | inspection + manual (read CSS/JS; real-page probe) | Planned |
| 5 | US2 AC2 | narrow cue ellipsis, next reachable, mark not truncated | CSS/JS | test — new e2e at 375 (with F1 caveat) | Planned |
| 6 | US2 AC3 | not applicable → `display:none`, cue unchanged | CSS/JS | inspection (read `[hidden]`/`renderCue`; plain-state probe) | Planned |
| 7 | Edge last screen | hidden | `projector.js` | test | Planned |
| 8 | Edge blank rest | hidden | `projector.js` | test | Planned |
| 9 | Edge leader-only text | hidden | `projector.js` + `voices.py` | test | Planned |
| 10 | Edge `J`/`K`/`Jemaat`/`Kuria`/`Bapa`/`Inang`/`Namaposo`/`P+J` | shown | `projector.js` + `voices.py` | test | Planned |
| 11 | Edge new entry | shown | `projector.js` | test | Planned |
| 12 | Edge refresh/move | re-evaluates | `projector.js` | test + inspection (e2e step/refresh; read `renderCue` call sites) | Planned |
| 13 | FR-001 | shown | same as 1 | test | Planned |
| 14 | FR-002 | hidden | same as 2/3 | test | Planned |
| 15 | FR-003 | right-edge control, 34×24, bright, outside cue/button | template/CSS/JS | inspection + manual | Planned |
| 16 | FR-004 | role/label/`display:none`, non-interactive | template/CSS/JS | inspection | Planned |
| 17 | FR-005 | re-eval on move/refresh/initial | `projector.js` | test + inspection | Planned |
| 18 | SC-001 | visible/hidden | same as 1/2 | test | Planned |
| 19 | SC-002 | hidden for song/passage/media/blank | same as 3 | test | Planned |
| 20 | SC-003 | leader-only hidden, `J` shown | same as 9/10 | test | Planned |
| 21 | SC-004 | new entry shown | same as 11 | test | Planned |
| 22 | SC-005 | widths/box/colour/gap/no overflow | template/CSS/JS | inspection + manual (probes at 1440/900/600/375; real-page probe; F1 caveat) | Planned |

**Split**: 15 test · 2 test+inspection · 5 inspection+manual · 0 manual (22 rows).

## Plan findings (gate 2, not silent gaps)

- **F1 — narrow-width collision (375).** The mark box starts at x267 (width 34) and the cue's right edge is at 271.5 (375 − (66 + 10vw)); the next button's right edge is the cue's right edge, so the mark overlaps the next button's right ~4.5px. Recommendation: when the mark is shown, reserve its width + gap in the cue's right constraint (`.cue { right: calc(66px + 10vw + 42px) }` under a mark-visible class) or move the mark further left; add FR-006/SC-006. Cost: SC-005's "next-entry button is visible" is visually compromised at 375; the e2e at 375 would need the reserved space. Owner decision needed at gate 2.
- **F2 — Go To loading slot.** `.cue-loading` is 14×14 at `right: 74px; bottom: 25px` (same 74px column, 5px lower); the mark is 34×24 at `right: 74px; bottom: 20px`. While a Go To fetch is active and the next screen is congregational, the spinner paints in the same slot and covers/obscures the mark. Recommendation: hide the mark while `gotoBusy` (toggle a body class in the Go To load begin/end); the spinner is the loading signal. Cost: a partially obscured mark during a Go To fetch; the spinner still signals loading. Add FR-006/SC-006 or a CSS/JS rule; owner decision needed at gate 2.

Both findings are measured, not hypothetical; neither is in the accepted spec. The plan does not silently fold them; the owner decides at gate 2.

## Exit gate (seven checks)

1. **Requirement coverage** — every FR/SC/story/edge row has a traceability row. ✓
2. **Entity coverage** — `data-model.md`: no persistent entities; runtime screen list and computed mark; no new field. ✓
3. **Interface coverage** — `contracts/README.md`: none, stated. ✓
4. **Decision provenance** — `research.md` D1–D9 plus F1/F2 recommendations with provenance. ✓
5. **Constitution conformance** — no `CONSTITUTION.md`; checked before Phase 0 and after Phase 1. ✓
6. **Zero unknowns** — research exits at 0; owner questions answered at Clarify; F1/F2 are decisions recorded for gate 2, not unknowns. ✓
7. **Verification declared** — split (15 test · 2 test+inspection · 5 inspection+manual · 0 manual); quickstart run/not-yet-runnable; e2e to be written at Tasks; F1/F2 verification planned. ✓

## Handoff

Plan exit gate; Checklist (owner ticks; generated, unticked), Tasks/Analyze written (this pack); gate 2 presents the full set; the owner's gate-2 word is the only authorisation to Implement.