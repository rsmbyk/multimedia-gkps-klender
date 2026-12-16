# Contracts: Clean single-label TOTP provisioning URI without account suffix

**Spec**: `specs/300-totp-qr-label/spec.md`

## HTTP Contract (`POST /settings/security/totp-qr/`)

Unchanged HTTP/JSON/SVG transport from spec 298 & 299 (`app-settings/R2`):
- Status `200`, headers `Cache-Control: no-store` and `X-Robots-Tag: noindex, nofollow`.
- JSON body `{"svg": <192x192 SVG with 4-module #FFFFFF quiet zone>, "manual_key": "<grouped Base32>"}` (`409` fail-closed when `APP_SETTINGS_TOTP_SECRET` is unset/malformed).

## Provisioning URI Contract (`otpauth://totp/...`)

Applies to both the string encoded in the QR SVG returned by `POST /settings/security/totp-qr/` and the `Provisioning URI:` line printed by `manage.py generate_settings_totp`:

| Mode | Condition | Emitted URI |
| --- | --- | --- |
| Default (no suffix) | `account` blank, `issuer='Multimedia GKPS Klender'` | `otpauth://totp/Multimedia%20GKPS%20Klender?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30` |
| Explicit two-part | Both `issuer` and `account` non-empty after `.strip()` | `otpauth://totp/<quote(issuer, safe='')>:<quote(account, safe='')>?secret=<CANONICAL>&issuer=<quote(issuer, safe='')>&algorithm=SHA1&digits=6&period=30` |
| Single non-empty part | Only one of `issuer` or `account` non-empty after `.strip()` | `otpauth://totp/<quote(single, safe='')>?secret=<CANONICAL>&algorithm=SHA1&digits=6&period=30` |
| Invalid empty label | Both `issuer` and `account` empty/whitespace/`None` | Raises `ValueError` |

## CLI Contract (`manage.py generate_settings_totp`)

```text
manage.py generate_settings_totp [--issuer ISSUER] [--label LABEL]
```

- `--issuer` defaults to `totp.DEFAULT_ISSUER` (`'Multimedia GKPS Klender'`).
- `--label` defaults to `totp.DEFAULT_ACCOUNT` (`''` — optional authenticator account suffix).
