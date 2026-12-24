# Fold: Media Library row buttons hide again after the preview closes

**Slice**: `304-media-row-preview-focus`
**Date**: 2026-12-16
**Outcome**: Converged (pass 1, `converge.md`), no accepted gaps.

## Capabilities touched

- `media-library` (`docs/spec/media-library.md`)

## Operations

| Capability | Operation | Requirement | Summary |
| --- | --- | --- | --- |
| `media-library` | modified | `R9` | Buttons paint on hover or real keyboard focus; quiet focus restored after a pointer-opened Preview does not paint them, and a keyboard-opened Preview returns visible focus to the row. One scenario added. |

## Counts

- Before: 12 requirements (`R1`–`R12` as numbered in the file).
- After: 12 requirements. No requirement added, removed, or renumbered;
  `R9` modified in place, `R<n>` preserved.

## Not folded

- None — every converged behaviour is in the `R9` delta above. The
  locally-red available-online glyph case is a pre-existing environment
  failure measured identical on unmodified code (`converge.md` note), not
  a behaviour change this slice owns.
