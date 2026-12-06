# Implementation Plan: a converted deck keeps the fills its pictures paint

**Spec**: `specs/265-emf-cell-backgrounds/spec.md` (Accepted, Gate 1 2026-12-05)
**Branch**: `fix/265-emf-cell-backgrounds`
**Bump**: `patch` — a defect fix in shipped rendering; no new capability, no interface, model or
dependency change (declared here for Gate 2 per VER-03; applied pre-merge per VER-04 against the
base's `VERSION` `1.37.23` at `daf41f8c` → `1.37.24` unless a sibling lands first).
**Preview**: `specs/265-emf-cell-backgrounds/preview/` — the Gate-1 preview: four before/after
page pairs from the full-pipeline experiment (unchanged by this pack).
**Anchor**: issue #686 (`Refs` only in the PR).

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 (patcher is stdlib-only: `struct`, `zipfile`, `zlib`) |
| Primary dependencies | Django 4.0, WhiteNoise — unchanged; **no new dependency** (D005) |
| Storage | PostgreSQL prod / sqlite tests — untouched; deck bytes stored as-is (US1-AC3) |
| Testing | Django `manage.py test` (classicist, test-first); LibreOffice-dependent tests skip when absent; `pdftoppm` for pixel assertions |
| Target platform | Vercel (`@vercel/python`) + local; conversion via the existing LibreOffice call |
| Project type | Django app; single internal function added to `multimedia/local_media.py` |
| Performance goals | patch runs only on the temp copy, only over EMF parts; ≤ the existing 120 s conversion ceiling, no measurable added latency (FR-004) |
| Constraints | FR-004 freezes the convert command, limits, profile, library record, projector, routes; stored deck bytes/SHA immutable; `.wmf` out of scope |
| Scale / scope | 1 module + 1 test module; 4 EMF parts on the reported deck (18 flipped cells); `CONVERTER_REVISION` `'1'` → `'2'` |

## Constitution Check

No `CONSTITUTION.md` in this repo. N/A (recorded). The slice is a defect fix restoring how
PowerPoint and Google Slides already paint the deck; it introduces no new pattern, dependency or
interface.

Re-checked after Phase 1: pass — Phase 1 added one internal function, a stdlib-only parser and
test fixtures; nothing contradicts a stated principle (no constitution exists to contradict).

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

Seven decisions: D001 patch placement inside `slide_pdf` · D002 stateful qualification contract
(owner decision) · D003 `.pptx` in-place zip span patch · D004 `.ppt` CFB `0xF01A` blip patch ·
D005 stdlib-only parsing · D006 synthetic fixtures, `.ppt` generated at test time · D007
`bump: patch`.

## Phase 1 — Design

- `data-model.md` — `DeckInput`, `MediaPart`, `EMRRecord`, the qualification contract, six invariants.
- `contracts/` — `none` (internal seam only; see `contracts/README.md`).
- `quickstart.md` — how to run and verify.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 qualify + flip, bytes outside unchanged | `multimedia/local_media.py` (`patch_deck_inputs`, EMR walk, zip span patch) | test | synthetic qualifying EMF flips; non-qualifying SHA-identical (SC-003); byte-diff outside spans = 0 |
| FR-002 fail-safe, never fails conversion | `multimedia/local_media.py` (restore-from-source path) | test | truncated / unparseable / over-budget inputs pass through; convert still runs |
| FR-003 revision change → re-convert once | `multimedia/local_media.py::CONVERTER_REVISION` | test | key changes `'1'` → `'2'`; identity unit test + second PDF written (SC-004) |
| FR-004 nothing else changes | `convert_slides`, limits, profile, views — untouched | inspection | diff review; existing assertions unchanged (SC-005) |
| US1 fills appear, only table pages change | full pipeline via `slide_pdf` | test | fixture deck: white-fill count/fraction up in table region (SC-001); reported deck: changed = {2, 11, 13, 14} (SC-002, measured pre-implementation) |
| US2 derivatives regenerate once | revision + identity tests | test | SC-004 |
| US3 only a qualifying EMF is touched | qualification unit tests | test | SC-003; four failing variants byte-identical |
| SC-001 fills in fixture PDF | `pdftoppm` renders in tests | test | before/after operator count + fraction |
| SC-002 only the four reported pages change | page-by-page image diff | manual | reported deck stays out of the repo (D008); measurement recorded in spec/research |
| SC-003 non-qualifying EMF unchanged | SHA-256 of archive part in test | test | — |
| SC-004 re-convert after the change | identity unit + real conversion | test | — |
| SC-005 suite green | `manage.py test multimedia` | test | existing assertions untouched |
| SC-006 `.ppt` deck converts with fills, bytes outside patched ranges unchanged | in-test `--convert-to ppt` fixture (D006) | test | fill count in region + whole-file diff outside ranges |

**Totals**: 11 test · 1 inspection · 1 manual.

## Exit gate (SDD-14 — seven checks, plus quickstart runnability)

- [x] **Requirement coverage** — FR-001–FR-004 and SC-001–SC-006 each have a traceability row
  (above); no requirement is uncovered.
- [x] **Entity coverage** — all five Key Entities are modelled in `data-model.md`: EMF part
  (`MediaPart`), OLE container (`DeckInput.container`), the patch contract (qualification
  section), Derived PDF, Converter revision.
- [x] **Interface coverage** — `contracts/README.md` states `none` explicitly (internal seam
  only), never silently absent.
- [x] **Decision provenance** — `research.md` D001–D007 each carries a Provenance line; the one
  owner decision (D002) is labelled as such with its date.
- [x] **Constitution conformance** — no `CONSTITUTION.md`; N/A recorded in the Constitution Check,
  re-checked after Phase 1.
- [x] **Zero unknowns** — `research.md` header says 0; the `Open` section is empty.
- [x] **Verification declared** — every row's Verified by column reads `test`, `inspection` or
  `manual`; totals stated (11 test · 1 inspection · 1 manual).
- [x] **Quickstart runnability** — the Run command was executed on this branch: 46 tests, OK
  (2026-12-05). The preview path exists; the two not-yet-runnable items are marked with reasons.

No code was written and `tasks.md` was not created at this stage (SDD-14).
