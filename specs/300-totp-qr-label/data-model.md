# Data Model: Clean single-label TOTP provisioning URI without account suffix

**Spec**: `specs/300-totp-qr-label/spec.md`

## Entities

### TOTP Provisioning URI (`otpauth://totp/...`) (stateless URI value object)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `secret` | 32-char unpadded uppercase Base32 string | Validated by `normalize_secret(secret)` (>= 16 decoded bytes, canonical Base32); raises `ValueError` if invalid | `FR-002` |
| `issuer` | stripped string | Defaults to `DEFAULT_ISSUER = 'Multimedia GKPS Klender'`; `(issuer or '').strip()` | `FR-001`, `FR-002` |
| `account` | stripped string | Defaults to `DEFAULT_ACCOUNT = ''`; `(account or '').strip()` | `FR-001`, `FR-002` |
| `label` | percent-encoded path string | `f'{quote(issuer, safe="")}:{quote(account, safe="")}'` when both `issuer` and `account` are non-empty; `quote(issuer or account, safe='')` when only one is non-empty; raises `ValueError` when both are empty | `FR-002` |
| `issuer_param` | optional query fragment | `f'&issuer={quote(issuer, safe="")}'` included strictly when both `issuer` and `account` are non-empty; omitted otherwise | `FR-002`, `FR-003` |
| `algorithm` | string constant | `'SHA1'` | `FR-002` |
| `digits` | integer constant | `6` (`TOTP_DIGITS`) | `FR-002` |
| `period` | integer constant | `30` (`TOTP_PERIOD`) | `FR-002` |

**Relationships**: Built by `totp.build_otpauth_uri()` (`multimedia/app_settings/totp.py`), invoked with defaults by `totp_qr_view()` (`POST /settings/security/totp-qr/`) before encoding into the `192×192` QR SVG via `qr.render_qr_svg()`, and invoked with `--label` / `--issuer` options by `manage.py generate_settings_totp`.
**Validation**: Both `normalize_secret(secret) is None` and empty `issuer` + `account` fail closed with `ValueError`; reserved URI characters (`:`, `/`, spaces) in `issuer` or `account` are escaped via `urllib.parse.quote(..., safe='')`.
**State transitions**: Stateless pure function (`secret, account, issuer -> otpauth:// URI string`).

## Invariants

- Calling `build_otpauth_uri(secret)` with defaults emits `otpauth://totp/Multimedia%20GKPS%20Klender?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30` (116 bytes for a 32-char secret, fitting QR Version 7 `45×45`, with no `:settings` and no `&issuer=`) (`FR-001`, `FR-002`).
- Calling `build_otpauth_uri(secret, account=..., issuer=...)` with both non-empty emits `Issuer:Account` + `&issuer=Issuer`, keeping spec 298/299 override callers and 160-byte Version 9 (`53×53`) QR coverage intact (`FR-002`, `FR-004`).
- `APP_SETTINGS_TOTP_SECRET` validation, `format_manual_key()`, and RFC 6238 TOTP verification stay completely unchanged (`FR-003`).

## Not modelled

- **Database schema / Django models / migrations**: No models, columns, indexes, or migrations are added or modified; `APP_SETTINGS_TOTP_SECRET` stays environment-only (`app-settings/R2`).
