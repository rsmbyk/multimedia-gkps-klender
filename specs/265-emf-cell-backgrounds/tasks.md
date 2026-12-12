# Tasks: a converted deck keeps the fills its pictures paint

**Spec**: `specs/265-emf-cell-backgrounds/spec.md`
**Plan**: `specs/265-emf-cell-backgrounds/plan.md`
**Verification split**: 11 test · 1 inspection · 1 manual

## Phase 1 — Setup

- [x] T001 [P] Fixture helpers in `multimedia/test_local_media.py`: a synthetic EMR-stream
  builder (knobs for the `SETBKMODE` sequence with `SAVEDC`/`RESTOREDC`, `ETO_OPAQUE`, differing
  `SETBKCOLOR`, a non-`(0,0,-1,-1)` `rcl`, no `ExtTextOut`, truncation), a minimal `.pptx` packer
  around one EMF part, and a white-fill counter over a `pdftoppm` render of a PDF page region.

## Phase 2 — Foundational (shared prerequisite: the record walk)

- [x] T002 [P] Test the stateful EMR walk in `multimedia/test_local_media.py`: chain parses
  `HEADER → … → EMR_EOF` with no overrun; truncated / non-4-aligned / corrupt chains are
  rejected; the `SAVEDC`/`RESTOREDC` stack yields the effective `SETBKMODE` and `SETBKCOLOR`
  at each text (FR-001 parse clause, FR-002).
- [x] T003 [P] Implement `_walk_emr()` in `multimedia/local_media.py` — the record chain walk
  with effective DC state, returning either the qualified flip set (offsets of TRANSPARENT
  `SETBKMODE` values) or a refusal (FR-001, contract in `data-model.md`).

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: a `.pptx` and a `.ppt` deck whose EMFs paint cell fills convert with those fills; the
stored deck never changes.
**Independent test**: white-fill operator count inside the table region of the derived PDF,
before vs after (US1 Independent Test).

- [x] T004 [P] [US1] End-to-end `.pptx` test in `multimedia/test_local_media.py`: a synthetic
  qualifying deck converts with fills present in the table region; the source file's SHA is
  unchanged afterwards; a deck with no EMF part passes through byte-identical (SC-001,
  US1-AC3, US1-AC4).
- [x] T005 [P] [US1] `.ppt` round-trip test in `multimedia/test_local_media.py`: generate the
  `.ppt` fixture in-test via `libreoffice --convert-to ppt` from the synthetic `.pptx` (skipped
  when LibreOffice is absent, the `test_real_impress_converts_verified_pptx_when_installed`
  pattern), convert it, assert fills in the table region and a whole-file diff showing every
  byte outside the patched ranges unchanged (SC-006, US1-AC5).
- [x] T006 [US1] Implement the pptx path of `patch_deck_inputs()` in `multimedia/local_media.py`:
  locate `ppt/media/*.emf` entries, raw-deflate decompress, qualify via `_walk_emr`, flip,
  recompress into the original compressed size (zero-pad), write the span, update the two CRC
  fields; entries that do not qualify or do not fit are left byte-identical (FR-001, FR-002
  budget clause, D003).
- [x] T007 [US1] Implement the ppt path of `patch_deck_inputs()` in `multimedia/local_media.py`:
  minimal stdlib compound-file reader (directory, FAT, miniFAT chains), OfficeArt `<HHI>` walk
  of the `Pictures` stream, `0xF01A` blips — zlib payload decompress / qualify / flip /
  recompress in place, raw-EMF payloads patched same-length, anything unrecognized untouched
  (FR-001, FR-002 container clause, D004, D005).
- [x] T008 [US1] Wire the patch into `slide_pdf` in `multimedia/local_media.py`: one call after
  `shutil.copyfile(source, input_path)` (L524) and before `convert(...)` (L526), with the
  restore-pristine-on-failure guard so a patch error restores `source` and the conversion
  proceeds (FR-002, US1-AC3, D001).

## Phase 4 — US2 (P2)

**Goal**: the already-cached derivative of the reported deck regenerates on its next request.
**Independent test**: convert, change the revision, convert again — the second call writes a new
PDF instead of returning the first (US2 Independent Test).

- [x] T009 [P] [US2] Revision tests in `multimedia/test_local_media.py`: the derivative key
  differs from the one built with `CONVERTER_REVISION = '1'`; a second request after the bump
  writes a second PDF rather than returning the first; repeated and concurrent requests then
  share one conversion; the library's record (SHA, name, family, references, deadline) is
  unchanged (SC-004, FR-003, US2-AC1..AC3).
- [x] T010 [US2] Bump `CONVERTER_REVISION` from `'1'` to `'2'` in `multimedia/local_media.py`
  (FR-003, D007's companion constant change).

## Phase 5 — US3 (P3) — proof of the guard

**Goal**: show the contract never touches anything it should not (the guard's implementation
landed in T003, T006, T008).
**Independent test**: non-qualifying EMFs come back byte-identical and their deck converts as
today (US3 Independent Test).

- [x] T011 [P] [US3] Non-qualifying byte-identity tests in `multimedia/test_local_media.py`:
  each failing variant (text under OPAQUE, `ETO_OPAQUE`, differing background colours, other
  rectangle, no `ExtTextOut`, already-OPAQUE) has its archive part's SHA-256 equal before and
  after the patch step (SC-003, US3-AC1, US3-AC2).
- [x] T012 [P] [US3] Fail-safe tests in `multimedia/test_local_media.py`: a truncated/corrupt
  EMF, an unopenable `.ppt` container, and a patch step forced to raise all leave the input
  byte-identical while the conversion still produces a PDF (FR-002, US3-AC3).
- [x] T013 [P] [US3] `.wmf` test in `multimedia/test_local_media.py`: a deck carrying a `.wmf`
  part passes through the patch step with that part byte-identical (US3-AC4).

## Phase 6 — Polish

- [x] T014 [P] Run the full suite —
  `DJANGO_DEVELOPMENT_MODE=True DJANGO_SECRET_KEY=test uv run --with-requirements requirements.txt python manage.py test multimedia`
  — green, with existing assertions unchanged (SC-005).
- [x] T015 [P] Inspection of the diff against FR-004: conversion command, 120-second ceiling,
  2 GB / 400 MB limits, private profile, the library's record, the projector, routes and
  payloads all untouched (FR-004 — inspection row, no test task).
- [ ] T016 Manual check for SC-002: convert the reported deck (kept outside the repo, D008) and
  page-diff all 17 pages — changed set exactly {2, 11, 13, 14}, the other 13 pixel-identical
  (SC-002 — manual row, no test task).

## Phase 7 — Analysis, gate 2, delivery

- [x] T017 Write `analysis.md` (date, artifact SHAs, metrics, findings with Disposition,
  History) and re-run Plan's exit-gate checks against it.
- [x] T018 Present gate 2 to the owner — spec, plan, traceability with the verification split,
  every checklist item unticked, tasks, analysis — through plan mode, and wait for Accept
  (SDD-18).
- [x] T019 After Accept: run the phases in order (Setup → Foundational → US1 → US2 → US3 →
  Polish), marking tasks `[X]` as they land; a failing sequential task halts the run; push only
  on the owner's word (SDD-19, SDD-20).
- [ ] T020 At Converged and Folded: pre-merge commit carries `VERSION` `1.37.24` and the
  `## [Unreleased]` changelog line against `bump: patch`, the typed delta into
  `docs/spec/media-library.md` (R7), the card ITEM-287 moved to done, and the PR opened with
  `Refs #686` — never `Closes` (VER-04, SDD-23, board rules).

## Phase 8 — Convergence

- [x] T017 Write `analysis.md` (date, artifact SHAs, metrics, findings with Disposition,
  History) and re-run Plan's exit-gate checks against it.

Pass 1 recorded in `converge.md` (2026-12-06). Outcome: converged with 1 accepted manual gap
(SC-002 / T016 — reported deck outside repo, D008; A1 accepted at gate 2). No `missing`,
`partial`, `contradicts`, or `unrequested` code gaps.
