# Fold: a converted deck keeps the fills its pictures paint

**Capability**: `docs/spec/media-library.md`
**Folded at**: 2026-12-06

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `R7` | qualifying EMF pictures (`.pptx` EMF part / `.ppt` OLE `0xF01A` blip) are patched on the temp copy only: every TRANSPARENT `SETBKMODE` flipped to OPAQUE when the stateful contract holds (clean chain to EOF, ≥1 ExtTextOut, every ExtTextOut under effective TRANSPARENT with no `ETO_OPAQUE` and `rcl=(0,0,-1,-1)`, one uniform bkcolor); non-qualifying / unparseable / over-budget / patch-error cases stay byte-identical and never fail the conversion; converter revision bumps so derivatives regenerate once. |

## Not folded — accepted gap

- **SC-002** (manual): the reported deck's 17-page pixel diff ({2,11,13,14} only) was measured before implementation and recorded in the spec/research, but the deck cannot enter the repo (D008). Owner accepted A1 at gate 2; T016 remains the delivery-time manual check on the real deck.

## Drift guard

- **Files changed in this capability**: `multimedia/local_media.py` (patch functions, one call in `slide_pdf`, `CONVERTER_REVISION`), `multimedia/test_local_media.py` (EmfCellBackgroundPatchTests).
- **Declared no behaviour change**: no — rendering defect fixed (cell fills now appear for qualifying EMFs); conversion command/limits/profile/routes/record/projector unchanged (FR-004).

<!-- A changed file with no delta is CRITICAL; Fold refuses to complete. -->
