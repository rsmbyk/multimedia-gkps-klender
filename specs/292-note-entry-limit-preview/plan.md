# Implementation Plan: Note entry text limit, note modal preview removal, untruncated reading stage

**Spec**: `specs/292-note-entry-limit-preview/spec.md`
**Branch**: `feat/292-note-entry-limit-preview`
**Bump**: `patch` — a behaviour fix: the note form caps at 64, the note modal
loses Preview, and the reading stage stops clamping/previewing notes.
`VERSION` and the changelog line land in the pre-merge delivery commit
(C-SDD-VER).
**Preview**: live at `http://127.0.0.1:8771/tatib/1/` with the four-entry fixture;
`specs/292-note-entry-limit-preview/preview/probe.py` drives the real page and
prints the checks. The gate-1 artifact is the spec pack/checklist, not a static
page.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 (`multimedia/web/reading`); no JS change |
| Primary dependencies | none added; no new package |
| Storage | no schema change, no migration; the existing `ServiceEntry.text` `TextField` stays unbounded |
| Testing | Django runner: 18 focused unit tests (`multimedia/web/tests.py`) + 10 E2E (`tests/e2e/test_operator_note.py`); live Playwright probe at 8771; `manage.py check`/`makemigrations --check` |
| Target platform | reading page `/tatib/<id>/` (editor, stage, contents) and the note new/edit modal; the dock/projector/overlay consume the same data and are unchanged |
| Project type | server-rendered Django templates/forms/views |
| Performance goals | none new; one form field cap and one view branch |
| Constraints | R83's Preview list stays Text/Passage/Song/Media; the removal is note-conditional; notes are never truncated on the stage; other kinds keep their clamp/preview; no migration; no commits before Fold; owner gates |
| Scale / scope | 3 source files, 5 new unit tests + 1 modified stage test, 2 new E2E, 1 live probe, spec pack, board card/row; no model/migration |

## Constitution Check

No `CONSTITUTION.md` exists at the base commit — optional, never auto-created
(SDD-01); the table is empty by absence, not by waiver.

Checked against `docs/PROCESS.md` and ADRs 0001/0002/0006 instead: the change is
three small source edits plus tests, on a slice branch, with the spec pack reviewed
at gate 1 and completed before gate 2. Re-checked after Phase 1: pass — no new
dependency, no schema/migration, no process deviation.

## Phase 0 — Research

See `research.md` (F1–F5, D001–D007). **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the note form field, the unbounded model column, the stage item,
  the `preview: None` payload and the non-UI endpoint; no schema.
- `contracts/none.md` — no external interface; the existing save/preview endpoints
  keep their shapes; the note preview endpoint remains.
- `quickstart.md` — dev server 8771, test DB helper, focused lanes, live probe,
  red-first commands, known-reds note.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 — 64 cap pair, 64 accepted, 65 refused, browser stops at 64 | `NoteEntryForm.text` (`entries.py`); note input (`_entry_form.html`); unit/E2E/probe | `test` → `test_new_note_form_caps_the_text_at_64_characters`, `test_note_text_of_64_characters_is_accepted`, `test_note_text_over_64_characters_is_refused`; `test_note_modal_has_no_preview_and_caps_input_at_64`; probe `typed_value_length: 64` | client `maxlength` mirrors `max_length`; server refuses 65 with the field message |
| US1/AC2 — 65 refused with no entry | `entries.py` `max_length=64`; form clean | `test` → `test_note_text_over_64_characters_is_refused` (400, message, no row); red-first on base | the browser cap prevents most 65 posts; the server is the authority |
| US1/AC3 — 64 saves exactly | `entries.py`; view save | `test` → `test_note_text_of_64_characters_is_accepted` | no truncation on save |
| US2/AC1 — new/edit note modal no Preview | `_entry_form.html` note-conditional action row; `views.py` note branch `preview: None` | `test` → `test_note_modal_has_no_preview_control` (both URLs); `test_note_modal_has_no_preview_and_caps_input_at_64` (E2E); probe count 0 | the endpoint remains; no UI path for notes |
| US2/AC2 — Save/Cancel only | `_entry_form.html` action row | probe `action_buttons` = Save (disabled empty)/Cancel; E2E/probe | the shared row is gated per kind |
| US2/AC3 — Save disabled until text | `_entry_form.html` existing disabled logic | probe `save_disabled: true` empty; E2E/probe | unchanged for other kinds |
| US3/AC1 — four-paragraph note whole, no `…`, no Preview; Edit/Delete remain | `views.py` note branch `clipped: False`, no preview | `test` → `test_note_stage_shows_full_text_and_offers_no_preview` (tail + no preview); E2E stage case; probe pk6 | red-first on base: tail missing + Preview |
| US3/AC2 — 64-character note whole, no Preview | `views.py` note branch | `test` → `test_note_stage_64_characters_is_whole_and_has_no_preview` (regression guard) | a 64-char single paragraph was never clamped on base; pins the rule |
| US3/AC3 — other kinds keep clamp/Preview | `views.py` note branch only; `_entry_form.html` note-conditional action | probe `text_entry.preview_button: true`, `still_clamped: true` (pk4); E2E/unit known reds unchanged | the text row still previews and clamps |
| FR-001 — 64 client + server, blank still refused | `entries.py`; `_entry_form.html`; tests/probe | unit 64/65/maxlength; E2E/probe | the form is the single source; model unchanged |
| FR-002 — modals no Preview; Save/Cancel; endpoint remains | `_entry_form.html`; `views.py`; `contracts/none.md` | unit modal pin; E2E/probe; contracts/none | removal scoped to the note modal/row |
| FR-003 — stage note full/no Preview for any stored length | `views.py` note branch | unit four/64; E2E stage; probe pk6 | old >64 data readable |
| FR-004 — other kinds unchanged | `views.py` note branch only; `_entry_form.html` note-conditional | probe pk4; E2E/unit known reds | text still Preview/clamped |
| FR-005 — new/edited ≤64; old >64 readable | `entries.py`; `views.py` | unit 64/65, stage four/64; probe edit pk5 | form is the limit, not the column |
| SC-001 — 64 saves/65 refused/browser 64 | unit 64/65/maxlength; E2E modal; probe | `test` + E2E + probe | the full pair |
| SC-002 — modals no Preview/Save-Cancel | unit modal; E2E/probe | `test_note_modal_has_no_preview_control`; E2E/probe | both modals |
| SC-003 — stage four/64 whole/no Preview | unit four/64; E2E stage; probe pk6/pk5 | `test` + E2E + probe | edit modal loads pk5 |
| SC-004 — other kinds/no new regression | unit 18/E2E 10; probe pk4; known reds base-verified | focused modules + probe; stash evidence | known reds unchanged |

**Verification split**: 18 unit · 2 E2E · 1 live probe · 1 inspection.

## Plan exit gate (SDD-14)

| Check | Result |
| --- | --- |
| Requirement coverage — every FR/SC/story scenario traced | pass — 18 rows above |
| Entity coverage — note form/model/stage item/payload None named | pass — `data-model.md` |
| Interface coverage — none declared with reason | pass — `contracts/none.md` |
| Decision provenance — every D has rationale, alternatives, provenance | pass — `research.md` D001–D007 |
| Constitution conformance — no constitution, no violations | pass — both checks above |
| Zero unknowns | pass — `research.md` ends at 0 |
| Verification declared — every row has a method and runnable path | pass — split 18/2/1/1; `quickstart.md` |

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| | | |

No violations.

## Project Structure

### Documentation

```
specs/292-note-entry-limit-preview/
  spec.md plan.md research.md data-model.md quickstart.md
  contracts/none.md checklists/requirements.md
  preview/README.md preview/probe.py tests_env.py
  tasks.md analysis.md converge.md fold.md        (later stages)
```

### Source

```
multimedia/web/reading/entries.py                   # NoteEntryForm.text max_length=64
multimedia/web/templates/reading/_entry_form.html    # mirrored maxlength; note-conditional Preview
multimedia/web/reading/views.py                     # note branch: no clamp, preview None
multimedia/web/tests.py                             # 5 new note tests (incl. 64 stage)
tests/e2e/test_operator_note.py                     # 2 new E2E (stage long/modal cap)
specs/292-note-entry-limit-preview/                 # this pack
backlog/board.md, backlog/items/ITEM-313-*           # card + Speccing row
docs/spec/reading.md                                # R84 update at Fold
VERSION, CHANGELOG.md                               # patch + line at delivery (pre-merge)
```

### Structure Decision

The cap lives in the form (server authority) and is mirrored by the template from
the same field, so the client and server cannot drift. Preview removal is
note-conditional in both places the UI reads it: the modal's action row and the
note branch's `preview: None`, which reuses the existing row guard. The stage
exemption is a note-only branch before the generic clamp; other kinds keep the
clamp and their preview. No new subsystem, model or endpoint.

## Fold / delivery (executed at Fold, not before)

- `docs/spec/reading.md` R84: 64-character form, no note-modal Preview, no note-stage
  clamp/preview; other kinds unchanged.
- `backlog/items/ITEM-313-...` status `Done` with the PR number and
  `closed_reason: merged into develop via #PR`; `backlog/board.md` row moves to Done.
- `VERSION` `1.45.4` (patch) and the `CHANGELOG.md` line in the pre-merge commit.
- One delivery commit (spec pack + code + tests + board + VERSION/changelog); PR
  draft, ready when the card's `In review` move is on it; merge is delivery.
- No branch deletion, no worktree removal, no prune after delivery.