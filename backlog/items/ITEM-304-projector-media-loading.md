---
id: ITEM-304
status: done
title: 'Projector media screens show a loading indicator instead of blank'
type: feat
priority: P2
effort: S
created: 2026-12-12
updated: 2026-12-12
spec: specs/280-projector-media-loading
branch: feat/280-projector-media-loading
pr: #720
issue: #721
closed_at: 2026-12-12
closed_reason: merged into develop (PR #720)
bump: patch
release_version: 1.52.0
---

# ITEM-304: Projector media screens show a loading indicator instead of blank

## Summary

Stepping onto a media screen in the projector window paints blank canvas until the
companion fetch (or PDF paint) settles: the image, audio player, video and PDF/slides
canvas all stay hidden while loading, and only a failure shows the missing-file glyph.
Blank therefore reads the same as an intentional blank rest. While a media entry is
loading or rendering on the projector, the stage SHALL show a quiet ring spinner centred
in the media area — reusing the projector's existing Go To spinner ring — until the media
itself (or the missing glyph on failure) replaces it.

## Notes

- Owner choice (2026-12-12): indicator centred in the media area on the stage, not
  operator-cue-only and not both.
- All five media families: image, audio, video, PDF, slides. Text, song, passage,
  break and rest screens never show it; display-off keeps the stage dark.
- `docs/spec/projector.md` R3 currently says a pending image paints neither picture nor
  glyph; this slice modifies that rule (neither, plus the loading ring) and adds the
  cross-family pending rule.
- Measured in the e2e with the companion response held, following the
  `test_image_display.py` pending pattern.

## Acceptance sketch

- Given a media screen whose fetch is held, when it becomes active, then a 44px ring is
  centred in its media box and the box carries `aria-busy`.
- Given the held fetch is released, then the media paints and the ring is gone; given it
  fails, the missing glyph paints and the ring is gone.
- Given a PDF page turn, then the ring shows until the new page paints.
- Given a text or rest screen, then no ring shows; with reduced motion the ring is static.

## Links

- Spec: specs/280-projector-media-loading/spec.md
- Related: docs/spec/projector.md R3, R6–R8; spec 136 (Go To loading ring);
  spec 243 (navigation loading feedback)
