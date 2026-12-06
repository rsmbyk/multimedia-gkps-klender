---
id: ITEM-287
status: done
title: 'Slide tables lose their cell backgrounds in the converted PDF'
type: fix
priority: P1
effort: L
created: 2026-12-05
updated: 2026-12-06
spec: 265-emf-cell-backgrounds
branch: fix/265-emf-cell-backgrounds
pr: 689
issue: 686
closed_at: '2026-12-06'
closed_reason: 'merged into develop (PR #689)'
bump: patch
release_version: '1.37.24'
---

# ITEM-287: Slide tables lose their cell backgrounds in the converted PDF

## Summary

A deck whose tables are embedded EMF pictures renders with the cell backgrounds missing: the
black cell text floats directly on the underlying photo (tatib/318 page 11, page 14) while
PowerPoint and Google Slides show the white cells. Every `EXTTEXTOUTW` in those EMFs reads
`fOptions = 0x0` under an effective `SETBKMODE TRANSPARENT` with a uniform white `SETBKCOLOR`,
and the GDI stream carries no vector fill record at all — the white cells come from the EMF+
payloads LibreOffice's import drops. LibreOffice paints a text run's background only when
bkmode is `OPAQUE`, so every fill is dropped in the PDF the projector shows.

## Notes

- Root cause isolated to LibreOffice's EMF import, not pdf.js: poppler's own render of the
  derived PDF reproduces the app's output exactly.
- Proof (byte level): flipping image18's two `SETBKMODE` records TRANSPARENT → OPAQUE makes LO's
  SVG export produce exactly 25 white fills, one per the file's 25 text records.
- Proof (full pipeline): patching all four deck EMFs under the stateful contract (owner,
  2026-12-05 — record chain parses cleanly to EOF, ≥1 `ExtTextOut`, every one under an effective
  TRANSPARENT bkmode with no `ETO_OPAQUE`, `rcl=(0,0,-1,-1)`, one uniform bkcolor; then flip the
  TRANSPARENT `SETBKMODE` values — 4-byte writes, no offsets touched) takes white fill ops in
  the converted PDF from 103 to 1453, and a 17-page diff touches only pages 2, 11, 13 and 14 —
  the four EMF tables; the other 13 pages are pixel-identical.
- Proof (in place): a `.pptx` zip rewritten this way differs from the original only inside the
  four EMF data spans plus their 8 CRC fields — 0 bytes elsewhere; a `.ppt`'s EMF blips are
  zlib streams in fixed space, and the patched recompression fits (page 11 white fraction
  0.028 → 0.063 on the round-tripped `.ppt`).
- Not a version regression: host LO 26.8.2.2 behaves the same as container 25.2.3.2, and
  ImageMagick delegates EMF to LO, so it is not an independent renderer either.
- Evidence crops and the patcher live in `/tmp/opencode/pptx-bug/` (`report-p{2,11,13,14}-orig-vs-patched.png`,
  `patch_pptx.py`); the reported deck itself stays out of the repo (D008, spec 166).
- Spec 166's cache key already carries LO version + font inventory + a revision constant — a
  conversion-input change must bump that revision or stale derivatives keep the defect.

## Acceptance sketch

- A fixture deck with a qualifying EMF table converts with its cell backgrounds present
  (white-fill count in the derived PDF above zero in the table region).
- An EMF that fails the stateful contract is left byte-identical.
- Pages 2/11/13/14 of the reported deck show white cells; the other 13 pages are unchanged.

## Links

- Spec: —
- Related items: — (render-fidelity precedent: [spec 166](../../specs/166-slides-render-fidelity/spec.md))
