# Convergence: Clean single-label TOTP provisioning URI without account suffix

**Spec**: `specs/300-totp-qr-label/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-16

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| — | — | `FR-001` | `multimedia/app_settings/totp.py:15-16` (`DEFAULT_ISSUER = 'Multimedia GKPS Klender'`, `DEFAULT_ACCOUNT = ''`); tested by `TotpAndQrTests.test_build_otpauth_uri_default_uses_single_label_without_suffix_or_issuer_param` (`multimedia/app_settings/tests.py:223-232`, OK) |
| — | — | `FR-002` | `multimedia/app_settings/totp.py:72-94` (`build_otpauth_uri` strips whitespace via `.strip()`, percent-encodes with `quote(..., safe='')`, emits single path label omitting `:` and `&issuer=` when only one of `issuer`/`account` is non-empty, emits `Issuer:Account` + `&issuer=Issuer` when both are non-empty, and raises `ValueError` when both are empty); tested by `TotpAndQrTests.test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` (`multimedia/app_settings/tests.py:234-268`, OK) |
| — | — | `FR-003` | `multimedia/app_settings/management/commands/generate_settings_totp.py:10-20` (keeps `--issuer` / `--label` flags and `totp.DEFAULT_*` defaults with clarified `--label` help copy), `multimedia/app_settings/views.py:335-343` (`totp_qr_view` delegates to `totp.build_otpauth_uri(secret)`); tested by `test_totp_generate_secret_and_management_command_output` (`multimedia/app_settings/tests.py:270-299`, OK) & `test_security_page_and_on_demand_totp_qr_popup_endpoint` (`multimedia/app_settings/tests.py:865-922`, OK) |
| — | — | `FR-004` | `multimedia/app_settings/tests.py:223-299, 333-355, 901-908` (`TotpAndQrTests` + `SettingsDirectoryAndSecurityTests` verify default suffix-free URI, overrides, escaping, empty-label rejections, Version 7 for 116-byte default URI, and Version 9 for 160-byte `account='settings'` URI across Versions 1–10, OK) |
| — | — | `US1/AC1` | `multimedia/app_settings/views.py:339-343` + `TotpAndQrTests.test_qr_svg_round_trip_encodes_valid_iso18004_matrix` & `SettingsDirectoryAndSecurityTests.test_security_page_and_on_demand_totp_qr_popup_endpoint` (`multimedia/app_settings/tests.py:301-311, 896-908`, decoded SVG equals `otpauth://totp/Multimedia%20GKPS%20Klender?secret=...&algorithm=SHA1&digits=6&period=30` without `:settings` or `&issuer=`, OK) |
| — | — | `US1/AC2` | `TotpAndQrTests.test_totp_generate_secret_and_management_command_output` (`multimedia/app_settings/tests.py:276-289`, default CLI call outputs clean `Provisioning URI:` without `:settings` or `&issuer=`, OK) |
| — | — | `US2/AC1` | `TotpAndQrTests.test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` & `test_totp_generate_secret_and_management_command_output` (`multimedia/app_settings/tests.py:235-244, 291-299`, explicit `issuer`+`account` and CLI `--issuer`/`--label` flags emit `<issuer>:<account>` + `&issuer=`, OK) |
| — | — | `US2/AC2` | `TotpAndQrTests.test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` (`multimedia/app_settings/tests.py:245-255`, `issuer`-only and `account`-only emit colonless path label without `&issuer=`, OK) |
| — | — | `US2/AC3` | `TotpAndQrTests.test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` (`multimedia/app_settings/tests.py:265-268`, empty/whitespace/`None` for both raise `ValueError`, OK) |
| — | — | `SC-001` | Checked by inspection (`INSP-01`): independent `jsQR` raster decode over real `qr.render_qr_svg()` output matched **10/10** payloads across Versions 1–10 including the 116-byte default `otpauth://` URI (Version 7, viewBox `53`, `hasSettings=false`, `hasIssuer=false`) |
| — | — | `SC-002` | `TotpAndQrTests.test_build_otpauth_uri_handles_overrides_escaping_and_empty_labels` & `test_qr_svg_round_trip_across_versions_1_to_10` (`multimedia/app_settings/tests.py:234-268, 333-355`, OK) |
| — | — | `SC-003` | `py -3.11 manage.py test multimedia.app_settings` (`Ran 41 tests in 10.250s OK`), `manage.py check` (`System check identified no issues (0 silenced)`), `manage.py makemigrations --check --dry-run` (`No changes detected`) |

**Outcome**: Converged — nothing remains (`0 missing · 0 partial · 0 contradicts · 0 unrequested`).
