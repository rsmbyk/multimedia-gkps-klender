# Implementation Plan: Note heading icon overlap

**Spec**: `specs/289-note-heading-icon-overlap/spec.md`
**Branch**: `fix/289-note-heading-icon-overlap`
**Bump**: `patch` — a fix restoring the intended heading geometry; `VERSION`
unchanged in this slice's commit, applied with the changelog line in the
pre-merge delivery commit (C-SDD-VER)
**Preview**: `specs/289-note-heading-icon-overlap/preview/index.html` (static
preview, gate 1 accepted)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 templates; CSS in `static/styles/design` |
| Primary dependencies | none added; no browser lane for this slice (owner direction, D003) |
| Storage | none; no migration |
| Testing | Django unit lane: pins in `multimedia/web/tests.py` (`OperatorNoteEntryTests`), neighbouring stage suites; preview inspection |
| Target platform | Reading stage + Generate dialog (editor surfaces) |
| Project type | Server-rendered templates + CSS |
| Performance goals | none |
| Constraints | Other kinds' geometry unchanged (FR-003); Generate scripture/song rows untouched (recorded assumption) |
| Scale / scope | One builder branch revision, two template class/icon placements, two CSS rules |

## Constitution Check

No `CONSTITUTION.md` exists at the base commit — optional, never auto-created
(SDD-01); the table is empty by absence, not by waiver.

Re-checked after Phase 1: pass — two presentation rules join an existing
selector group; nothing else moves.

## Phase 0 — Research

See `research.md` (D001–D003). **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the stage item dict shape change only; no schema change.
- `contracts/` — `none.md`: no external interface changes.
- `quickstart.md` — collectstatic, dev server on 8770, targeted unit lane.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 | builder note branch + `--note` CSS in `views.py`, templates, `components.css` | `inspection` — preview panel 1 vs the implemented stage at Converge | 64px column, body text no heading |
| US1/AC2 | ≤520px media rule | `inspection` — preview resized to ≤520px shows the 60px column clear | same rule group as scripture/song |
| US1/AC3 | builder branch shared with Generate items; `generate.css` column | `inspection` — preview panel 2 vs the Generate dialog | fixed row body text clear |
| FR-001 | `tatib.html` modifier + icon placement; `components.css` rules | `test` → `test_note_stage_item_carries_the_note_modifier_class`, `test_note_heading_column_rules_exist_in_the_stylesheets`, updated `test_note_stage_and_toc_rendering` (untitled shape) | red before the fix (candidate run) |
| FR-002 | `_generate_modal.html` section class; `generate.css` rule | `test` → the stylesheet pin asserts the Generate column rule; item shape shared with FR-001 | other kinds' rows untouched |
| FR-003 | no other selectors moved | `test` → targeted stage/kind suites in `quickstart.md` green | scripture/song/media/text geometry |
| SC-001 | FR-001 + preview | `inspection` — US1/AC1 row | no browser probe (owner direction) |
| SC-002 | FR-002 | `test` → FR-002 pin | 64px rule present over the 24px base |
| SC-003 | FR-003 | `test` → FR-003 suites | known-reds unchanged, per Converge |

**Verification split**: 4 test · 5 inspection · 0 manual

## Plan exit gate (SDD-14)

| Check | Result |
| --- | --- |
| Requirement coverage — every FR/SC/story scenario traced | pass — 9 rows above |
| Entity coverage — stage item shape named | pass — `data-model.md` |
| Interface coverage — none declared with reason | pass — `contracts/none.md` |
| Decision provenance — every D has rationale, alternatives, provenance | pass — `research.md` D001–D003 |
| Constitution conformance — no constitution, no violations | pass — both checks above |
| Zero unknowns | pass — `research.md` ends at 0 |
| Verification declared — every row has a method and runnable path | pass — split 4/5/0; `quickstart.md` |

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| | | |

No violations.

## Project Structure

### Documentation

```
specs/289-note-heading-icon-overlap/
  spec.md plan.md research.md data-model.md quickstart.md
  contracts/none.md checklists/requirements.md
  preview/README.md preview/index.html preview/assets/
  tasks.md analysis.md converge.md fold.md        (later stages)
```

### Source

```
multimedia/web/reading/views.py                    # note branch: untitled-style paras/toc
multimedia/web/templates/reading/tatib.html        # --note class; icon outside the heading
multimedia/web/templates/reading/_generate_modal.html  # fixed-row section class
static/styles/design/components.css                # --note in the 64px/60px rules
static/styles/design/generate.css                  # fixed-row --note column
multimedia/web/tests.py                            # pins + updated 287 rendering pin
docs/spec/reading.md                               # R84 modified at Fold
backlog/board.md, backlog/items/ITEM-310-*         # card moves with the slice
VERSION, CHANGELOG.md                              # patch bump + line at delivery (pre-merge)
```

### Structure Decision

The fix lands exactly where the geometry already lives — the scripture/song
selector group and the builder's untitled-text path — because D001/D002
established the note was missing from both mechanisms rather than needing a
new one.
