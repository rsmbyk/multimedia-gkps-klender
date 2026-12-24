# Feature Specification: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Slice**: `specs/299-totp-qr-format-bits`
**Branch**: `fix/299-totp-qr-format-bits`
**Created**: 2026-12-15
**Status**: Accepted
**Input**: Owner report on staging: Google Authenticator cannot scan the QR code shown in `/settings/security/` ("Something went wrong"), while manual setup with the displayed key works.

## User Scenarios & Testing

### US1 — Standard authenticator apps scan the TOTP setup QR code (P1)

**Why this priority**: The QR dialog in `/settings/security/` is the primary onboarding path for TOTP sign-in (`app-settings/R2`); an unreadable QR forces manual 32-character key entry.
**Independent Test**: Generate the QR SVG for the canonical `otpauth://` URI produced by `POST /settings/security/totp-qr/` and decode it with an ISO/IEC 18004-compliant reader; the decoded string equals the exact `otpauth://` URI.

**Acceptance scenarios**

1. **Given** `APP_SETTINGS_TOTP_SECRET` is configured and the owner clicks `Show QR code` on `/settings/security/` (`POST /settings/security/totp-qr/`), **When** the returned SVG QR code is parsed by an ISO/IEC 18004-compliant scanner (such as Google Authenticator), **Then** both format-information strips decode to ECC level `M` and the chosen mask pattern with valid BCH(15, 5), the fixed dark module at `(size - 8, 8)` is dark, and the decoded payload matches the exact `otpauth://totp/...` URI.
2. **Given** UTF-8 payloads spanning QR Versions 1 through 10 (including all 8 mask patterns `0..7` and the 160-byte `otpauth://` URI), **When** encoded to a matrix and rendered to SVG, **Then** every generated QR code carries identical MSB-first format information in both ISO/IEC 18004 Figure 25 locations, preserves the dark module at `(size - 8, 8)`, and decodes back to the exact input text.

### US2 — Automated QR verification catches ISO/IEC 18004 placement regressions (P2)

**Why this priority**: Spec 298's self-written SVG decoder mirrored the same reversed bit-order bug and never verified the vertical strip, split copy, or fixed dark module, allowing an unscannable QR code to pass unit tests.
**Independent Test**: Run the QR test suite against a matrix with bit-reversed format bits, a corrupted split copy, or a cleared dark module, and observe the verifier reject each defect while passing compliant matrices across Versions 1–10 and Masks 0–7.

**Acceptance scenarios**

1. **Given** an SVG QR code rendered by `render_qr_svg()`, **When** verified by the test decoder, **Then** the decoder reads both ISO/IEC 18004 Figure 25 format copies MSB-first (top-left perimeter and bottom-left/top-right split), asserts both copies match the ISO/IEC 18004 Table C.1 BCH(15, 5) code for ECC level `M` and the same mask ID, asserts `(size - 8, 8)` is dark, verifies BCH(18, 6) version info for Versions 7–10, validates Reed-Solomon syndromes, and asserts exact payload recovery.
2. **Given** a reference payload with known ISO/IEC 18004 Table C.1 format strings across all 8 masks (`0..7`), **When** tested directly, **Then** every placed bit coordinate matches the published ISO/IEC 18004 Figure 25 layout.

### Edge Cases

- **When** the winning mask pattern has bit 7 equal to `0` (masks 0, 1, 5, 7, where the broken encoder previously overwrote `(size - 8, 8)` to white), **Then** the fixed dark module at `(size - 8, 8)` remains dark (`True`) and bit 7 is written exclusively to `(8, 8)` and `(8, size - 8)`.
- **When** the payload length triggers Version 7–10 (including standard 32-character Base32 TOTP `otpauth://` URIs at Version 9, 53×53 modules), **Then** both 18-bit version-information blocks and both 15-bit format-information copies remain intact without overlapping data codewords or finder separators.
- **When** the payload reaches the Version 10 ECC-M byte-mode capacity limit or exceeds it, **Then** valid payloads up to capacity encode cleanly and oversized payloads still raise `ValueError`.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | `_apply_format_bits()` MUST write the 15-bit masked BCH(15, 5) format string MSB-first (bit 14 → bit 0) into both ISO/IEC 18004 Figure 25 locations: top-left perimeter `(8,0)..(8,5), (8,7), (8,8), (7,8), (5,8)..(0,8)` and split copy `(size-1,8)..(size-7,8), (8,size-8)..(8,size-1)`. | `app-settings/R2` |
| FR-002 | The fixed dark module at `(size - 8, 8)` MUST remain dark (`True`) after format-bit application for every version (`1..10`) and mask pattern (`0..7`). | `app-settings/R2` |
| FR-003 | The `POST /settings/security/totp-qr/` endpoint, `totp.build_otpauth_uri()`, `totp.format_manual_key()`, modal `<dialog>` markup, `192×192` SVG dimensions, `#FFFFFF` 4-module quiet zone, and `no-store` / `noindex, nofollow` headers MUST remain unchanged. | `app-settings/R2` |
| FR-004 | The QR test suite MUST verify both ISO/IEC 18004 Figure 25 format copies MSB-first against ISO/IEC 18004 Table C.1 values, verify the fixed dark module at `(size - 8, 8)`, and verify round-trip decoding across Versions 1–10 (including all 8 mask patterns and the default `otpauth://` URI). | `app-settings/R2` |

### Key Entities

- **Format Information Bitstring** — 15-bit masked BCH(15, 5) word encoding ECC level `M` (`0b00`) and mask pattern (`0..7`), XORed with `0x5412`, placed MSB-first in two redundant 15-module copies around the finder patterns.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | An independent ISO/IEC 18004 QR decoder (e.g., `jsQR` / Google Authenticator) decodes the generated SVG for the default `otpauth://` URI and Versions 1–10 with 100% exact payload recovery (10/10 versions). | Independent decoder verification across Versions 1–10 + live scan check after deploy |
| SC-002 | Both format-information strips match the published ISO/IEC 18004 Table C.1 bitstrings verbatim and `(size - 8, 8)` is dark for 8/8 mask patterns (`0..7`). | Automated unit test assertions in `multimedia/app_settings/tests.py` |
| SC-003 | Zero regressions in the existing `multimedia.app_settings` test suite. | `py -3.11 manage.py test multimedia.app_settings` exits 0 with 0 failures/errors |

## UI/UX

`n/a — no layout, sizing, colour, typography, copy, or interaction changes; only the ISO/IEC 18004 format-information module bits inside the existing 192×192 QR SVG change so standard authenticator apps can scan it.`

## Assumptions

- Keep pure-Python zero-dependency QR encoding in `multimedia/app_settings/qr.py` (no third-party Python QR dependency added to `requirements.txt`) — preserves the project's dependency-free default and spec 298's design.
- Keep `totp.build_otpauth_uri()` (`Multimedia%20GKPS%20Klender:settings`, `SHA1`, `6` digits, `30` s) and `192×192` SVG size unchanged — Google Authenticator already accepts the manual key and `jsQR` decoded the exact 160-byte URI once format bits were fixed.
- SemVer bump is `patch` (declared formally at Plan) — fixes broken behaviour in an existing feature (`app-settings/R2`) with no new capability or breaking change.

## Clarifications

### Session 2026-12-15

- None required — root cause verified against ISO/IEC 18004 Figure 25, Table C.1, and independent `jsQR` decoding across Versions 1–10; zero `[NEEDS CLARIFICATION]` markers remain.
