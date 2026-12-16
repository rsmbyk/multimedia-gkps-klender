# Quickstart: Clean single-label TOTP provisioning URI without account suffix

**Spec**: `specs/300-totp-qr-label/spec.md` · See [`data-model.md`](data-model.md) and [`contracts/README.md`](contracts/README.md).

## Prerequisites

- Python 3.11 (`py -3.11`) on Windows for running Django 4.0.1 tests (`DJANGO_DEVELOPMENT_MODE=True`).
- Optional independent decoder check: Node.js + `jsqr` (cached under `%LOCALAPPDATA%\npm-cache\_npx` or installed on demand).

## Setup

From the slice worktree root (`C:/Users/Javan/.gemini/antigravity/worktrees/300-totp-qr-label/multimedia-gkps-klender`):

```powershell
$env:DJANGO_DEVELOPMENT_MODE = "True"
$env:DJANGO_SECRET_KEY = "test-secret-key"
```

## Run

Inspect the generated `otpauth://` URI for a sample secret (prints the legacy `:settings` URI until Implement lands, then prints the suffix-free `Multimedia%20GKPS%20Klender` URI):

```powershell
py -3.11 -c "from multimedia.app_settings import totp; print(totp.build_otpauth_uri('JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP'))"
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| App settings & TOTP/QR unit suite | `py -3.11 manage.py test multimedia.app_settings` | All tests pass (`OK`, 0 failures, 0 errors) |
| Django config & migration check | `py -3.11 manage.py check; py -3.11 manage.py makemigrations --check --dry-run` | `System check identified no issues` and `No changes detected` |
| Independent ISO/IEC 18004 (`jsQR`) check | Node script rendering SVGs via `py -3.11` for the default 116-byte URI (Version 7) + V1–V10 and decoding pixel RGBA buffer with `jsQR` | 10/10 exact payload matches (`match=true`) and default URI has no `:settings` / `&issuer=` |

## Not yet runnable

- Live mobile Google Authenticator QR scan against `https://multimedia-gkps-klender-staging.up.railway.app/settings/security/` — waits until the slice is merged to `develop` and deployed to Railway staging (verified independently against `jsQR` locally in the meantime).
