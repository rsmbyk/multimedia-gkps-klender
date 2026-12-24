# Convergence: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Spec**: `specs/299-totp-qr-format-bits/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-15

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| — | — | `FR-001` | `multimedia/app_settings/qr.py:224-245` (`_apply_format_bits` writes `fmt >> (14 - idx)` MSB-first to `_FORMAT_COORDS_TL` and `coords_split`); tested by `TotpAndQrTests.test_qr_format_bits_match_iso18004_table_c1_for_all_masks` (`multimedia/app_settings/tests.py:250-257`, OK) |
| — | — | `FR-002` | `multimedia/app_settings/qr.py:233-239` (vertical split ends at `size - 7`, preserving `(size - 8, 8)`); tested by `TotpAndQrTests.test_qr_format_bits_preserve_dark_module_for_all_masks` (`multimedia/app_settings/tests.py:259-268`, OK) |
| — | — | `FR-003` | `multimedia/app_settings/{views,totp}.py` unchanged; `qr.render_qr_svg()` preserves `192×192`, `#FFFFFF` 4-module quiet zone; verified by `test_security_page_and_on_demand_totp_qr_popup_endpoint` & `test_every_settings_and_qr_response_carries_nostore_and_noindex` (39/39 OK) |
| — | — | `FR-004` | `multimedia/app_settings/tests.py:25-115, 250-341` (`_decode_svg_qr` checks both Fig. 25 strips MSB-first against `_ISO18004_FORMAT_M` and `(dim - 8, 8)`); `test_qr_svg_round_trip_across_versions_1_to_10` + negative decoder tests pass (9/9 `TotpAndQrTests` OK) |
| — | — | `US1/AC1` | `TotpAndQrTests.test_qr_svg_round_trip_encodes_valid_iso18004_matrix` + `test_security_page_and_on_demand_totp_qr_popup_endpoint` (OK) |
| — | — | `US1/AC2` | `TotpAndQrTests.test_qr_svg_round_trip_across_versions_1_to_10` + `test_qr_capacity_limit_raises_value_error` (V1–V10, UTF-8, 213-byte max, 214-byte `ValueError`, OK) |
| — | — | `US2/AC1` | `TotpAndQrTests.test_qr_svg_decoder_rejects_broken_format_or_dark_module` (`multimedia/app_settings/tests.py:299-341`, rejects bit reversal, split mismatch, cleared `(dim - 8, 8)`, OK) |
| — | — | `US2/AC2` | `TotpAndQrTests.test_qr_format_bits_match_iso18004_table_c1_for_all_masks` (V1, V7, V9 × masks `0..7`, OK) |
| — | — | `SC-001` | Checked by inspection (`INSP-01`): independent `jsQR` raster decode over real `qr.render_qr_svg()` output matched **10/10** payloads across Versions 1–10 including the 160-byte `otpauth://` URI (V9, 53×53) |
| — | — | `SC-002` | `TotpAndQrTests.test_qr_format_bits_match_iso18004_table_c1_for_all_masks` & `test_qr_format_bits_preserve_dark_module_for_all_masks` (8/8 Table C.1 masks + `(size - 8, 8)` dark, OK) |
| — | — | `SC-003` | `py -3.11 manage.py test multimedia.app_settings` (`Ran 39 tests in 16.068s OK`), `manage.py check` (`0 issues`), `manage.py makemigrations --check --dry-run` (`No changes detected`) |

**Outcome**: Converged — nothing remains (`0 missing · 0 partial · 0 contradicts · 0 unrequested`).
