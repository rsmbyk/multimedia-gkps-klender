# Implementation Plan: Preview the current value in a service entry's new/edit modal

**Spec**: `specs/281-entry-modal-preview/spec.md`
**Branch**: `feat/281-entry-modal-preview`
**Base**: `6408edfa` (`feat/279` merge on the worktree), 2026-12-13
**Bump**: patch 1.41.3 → 1.42.1 (declared at Plan; not applied — the slice is uncommitted)
**Preview**: `specs/281-entry-modal-preview/preview/README.md` (live)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0, Django REST Framework; browser JavaScript/jQuery; Django templates |
| Primary dependencies | `multimedia.web.reading.views`, `multimedia.tatib.models`, `multimedia.tatib.screen_breaks.line_shape`, `static/web/entries.js`, `static/web/media-entry.js`, `static/web/media-pdf.js`, `static/web/preview.js`, `static/styles/design/components.css`; Playwright (Python) E2E via Django `StaticLiveServerTestCase` |
| Storage | PostgreSQL; no schema, model or migration change |
| Testing | Django `manage.py test` on throwaway DB `gkps146`; new app tests (9) and new E2E (2) plus the existing `test_entry_preview.py` module; full modules have pre-existing red on the base |
| Target platform | Vercel (`@vercel/python`) and the browser; no new deployment surface |
| Project type | Server-rendered Django app with template partials and vanilla JS |
| Performance goals | No new network/model/render path for Save; Preview is one POST per open plus the existing media loads; no p95 goal |
| Constraints | Read-only preview; no Save payload/model/route change; slides chosen but unsaved are imported to the Media Library so they render; the dialog stays above the page sidebars; the confirm layer is hidden when its popover is closed |
| Scale / scope | Four entry kinds × create/edit; text saved/reset split, passage range, song selection, media image/audio/video/PDF/slides; disabled states; closing/focus return |

## Constitution Check

`CONSTITUTION.md` is not present at the repo root (SDD-01: optional, never auto-created), so
there is no principle table to check. Re-checked after Phase 1: still absent; no check is owed.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — no database entity; the form payload, preview fragment and media source are
  render-time/DOM entities; invariants and not-modelled.
- `contracts/entry-preview.md` — the one new interface (`POST /editor/entry/preview/`) and what is
  deliberately not exposed.
- `quickstart.md` — how to run the 9 app tests and 2 E2E tests on `gkps146`, the base comparison,
  the probes, and the live preview path.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 + FR-001/002/003 + SC-001 — new text preview, read-only split | `_entry_form.html` button; `entries.js` `openFormPreview`/`wireEntryPreview`; `views.py` `entry_preview`/`_text_preview_values`; `_entry_preview_fragment.html` | `test` → `tests/e2e/test_entry_preview.py::EntryPreviewE2ETests::test_the_modal_preview_shows_each_kind_before_saving` (media/song/passage blocks) + `multimedia/web/reading/test_entry_preview.py` text tests | The e2e covers passage/song/media; text endpoint is covered by the app tests |
| US1/AC2 + FR-003 + SC-003 — edited text keeps the saved split when the shape matches | `views.py` `_text_preview_values` (line-shape check) + fragment | `test` → `multimedia.web.reading.test_entry_preview::test_text_preview_keeps_the_saved_split_and_is_read_only` | 200, `data-can-edit="false"`, `data-screen-breaks="[1, 3]"`, `Add break` |
| US1/AC3 + FR-003 + SC-003 — line-shape change resets the split with the notice | same | `test` → `...::test_text_preview_resets_the_split_when_the_line_shape_changes` | `data-screen-breaks="null"` + reset notice |
| US1/AC4 + FR-004 + SC-001 — passage reference and full range | `views.py` `_modal_entry`/`_entry_preview`; fragment passage branch | `test` → `...::test_scripture_preview_renders_the_range_and_is_read_only` + e2e passage block | `Matius 5:2-3`, `ayat 2/3`, not `ayat 4` |
| US1/AC5 + FR-004 + SC-001 — song heading and selected verses under tabs | same + fragment song branch | `test` → `...::test_song_preview_renders_the_selected_verses_under_tabs` + e2e song block | heading, `bait 1/3`, not `bait 2`, tabs `1`/`3` |
| US1/AC6/7 + FR-005 + SC-001 — media from file bytes or sha256; slides imported | `media-entry.js` `source`/`previewEntry`, `media-pdf.js` `loadBytes`, `preview.js` `loadInlineImage`/`loadBytes`, `entries.js` `mediaPreviewMarkup`, fragment media branches | `test` → e2e `...test_the_modal_preview_shows_each_kind_before_saving` (chosen PNG) + `probe_slides.py` (uploaded/library slides) | The e2e covers a chosen image; slides via the probe |
| US2/AC1/2/3 + FR-002 + SC-002 — unsaved form values appear; stage unchanged | `entries.js` `previewPayload` + `views.py` endpoint | `test` → e2e `...test_the_modal_preview_shows_the_edited_text_before_saving` | new words in the dialog; stage unchanged |
| US3/AC1-4 + FR-001/006 + SC-008 — disabled until previewable, mirrors Save | `entries.js` `sync` (button disabled = save disabled), `media-entry.js` `change` dispatch, `components.css` disabled | `inspection` — `sync()` reads `save.disabled`; e2e media `expect(...).to_be_enabled` after a file | Empty text / incomplete passage / empty song / no media are the disabled cases |
| US4/AC1-3 + FR-007 + SC-007 — close only the preview; modal stays open; focus returns | `preview.js` `openContent`/`closePreview`/`origin`/`trigger`; `_entry_form.html` | `inspection` — origin/trigger retained and focus restored on close; existing preview close e2e covers the dialog alone | Not a dedicated e2e for the modal-preview pairing |
| US5/AC1-3 + FR-006 + SC-004 — read-only: no save, no editable gaps, empty save URL | fragment `preview_readonly`/`editor_enabled`; `preview.js` `saveBreaks` guard; app test | `test` → `...::test_text_preview_keeps_the_saved_split_and_is_read_only` (`data-can-edit="false"`) + `inspection` of the JS guard | No save URL for modal text |
| FR-008 + SC-006 — dialog above sidebars; confirm layer hidden when popover closed | `components.css` `#previewModal { z-index: 2147483647 }`, `.preview__confirm-layer:not(:popover-open) { display: none }` | `inspection` + existing e2e `test_the_preview_dialog_sits_on_the_shared_scrim` | z-index/overlays; scrim unchanged |
| FR-009 + SC-009 — one read-only route; no Save/model/payload change | `urls.py`, `views.py`, diff | `inspection` — no model/migration/save payload/route; only the new preview route; full-suite delta vs base | Branch 104F/81E vs base 107F/106E; difference = new tests on base |
| SC-005 — action-row geometry and media-note centring | `components.css` `.editor__preview`, `:has(.editor__preview)` ordering, `.media-entry__note` | `inspection` + `probe_slides.py` (10 assertions: 326px/1114px/dx=dy=0/1-2) | Probe is the measured evidence |

**Verification split**: 13 test · 8 inspection · 0 manual.

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| none — no constitution violation and no complexity deviation | — | — |

## Project Structure

### Documentation

```
specs/281-entry-modal-preview/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/README.md  contracts/entry-preview.md
  checklists/requirements.md
  preview/README.md
```

### Source

```
multimedia/web/reading/views.py                 _text_preview_values, _modal_entry, entry_preview,
                                               _screen_state_signature_parts
multimedia/web/urls.py                          editor/entry/preview/ → web-entry-preview
multimedia/web/templates/reading/_entry_form.html  Preview button + status slot
multimedia/web/templates/reading/_entry_preview_fragment.html  new shared fragment (media inline + text gaps)
multimedia/web/templates/reading/_preview_src.html  delegates to the fragment
static/web/entries.js                           previewPayload, mediaPreviewMarkup, openFormPreview, wireEntryPreview
static/web/media-entry.js                       source/previewEntry (blob vs sha; slides import), change dispatch
static/web/media-pdf.js                         loadBytes for object-URL PDFs/slides
static/web/preview.js                           openContent refactor, inline image/pdf loading, revokeInlineContent
static/styles/design/components.css              .editor__preview, action-row ordering, media-note centring,
                                               #previewModal z-index, confirm-layer display:none
tests/e2e/test_entry_preview.py                 two modal-preview tests + verse-ID fixture fix
multimedia/web/reading/test_entry_preview.py     new endpoint test module (9 tests)
```

### Structure Decision

The preview is built server-side from the form's values by one read-only endpoint that renders
the same `_entry_preview_fragment.html` the stage uses, so the modal and the stage cannot drift.
The control reads the form through the same controls the form submits (pickers write hidden
selects, verses are checkboxes), POSTs a small JSON payload, and opens the returned HTML in
`#previewModal` via the existing `gkpsPreview.open` seam. Media has no server copy until save, so
the client builds the media markup from a blob URL (chosen file) or the sha256 (library file);
slides are imported to the Media Library first because the PDF companion needs a library identity.
Read-only is carried by `editor_enabled=false`/`preview_readonly=true` on the fragment, which the
dialog already honours; `saveBreaks` refuses a non-editable split. The action row's order and the
status slot are CSS `:has()`-driven, so Save/Cancel markup is untouched. The dialog's z-index and
the confirm layer's closed state are two CSS fixes for layer/visibility, not new components.

## Exit Gate

| Check | Result |
| --- | --- |
| Requirement coverage | 9/9 FR, 9/9 SC (SC-001–SC-009), US1–US5 and their scenarios in the traceability table |
| Entity coverage | form payload, preview fragment, media source in `data-model.md`; no database entity |
| Interface coverage | one interface documented in `contracts/entry-preview.md`; nothing else exposed |
| Decision provenance | `research.md` D001–D007; slides-import and read-only scope are recorded decisions/assumptions |
| Constitution conformance | no `CONSTITUTION.md`; n/a by SDD-01, no violation |
| Zero unknowns | `research.md` reports 0 |
| Verification declared | every traceability row names a method; 13 test · 8 inspection · 0 manual |
| Green evidence | 9/9 app tests OK; 2/2 new E2E OK on `gkps146`; the three `test_entry_preview.py` errors are pre-existing on the base |

**Quickstart runnability**: the commands in `quickstart.md` run; the full `test_entry_preview.py`
module's three pre-existing errors (arrow-key/header-scroll, `#chapters` intercepts the preview
body) reproduce on the base and are not slice failures. The new tests are red on the unmodified
base (no button/endpoint) and green on the slice.