# Implementation Plan: Generated entries carry the slot's title

**Spec**: `specs/260-slot-entry-titles/spec.md` — Accepted at gate 1, 2026-11-29.
**Branch**: `feat/260-slot-entry-titles` (cut from `origin/develop` at `335e82dd`)
**Bump**: `patch` — declared here, shown at gate 2, first stamped 1.37.15 → 1.37.16 and, because
sibling 259 merged with that same number, renumbered to **1.37.17** in the pre-merge merge commit
before the merge.
`origin/develop` still reads `1.37.15` at Plan; re-check before the stamp.
**Preview**: live at `http://127.0.0.1:8780/tatib/324/` against `http://127.0.0.1:8781/tatib/324/`;
values frozen in the spec's `## UI/UX` before gate 1.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0.1; ES5-style vanilla JS |
| Primary dependencies | Django ORM and forms, DRF-free endpoints; no new dependency |
| Change surface | `multimedia/web/reading/views.py` (`entry_form`, `entry_validate`, `tatib_generate`, `_copy_entry`, one helper); `multimedia/web/templates/reading/_entry_form.html` (two Title inputs); `static/web/entries.js` (`newUrl`, `openSlotForm`) |
| Storage | No migration: `ServiceEntry.title` already exists. Only its source at generation changes |
| Testing | Django `Client` tests in `multimedia/web/test_tatib_templates.py`; one Playwright E2E module `tests/e2e/test_slot_title_field.py` for the live Set path (suite deferred to push); `preview/probe.py` and `preview/check_generate.py` for frozen before/after values |
| Target platform | Local Django dev server and Vercel `@vercel/python`; browser Chromium at 1440×900 |
| Performance goals | Same request count and one INSERT per generated row — no extra UPDATE, no new fetch |
| Constraints | No schema or route change; template stays byte-identical; no commit before Fold; no push without a separate word; user-visible acceptance stays Playwright |
| Scale / scope | Four slot kinds exist; the rule touches text and media only (assumption 8) |

## Constitution Check (before Phase 0)

No `CONSTITUTION.md` at the repo root — nothing to check. Complexity Tracking stays empty.

## Phase 0 — Research

See `research.md`: D001–D009, each with rationale, alternatives and provenance. **Unknowns remaining:
0.** The sole Clarify question timed out and is recorded as assumption 8, not carried forward as an
open design question.

## Phase 1 — Design

- `data-model.md` — no schema change; records where the title's authority moves, and the render
  context that carries the lock.
- `contracts/entry-modal.md` — the `slot` query parameter on the New form and the `entry` parameter
  on validation; the readonly field contract.
- `contracts/generate.md` — the unchanged JSON slots shape and the new title source for resolved rows.
- `quickstart.md` — runnable probe, seed, server and targeted-test commands.

The design follows the approved live preview: no new component, no new CSS, no new JS state beyond
one URL parameter.

## Constitution Check (after Phase 1)

Unchanged: still no constitution; no Complexity Tracking entry added.

## Traceability

| Requirement / scenario | Component | Verified by |
| --- | --- | --- |
| US1/AC1 + FR-001 + SC-001 — fill-in's title wins over the settled form's title | `tatib_generate` fill-in branch | `test` → `multimedia.web.test_tatib_templates.SlotTitleGenerationTests.test_fill_in_generated_entry_uses_slot_title` |
| US1/AC2 + FR-002 + SC-002 — text choice's title wins over the option's title | `tatib_generate` choice branch, `_copy_entry` | `test` → `…SlotTitleGenerationTests.test_text_choice_generated_entry_uses_choice_title` |
| US1/AC2 + FR-002 + SC-002 — media choice, same rule with media identity preserved | same | `test` → `…SlotTitleGenerationTests.test_media_choice_generated_entry_uses_choice_title` |
| US2/AC1 + FR-003 + SC-003 — text Set form prefilled and locked | `entry_form`, `_entry_form.html` text field | `test` → `…SlotTitleFormTests.test_text_set_form_prefills_and_locks_title` |
| US2/AC2 — keyboard input cannot change the locked title | `readonly` field on the real modal | `inspection` — `preview/probe.py` `text.afterTyping == "Doa Pembuka"` on slice, `"TYPED"` on base; E2E companion below |
| US2/AC2 — live modal, clicked from Use template → Set | `static/web/entries.js`, `entry_form` | `test` → `tests.e2e.test_slot_title_field.SlotTitleFieldE2ETests.test_set_form_title_prefilled_and_uneditable` (written in Implement, run at push) |
| US2/AC3 + FR-003 — media Set form prefilled and locked | `entry_form`, `_entry_form.html` media field | `test` → `…SlotTitleFormTests.test_media_set_form_prefills_and_locks_title` |
| US2/AC4 + FR-004 — validation error keeps the prefill and the lock | `entry_validate` error render | `test` → `…SlotTitleFormTests.test_validation_error_keeps_slot_title_and_readonly` |
| US3/AC1 + FR-005 — ordinary Add forms stay blank and editable | `_locked_slot_title` guard, `entry_form` | `test` → `…SlotTitleFormTests.test_ordinary_forms_leave_title_editable` |
| US3/AC2 + FR-005 — choice's Add option stays blank and editable | `_entry_parent` + guard | `test` → `…SlotTitleFormTests.test_add_option_form_leaves_title_editable` |
| Edge — an empty slot title stays empty in modal and generated row | same three sites | `test` → `…SlotTitleFormTests.test_empty_slot_title_stays_empty` |
| Edge — a song or passage fill-in/choice keeps its source title | TEXT/MEDIA guard in both generator branches | `inspection` — read both guards and the base/slice `check_generate.py` output; the four-kind fixture includes no song/passage row by design (assumption 8) |
| Edge — an unsettled choice is still refused; template stays byte-identical; SC-005 | existing generation transaction | `test` → existing `multimedia.web.test_tatib_templates` module, named and run with a throwaway database at Converge |
| SC-001 / SC-002 — written records through the real endpoint, both sides | `preview/check_generate.py` through `web-tatib-generate` | `inspection` — base `HACKED`/`Ops A`/`Gambar Opsi`, slice `Doa Pembuka`/`Penutup`/`Gambar Penutup` |
| SC-003 / SC-004 — every modal state, both servers | `preview/probe.py` | `inspection` — Set `readOnly true`, others `false`, both servers' values from the frozen table |
| UI/UX values still match | frozen `## UI/UX` table | `inspection` — re-run both probes after the last edit and compare line by line |
| Change scope | behaviour files only | `inspection` — `git diff --name-only 335e82dd` names `views.py`, `_entry_form.html`, `entries.js`, plus the pack and board at Fold |
| Production confirmation | deployed template page | `manual` — from `/`, open a template, **Use template** → **Set**, read the locked title, **Create**, read the generated row's title |

**Verification split**: 11 test · 6 inspection · 1 manual. The E2E test module is written in
Implement and executed at the push step; the in-between evidence is the fast Django module and the
live probe, as the owner requires.

## Plan exit gate (seven checks)

1. Requirement coverage — every FR, SC and story scenario has a row: pass (FR-001…FR-005, SC-001…SC-005, US1/AC1-2, US2/AC1-4, US3/AC1-2 and the three edge cases).
2. Entity coverage — no new entity; `ServiceEntry.title`, `fill_kind` and `parent` are named in `data-model.md`: pass.
3. Interface coverage — two internal endpoint contracts and their guards are written: pass.
4. Decision provenance — D001–D009 each name rationale, alternatives and provenance: pass.
5. Constitution conformance — no constitution, no violations: pass.
6. Zero unknowns — research exit: pass.
7. Verification declared — split above, with file/function or explicit steps; `quickstart.md` commands run now except the E2E module, marked not-yet-runnable until Implement: pass.

No implementation work is done in Plan and `tasks.md` is not created here; both are gate-2 materials.
