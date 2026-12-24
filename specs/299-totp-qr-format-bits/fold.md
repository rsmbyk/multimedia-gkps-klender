# Fold: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Capability**: `docs/spec/app-settings.md`
**Folded at**: 2026-12-15

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `R2` | Clarified that the on-demand `POST /settings/security/totp-qr/` `192×192` SVG conforms to ISO/IEC 18004 Figure 25 and Table C.1 (MSB-first format bits at both top-left and split locations, preserving the `(size - 8, 8)` dark module across Versions 1–10 and Masks `0..7`), adding a matching scenario bullet (requirements count `5 → 5`). |

## Drift guard

- **Files changed in this capability**: `multimedia/app_settings/qr.py`, `multimedia/app_settings/tests.py`
- **Declared no behaviour change**: no — fixes ISO/IEC 18004 format-bit placement in `qr.py` so the QR code scans under `app-settings/R2`.
