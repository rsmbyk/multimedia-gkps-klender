# Requirements Checklist: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Spec**: `specs/299-totp-qr-format-bits/spec.md` · **Created**: 2026-12-15 · **Depth**: Lite

- [x] CHK001 Are both ISO/IEC 18004 Figure 25 format-information coordinate sequences and MSB-first bit ordering unambiguously specified across Versions 1–10? [Clarity, Spec §FR-001]
- [x] CHK002 Is preservation of the fixed dark module at `(size - 8, 8)` explicitly required for every mask pattern (`0..7`) including bit-7-zero masks (`0, 1, 5, 7`)? [Completeness, Spec §Edge Cases, §FR-002]
- [x] CHK003 Are the unchanged surface contracts (`POST /settings/security/totp-qr/`, `otpauth://` URI, manual key, `192×192` SVG, quiet zone, `no-store` / `noindex, nofollow`) consistent with `app-settings/R2`? [Consistency, Spec §FR-003]
- [x] CHK004 Are automated test verification requirements measurable across format strips, Table C.1 BCH(15, 5) codes, dark module preservation, Versions 1–10, and Masks 0–7? [Measurability, Spec §US2, §FR-004, §SC-002]
- [x] CHK005 Are every user story scenario, edge case (Version 7–10 version blocks, Version 10 capacity bounds), and success criterion traceable to `FR-001`–`FR-004` without coverage gaps? [Coverage, Spec §Requirements, §Success Criteria]
- [x] CHK006 Is the `n/a` UI/UX declaration and zero-dependency assumption consistent with keeping the rendered dialog and SVG presentation intact? [Consistency, Spec §UI/UX, §Assumptions]
