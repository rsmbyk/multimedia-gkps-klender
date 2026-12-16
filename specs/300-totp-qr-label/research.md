# Research: Clean single-label TOTP provisioning URI without account suffix

**Spec**: `specs/300-totp-qr-label/spec.md`
**Unknowns remaining**: 0

## D001 — Single-label `otpauth://` URI format when account suffix is empty

- **Decision**: Set `DEFAULT_ACCOUNT = ''` (keeping `DEFAULT_ISSUER = 'Multimedia GKPS Klender'`) in `multimedia/app_settings/totp.py`. In `build_otpauth_uri(secret, account=DEFAULT_ACCOUNT, issuer=DEFAULT_ISSUER)`, strip leading/trailing whitespace on `issuer` and `account` (`(issuer or '').strip()`, `(account or '').strip()`), raise `ValueError` if both are empty, percent-encode label segments with `urllib.parse.quote(..., safe='')`, emit `otpauth://totp/<single>?secret=<canonical>&algorithm=SHA1&digits=6&period=30` (no `:` and no `&issuer=`) when only one of `issuer`/`account` is non-empty, and emit `otpauth://totp/<issuer>:<account>?secret=<canonical>&issuer=<issuer>&algorithm=SHA1&digits=6&period=30` when both are non-empty.
- **Rationale**: Per Google Authenticator's Key URI Format ABNF (`label = accountname / issuer (":" / "%3A") *"%20" accountname`), an unprefixed path label without `&issuer=` renders strictly that single name (`Multimedia GKPS Klender`). Including `&issuer=Multimedia%20GKPS%20Klender` on a colonless path causes Google Authenticator to repeat the string (`Multimedia GKPS Klender (Multimedia GKPS Klender)` or `Multimedia GKPS Klender: Multimedia GKPS Klender`), while a trailing empty account (`Issuer:`) can fail validation. Using `quote(..., safe='')` prevents reserved `:` or `/` characters inside a label from being misinterpreted as delimiter or path separators.
- **Alternatives considered**:
  - Sending `otpauth://totp/Multimedia%20GKPS%20Klender?secret=...&issuer=Multimedia%20GKPS%20Klender` — rejected because Google Authenticator treats a colonless path as the account name and repeats the site name when `&issuer=` matches it.
  - Sending `otpauth://totp/Multimedia%20GKPS%20Klender:?secret=...` with an empty account — rejected because trailing empty accounts can be rejected or display trailing punctuation.
  - Removing `DEFAULT_ACCOUNT` entirely — rejected because existing imports and `manage.py generate_settings_totp` default arguments reference `totp.DEFAULT_ACCOUNT`.
- **Provenance**: research (Google Authenticator Key URI Format specification; verified against `multimedia/app_settings/totp.py` and `multimedia/app_settings/views.py`).

## D002 — Backward-compatible CLI flags in `generate_settings_totp`

- **Decision**: Keep `--issuer` (default `totp.DEFAULT_ISSUER`) and `--label` (default `totp.DEFAULT_ACCOUNT`, now `''`) on `multimedia/app_settings/management/commands/generate_settings_totp.py`, updating `--label` help text to `'Optional authenticator account suffix (omit for single-label URI).'`.
- **Rationale**: Running `manage.py generate_settings_totp` with no flags immediately aligns with `POST /settings/security/totp-qr/` while operators who pass `--label <name>` or `--issuer <name>` explicitly keep working unchanged.
- **Alternatives considered**:
  - Removing `--label` from `generate_settings_totp` — rejected as an unnecessary breaking CLI change.
- **Provenance**: research (`multimedia/app_settings/management/commands/generate_settings_totp.py`).

## D003 — Automated test coverage and QR Version 7/9 preservation

- **Decision**: Run local tests via `py -3.11 manage.py test multimedia.app_settings` (`DJANGO_DEVELOPMENT_MODE=True`, `DJANGO_SECRET_KEY` set). Add unit tests in `TotpAndQrTests` for the default single-label URI, explicit `issuer`+`account`, single-sided overrides, whitespace stripping, reserved characters (`:`, `/`), both-empty `ValueError`, and CLI default + `--label` override; strengthen `SettingsDirectoryAndSecurityTests.test_security_page_and_on_demand_totp_qr_popup_endpoint` to assert the decoded SVG URI has no `:settings` and no `&issuer=`; update `test_qr_svg_round_trip_across_versions_1_to_10` so the 116-byte default URI verifies Version 7 (`45×45`) and `build_otpauth_uri('JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP', account='settings')` (160 bytes) verifies Version 9 (`53×53`). Cross-verify with independent `jsQR` decode (`INSP-01`).
- **Rationale**: Shrinking the default URI from 160 bytes to 116 bytes drops it from QR Version 9 to Version 7; updating the Version 7 and Version 9 test payloads preserves full ISO/IEC 18004 Versions 1–10 test coverage without weakening spec 299's guarantees.
- **Alternatives considered**:
  - Dropping Version 9 coverage from `test_qr_svg_round_trip_across_versions_1_to_10` — rejected because it would weaken spec 299's QR version matrix coverage.
- **Provenance**: research (`multimedia/app_settings/tests.py`, `multimedia/app_settings/qr.py` `_VERSION_SPECS_M`).

## Open

<!-- empty when Phase 0 is finished; anything here blocks Phase 1 -->
