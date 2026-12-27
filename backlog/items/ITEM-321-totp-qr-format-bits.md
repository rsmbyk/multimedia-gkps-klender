---
id: ITEM-321
status: done
title: 'TOTP setup QR code cannot be scanned by authenticator apps'
type: fix
priority: P1
effort: S
created: 2026-12-15
updated: 2026-12-15
spec: specs/299-totp-qr-format-bits
branch: fix/299-totp-qr-format-bits
pr: 756
issue: 755
closed_at: 2026-12-15
closed_reason: merged into develop via #756
bump: patch
release_version: 1.52.0
---

# ITEM-321: TOTP setup QR code cannot be scanned by authenticator apps

## Summary

`_apply_format_bits()` in `multimedia/app_settings/qr.py` writes the 15-bit format string in reversed bit order, leaves `(8, size - 8)` unwritten in the split copy, and writes 8 bits instead of 7 on the bottom-left strip — overwriting the fixed dark module `(size - 8, 8)` on masks whose bit 7 is `0`. As a result, Google Authenticator cannot scan the `/settings/security/` QR code ("Something went wrong"), even though the manual setup key works.

## Notes

- Owner report on staging (`https://multimedia-gkps-klender-staging.up.railway.app/settings/security/`): scanning the QR code fails in Google Authenticator while manual setup with the displayed key works.
- Root cause confirmed against ISO/IEC 18004 Figure 25 and Table C.1, and reproduced with `jsQR` returning `null` on the current encoder output for the `otpauth://` URI.
- The existing `_decode_svg_qr()` helper in `multimedia/app_settings/tests.py` checked only row 8 using the same inverted `<< i` loop and never verified the vertical strip, split copy, or fixed dark module.

## Acceptance sketch

- Given a TOTP `otpauth://` URI or any UTF-8 payload across QR Versions 1–10 and Masks 0–7, when rendered by `multimedia.app_settings.qr`, then both ISO/IEC 18004 Figure 25 format copies are written MSB-first, `(size - 8, 8)` remains dark, and independent ISO/IEC 18004 decoding recovers the exact payload.
- Given the test suite verifies QR SVGs, when executed, then it validates both format copies MSB-first against ISO/IEC 18004 Table C.1, checks `(size - 8, 8)`, and covers Versions 1–10 and Masks 0–7.

## Links

- Spec: [299](../../specs/299-totp-qr-format-bits/spec.md)
- Related items: [ITEM-320](ITEM-320-app-settings.md)
