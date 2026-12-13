# Implementation Plan: Operator note entry

**Spec**: `specs/287-operator-note-entry/spec.md`
**Branch**: `feat/287-operator-note-entry`
**Bump**: `minor` — a new entry capability (VER-10); `VERSION` unchanged in
this slice's commit, applied with the changelog line in the pre-merge delivery
commit (C-SDD-VER)
**Preview**: `specs/287-operator-note-entry/preview/README.md` (static preview,
gate 1 accepted)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 (`multimedia/tatib`, `multimedia/web/reading`); vanilla JS + jQuery in `static/web` |
| Primary dependencies | none added; Playwright (Python) for user-visible E2E |
| Storage | existing `ServiceEntry` rows + one choices migration (0016); no new table |
| Testing | Django runner; domain/payload/form cases in `multimedia/tatib/tests.py` and `multimedia/web/tests.py` (+ `reading/test_entry_preview.py`), browser acceptance in new `tests/e2e/test_operator_note.py` through `StaticLiveServerTestCase` |
| Target platform | Editor (reading stage), OBS dock, projector window, OBS overlay source — same surfaces as today |
| Project type | Server-rendered Django app; behaviour across Python views/forms and the three JS surfaces |
| Performance goals | none new; one blank screen per note in the existing screen lists |
| Constraints | Shared payload stays one screen/entry list for projector, dock and overlay (spec 259); Go To `search()` untouched (spec 104 freeze); slots keep four kinds (Clarify); no commits before Fold (GIT-06) |
| Scale / scope | One model choice + validation branch, one payload branch, editor form/template/JS wiring at the existing registries, cue branch extension, search page widening; generation copy unchanged |

## Constitution Check

No `CONSTITUTION.md` exists at the base commit — the constitution is optional
and never auto-created (SDD-01), so the table is empty by absence, not by waiver.

Re-checked after Phase 1: pass — the design adds a kind value and branches at
existing registries; no new component, dependency, persisted shape or surface
is introduced, and no principle is needed from a constitution that does not exist.

## Phase 0 — Research

See `research.md` (D001–D007). **Unknowns remaining: 0** (editor field shape,
slot exclusion and search treatment decided by the owner at Clarify; glyph and
tile geometry accepted at gate 1 with the preview).

## Phase 1 — Design

- `data-model.md` — the NOTE choice on `ServiceEntry`, its one blank payload
  screen and entry row, invariants; migration 0016 alters choices only.
- `contracts/` — `http.md`: `kind=note` on the entry endpoints and the preview
  payload, with refusals; neighbours unchanged. The data island is specified
  in `data-model.md`.
- `quickstart.md` — dev-mode run on 8769, targeted unit/E2E commands,
  reduced-motion manual check.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 | `NoteEntryForm` + `KINDS/FORMS` in `entries.py`; add buttons in `tatib.html` | `test` → `OperatorNoteEntryTests::test_add_note_between_entries` (unit), `test_add_note_from_the_between_add_row` (E2E) | contents position + order shift |
| US1/AC2 | entry save/reorder/delete endpoints; stage/toc builders | `test` → `test_edit_reorder_and_delete_a_note` (unit), E2E contents order asserts | delete compacts |
| US1/AC3 | form `clean_text` strip + model clean | `test` → `test_blank_note_text_is_refused`, E2E disabled-save assert | no row created/changed |
| US1/AC4 | `_copy_entry` (unchanged) + generate flow | `test` → template generate cases in `test_tatib_templates.py`-style unit + E2E generate | relative position kept |
| US2/AC1 | `_projector_data` note branch; dock render; cue branch | `test` → `test_operator_note` E2E step-onto asserts (dock live, stage blank, overlay empty, cue label) | one step, three surfaces |
| US2/AC2 | shared screen list order | `test` → same E2E, next-step assert | following song paints as before |
| US2/AC3 | payload branch at list edges | `test` → `test_note_first_and_last_payload` (unit), E2E first/last steps | no next segment after final note |
| US2/AC4 | payload branch per note | `test` → `test_consecutive_notes_each_contribute_one_blank_screen` (unit) | each note its own step |
| US2/AC5 | dock item click path (unchanged) | `test` → E2E modelled on `test_dock_item_click_keeps_hidden` | eye flag kept |
| US3/AC1 | `bandText`/`entryLabel` (unchanged) + cue next branch | `test` → E2E Next band + cue-next DOM asserts | before any step |
| US3/AC2 | dock header toggle vs item jump (unchanged rules) | `test` → E2E header-click no-project + row-click jump asserts | dock R14 |
| FR-001 | `ServiceEntryKind.NOTE`, `clean()` branch in `tatib/models.py` | `test` → `NoteEntryModelTests` (blank refused, resolve empty, kind value 7) | unused fields inert |
| FR-002 | `NoteEntryForm`; `_entry_form.html` note branch; `entries.js` guard | `test` → form/endpoint cases + `test_entry_preview.py` blank-note 400; E2E disabled states | contract in `contracts/http.md` |
| FR-003 | `_tatib_stage` note case; `_toc_mark.html` note glyph; `_entry_kind_icon.html` | `test` → stage/toc rendering asserts in `OperatorNoteEntryTests` | heading = text, mark `note` |
| FR-004 | `_copy_entry` unchanged (D004) | `test` → US1/AC4 rows | copy-as-template too |
| FR-005 | `_projector_data` NOTE branch in `views.py` | `test` → `test_note_payload_is_one_blank_screen_with_the_text_as_label` | title/content = text |
| FR-006 | `renderCue` untitled branches include `note` (`projector.js`) | `test` → E2E cue live/next labels + hover scroll (modelled on the cue-search/verse-counter E2E) | reduced-motion still in SC-003 |
| FR-007 | overlay blank handling (unchanged) | `test` → E2E overlay empty at note step; existing overlay suites green | no overlay code change expected |
| FR-008 | `ENTRY_KIND_MARKS.note` in `obs-dock.js`; generic row paths | `test` → E2E dock asserts (US2/US3 rows) + `test_obs_dock` green | Rest row from the blank screen |
| FR-009 | `SlotKind`/`SLOT_LABELS` unchanged; validate endpoint | `test` → slot-kind values unit assert; note pk to validate answers 400 (existing shape) | template suites green |
| FR-010 | `_page_tatib_rows`/`_page_tatib_hits` widened (`search.py`) | `test` → page-search unit cases on a distinctive note phrase | Go To `search()` untouched |
| FR-011 | no existing-kind code paths changed outside the named branches | `test` → targeted suites in `quickstart.md` (web tests, dock, projector, overlay, templates) | break retirement untouched |
| SC-001 | US1 rows | `test` → the US1 unit + E2E cases above | editor lifecycle + generation |
| SC-002 | US2 rows | `test` → the three-surface E2E | blank stage/overlay, live dock, cued projector |
| SC-003 | FR-006 hover (test) + reduced-motion still | `manual` — quickstart reduced-motion steps; hover half in the FR-006 E2E | OS setting on, step onto a long note |
| SC-004 | FR-011 rows | `test` → same targeted suites | known-red board items unchanged |
| UI/UX preview | implemented surfaces vs `preview/index.html` panels 1–8 | `inspection` — at Converge, compare add row/tile geometry (300px row), glyph at 20px/16px, cue still+hover, dock Rest row against the accepted specimens | gate-1 components are the entries |

**Verification split**: 25 test · 1 inspection · 1 manual

## Plan exit gate (SDD-14)

| Check | Result |
| --- | --- |
| Requirement coverage — every FR/SC/story scenario traced | pass — 27 rows above |
| Entity coverage — note entry, payload screen/entry named | pass — `data-model.md` |
| Interface coverage — endpoints + preview amended, neighbours declared; island specified | pass — `contracts/http.md`, `data-model.md` |
| Decision provenance — every D has rationale, alternatives, provenance | pass — `research.md` D001–D007 |
| Constitution conformance — no constitution, no violations | pass — both checks above |
| Zero unknowns | pass — `research.md` ends at 0; Clarify markers all closed |
| Verification declared — every row has a method and runnable path | pass — split 25/1/1; `quickstart.md` |

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| | | |

No violations.

## Project Structure

### Documentation

```
specs/287-operator-note-entry/
  spec.md plan.md research.md data-model.md quickstart.md
  contracts/README.md contracts/http.md checklists/requirements.md
  preview/README.md preview/index.html preview/assets/
  tasks.md analysis.md converge.md fold.md        (later stages)
```

### Source

```
multimedia/tatib/models.py                          # NOTE=7, clean() text rule, resolve() ('','')
multimedia/tatib/migrations/0016_*.py               # choices-only alteration
multimedia/web/reading/entries.py                   # KINDS/FORMS/TITLES + NoteEntryForm
multimedia/web/reading/views.py                     # _tatib_stage note case; _projector_data note branch; entry_preview note branch
multimedia/web/reading/search.py                    # page rows/hits include NOTE
multimedia/web/templates/reading/tatib.html         # + Note buttons (3 sites)
multimedia/web/templates/reading/_entry_form.html   # note field branch
multimedia/web/templates/reading/_toc_mark.html     # note glyph
multimedia/web/templates/reading/_entry_kind_icon.html  # note glyph branch + include sites
static/web/entries.js                               # note save guard + previewPayload
static/web/obs-dock.js                              # ENTRY_KIND_MARKS.note
static/web/projector.js                             # renderCue running-label branches include note
static/styles/design/components.css                 # empty-actions 300px + narrow rule
multimedia/tatib/tests.py                           # NoteEntryModelTests
multimedia/web/tests.py                             # OperatorNoteEntryTests (forms, endpoints, payload, search, stage)
multimedia/web/reading/test_entry_preview.py        # note preview cases
tests/e2e/test_operator_note.py                     # three-surface acceptance
docs/GLOSSARY.md                                    # Note entry term (Fold-era polish task)
docs/spec/reading.md, dock.md, projector.md, overlay.md  # capabilities folded at Fold
backlog/board.md, backlog/items/ITEM-308-*          # card moves with the slice
VERSION, CHANGELOG.md                               # minor bump + line at delivery (pre-merge)
```

### Structure Decision

Every change lands at an existing registry or branch point — KINDS/FORMS/
TITLES, the payload builder's per-kind branches, the cue's untitled-text
branches, the three mark registries — because D001–D006 established the note
is a new value flowing through shared machinery, not a new subsystem. The one
new file is the E2E module, following the per-surface E2E naming.
