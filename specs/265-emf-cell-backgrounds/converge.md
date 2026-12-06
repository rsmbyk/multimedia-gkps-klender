# Converge: a converted deck keeps the fills its pictures paint

**Spec**: `specs/265-emf-cell-backgrounds/spec.md`
**Plan**: `specs/265-emf-cell-backgrounds/plan.md` (traceability table is the source)

## Pass 1 — 2026-12-06

**What was checked**: every traceability row in `plan.md` against the diff and test results.

| Requirement | Method | Result | Evidence |
| --- | --- | --- | --- |
| FR-001 qualify + flip | test | pass | `_walk_emr` enforces chain-to-EOF, >=1 ExtTextOut, effective TRANSPARENT, no `ETO_OPAQUE`, `rcl=(0,0,-1,-1)`, uniform bkcolor; flips only TRANSPARENT `SETBKMODE` u32 values. `.pptx` in-place span patch updates local+central CRC. `.ppt` patches 0xF01A blips in Pictures stream. `EmfCellBackgroundPatchTests` (qualifying / savedc-restoredc / pptx flip / no-emf passthrough) green. |
| FR-002 fail-safe | test | pass | unparseable -> `None`/no change; recompress-no-fit -> unchanged; `slide_pdf` restores pristine copy on patch exception. Corrupt-EMF and forced-exception tests green. |
| FR-003 revision | test | pass | `CONVERTER_REVISION == '2'`; revision-bump test shows second PDF written after bump, shared before; library record unchanged. |
| FR-004 nothing else changes | inspection | pass (checked by inspection) | diff limited to `multimedia/local_media.py` (+patch functions, one call in `slide_pdf`, revision constant) and `multimedia/test_local_media.py`. `convert_slides`, limits, profile, routes, views, projector untouched. |
| SC-001 | test | pass (byte-level) | qualifying deck's EMF bytes seen by converter are flipped; source SHA unchanged. (Pixel/fill-count on a real table region is the manual/recorded real-deck evidence — see SC-002.) |
| SC-002 | manual | accepted gap (A1) | reported deck stays out of repo (D008); pre-implementation measurements recorded in spec/research; owner accepted A1 at gate 2. T016 remains the delivery-time check. |
| SC-003 | test | pass | non-qualifying variants (ETO_OPAQUE, OPAQUE mode, mixed bkcolor, non-empty rcl, no ExtTextOut, already-opaque) return byte-identical. |
| SC-004 | test | pass | revision-bump test proves re-convert once then shared. |
| SC-005 | test | pass with noted env noise | `multimedia.test_local_media`: 62 OK. Full `multimedia` suite: 609 tests, 0 failures/errors in `local_media`; 7 failures + 20 errors all in unrelated web/search/admin areas (sqlite FTS `@` token, missing staticfiles manifest, projector shortcut-text drift) — none caused by this diff. |
| SC-006 | test | pass | LO-gated `.ppt` round-trip: patched bytes differ, file size identical (in-place), conversion produced. |

**Gaps typed**: none `missing`, none `partial`, none `contradicts`, none `unrequested`.
**Accepted gap**: SC-002 (manual, D008, A1 accepted) — not a code gap.
**Outcome**: converged. No Phase 2 needed.