# Tasks: Generated entries carry the slot's title

**Spec**: `specs/260-slot-entry-titles/spec.md` (Accepted at gate 1, 2026-11-29)
**Plan**: `specs/260-slot-entry-titles/plan.md` — verification split 11 test · 6 inspection · 1 manual
**Order used**: one thread, Setup → Foundational → US1 → US2 → US3 → Polish → Fold → Delivery.
`[P]` marks order independence, not concurrency.

Chronology: the three behaviour-file edits were already made uncommitted as the gate-1 live
preview. Implement re-assesses them against these tasks; it does not re-type them or commit early.

## Setup

- [X] T001 [P] [SETUP] Verify the worktree is on `feat/260-slot-entry-titles` at `335e82dd`, zero commits ahead, with `_static/` and `__pycache__` ignored.
- [X] T002 [P] [SETUP] Confirm both preview URLs still answer 200 on 8780/8781 and that template pk 324 has the four seeded slots; re-seed with `preview/seed.py` if not.

## Foundational

- [X] T003 [FOUNDATIONAL] Confirm [contracts/entry-modal.md](contracts/entry-modal.md) and [contracts/generate.md](contracts/generate.md): one new query parameter, no new route, no migration.
- [X] T004 [FOUNDATIONAL] `inspection` — read `views.py`, `_entry_form.html` and `entries.js` and identify the exact sites named in the traceability table before touching them.

## US1 — The generated entry names the slot it replaced (P1) 🎯 MVP

**Goal**: the dated service carries the slot's title, not the typed form title or the option's title.
**Independent test**: `check_generate.py` on both worktrees — base `HACKED`/`Ops A`/`Gambar Opsi`, slice `Doa Pembuka`/`Penutup`/`Gambar Penutup`.

- [X] T005 [US1] `test` — write a failing Django test `multimedia.web.test_tatib_templates.SlotTitleGenerationTests.test_fill_in_generated_entry_uses_slot_title` (FR-001, SC-001, US1/AC1): settle a text fill-in titled `Doa Pembuka` with form title `HACKED`, generate, assert `Doa Pembuka`.
- [X] T006 [US1] make T005 pass in `tatib_generate`'s fill-in branch and confirm the template's row is unchanged.
- [X] T007 [US1] `test` — write a failing test `…SlotTitleGenerationTests.test_text_choice_generated_entry_uses_choice_title` (FR-002, SC-002, US1/AC2): choice `Penutup`, option `Ops A`, generated title `Penutup` with the option's text intact.
- [X] T008 [US1] make T007 pass via `_copy_entry`'s optional title override, leaving other call sites untouched.
- [X] T009 [US1] `test` — write a failing test `…SlotTitleGenerationTests.test_media_choice_generated_entry_uses_choice_title` (FR-002, SC-002, US1/AC2): media choice `Gambar Penutup`, option `Gambar Opsi`, generated title `Gambar Penutup` with media identity intact.
- [X] T010 [US1] make T009 pass with the same TEXT/MEDIA guard used for the text choice.

## US2 — The Set modal starts with the slot's title and holds it (P2)

**Goal**: the Title field is prefilled and non-editable on first paint and after a validation error.
**Independent test**: Title `""`/`false` on base vs `Doa Pembuka`/`true` on slice, with `TYPED` rejected.

- [X] T011 [US2] `test` — write a failing test `…SlotTitleFormTests.test_text_set_form_prefills_and_locks_title` (FR-003, SC-003, US2/AC1): `GET web-entry-new?kind=text&tatib=<t>&slot=<fill pk>` returns `#id_title` with the slot title and `readonly`.
- [X] T012 [US2] make T011 pass with `_locked_slot_title`, the `slot` parameter in `entries.js` and the text Title input.
- [X] T013 [US2] `test` — write a failing E2E `tests.e2e.test_slot_title_field.SlotTitleFieldE2ETests.test_set_form_title_prefilled_and_uneditable` (US2/AC1-2): click from the template page through **Use template** → **Set**, read value/`readOnly`, insert `TYPED` with real keystrokes, assert unchanged. Do not run the browser suite now; it is executed at push.
- [X] T014 [US2] make T013 pass in the real page path; keep the test in the tree for the push step.
- [X] T015 [US2] `test` — write a failing test `…SlotTitleFormTests.test_media_set_form_prefills_and_locks_title` (FR-003, US2/AC3) for the media Title input.
- [X] T016 [US2] make T015 pass with the same context flags on the media branch.
- [X] T017 [US2] `test` — write a failing test `…SlotTitleFormTests.test_validation_error_keeps_slot_title_and_readonly` (FR-004, SC-003, US2/AC4): POST `title=HACKED` to `web-entry-validate` with an invalid media form, assert the 400 fragment holds `Liturgi`/`readonly`.
- [X] T018 [US2] make T017 pass in `entry_validate`'s error render.

## US3 — Every other entry modal keeps its own title (P2)

**Goal**: the lock is bound to the fill-in Set path only.
**Independent test**: probe `otherForms` all `""`/`false` on both servers.

- [X] T019 [US3] `test` — write a failing test `…SlotTitleFormTests.test_ordinary_forms_leave_title_editable` (FR-005, US3/AC1): `+ Text` and `+ Media` New forms and an Edit form have no prefill and no `readonly`.
- [X] T020 [US3] make T019 pass through the `pk`/`parent` guard in `entry_form`.
- [X] T021 [US3] `test` — write a failing test `…SlotTitleFormTests.test_add_option_form_leaves_title_editable` (FR-005, US3/AC2): `parent=<choice>` New form has an empty editable Title and saves an option with its own title.
- [X] T022 [US3] make T021 pass; confirm `_entry_parent` still fixes the option's kind.

## Polish

- [X] T023 [Polish] `test` — write and pass `…SlotTitleFormTests.test_empty_slot_title_stays_empty`: an untitled fill-in yields an empty, locked Title and an empty generated title.
- [X] T024 [Polish] `test` — run the named existing module `multimedia.web.test_tatib_templates` with `DATABASE_URL=$(python specs/260-slot-entry-titles/preview/db_url.py gkps260tests)`; covers SC-005, an unsettled choice, template immutability and song/passage behaviour unchanged.
- [X] T025 [Polish] `inspection` — read both TEXT/MEDIA guards in `tatib_generate` and confirm song/passage rows take the source title (assumption 8).
- [X] T026 [Polish] `inspection` — re-run `preview/probe.py` on 8780/8781 and compare every line with the frozen `## UI/UX` table.
- [X] T027 [Polish] `inspection` — re-run `preview/check_generate.py` on both worktrees and confirm the four generated titles and unchanged content.
- [X] T028 [Polish] `inspection` — `git diff --name-only 335e82dd` names only `views.py`, `_entry_form.html` and `entries.js` as behaviour files.
- [ ] T029 [Polish] `manual` — after deployment: from `/`, open a template, **Use template** → **Set**, read the locked title, **Create**, read the generated row's title.
- [X] T030 [Polish] Fold — only at Converged: first commit with spec pack, code, card row and the `reading/R36` replacement block; suite green first.
- [ ] T031 [Delivery] After a separate owner word: verify card ID and patch number again, create the tracker anchor if needed, PR, version/changelog line, card moves and report. No push before that word.
- [X] T032 [Polish] `partial` finding from Convergence pass 1 — replace the Title-fill pins in the three E2E helpers with prefill/`readOnly` assertions against the slot's own title; new E2E module passes as a targeted run.
- [X] T033 [Polish] `partial` finding from Convergence pass 1 — scope row records the behaviour files plus their test pins; `git diff --name-only 335e82dd` confirms no other product file changed.
