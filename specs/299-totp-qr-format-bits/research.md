# Research: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Spec**: `specs/299-totp-qr-format-bits/spec.md`
**Unknowns remaining**: 0

## D001 — Explicit ISO/IEC 18004 Figure 25 format-bit coordinates

- **Decision**: Replace the loop-index bit shifting in `_apply_format_bits()` (`multimedia/app_settings/qr.py`) with explicit MSB-first coordinate placement (`bit = bool((fmt >> (14 - idx)) & 1)` for `idx in range(15)`) over the two ISO/IEC 18004 Figure 25 sequences:
  - Top-left perimeter (`coords_tl`): `(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8), (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)`.
  - Split copy (`coords_split`): `(size - 1, 8)` through `(size - 7, 8)` (7 bits, stopping before the fixed dark module at `(size - 8, 8)`) followed by `(8, size - 8)` through `(8, size - 1)` (8 bits).
- **Rationale**: The existing implementation had three simultaneous bugs against ISO/IEC 18004 §7.9 Figure 25:
  1. It shifted `(fmt >> i) & 1`, placing LSB (`bit 0`) at `(8, 0)` and MSB (`bit 14`) at `(0, 8)` — backwards relative to ISO/IEC 18004 Figure 25 (MSB `bit 14` at `(8, 0)` and `(size - 1, 8)` down to LSB `bit 0` at `(0, 8)` and `(8, size - 1)`).
  2. Its bottom-left vertical strip ran `for i in range(8)` (`size - 1`..`size - 8`), overwriting the fixed dark module `(size - 8, 8)` whenever bit 7 was `0` (masks 0, 1, 5, 7).
  3. Its top-right horizontal strip started at `i = 8` (`size - 7`..`size - 1`, 7 bits instead of 8), leaving `(8, size - 8)` unwritten.
  Explicit coordinate tuples make every module position self-documenting and impossible to mis-index. Verified in memory against `jsQR`: current `qr.py` returned `null` on the canonical 160-byte `otpauth://` URI, whereas the explicit coordinate layout decoded 10/10 payloads across Versions 1–10.
- **Alternatives considered**:
  - Fixing the existing `if/elif` branch arithmetic in `_apply_format_bits()` — rejected because offset arithmetic (`size - 15 + i`, `15 - i - 1`) obscures which ISO/IEC 18004 bit index maps to which coordinate and caused the bug originally.
  - Adding a third-party Python QR dependency (`qrcode` / `segno`) — rejected to preserve the zero-dependency pure-Python design established in spec 298.
- **Provenance**: research (ISO/IEC 18004:2015 §7.9 Fig. 25, Table C.1; verified against independent `jsQR` decoder).

## D002 — Independent ISO/IEC 18004 test verification

- **Decision**: Fix `_decode_svg_qr()` in `multimedia/app_settings/tests.py` to read BOTH ISO/IEC 18004 Figure 25 format locations MSB-first (`bit 14` at `(8, 0)` / `(size - 1, 8)` down to `bit 0` at `(0, 8)` / `(8, size - 1)`), assert both copies agree and match the published ISO/IEC 18004 Table C.1 ECC-M values (`{0: 0x5412, 1: 0x5125, 2: 0x5E7C, 3: 0x5B4B, 4: 0x45F9, 5: 0x40CE, 6: 0x4F97, 7: 0x4AA0}`), and assert `(dim - 8, 8)` is dark. Add targeted unit tests covering all 8 masks (`0..7`), dark-module preservation on masks `0, 1, 5, 7`, round-trip encoding/decoding across Versions 1–10 (plus V10 capacity overflow `ValueError`), and negative verifier tests rejecting bit-reversed format bits, split-copy mismatches, and a cleared dark module. Supplement automated unit tests with an independent `jsQR` inspection across Versions 1–10 and the default `otpauth://` URI.
- **Rationale**: Spec 298's `_decode_svg_qr()` mirrored the same inverted `<< i` shift along row 8 and never checked column 8, the split strip, or `(dim - 8, 8)`, letting a non-compliant matrix pass unit tests.
- **Alternatives considered**:
  - Bundling `jsQR` or a third-party QR library into `requirements-dev.txt` — unnecessary for routine test runs when the stdlib verifier directly validates both Figure 25 locations, Table C.1 BCH(15, 5), dark module, V7–V10 BCH(18, 6), and RS syndromes, while `jsQR` runs as an independent cross-check during verification.
- **Provenance**: research (`multimedia/app_settings/tests.py`; ISO/IEC 18004 Table C.1).

## D003 — Local test execution lane

- **Decision**: Execute local Django tests via `py -3.11 manage.py test multimedia.app_settings` with `DJANGO_DEVELOPMENT_MODE=True` and `DJANGO_SECRET_KEY` set in environment (leaving `requirements.txt` and Docker/Postgres configs untouched).
- **Rationale**: Host default Python 3.14 lacks stdlib `cgi` required by Django 4.0.1, whereas Python 3.11 (`py -3.11`) is installed on the machine and runs the `app_settings` suite cleanly with zero schema changes.
- **Alternatives considered**: Running via `python` (fails on Python 3.14 `import cgi`).
- **Provenance**: research (spec 297 `research.md` D7; verified host `py -3.11`).

## Open

<!-- empty when Phase 0 is finished; anything here blocks Phase 1 -->
