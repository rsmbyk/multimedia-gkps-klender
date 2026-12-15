# Quickstart: ISO/IEC 18004 format-bit placement for the TOTP setup QR code

**Spec**: `specs/299-totp-qr-format-bits/spec.md` · See [`data-model.md`](data-model.md) and [`contracts/README.md`](contracts/README.md).

## Prerequisites

- Python 3.11 (`py -3.11`) on Windows for running Django 4.0.1 tests (`DJANGO_DEVELOPMENT_MODE=True`).
- Optional independent decoder check: Node.js + `jsqr` (cached under `%LOCALAPPDATA%\npm-cache\_npx` or installed on demand).

## Setup

From the slice worktree root (`C:/Users/Javan/.gemini/antigravity/worktrees/299-totp-qr-format-bits/multimedia-gkps-klender`):

```powershell
$env:DJANGO_DEVELOPMENT_MODE = "True"
$env:DJANGO_SECRET_KEY = "test-secret-key"
```

## Run

Generate and inspect the SVG for a sample `otpauth://` URI without touching any database:

```powershell
py -3.11 -c "from multimedia.app_settings import qr, totp; print(len(qr.render_qr_svg(totp.build_otpauth_uri('JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP'))))"
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| App settings & QR unit suite | `py -3.11 manage.py test multimedia.app_settings` | All tests pass (`OK`, 0 failures, 0 errors) |
| Django config & migration check | `py -3.11 manage.py check; py -3.11 manage.py makemigrations --check --dry-run` | `System check identified no issues` and `No changes detected` |
| Independent ISO/IEC 18004 (`jsQR`) check | Node script rendering SVGs via `py -3.11` across V1–V10 + `otpauth://` URI and passing pixel RGBA buffer to `jsQR` | 10/10 exact payload matches (`match=true`) |

## Not yet runnable

- Live mobile Google Authenticator QR scan against `https://multimedia-gkps-klender-staging.up.railway.app/settings/security/` — waits until the slice is merged to `develop` and deployed to Railway staging (verified independently against `jsQR` locally in the meantime).
