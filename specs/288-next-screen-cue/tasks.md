# Tasks: next-screen congregation cue

**Spec**: `specs/288-next-screen-cue/spec.md`
**Plan**: `specs/288-next-screen-cue/plan.md`
**Verification split**: 15 test · 2 test+inspection · 5 inspection+manual · 0 manual (22 rows)

## Phase 1 — Setup

- [X] T001 Verify the slice worktree, branch `feat/288-next-screen-cue`, the main checkout's venv and the seeded preview service (336) at `http://127.0.0.1:8766/projector?service=336`; run the quickstart setup — `~/.hermes/worktrees/multimedia-gkps-klender/288-next-screen-cue`, `specs/288-next-screen-cue/quickstart.md`
- [ ] T002 Record the targeted unit lane green/red on the untouched base (known-reds from `backlog/board.md` noted, not fixed) — commands in `quickstart.md`

## Phase 2 — Foundational

- [X] T003 [P] Write failing E2E for US1 AC1–AC3 and the edge rows: next screen congregational (`J`/`K`/`Jemaat`/`Kuria`/`Bapa`/`Inang`/`Namaposo` and a joined `P+J`) shows the mark; the current screen being congregational hides it; next song/passage/media/blank rest hides it — `tests/e2e/test_projector_cue.py`
- [X] T004 Implement the mark computation and DOM: `projector.js` `renderCue()` recomputes `nextHasCongregation` from `screenData[current + 1]`/`entries` and toggles `#cue-congregation`; `projector_controls.html` adds the `#congregation-icon` symbol and the non-interactive span outside `#corner-cue`, sibling of `#keys`; `projector.css` adds the 34×24, `right: 74px; bottom: 20px`, bright `var(--on)` rule and `display:none` for `hidden` — `static/web/projector.js`, `multimedia/web/templates/reading/projector_controls.html`, `static/styles/design/projector.css`
- [X] T005 [P] Write failing E2E for US2 AC1–AC3: shown state is 34×24, 8px left of `#keys`, bright `rgb(232,228,220)`, vertically centred, outside the cue and outside the button; plain state is `display:none` with the cue unchanged; narrow cue keeps the next entry reachable — `tests/e2e/test_projector_cue.py`
- [X] T006 Write failing E2E for FR-003/FR-004/FR-005 and SC-001–SC-005: role/label/display none, re-evaluation on move/refresh/initial, last screen/blank rest/leader-only/labels/new entry — `tests/e2e/test_projector_cue.py`
- [X] T007 Manual: run the real-page probe (`/home/rsmbyk/.hermes/cache/scratch/gkps_real_cue_probe.py`) and the mock probe (`specs/288-next-screen-cue/preview/probe.py`); record 1440/900/600/375 measurements, the 375 collision (F1) and the Go To loading slot (F2) in the quickstart/analysis — `specs/288-next-screen-cue/quickstart.md`, `specs/288-next-screen-cue/analysis.md`

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: The projector shows the bright congregation mark immediately left of the keyboard button on the screen immediately before one that has a `join`/`assembly` line, including when that screen starts a new entry.
**Independent test**: step a seeded service 336 to `1/2` (`P: Marilah…`, next `Doa` with `J: Amin.`) and see the mark; step to `2/2` (`J: Amin.`, next `Berdiri` non-congregational) and it hides; open a new entry whose first screen has a congregational line and see it show.

- [X] T008 [US1] Implement the mark's next-screen computation in `renderCue()` (data model: `screenData[current + 1]`, `entries`, blank/text/line-voice rules; no new payload/route/model) — `static/web/projector.js`
- [X] T009 [US1] Add the non-interactive mark DOM (symbol + span) in `projector_controls.html`, outside `#corner-cue` and outside `#keys`, with `role="img"`/label and `hidden` — `multimedia/web/templates/reading/projector_controls.html`
- [X] T010 [US1] Add the mark's 34×24, `right: 74px; bottom: 20px`, bright `var(--on)`, 1:1 SVG and `display:none` rule in `projector.css`; keep the cue and `#keys` unchanged — `static/styles/design/projector.css`
- [X] T011 [US1] Re-run the US1 E2E and the real-page probe; confirm shown/hidden and no other cue change — `tests/e2e/test_projector_cue.py`, scratch probes

## Phase 4 — US2 (P2)

**Goal**: The mark sits in the right-edge control without disturbing the cue, the button or the projected content.
**Independent test**: inspect/click through the plain state (`display:none`, cue text unchanged) and the shown state (34×24/gap/colour/bright/centred) at 1440/900/600/375; toggle keys/plain and confirm no interaction from the mark.

- [X] T012 [US2] Add the FR-003 geometry/colour/box rule and the FR-004 accessibility attributes/CSS in the implementation above; confirm the mark is outside the cue and outside the button and has no click/hover/focus handlers — `static/styles/design/projector.css`, `multimedia/web/templates/reading/projector_controls.html`
- [X] T013 [US2] Re-run the US2 E2E at four widths; record the 375 collision (F1) and the Go To loading slot (F2) for the owner's gate-2 decision, not as silent gaps — `tests/e2e/test_projector_cue.py`, `specs/288-next-screen-cue/analysis.md`

## Phase 5 — Polish

- [ ] T014 Add the mark/next-screen-cue term to `docs/GLOSSARY.md` only if the term is not already canonical; otherwise no change — `docs/GLOSSARY.md`
- [X] T015 Re-run the probes at 1440/900/600/375; confirm no other cue/keyboard change; update the preview README's recorded result and shots — `specs/288-next-screen-cue/preview/README.md`, `specs/288-next-screen-cue/preview/index.html`
- [X] T016 Fold preparation (executed at Fold): capability deltas for `projector` (`docs/spec/projector.md`), card/board moves, patch 1.45.2 and changelog line in the pre-merge delivery commit — `docs/spec/projector.md`, `backlog/`, `VERSION`, `CHANGELOG.md`

## Phase 6 — Convergence

<!-- written by Converge only; absent until it runs -->