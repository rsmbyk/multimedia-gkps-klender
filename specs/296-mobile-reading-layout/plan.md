# Plan — mobile reading layout revamp (296)

**Slice**: `specs/296-mobile-reading-layout` · **Branch**: `feat/296-mobile-reading-layout` · **Demand**: ITEM-318 (anchor #750)
**Gate 1**: Accepted by the owner 2026-12-15 (spec + preview + assumptions; zero clarification markers).

## Technical Context

- **Stack**: Python 3.12 / Django 4.0.1 / DRF (unchanged); server-rendered templates, vanilla JS; styles in `static/styles/design/{tokens,components,generate}.css`; no new dependency (owner preference: dependency-free, hand-written CSS/JS).
- **Surfaces touched**: `multimedia/web/templates/reading/{base,_entry_acts,_entry_form,_tatib_panel,_songbooks_panel,_song_list,_chapters,song,tatib,media_library,_preview_modal,_generate_modal,_editor_modal}.html`; `static/styles/design/{components,generate}.css`; `static/web/{reading,entries,songs_verse,preview,media-library,date-picker}.js`; tests in `tests/e2e/` (phone viewports) plus geometry probes beside the preview.
- **No-go areas**: endpoints, models, saved values, the >720px presentations, Search design, compact-editor fields, Generate layout (FR-018).
- **Constitution Check**: no `CONSTITUTION.md` exists and none is auto-created (SDD-01) — Principles: n/a, no violation to justify. Re-run after Phase 1 below with the same result.

## Phase 0 — Research

`research.md` (D1–D8): sheet surface, hold timing/cancel, stage-as-scroller at ≤720px, tokenised toolbar heights, audit-chosen modal-fit mechanisms, picker DOM reuse, coarse-pointer gap state, ≥44px/16px minima. Zero unknowns remain; open measurements are assigned to Tasks audits.

## Phase 1 — Design artifacts

- `data-model.md` — UI state model (identity, sheet, seam, gap reveal, picker presentation, fit box); no data change.
- `contracts/README.md` — `none` (no external interface), internal behaviour contracts listed.
- `quickstart.md` — preview + existing stack/test commands; new tests marked not-yet-runnable until Implement.
- Preview components are this table's entries (SDD-13): the 10 preview frames map to US1–US9 below.

## Traceability

`Verified by`: **test** = Playwright (Python) E2E / geometry probe (repo TDD deviation for user-visible acceptance); **manual** = real-device steps in the row; **inspection** = read the named evidence.

| Req | Story/scenario | Component | Verified by |
| --- | --- | --- | --- |
| FR-001 | US1.1–1.3, 1.7 | `base.html` topbar; `reading.js` identity sync; `components.css` ≤720 | test |
| FR-002 | US1.4 | `components.css` stage scroller ≤720; `scrollbars.js` | test |
| FR-003 | US2.1 | `base.html #panelCollapse`; `reading.js` mini transitions | test |
| FR-004 | US2.2 | `base.html #chCollapse`; `components.css .ch__top` | test |
| FR-005 | US2.3 | `_chapters.html`; `components.css` chapter grid ≤720 | test |
| FR-006 | US3.1–3.5 | `_songbooks_panel`, `_song_list`, `_tatib_panel`; `reading.js` hold binding | test |
| FR-007 | US3, US5, US6 (sheet contract) | new sheet dialog markup in `base.html`; focus/dismiss wiring | test |
| FR-008 | US4.1–4.5 | `song.html` verse rows; `songs_verse.js` tap/hold | test |
| FR-009 | US5.1–5.3 | `_entry_acts.html`; `tatib.html` entries; `entries.js` | test |
| FR-010 | US5.4–5.6 | `tatib.html` seams; add sheet; `entries.js` insertion | test |
| FR-011 | US6.1–6.4 | `media-library.js` row builder; sheet actions | test |
| FR-012 | US7.4 | `_entry_form.html .editor__preview`; `components.css` ≤720 | test |
| FR-013 | US7.1 | large frame CSS (`.editor[data-editor-size=large]`); `entries.js` editor open | manual — steps: on a real phone at 390×844 and landscape, open New text and New media, focus each field, confirm actions reachable with keyboard open/closed and content scrolls internally |
| FR-014 | US7.2 | editor/preview/generate dialogs; `preview.js`, `entries.js`, `generate.js` stacking | test |
| FR-015 | US7.3 | all dialogs in fit matrix; geometry probes | test |
| FR-016 | US8.1–8.3 | `preview.js` gap wiring; `.preview__gap` states | test |
| FR-017 | US9.1–9.5 | `entries.js` picker menus; `date-picker.js`; picker CSS ≤720 | test |
| FR-018 | all guardrails (R13/R15/R36, desktop) | existing suites + desktop-viewport E2E spot rows | test |
| SC-001 | target sizes everywhere | probes measuring boxes at 320/390/720 | test |
| SC-002 | toolbar identity + scrollbar lane | geometry probes | test |
| SC-003 | landing centre (R15) | centre probe at phone sizes | test |
| SC-004 | chapter grid/back bar metrics | geometry probes | test |
| SC-005 | gesture grammar per surface | touch-sequence E2E | test |
| SC-006 | keyboard/dvh/safe-area truth | real-device pass: keyboard open in large modal + picker search, landscape, sticky-hover check on rows | manual |
| SC-007 | picker presentations + desktop unchanged | E2E both viewports | test |
| SC-008 | suite health | fast-lane run output read at Converge | inspection |

**Verification split**: 23 test · 1 inspection · 2 manual (26 rows).

## Versioning

`bump: minor` — declared here, shown at gate 2, applied in the pre-merge delivery commit only (VER-03/04). Rationale: a new phone presentation capability across existing surfaces (sheets, grids, gestures), comparable to spec 138's minor; no breaking change to data or endpoints. Card `bump:` set to match.

## Exit gate (SDD-14)

- Requirement coverage — FR-001…FR-018 each traced above. ✔
- Entity coverage — data-model.md entities map to FR-006/007/010/016/017. ✔
- Interface coverage — contracts `none` stated explicitly, internal contracts listed. ✔
- Decision provenance — research.md D1–D8 with alternatives and owners' walk decisions. ✔
- Constitution conformance — no constitution file exists (n/a, recorded). ✔
- Zero unknowns — research open items are assigned audits, not design questions. ✔
- Verification declared — every row has a method; split stated above. ✔
- quickstart runnability — preview opens over `file://`; stack/test commands are the ARCHITECTURE-documented ones; new tests marked not-yet-runnable with reason. ✔

No code is written and `tasks.md` is not created in Plan (SDD-14); Tasks follows.
