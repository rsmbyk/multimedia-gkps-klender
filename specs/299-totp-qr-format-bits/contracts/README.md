# Contracts: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Spec**: `specs/299-totp-qr-format-bits/spec.md`

none — this slice fixes internal QR matrix format-bit placement only; `POST /settings/security/totp-qr/` keeps its existing HTTP contract, JSON shape (`{"svg": ..., "manual_key": ...}`), `192×192` SVG dimensions, `otpauth://` URI format, and `Cache-Control: no-store` / `X-Robots-Tag: noindex, nofollow` headers from spec 298 (`app-settings/R2`).
